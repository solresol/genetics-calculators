#!/usr/bin/env python3
"""Stage exactly the public standalone educational genetics calculator."""
from pathlib import Path
import json
import sys
import shutil
import subprocess

root = Path(__file__).resolve().parent.parent
bundle = root / "dist" / "pedigree_analyzer.html"
dest = root / "dist" / "cloudflare"
html = bundle.read_text(encoding="utf-8")
if "Genetic Pedigree Probability Analyzer" not in html or 'src="script.js"' in html or 'href="styles.css"' in html:
    raise SystemExit("Expected bundled calculator HTML, not unbundled source")
if dest.exists():
    raise SystemExit("Generated dist/cloudflare already exists; remove that generated directory before re-staging.")
dest.mkdir()
shutil.copyfile(bundle, dest / "index.html")
revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
(dest / "build.json").write_text(json.dumps({"revision": revision}) + "\n", encoding="utf-8")
files = [p for p in dest.rglob("*") if p.is_file()]
if {p.name for p in files} != {"index.html", "build.json"}:
    raise SystemExit("Unexpected public asset set")
if any(p.stat().st_size > 25 * 1024**2 for p in files):
    raise SystemExit("Cloudflare Workers Free asset limit exceeded")
print(f"{len(files)} assets; {sum(p.stat().st_size for p in files):,} bytes; largest {max(p.stat().st_size for p in files):,} bytes")

if "--canary" in sys.argv:
    (dest / "_headers").write_text("/*\n  X-Robots-Tag: noindex\n", encoding="utf-8")
