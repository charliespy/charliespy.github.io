# frozen_string_literal: true

require "date"
require "open3"
require "time"

# Gives every page and post a `last_modified_at` date: when its content last changed, taken from
# git (the date of the last commit that touched the file). jekyll-sitemap prints it as <lastmod>,
# jekyll-feed as each post's <updated>, and _includes/structured-data.html as dateModified.
#
# Search engines only trust <lastmod> when it is accurate, so the date never comes from "now":
#   - a post or page: the last commit that touched its own file;
#   - the home page: also no older than _config.yml, which holds the name, tagline,
#     description and links it shows (other pages don't follow _config.yml, so a settings
#     tweak doesn't re-date the whole site);
#   - a page that reads _data files (`site.data.NAME` or `site.data["NAME"]` in its own source,
#     e.g. the home page reads experience, projects and publications): the newest of its file
#     and those data files (or data folders);
#   - a page that lists posts (`site.posts`, `site.tags` or `site.categories`, e.g. /blog/ and
#     /blog/tags/): also no older than the newest published post that isn't unlisted, or the
#     last commit that deleted a post;
#   - a blog post: never earlier than its publish date.
# Shared layouts and includes don't count (nor _data they read, like the job title in the
# schema.org data on every page): a design tweak isn't new content. Nor do a post's links to
# other posts (Newer/Older, Related). Any commit to a file counts, front matter included.
# A `last_modified_at:` set by hand (front matter or _config.yml defaults) always wins.
#
# Needs the full git history (the workflow checks out with fetch-depth: 0). In a shallow clone
# every file looks changed in the newest commit, so the plugin sets no dates there and warns.
# Merges count as changing what they brought into the branch, dated when they landed (on a pull
# request build, GitHub's test merge stands in for the squash merge to come).
# Files git doesn't know yet (a draft you haven't committed) use the file's own modified time;
# files git ignores (made by the build, like _data/og_cards.json) don't count.
#
# Not covered: a static .html or .pdf file (none today) is listed by jekyll-sitemap with its
# file time, which on CI is the checkout time, so it would look changed on every deploy. If you
# add one, give an .html file front matter (it then counts as a page), or handle PDFs here.
#
# (The jekyll-last-modified-at gem does the git part, but not the data-file and newest-post
# rules, and it runs git once per file; this reads the whole history in one git call.)
module LastModifiedAt
  class Generator < Jekyll::Generator
    safe true
    priority :highest # before jekyll-sitemap and jekyll-feed read the dates
    CACHE = {} # [site folder, HEAD commit] => commit_dates, for `jekyll serve` rebuilds

    def generate(site)
      @site = site
      @ignored = {}
      @dates = commit_dates
      return unless @dates

      # Posts get their date from the file name. Jekyll gives undated documents in other
      # collections the build time, so only posts use their date as the earliest possible one.
      docs = site.collections.values.flat_map(&:docs)
      docs.each do |doc|
        stamp(doc) { [newest(doc.relative_path), (to_time(doc.date) if doc.collection.label == "posts")].compact.max }
      end

      # Published posts, plus the commit that deleted a post (unpublished drafts and unlisted
      # posts don't count: the lists don't show them, see _plugins/unlisted.rb).
      deleted = @dates.select { |path, _| path.start_with?("_posts/") && !File.exist?(site.in_source_dir(path)) }
      listed = site.posts.docs.reject { |doc| Unlisted.unlisted?(doc) }
      newest_post = [*listed.map { |doc| to_time(doc.data["last_modified_at"]) }, *deleted.values].compact.max
      site.pages.each do |page|
        stamp(page) do
          dates = [newest(page.relative_path)]
          dates << newest("_config.yml") if page.url == "/"
          dates.concat(data_paths(page.content).map { |path| newest(path) })
          dates << newest_post if page.content.match?(/\bsite\.(posts|tags|categories)\b/)
          dates.compact.max
        end
      end
    end

    private

    def stamp(item)
      return unless item.data["last_modified_at"].nil? # [] also sees _config.yml defaults
      return unless File.file?(@site.in_source_dir(item.relative_path))

      date = yield
      item.data["last_modified_at"] = date if date
    end

    # _data files or folders a page's own source reads, relative to the site folder.
    def data_paths(content)
      data_dir = @site.config["data_dir"] || "_data"
      names = content.scan(/\bsite\.data(?:\.([A-Za-z0-9_-]+)|\[\s*["']([^"']+)["']\s*\])/).flatten.compact.uniq
      names.flat_map do |name|
        Dir.glob(["#{name}.{yml,yaml,json,csv,tsv}", name], base: @site.in_source_dir(data_dir))
           .map { |path| File.join(data_dir, path) }
      end
    end

    # Date of the last commit that touched `path` (a file, or anything ever in a folder,
    # relative to the site folder), or its modified time if git doesn't track it (nil if git
    # ignores it). nil if it doesn't exist.
    def newest(path)
      full = @site.in_source_dir(path)
      return nil unless File.exist?(full)

      date = if File.directory?(full)
               prefix = "#{path.chomp('/')}/"
               @dates.select { |file, _| file.start_with?(prefix) }.values.max
             else
               @dates[path]
             end
      return date if date

      # check-ignore succeeds (prints "") only when git ignores the path.
      @ignored[path] = !git("check-ignore", "-q", "--", path).nil? unless @ignored.key?(path)
      @ignored[path] ? nil : File.mtime(full)
    end

    def to_time(value)
      case value
      when Time then value
      when Date then value.to_time
      when String then Jekyll::Utils.parse_date(value, "last_modified_at must be a date").to_time
      end
    end

    # {path => date of the newest commit that touched it}, paths relative to the site folder,
    # from one pass over the history, kept until HEAD moves (so `jekyll serve` rebuilds don't
    # re-read it). nil (with a warning) if there's no usable history.
    def commit_dates
      inside = git("rev-parse", "--is-inside-work-tree")
      if inside != "true"
        Jekyll.logger.warn "LastModifiedAt:", "not a git checkout; pages get no last-modified date"
        return nil
      elsif git("rev-parse", "--is-shallow-repository") == "true"
        Jekyll.logger.warn "LastModifiedAt:", "shallow git clone (use fetch-depth: 0); pages get no last-modified date"
        return nil
      end

      head = git("rev-parse", "HEAD")
      return CACHE[[@site.source, head]] if head && CACHE.key?([@site.source, head])

      # "-z" keeps odd file names intact. Each commit is "\0\1<date>\0" then its file names,
      # each ending in \0 (git puts a newline before the first one). --first-parent -m: a merge
      # lists what it brought in, compared with the branch it landed on. --no-renames: rename
      # detection would need old file contents, which the CI checkout skips.
      log = git("log", "--first-parent", "-m", "--no-renames", "--relative", "--name-only", "-z",
                "--format=%x00%x01%cI", "--", ".")
      unless log
        Jekyll.logger.warn "LastModifiedAt:", "git log failed; pages get no last-modified date"
        return nil
      end

      dates = {}
      current = nil
      log.split("\0").each do |field|
        field = field.delete_prefix("\n")
        next if field.empty?

        if field.start_with?("\1")
          current = Time.iso8601(field.delete_prefix("\1")).localtime
        elsif current
          dates[field] = [dates[field], current].compact.max # newest, whatever order git lists
        end
      end
      CACHE.clear
      CACHE[[@site.source, head]] = dates if head
      dates
    end

    def git(*args)
      out, status = Open3.capture2("git", "-C", @site.source, "-c", "core.quotePath=false", *args, err: File::NULL)
      status.success? ? out.strip : nil
    rescue SystemCallError
      nil
    end
  end
end
