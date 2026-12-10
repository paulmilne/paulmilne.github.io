#!/usr/bin/env python3
"""Control which posts leave this Mac.

Every post (a folder with an index.qmd inside a site section) carries a `publish:` tag in its front matter:

    publish: true      live: committed and pushed to GitHub with its rendered page
    publish: false     held: kept on this Mac until published (the default for a new post with no tag)
    publish: private   never leaves this Mac

and optionally a `series:` tag naming the series it belongs to.

Held and private posts are kept out of git with a managed block in .git/info/exclude (which is itself never committed),
and are marked `draft: true` so Quarto leaves them out of listings, search and the sitemap.

Usage (from the repository root):
    tools/publish.py status [TARGET...]        what is live, held and private, and anything inconsistent
    tools/publish.py publish TARGET...         tag as live (then render, then push)
    tools/publish.py hold TARGET...            tag as held
    tools/publish.py private TARGET...         tag as private
    tools/publish.py push [TARGET...] [--no-push]
                                               commit the targets' source, rendered pages and the listing pages that
                                               show them, then push. With no TARGET, every live post with changes.
    tools/publish.py sync                      rebuild the exclude list and draft flags from the tags

A TARGET is a series name (`safe`), a section (`intelligence/`), a post folder (`complexity/safe-4-transformation`)
or a shell pattern (`intelligence/escape-*`).
"""
import fnmatch, os, re, subprocess, sys

ROOT = subprocess.run(['git', 'rev-parse', '--show-toplevel'], capture_output=True, text=True, check=True).stdout.strip()
os.chdir(ROOT)
SECTIONS = ['posts', 'explainers', 'probability', 'cosmology', 'astronomy', 'sci-fi', 'mechanics', 'sailing', 'electronics',
            'complexity', 'papers', 'ai', 'space', 'geb', 'intelligence', 'information', 'economics', 'world', 'maths', 'advent']
BEGIN, END = '# >>> tools/publish.py: held and private posts (managed, do not edit)', '# <<< tools/publish.py'

def git(*a, check=True):
    return subprocess.run(['git', *a], capture_output=True, text=True, check=check).stdout

# ---------------------------------------------------------------- front matter
def front(path):
    with open(path, encoding='utf-8') as f: text = f.read()
    m = re.match(r'---\n(.*?)\n---\n', text, re.S)
    return text, m
def get(path, key):
    text, m = front(path)
    if not m: return None
    k = re.search(rf'^{key}:\s*(.*?)\s*$', m.group(1), re.M)
    return k.group(1).strip('"\'') if k else None
def put(path, key, value, keep_time=False):
    """set key: value in the front matter (value None removes the key)"""
    st = os.stat(path); text, m = front(path)
    if not m: sys.exit(f'{path}: no front matter')
    head = m.group(1); pat = re.compile(rf'^{key}:.*$\n?', re.M)
    if value is None: new = pat.sub('', head).rstrip('\n')
    elif pat.search(head): new = pat.sub(f'{key}: {value}\n', head, count=1).rstrip('\n')
    else: new = head + f'\n{key}: {value}'
    if new == head: return False
    with open(path, 'w', encoding='utf-8') as f: f.write('---\n' + new + '\n---\n' + text[m.end():])
    if keep_time: os.utime(path, (st.st_atime, st.st_mtime))
    return True

# ---------------------------------------------------------------- posts
def posts():
    out = []
    for sec in SECTIONS:
        if not os.path.isdir(sec): continue
        for d in sorted(os.listdir(sec)):
            q = os.path.join(sec, d, 'index.qmd')
            if d.startswith(('_', '.')) or not os.path.isfile(q): continue
            out.append(dict(dir=f'{sec}/{d}', qmd=q, sec=sec, state=state(q), series=get(q, 'series')))
    return out
def state(q):
    v = (get(q, 'publish') or 'false').lower()
    return 'live' if v == 'true' else 'private' if v == 'private' else 'held'
def select(targets, allp):
    if not targets: return allp
    sel = []
    for t in targets:
        t = t.rstrip('/') if not t.endswith('/') else t
        hit = [p for p in allp if p['series'] == t or p['dir'] == t.rstrip('/') or (t.endswith('/') and p['sec'] == t[:-1])
               or fnmatch.fnmatch(p['dir'], t)]
        if not hit: sys.exit(f'no post or series matches {t!r}')
        sel += [p for p in hit if p not in sel]
    return sel
def html(p): return f"docs/{p['dir']}/index.html"
def tracked(p): return bool(git('ls-files', p['qmd']).strip())
def pushed(p): return subprocess.run(['git', 'cat-file', '-e', f"origin/main:{p['qmd']}"], capture_output=True).returncode == 0

