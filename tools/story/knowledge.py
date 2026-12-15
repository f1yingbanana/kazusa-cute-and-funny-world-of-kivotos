"""Merge the domain knowledge lists into one sheet per character. Run: python3 -I knowledge.py"""
import json, os, glob, collections
K = os.path.expanduser('~/.cache/kazusa-wiki/kivotos-update'); W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
cast = set(os.listdir(f'{W}/workspaces'))
sheets = collections.defaultdict(lambda: {'knows': [], 'partly': [], 'wrong': []})
bad = collections.Counter(); n = 0
for f in sorted(glob.glob(f'{K}/ref/knowledge/_domains/*.json')):
    try: items = json.load(open(f))
    except Exception as e: print('INVALID', f, e); continue
    dom = os.path.basename(f)[:-5]
    for it in items:
        n += 1
        tail = f" (how: {it['how']})" if it.get('how') else ''
        src = f" [{it.get('source','')}; {dom}]"
        for i in it.get('knows', []):
            if i not in cast: bad[i] += 1; continue
            sheets[i]['knows'].append(f"- on `{it.get('page')}`: {it['item']}{tail}{src}")
        for p in it.get('partly', []):
            if p.get('id') not in cast: bad[p.get('id')] += 1; continue
            sheets[p['id']]['partly'].append(f"- on `{it.get('page')}`: you know only this much: {p.get('knows')} (the whole of it, which you do NOT know: {it['item']}){src}")
        for p in it.get('wrong', []):
            if p.get('id') not in cast: bad[p.get('id')] += 1; continue
            sheets[p['id']]['wrong'].append(f"- on `{it.get('page')}`: you believe: {p.get('believes')} (the truth, which you do NOT know: {it['item']}){src}")
for i in sorted(cast):
    s = sheets[i]
    open(f'{K}/ref/knowledge/{i}.md', 'w').write(
        f"# What {i} knows that the public pages leave out\n\nCollected from the timeline's secrets and every writer's notes. Each item names the World Wiki page it is about: put it in this character's own wiki on the page with that id (`wiki/concepts/<id>.md`, or `wiki/characters/<id>.md` for a person), in their voice, with how they learned it. Nothing here goes on a World Wiki page.\n"
        f"\n## Knows ({len(s['knows'])})\n" + ('\n'.join(s['knows']) or '- nothing listed') +
        f"\n\n## Knows only part ({len(s['partly'])})\n" + ('\n'.join(s['partly']) or '- nothing listed') +
        f"\n\n## Is wrong about ({len(s['wrong'])})\n" + ('\n'.join(s['wrong']) or '- nothing listed') + '\n')
sz = sorted((len(sheets[i]['knows']) + len(sheets[i]['partly']) + len(sheets[i]['wrong']), i) for i in cast)
print('items', n, 'characters', len(cast), 'with none', sum(1 for c, _ in sz if c == 0), 'top', sz[-5:])
print('ids named that have no workspace (page-only people or typos):', bad.most_common(30))
