"""Decide which pages the 'Render changed pages' workflow should render.

Prints one .qmd path per line on stdout. Pages that run Python, R or Julia when rendered are skipped (their packages and data
live on the Mac), with a warning in the workflow log. Listing pages that link to a changed post are added, so titles and
descriptions on the section index and home page stay in step.
Usage: changed_pages.py BEFORE_SHA AFTER_SHA "optional space-separated list of .qmd files"
"""
import os, re, subprocess, sys

before, after, manual = (sys.argv[1:4] + ["", "", ""])[:3]

def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True).stdout.split()

if manual.strip():
    changed = manual.split()
else:
    changed = []
    if before and set(before) != {"0"}:
        changed = git("diff", "--name-only", "--diff-filter=AM", before, after)
    if not changed:
        changed = git("diff", "--name-only", "--diff-filter=AM", "HEAD^", "HEAD")

# Only render what the project renders: the folders listed under project: render: in _quarto.yml, plus top-level pages.
cfg = open("_quarto.yml").read()
included = set(re.findall(r'^\s*-\s*"([^"!*][^"]*)/\*\*"', cfg, re.M))
excluded = set(re.findall(r'^\s*-\s*"!([^"]+)"', cfg, re.M))

EXEC = re.compile(r"^\s*```+\s*\{\s*(python|r|julia)\b", re.M | re.I)
FRONT_EXEC = re.compile(r"^(jupyter|engine)\s*:", re.M)

def executable(path):
    text = open(path, encoding="utf-8").read()
    front = text.split("---", 2)[1] if text.startswith("---") else ""
    return bool(EXEC.search(text) or FRONT_EXEC.search(front))

def front_matter(text):
    return text.split("---", 2)[1] if text.startswith("---") else ""

def front_matter_changed(path):
    """True if the YAML header differs from the previous version (always true for new files and manual runs)."""
    if manual.strip() or not before or set(before) == {"0"}:
        return True
    old = subprocess.run(["git", "show", f"{before}:{path}"], capture_output=True, text=True)
    if old.returncode != 0:
        return True
    return front_matter(old.stdout) != front_matter(open(path, encoding="utf-8").read())

def in_project(path):
    if path in excluded or any(path.startswith(e.rstrip("/") + "/") for e in excluded):
        return False
    top = path.split("/")[0]
    return "/" not in path or top in included

out, seen = [], set()
def add(p):
    if p not in seen and os.path.exists(p):
        seen.add(p); out.append(p)

for f in changed:
    if not f.endswith(".qmd") or f.startswith("docs/") or not os.path.exists(f) or not in_project(f):
        continue
    if executable(f):
        print(f"::warning file={f}::{f} runs Python, R or Julia when rendered, so it was not rendered here. Render it on the Mac.", file=sys.stderr)
        continue
    add(f)
    parts = f.split("/")
    if len(parts) >= 3 and front_matter_changed(f):   # a post's title, date etc. changed: refresh its section listing and the home page
        for lst in (f"{parts[0]}/index.qmd", "index.qmd"):
            if os.path.exists(lst) and not executable(lst):
                add(lst)

print("\n".join(out))
