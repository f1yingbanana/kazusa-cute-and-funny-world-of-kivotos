"""Slice the digests for planners and writers. Run after digests are complete:  python3 -I extract.py"""
import os, re, glob, json, collections
K = os.path.expanduser('~/.cache/kazusa-wiki/kivotos-update')
T = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D = sorted(glob.glob(K + '/digests/*/*.md'))
def unit(f): return os.path.relpath(f, K + '/digests')[:-3]
def sections(t):
    out = collections.OrderedDict(); cur = None
    for line in t.split('\n'):
        m = re.match(r'^## +(.*?)\s*$', line)
        if m: cur = m.group(1).strip().lower(); out[cur] = []
        elif cur: out[cur].append(line)
        elif line.startswith('# '): out['_title'] = [line[2:].strip()]
    return {k: '\n'.join(v).strip() for k, v in out.items()}
def people(body):
    out = []; cur = None
    for line in body.split('\n'):
        m = re.match(r'^### +(.*?)\s*$', line)
        if m: cur = [m.group(1), []]; out.append(cur)
        elif cur: cur[1].append(line)
    return [(h, '\n'.join(b).strip()) for h, b in out]
os.makedirs(K + '/ref/by-character', exist_ok=True)
cast = sorted(f[:-3] for f in os.listdir(T + '/shared/wiki/characters'))
over, npcs, places, lore = [], [], [], []
by = collections.defaultdict(list)
units_of = collections.defaultdict(list)
for f in D:
    u = unit(f); s = sections(open(f).read()); title = s.get('_title', u)
    over.append(f"\n# [{u}] {title}\n\n## Placement\n{s.get('placement','')}\n\n## Public and private\n{s.get('public and private','')}\n\n## Open threads\n{s.get('open threads','')}\n")
    ppl = people(s.get('people', ''))
    rel = [l for l in s.get('relationships', '').split('\n') if l.strip()]
    sec = s.get('public and private', '')
    for h, b in ppl:
        if re.match(r'NPC:', h, re.I):
            npcs.append(f"\n### {h}  — in [{u}] {title}\n{b}")
        else:
            cid = re.split(r'[\s(]', h.strip('`'))[0].strip('`')
            if cid in cast:
                units_of[cid].append(u)
                mine = [l for l in rel if cid in l]
                given = cid.split('-')[0].capitalize()
                secl = [l for l in sec.split('\n') if cid in l or given in l]
                by[cid].append(f"\n# [{u}] {title}\n{s.get('placement','').splitlines()[0] if s.get('placement') else ''}\n\n## You in this story\n{b}\n\n## Relationships shown\n" + '\n'.join(mine) + ("\n\n## Public/secret lines that mention you\n" + '\n'.join(secl) if secl else '') + '\n')
    npc_rel = [l for l in rel if 'NPC:' in l]
    if npc_rel: npcs.append(f"\n(relationships in [{u}])\n" + '\n'.join(npc_rel))
    for l in s.get('places', '').split('\n'):
        if l.strip(): places.append(f"[{u}] {l.strip()}")
    for l in s.get('groups and lore', '').split('\n'):
        if l.strip(): lore.append(f"[{u}] {l.strip()}")
open(K + '/ref/digest-overview.md', 'w').write('# Every story digest: placement, what is public or secret, open threads\n' + ''.join(over))
open(K + '/ref/digest-npcs.md', 'w').write('# Every NPC entry from the digests\n' + '\n'.join(npcs))
open(K + '/ref/digest-places.md', 'w').write('# Every place line from the digests\n' + '\n'.join(places))
open(K + '/ref/digest-lore.md', 'w').write('# Every group/lore line from the digests\n' + '\n'.join(lore))
for cid in cast:
    open(K + f'/ref/by-character/{cid}.md', 'w').write(f'# Where {cid} appears in the story digests ({len(by[cid])} stories)\n\nFull digests: K/digests/<unit>.md for each [unit] below.\n' + ''.join(by[cid]))
json.dump(units_of, open(K + '/ref/units-by-character.json', 'w'), indent=0)
for n in ('digest-overview', 'digest-npcs', 'digest-places', 'digest-lore'):
    print(n, os.path.getsize(K + f'/ref/{n}.md'))
sz = sorted((os.path.getsize(K + f'/ref/by-character/{c}.md'), c) for c in cast)
print('by-character min/median/max', sz[0], sz[len(sz)//2], sz[-1])
print('cast with no story:', [c for c in cast if not by[c]])