# ---------------------------------------------------------------- sync
def sync(allp, quiet=False):
    for p in allp:   # draft flag follows the tag; keep the file time so the render check is not disturbed needlessly
        want = None if p['state'] == 'live' else 'true'
        if (get(p['qmd'], 'draft') or None) != want: put(p['qmd'], 'draft', want, keep_time=False)
    lines = [BEGIN]
    for p in allp:
        if p['state'] != 'live': lines += [f"/{p['dir']}/", f"/docs/{p['dir']}/"]
    lines.append(END)
    ex = '.git/info/exclude'; os.makedirs(os.path.dirname(ex), exist_ok=True)
    old = open(ex).read() if os.path.exists(ex) else ''
    old = re.sub(re.escape(BEGIN) + r'.*?' + re.escape(END) + r'\n?', '', old, flags=re.S)
    with open(ex, 'w') as f: f.write(old.rstrip('\n') + ('\n' if old.strip() else '') + '\n'.join(lines) + '\n')
    leaks = [p for p in allp if p['state'] != 'live' and tracked(p)]
    if leaks and not quiet:
        print('\nThese held or private posts are already tracked by git, so the exclude list cannot hide them:')
        for p in leaks: print(f"  {p['dir']}  ({'already on GitHub' if pushed(p) else 'committed locally, not pushed'})")
        print('To untrack them (the files stay on disk):  git rm -r --cached <folder> docs/<folder>  then commit.')

# ---------------------------------------------------------------- commands
def status(targets):
    allp = posts(); sel = select(targets, allp)
    for p in sel:
        flags = []
        if p['state'] != 'live' and tracked(p): flags.append('tracked by git' + (', on GitHub' if pushed(p) else ''))
        if p['state'] == 'live':
            if not os.path.exists(html(p)): flags.append('not rendered')
            elif os.path.getmtime(p['qmd']) > os.path.getmtime(html(p)): flags.append('source newer than page')
            if not tracked(p): flags.append('not committed')
            elif not pushed(p): flags.append('not pushed')
        print(f"{p['state']:8s} {p['dir']:58s} {p['series'] or '':22s} {'; '.join(flags)}")
    n = {s: sum(p['state'] == s for p in sel) for s in ('live', 'held', 'private')}
    print(f"\n{len(sel)} posts: {n['live']} live, {n['held']} held, {n['private']} private")

def tag(targets, value):
    allp = posts(); sel = select(targets, allp)
    for p in sel: put(p['qmd'], 'publish', value); p['state'] = state(p['qmd']); print(f"{p['state']:8s} {p['dir']}")
    sync(allp)
    if value == 'true': print('\nNow render (quarto render, or the posts and their section pages), then: tools/publish.py push ' + ' '.join(targets))

LISTINGS = ['docs/index.html', 'docs/search.json', 'docs/sitemap.xml', 'docs/listings.json', 'docs/index.xml']
def push(args):
    nopush = '--no-push' in args; targets = [a for a in args if a != '--no-push']
    allp = posts(); sync(allp, quiet=True)
    sel = [p for p in select(targets, allp) if p['state'] == 'live']
    if not targets: sel = [p for p in sel if git('status', '--porcelain', p['dir'], f"docs/{p['dir']}").strip()]
    if not sel: sys.exit('nothing live to push')
    bad = [p['dir'] for p in sel if not os.path.exists(html(p)) or os.path.getmtime(p['qmd']) > os.path.getmtime(html(p))]
    if bad: sys.exit('render these first:\n  ' + '\n  '.join(bad))
    paths = []
    for p in sel: paths += [p['dir'], f"docs/{p['dir']}"]
    for s in sorted({p['sec'] for p in sel}): paths += [f'{s}/index.qmd', f'docs/{s}/index.html', f'docs/{s}/index.xml']
    paths += LISTINGS
    paths = [x for x in paths if os.path.exists(x)]
    subprocess.run(['git', 'add', '-A', '--', *paths], check=True)
    if not git('diff', '--cached', '--name-only').strip(): sys.exit('nothing to commit')
    names = sorted({p['series'] or p['dir'] for p in sel})
    msg = 'Publish ' + ', '.join(names[:6]) + (' and more' if len(names) > 6 else '')
    subprocess.run(['git', 'commit', '-m', msg], check=True)
    if nopush: print('committed; not pushed (--no-push)')
    else: subprocess.run(['git', 'push', 'origin', 'HEAD'], check=True)

def init():
    """one-off: tag every post. Posts committed to git are live, drafts and untracked posts are held. Adds a series tag
    from the folder name (safe-1-knapsack -> safe). File times are kept so nothing looks newly edited."""
    for p in posts():
        q = p['qmd']
        if get(q, 'publish') is None:
            live = tracked(p) and (get(q, 'draft') or '').lower() != 'true'
            put(q, 'publish', 'true' if live else 'false', keep_time=True)
        if get(q, 'series') is None:
            name = os.path.basename(p['dir'])
            m = re.match(r'^()part-\d+', name) or re.match(r'^(.*?)-part-\d+', name) or re.match(r'^(.*?)-\d+[a-z]?(?:-.*)?$', name)
            s = m.group(1) if m else None
            if p['sec'] == 'advent' or (m and not s): s = p['sec']
            if name.startswith('escape-'): s = 'escape-and-evasion'
            if s: put(q, 'series', s, keep_time=True)
    allp = posts(); sync(allp); status([])

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] in ('-h', '--help'): print(__doc__); sys.exit(0)
    cmd, rest = a[0], a[1:]
    if cmd == 'status': status(rest)
    elif cmd == 'publish': tag(rest, 'true')
    elif cmd == 'hold': tag(rest, 'false')
    elif cmd == 'private': tag(rest, 'private')
    elif cmd == 'push': push(rest)
    elif cmd == 'sync': sync(posts())
    elif cmd == 'init': init()
    else: sys.exit(__doc__)
