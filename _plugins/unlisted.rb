# frozen_string_literal: true

# Unlisted posts: `unlisted: true` in a post's front matter publishes it at its normal
# /blog/<slug>/ link but keeps it off every list on the site, so it can be shared before it goes
# public. Hidden, not private: anyone with the link (or the public repo) can read it.
#
# This file does the parts templates can't:
#   - leaves the post out of sitemap.xml (`sitemap: false`, so IndexNow never hears of it);
#   - marks the page `noindex` (_includes/head.html prints the robots tag);
#   - leaves it out of jekyll-feed's feed.xml.
# The templates skip it themselves: blog/index.html, blog/tags.html, llms.txt and the Newer/Older
# and Related links in _layouts/post.html. _plugins/last_modified.rb skips it when dating the
# post lists. og-cards.json keeps it, so it still gets a link-preview card.
module Unlisted
  def self.unlisted?(post)
    post.data["unlisted"] == true
  end

  Jekyll::Hooks.register :site, :post_read do |site|
    site.posts.docs.each do |post|
      value = post.data["unlisted"]
      if value == true
        post.data["sitemap"] = false
        post.data["noindex"] = true
      elsif !value.nil? && value != false
        Jekyll.logger.warn "Unlisted:", "#{post.relative_path} has unlisted: #{value.inspect}; " \
                                        "only `unlisted: true` hides a post, so it stays listed"
      end
    end
  end

  # jekyll-feed builds feed.xml from its own template, with no setting to skip a post. Add one
  # filter to that template, just before it sorts the posts. If a jekyll-feed update changes
  # that line, stop the build rather than risk putting an unlisted post in the feed.
  FEED_ANCHOR = '{% assign posts = posts | sort: "date" | reverse %}'
  FEED_FILTER = '{% assign posts = posts | where_exp: "post", "post.unlisted != true" %}'

  Jekyll::Hooks.register :site, :pre_render do |site|
    next unless defined?(JekyllFeed::PageWithoutAFile)

    site.pages.grep(JekyllFeed::PageWithoutAFile).each do |feed|
      next if feed.content.include?(FEED_FILTER)
      unless feed.content.include?(FEED_ANCHOR)
        raise Jekyll::Errors::FatalException,
              "Unlisted: jekyll-feed's template changed, so #{feed.url} can't skip unlisted posts. " \
              "Update FEED_ANCHOR in _plugins/unlisted.rb."
      end

      feed.content = feed.content.sub(FEED_ANCHOR, FEED_FILTER + FEED_ANCHOR)
    end
  end
end
