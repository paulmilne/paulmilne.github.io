"""Tidy two side effects of rendering on a Linux runner instead of the Mac.

1. Quarto names compiled assets by a hash of their contents. The runner's Sass build orders a few CSS rules differently, so
   it writes, for example, a new bootstrap-<hash>.min.css that is the same size and does the same thing. Point the
   re-rendered pages back at the copy already in the repository and delete the new one, so every page keeps one stylesheet.
2. Rendering a single page adds its sections to docs/search.json but does not remove sections that no longer exist.
   Drop search entries for re-rendered pages whose anchor is no longer in the page.
Usage: tidy_docs.py page.qmd [page.qmd ...]
"""
import json, os, re, subprocess, sys

def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True).stdout.split()

HASHED = re.compile(r"^(?P<stem>.+)-(?P<hash>[0-9a-f]{32})(?P<ext>(\.min)?\.(css|js))$")
tracked = git("ls-files", "docs/site_libs")
untracked = git("ls-files", "--others", "--exclude-standard", "docs")
pages = [p for p in git("diff", "--name-only", "--", "docs") + untracked if p.endswith(".html")]
for new in [u for u in untracked if u.startswith("docs/site_libs/")]:
    m = HASHED.match(os.path.basename(new))
    if not m:
        continue
    folder = os.path.dirname(new)
    olds = [t for t in tracked if os.path.dirname(t) == folder and (mm := HASHED.match(os.path.basename(t)))
            and mm["stem"] == m["stem"] and mm["ext"] == m["ext"]]
    if len(olds) != 1:
        continue
    old_name, new_name = os.path.basename(olds[0]), os.path.basename(new)
    for p in pages:
        s = open(p, encoding="utf-8").read()
        if new_name in s:
            open(p, "w", encoding="utf-8").write(s.replace(new_name, old_name))
    os.remove(new)
    print(f"kept {old_name} in place of {new_name}")

path = "docs/search.json"
if os.path.exists(path):
    raw = open(path, encoding="utf-8").read(); entries = json.loads(raw)
    rendered = {}
    for q in sys.argv[1:]:
        html = "docs/" + q[:-4] + ".html"
        if os.path.exists(html):
            rendered[q[:-4] + ".html"] = open(html, encoding="utf-8").read()
    keep = []
    for e in entries:
        page, _, frag = e.get("href", "").partition("#")
        if frag and page in rendered and f'id="{frag}"' not in rendered[page]:
            print(f"dropped stale search entry {e['href']}")
            continue
        keep.append(e)
    if len(keep) != len(entries):
        open(path, "w", encoding="utf-8").write(json.dumps(keep, indent=2, ensure_ascii=False))
