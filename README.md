# charliespy.github.io

Personal website of Charlie Sun, live at <https://charliesun.io>. Built with
[Jekyll](https://jekyllrb.com/) and deployed by GitHub Actions on every push to `main`.

## Editing content

Most content lives in plain data files, so you rarely need to touch HTML:

| What | Where |
|---|---|
| Name, tagline, email, social links | `_config.yml` |
| About text | `index.html` (the "About" section) |
| Publications | `_data/publications.yml` (empty, so the section is hidden; add an entry and it appears) |
| Projects | `_data/projects.yml` |
| Experience | `_data/experience.yml` |
| Hobbies | `_data/misc.yml` |
| Photo and images | `assets/img/` |
| Site icon (favicon) | `favicon.svg`, `favicon.ico`, `apple-touch-icon.png`, `assets/img/icons/`; rebuild all of them with `tools/favicon/make_favicons.py` (setup steps at the top of that file) |

## Writing a blog post

Add a Markdown file to `_posts/` named `YYYY-MM-DD-some-slug.md`:

```markdown
---
title: My post title
type: piece          # "piece" for a longer post, "note" for a short one
tags: [agents, hci]
description: Optional one-line summary shown in the feed.
---
Post body in Markdown.
```

Each post gets its own link-preview card (the image X, LinkedIn and iMessage show), drawn on
deploy by `tools/og/make_og_cards.py`. It uses the post title and a default graphic; optional
`card_kicker`, `card_title`, `card_accent`, `card_art`, `card_labels` and `card_theme` front
matter fine-tune it, and `image:` replaces it with your own picture (all listed at the top of
that file). To see the cards locally, run `bundle exec jekyll build`, then that script, then
`bundle exec jekyll serve` (setup steps at the top of the file).

Notes are shown in full in the feed; pieces show a short excerpt with "Continue reading".
The post appears at `/blog/some-slug/`, in the RSS feed (`/feed.xml`) and on the topics page.

### Sharing a post before it's public

Add `unlisted: true` to a post's front matter and push. The post goes live at its normal
`/blog/some-slug/` link, with a small "Unlisted preview" note at the top, but nothing on the site
points to it: it's left out of the blog list, the topics page, the Newer/Older and Related links,
`/feed.xml`, `/sitemap.xml` (so IndexNow never hears of it), `/llms.txt` and the blog's
last-updated date. Its page also tells search engines not to list it (`noindex`). It still gets
its link-preview card, so the link looks right in iMessage.

To publish it for real, delete the `unlisted: true` line and push. If it sat unlisted for a while,
change the date in its file name to today so it shows up as new at the top of the blog (the link
stays the same: it uses only the `some-slug` part).

Unlisted means hidden, not private: anyone with the link can read it, and the repo is public, so
the post is on GitHub too. Fine for drafts you share with friends, not for anything secret.

## Running locally

```bash
bundle install
bundle exec jekyll serve      # http://localhost:4000
```

## Search engines

Nothing to do by hand: publishing is enough.

- **Google** reads `/sitemap.xml`. Each page there has a `<lastmod>` date: the last commit that
  changed the page (or, for the home page and /misc/, the `_data` file it shows; for /blog/ and
  the topics page, the newest post). `_plugins/last_modified.rb` works this out from git, so the
  dates are only as fresh as the content. The same date is each post's `dateModified`.
- **Bing, Yandex, Naver, Seznam** (and through Bing, ChatGPT search, DuckDuckGo and Copilot) get
  an [IndexNow](https://www.indexnow.org) ping after each deploy, listing only the pages whose
  `<lastmod>` changed since the live site (plus new and removed pages). See
  `tools/indexnow/indexnow.py` and `.github/workflows/indexnow.yml`; the `<hex>.txt` file in the repo root is its (public) key.
  Submissions show up in Bing Webmaster Tools under **IndexNow**.
