#!/usr/bin/env python3
"""Check every exact public asset, legacy URL and missing-file behavior."""
import argparse
import re
import time
import urllib.error
import urllib.request
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("directory", type=Path)
parser.add_argument("base")
parser.add_argument("--canary", action="store_true")
parser.add_argument("--allow-insights", action="store_true")
opts = parser.parse_args()
base = opts.base.rstrip("/")
files = sorted(p for p in opts.directory.rglob("*") if p.is_file() and p.name != "_headers")
checks = [("/", opts.directory / "index.html"), *[("/" + p.relative_to(opts.directory).as_posix(), p) for p in files]]
mime = {".html": "text/html", ".css": "text/css", ".json": "application/json"}
# Cloudflare Web Analytics can append its own known, external Insights script to production HTML.
beacon = re.compile(
    rb'<script type="module" src="https://static\.cloudflareinsights\.com/beacon\.min\.js/[A-Za-z0-9]+" '
    rb'integrity="sha512-[A-Za-z0-9+/=]+" data-cf-beacon=\'[^\'\r\n]+\' '
    rb'crossorigin="anonymous"></script>\n(?=</body>)'
)
headers = {"User-Agent": "Educational-Game-Deployment-Check/1.0 (+https://github.com/solresol/genetics-calculators)", "Cache-Control": "no-cache"}
def get(path):
    req = urllib.request.Request(base + path, headers=headers)
    return urllib.request.urlopen(req, timeout=25)
def check_all():
    for path, file in checks:
        with get(path) as response:
            data = response.read()
            assert response.status == 200, path
            assert response.headers.get_content_type() == mime[file.suffix], f"{path}: MIME {response.headers.get_content_type()}"
            assert ("noindex" in response.headers.get("X-Robots-Tag", "")) == opts.canary, f"{path}: crawl policy"
            if opts.allow_insights and file.suffix == ".html" and data != file.read_bytes():
                data, count = beacon.subn(b"", data)
                assert count == 1, f"{path}: unexpected HTML transform"
            assert data == file.read_bytes(), f"{path}: asset mismatch"
    try:
        with get("/_not_a_real_game_cloudflare_verification_404") as response:
            raise AssertionError(f"missing path returned {response.status}")
    except urllib.error.HTTPError as exc:
        if exc.code != 404:
            raise
for i in range(6):
    try:
        check_all()
        print(f"{base}: {len(checks)} asset/entry point checks, MIME, crawl policy and 404 matched")
        break
    except urllib.error.HTTPError as exc:
        # A newly deployed asset may briefly return 404 before edge propagation.
        # No retry for authentication, access or any unexpected HTTP error.
        if exc.code != 404 or i == 5:
            raise
        time.sleep(10)
    except AssertionError:
        if i == 5:
            raise
        time.sleep(10)
