"""Tell search engines which pages changed, using IndexNow (https://www.indexnow.org).

IndexNow is one shared "this page changed" ping that Bing, Yandex, Naver, Seznam and others
pass on to each other (Bing's index also feeds ChatGPT search, DuckDuckGo and Copilot). Google
doesn't take part; it reads <lastmod> in /sitemap.xml instead (see _plugins/last_modified.rb).

GitHub Actions runs this in two steps:

1. In .github/workflows/pages.yml, before deploying, `changed` compares the sitemap Jekyll just
   built with the one that is live right now. A page counts as changed if it is new, its
   <lastmod> is newer than the live one (or the live one has none), or it was removed from the
   site (so engines drop it). It prints the list and the exact request it would send, so on its
   own it is a dry run; with --out it also saves the list (the "plan") for step 2.
2. In .github/workflows/indexnow.yml, after a successful deploy from main, `send` waits until
   the public sitemap shows the new deploy (GitHub Pages' cache can lag a few minutes), then
   posts the plan to api.indexnow.org, retrying a couple of times if IndexNow is busy or down.
   If nothing changed it sends nothing. If it still fails, the run shows a warning listing
   the pages, and the deploy still counts as a success.

IndexNow checks that the site owns the key: the key file is <key>.txt in the repo root
(the file name and its contents are the same random hex). The key isn't a secret; anyone can
read it on the live site. To change it, replace that file (and only keep one).

Usage (from the repo root, Python 3.11+, no packages needed):
    bundle exec jekyll build
    python3 tools/indexnow/indexnow.py changed --new _site/sitemap.xml          # dry run
    python3 tools/indexnow/indexnow.py changed --new _site/sitemap.xml --old saved-sitemap.xml
    python3 tools/indexnow/indexnow.py changed --new _site/sitemap.xml --out plan.json
    python3 tools/indexnow/indexnow.py send --plan plan.json                    # really sends
    (to send, the workflow also passes --wait-for <the deployed sitemap>)
"""

from __future__ import annotations

import argparse
import http.client
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

ENDPOINT = "https://api.indexnow.org/indexnow"
MAX_URLS = 10_000  # the most IndexNow takes in one request
RETRY_WAITS = (30, 90)  # seconds to wait before the 2nd and 3rd try
REPO = Path(__file__).resolve().parents[2]
NET_ERRORS = (OSError, http.client.HTTPException)  # URLError and timeouts are OSErrors too
FLOOR = datetime.min.replace(tzinfo=timezone.utc)  # stands in for "no <lastmod>"
NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
USER_AGENT = "charliesun.io-indexnow (+https://github.com/charliespy/charliespy.github.io)"


def warn(message: str) -> None:
    """A yellow warning on the GitHub run page (plain text elsewhere)."""
    if os.environ.get("GITHUB_ACTIONS"):
        # GitHub's escapes, so a multi-line message stays one warning.
        message = message.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
        print(f"::warning title=IndexNow::{message}")
    else:
        print(f"warning: {message}", file=sys.stderr)


def summary(lines: list[str]) -> None:
    """Lines for the run's summary page on GitHub."""
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a", encoding="utf-8") as out:
            out.write("\n".join(lines) + "\n")


