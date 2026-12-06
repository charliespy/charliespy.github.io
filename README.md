# charliespy.github.io

Personal website of Charlie Sun, live at <https://charliesun.io>. Built with
[Jekyll](https://jekyllrb.com/) and deployed by GitHub Actions on every push to `main`.

## Editing content

Most content lives in plain data files, so you rarely need to touch HTML:

| What | Where |
|---|---|
| Name, tagline, email, social links | `_config.yml` |
| About text | `index.html` (the "About" section) |
| Publications | `_data/publications.yml` (empty; copy the commented example) |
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
