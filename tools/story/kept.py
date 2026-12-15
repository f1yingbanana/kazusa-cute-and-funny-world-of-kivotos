#!/usr/bin/env python3
"""Check that no existing text was lost.

  python3 -I kept.py <path> [<path> ...]     paths inside the template repo: files or folders

For every Markdown file under the paths that existed at git HEAD, each sentence
of the old body must still appear, word for word, in the new file (anywhere in
it). Prints the missing sentences per file; prints "OK" when nothing is missing.
Front matter is not compared. Whitespace, line wrapping, list bullets, quote
marks ('>') and emphasis marks are ignored.
"""
import os, re, subprocess, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def body(t):
    return re.sub(r'\A---\n.*?\n---\n', '', t, flags=re.S)
def norm(t):
    t = re.sub(r'\[\[([^\]|]+)\|([^\]]+)\]\]', r'\2', t)      # [[id|words]] -> words
    t = re.sub(r'\[\[([^\]]+)\]\]', r'\1', t)
    t = re.sub(r'^\s*(>|[-*]|\d+\.)\s*', '', t, flags=re.M)
    t = re.sub(r'[*_`>]', '', t)
    t = t.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    return re.sub(r'\s+', ' ', t).strip().lower()
def sentences(t):
    out = []
    for block in re.split(r'\n\s*\n', body(t)):
        if re.match(r'\s*#', block) and '\n' not in block.strip(): continue   # headings may change
        if re.match(r'\s*Known by:', block): continue
        b = norm(block)
        for s in re.split(r'(?<=[.!?…])\s+(?=[A-Za-z0-9"\'(\[])', b):
            s = s.strip()
            if len(s) >= 12: out.append(s)
    return out
def old(rel):
    r = subprocess.run(['git', '-C', REPO, 'show', 'HEAD:' + rel], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None
def files(p):
    p = os.path.abspath(p)
    if os.path.isdir(p):
        for d, _, fs in os.walk(p):
            for f in fs:
                if f.endswith('.md'): yield os.path.join(d, f)
    else: yield p
bad = 0
tracked = set(subprocess.run(['git', '-C', REPO, 'ls-files'], capture_output=True, text=True).stdout.split('\n'))
seen = set()
for arg in sys.argv[1:]:
    for f in files(arg if os.path.isabs(arg) else os.path.join(REPO, arg)):
        rel = os.path.relpath(f, REPO); seen.add(rel)
        o = old(rel)
        if o is None: continue
        new = norm(body(open(f).read()))
        miss = [s for s in sentences(o) if s not in new]
        if miss:
            bad += 1; print(f'\n{rel}: {len(miss)} old sentence(s) missing')
            for s in miss: print('  - ' + s[:300])
    a = os.path.relpath(os.path.abspath(arg if os.path.isabs(arg) else os.path.join(REPO, arg)), REPO)
    for t in tracked:
        if t.endswith('.md') and (t == a or t.startswith(a.rstrip('/') + '/')) and t not in seen and not os.path.exists(os.path.join(REPO, t)):
            bad += 1; print(f'\n{t}: FILE DELETED')
print('OK' if not bad else f'\n{bad} file(s) lost text')