def parse_lastmod(text: str | None) -> datetime | None:
    if not text or not text.strip():
        return None
    try:
        when = datetime.fromisoformat(text.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return when if when.tzinfo else when.replace(tzinfo=timezone.utc)


def parse_sitemap(xml: bytes) -> dict[str, datetime | None]:
    """{url: lastmod or None} for every <url> in a sitemap."""
    root = ET.fromstring(xml)
    pages = {}
    for node in root.findall("sm:url", NS):
        loc = (node.findtext("sm:loc", default="", namespaces=NS) or "").strip()
        if loc:
            pages[loc] = parse_lastmod(node.findtext("sm:lastmod", namespaces=NS))
    return pages


def site_root(site: str | None, pages: dict) -> str:
    """The site's address ending in "/", e.g. https://charliesun.io/ (or .../repo/ with a
    baseurl). From --site if given, else the sitemap's home page (the listed page that every
    other one starts with), else the scheme and host of its first page."""
    if site:
        return site.rstrip("/") + "/"
    homes = [url for url in pages if url.endswith("/") and all(other.startswith(url) for other in pages)]
    if homes:
        return min(homes, key=len)
    first = urlsplit(next(iter(pages)))
    return f"{first.scheme}://{first.netloc}/"


def fetch(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


def read_old(source: str) -> bytes | None:
    """The live sitemap (a URL) or a saved one (a file). None if it couldn't be read (any
    error, 404 included: the site has a sitemap, so a 404 means something is off), in which
    case nothing is sent rather than the whole site."""
    if not source.startswith(("http://", "https://")):
        try:
            return Path(source).read_bytes()
        except OSError as err:
            warn(f"couldn't read {source} ({err}); sending nothing")
            return None
    # A miss here means this deploy's changes are never announced (the next deploy compares
    # with a live sitemap that already has them), so try a few times; once for a pull request,
    # where it's only a dry run.
    dry = os.environ.get("GITHUB_EVENT_NAME") == "pull_request"
    for wait in (0,) if dry else (0, *RETRY_WAITS):
        time.sleep(wait)
        try:
            # The query string skips the CDN's cached copy, so this is what's really live now.
            return fetch(f"{source}?t={int(time.time())}")
        except urllib.error.HTTPError as err:
            error = f"HTTP {err.code}"
        except NET_ERRORS as err:
            error = str(err)
    warn(f"couldn't read the live sitemap {source} ({error}); this deploy's changes won't be announced")
    return None


def changed_urls(old: dict[str, datetime | None], new: dict[str, datetime | None]) -> list[str]:
    """New pages, pages with a newer <lastmod>, then removed pages. Newest first."""
    updated = [
        url for url, when in new.items()
        if url not in old or (when is not None and (old[url] is None or when > old[url]))
    ]
    updated.sort(key=lambda url: new[url] or FLOOR, reverse=True)
    removed = sorted(url for url in old if url not in new)
    return updated + removed


def find_key() -> str:
    """The IndexNow key: the one <hex>.txt file in the repo root whose contents match its name."""
    keys = [
        path.stem for path in REPO.glob("*.txt")
        if re.fullmatch(r"[0-9a-f]{8,128}", path.stem) and path.read_text().strip() == path.stem
    ]
    if len(keys) != 1:
        raise ValueError(f"expected one IndexNow key file (<hex>.txt) in the repo root, found {len(keys)}")
    return keys[0]


def build_payload(root: str, urls: list[str]) -> dict:
    """The IndexNow request body. Every URL must be on the site's host; others are dropped."""
    host = urlsplit(root).hostname or ""
    same_host = [url for url in urls if urlsplit(url).hostname == host]
    if len(same_host) < len(urls):
        warn(f"skipping {len(urls) - len(same_host)} address(es) not on {host}")
    key = find_key()
    return {"host": host, "key": key, "keyLocation": f"{root}{key}.txt", "urlList": same_host}


def cmd_changed(args: argparse.Namespace) -> int:
    def save(root: str | None, urls: list[str]) -> None:
        if args.out:
            Path(args.out).write_text(json.dumps({"site": root, "urls": urls}, indent=2) + "\n")

    new = parse_sitemap(Path(args.new).read_bytes())
    if not new:
        warn(f"{args.new} lists no pages; sending nothing")
        save(None, [])
        return 0
    root = site_root(args.site, new)
    old_source = args.old or f"{root}sitemap.xml"
    raw = read_old(old_source)
    try:
        old = parse_sitemap(raw) if raw is not None else None
    except ET.ParseError as err:
        warn(f"the live sitemap isn't valid XML ({err}); sending nothing this time")
        old = None
    if old is None:
        save(root, [])
        return 0

    urls = changed_urls(old, new)
    if len(urls) > MAX_URLS:
        warn(f"{len(urls)} pages changed; sending only {MAX_URLS} (newest first)")
        urls = urls[:MAX_URLS]
    save(root, urls)

    print(f"Compared {args.new} ({len(new)} pages) with {old_source} ({len(old)} pages).")
    if not urls:
        print("Nothing changed, so nothing would be sent.")
        summary(["### IndexNow", "", "No pages changed since the live site; nothing to send."])
        return 0
    print(f"{len(urls)} changed page(s):")
    for url in urls:
        mark = "removed" if url not in new else ("new" if url not in old else "updated")
        print(f"  {mark:8} {url}  (lastmod {old.get(url) or '-'} -> {new.get(url) or '-'})")
    try:
        payload = build_payload(root, urls)
        print(f"\nRequest it would send (POST {ENDPOINT}):")
        print(json.dumps(payload, indent=2))
    except ValueError as err:
        warn(str(err))
    summary(["### IndexNow", "", f"{len(urls)} page(s) changed compared with the live site (sent only after a deploy from main):", ""]
            + [f"- {url}" for url in urls])
    return 0


def shows_deploy(live: dict, want: dict, gone: list[str]) -> bool:
    """True if the live sitemap shows this deploy: every page of it is live and at least as
    new, and the pages it removed (`gone`) are no longer listed. A later deploy that is
    already live counts too, unless it removed pages; then the wait runs to its time limit
    and sends anyway."""
    return not any(url in live for url in gone) and all(
        url in live and (live[url] or FLOOR) >= (when or FLOOR) for url, when in want.items()
    )


def wait_until_live(built: Path, root: str, urls: list[str], timeout: int) -> None:
    """Wait until the public sitemap (the CDN's copy, as search engines see it) shows the
    deploy. GitHub Pages' CDN can keep serving old pages for a few minutes after a deploy;
    announcing before then could let an engine read the old version. Gives up (and sends
    anyway) after `timeout` seconds."""
    try:
        want = parse_sitemap(built.read_bytes())
    except (OSError, ET.ParseError) as err:
        warn(f"couldn't read the deployed sitemap {built} ({err}); sending without waiting")
        return
    gone = [url for url in urls if url not in want]
    url = f"{root}sitemap.xml"
    deadline = time.monotonic() + timeout
    while True:
        try:
            if shows_deploy(parse_sitemap(fetch(url)), want, gone):
                print(f"{url} shows the new deploy.")
                return
        except (*NET_ERRORS, ET.ParseError):
            pass
        if time.monotonic() >= deadline:
            warn(f"{url} still didn't show the new deploy after {timeout}s; sending anyway")
            return
        print(f"Waiting for {url} to show the new deploy...")
        time.sleep(30)


def post(payload: dict) -> tuple[int | None, str]:
    """POST to IndexNow; (HTTP status, reply), status None if it couldn't be reached."""
    request = urllib.request.Request(
        ENDPOINT, data=json.dumps(payload).encode(), method="POST",
        headers={"Content-Type": "application/json; charset=utf-8", "User-Agent": USER_AGENT},
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.status, response.read().decode(errors="replace").strip()
    except urllib.error.HTTPError as err:
        return err.code, err.read().decode(errors="replace").strip()
    except NET_ERRORS as err:
        return None, str(err)


def cmd_send(args: argparse.Namespace) -> int:
    try:
        plan = json.loads(Path(args.plan).read_text())
        root, urls = plan.get("site"), plan["urls"]
        if not isinstance(urls, list) or not all(isinstance(url, str) for url in urls):
            raise ValueError("urls must be a list of addresses")
    except (OSError, ValueError, KeyError, AttributeError) as err:
        warn(f"couldn't read the plan {args.plan} ({err}); sending nothing")
        return 0
    if not urls:
        print("Nothing changed; nothing sent.")
        return 0
    root = site_root(args.site or root, dict.fromkeys(urls))
    try:
        payload = build_payload(root, urls)
    except ValueError as err:
        warn(f"{err}; sending nothing")
        return 0
    if not payload["urlList"]:
        warn(f"none of the addresses are on {payload['host']}; sending nothing")
        return 0
    if args.wait_for:
        wait_until_live(Path(args.wait_for), root, payload["urlList"], args.timeout)

    print(f"Sending {len(payload['urlList'])} address(es) to {ENDPOINT}:")
    for url in payload["urlList"]:
        print(f"  {url}")
    # 200 = received, 202 = received, key check still pending. 429 (too many requests), 5xx and
    # network errors are worth another try; 400 (bad request), 403 (key not valid) and 422
    # (addresses don't match the host) are not.
    for attempt, wait in enumerate((0, *RETRY_WAITS), start=1):
        if wait:
            print(f"Trying again in {wait}s...")
            time.sleep(wait)
        status, reply = post(payload)
        print(f"Try {attempt}: " + (f"HTTP {status}" if status else "no answer") + (f": {reply}" if reply else ""))
        if status in (200, 202):
            summary(["### IndexNow", "", f"Sent {len(payload['urlList'])} address(es); IndexNow answered HTTP {status}."])
            return 0
        if status is not None and status != 429 and status < 500:
            break

    reason = f"HTTP {status}" if status else "couldn't reach it"
    warn(f"IndexNow didn't take the submission ({reason}: {reply[:200]}). The deploy is fine; "
         f"these pages weren't announced. To retry, re-run this workflow run from the Actions tab "
         f"(within 7 days): {' '.join(payload['urlList'])}")
    summary(["### IndexNow", "", f"Submission failed ({reason}). Not announced:", ""]
            + [f"- {url}" for url in payload["urlList"]])
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    changed = sub.add_parser("changed", help="list pages that changed since the live site (dry run)")
    changed.add_argument("--new", required=True, help="the freshly built sitemap, e.g. _site/sitemap.xml")
    changed.add_argument("--old", help="the sitemap to compare with: a URL or a file (default: the live one)")
    changed.add_argument("--site", help="the site's address, e.g. https://charliesun.io (default: from the sitemap)")
    changed.add_argument("--out", help="save the list here (a JSON plan for `send`)")
    changed.set_defaults(run=cmd_changed)
    send = sub.add_parser("send", help="send a saved plan to IndexNow")
    send.add_argument("--plan", required=True, help="the JSON plan `changed --out` saved")
    send.add_argument("--site", help="the site's address (default: the one in the plan)")
    send.add_argument("--wait-for", help="the deployed sitemap file: wait until the public one matches it")
    send.add_argument("--timeout", type=int, default=600, help="longest wait for --wait-for, in seconds")
    send.set_defaults(run=cmd_send)
    args = parser.parse_args()
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())
