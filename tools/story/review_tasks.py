"""Build one canon-review task file per domain. Run after Stage A: python3 -I review_tasks.py"""
import json, os, re, glob, collections
K = os.path.expanduser('~/.cache/kazusa-wiki/kivotos-update'); W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
J = lambda f: json.load(open(f'{K}/ref/{f}'))
arcs, roster, places, lore, asg = J('arcs.json'), J('roster.json'), J('places.json'), J('lore.json'), J('assignments.json')
DIST = ['abydos','arius','du','gehenna','highlander','hyakkiyako','millennium','odyssey','red_winter','shanhaijing','trinity','valkyrie_srt','wild_hunt','world']
exists = lambda kind, i: os.path.exists(f"{W}/shared/wiki/{kind}/{i}.md")
D = {d: collections.OrderedDict(arcs=[], groups=[], lore=[], places=[], people=[], reports=set()) for d in DIST}
def dist(d): return d if d in D else 'world' if d in ('misc', None, '') else 'du'
for a in arcs:
    if a.get('page') is False: continue
    D[dist((a.get('schools') or ['du'])[0])]['arcs'].append(a['id'])
for g in lore['groups_new']: D[dist(g['district'])]['groups'].append(g['id'])
for g in lore['lore_new']: D[dist(g['district'])]['lore'].append(g['id'])
for g in lore.get('wiki_for_existing', []):
    t = open(f"{W}/shared/wiki/concepts/{g['id']}.md").read() if exists('concepts', g['id']) else ''
    D[dist(g['district'])]['groups' if re.search(r'^group: true', t, re.M) else 'lore'].append(g['id'])
for p in places['new']: D[dist(p['district'])]['places'].append(p['id'])
for r in roster:
    if r['tier'] in ('cast', 'page'):
        D[dist(r.get('district') or 'du')]['people'].append(r['id'])
        h = (r.get('home') or {}).get('new')
        if h and r['tier'] == 'cast': D[dist(r.get('district') or 'du')]['places'].append(h)
# reports: by task label
labels = json.load(open(f'{K}/ref/tasks/_labels.json'))
for kind, ls in labels.items():
    for i, lab in enumerate(ls):
        rep = f'{kind}-{i:02d}'
        if kind == 'arcs': D[dist(lab.split()[1])]['reports'].add(rep)
        elif kind == 'schools': D[dist(lab.split()[0])]['reports'].add(rep)
        elif kind == 'npcs':
            ids = re.findall(r'^- ([a-z0-9\-]+)$', open(f'{K}/ref/tasks/{rep}.md').read(), re.M)
            for r in roster:
                if r['id'] in ids: D[dist(r.get('district') or 'du')]['reports'].add(rep)
        elif kind == 'sensei': D['du']['reports'].add(rep)
tasks = []
def emit(name, d, v):
    n = sum(len(v[k]) for k in ('arcs', 'groups', 'lore', 'places', 'people'))
    miss = [i for k in ('arcs', 'groups', 'lore', 'places') for i in v[k] if not exists('concepts', i)] + [i for i in v['people'] if not exists('characters', i)]
    t = f"# Task: canon review — {name}\n\nIn the briefs, K = {K} and WORLD = {W}. Do not spawn subagents.\n\nRead {K}/brief/review-canon.md and follow it exactly. Your task name: `{name}`.\n\nYour pages ({n}). Concept pages are WORLD/shared/wiki/concepts/<id>.md; people are WORLD/shared/wiki/characters/<id>.md (new characters only).\n"
    for k, title in (('arcs', 'Story arcs and events'), ('groups', 'Groups'), ('lore', 'Lore'), ('places', 'Places added in this job'), ('people', 'New characters')):
        if v[k]: t += f"\n{title} ({len(v[k])}):\n" + '\n'.join(f'- {i}' for i in v[k]) + '\n'
    if miss: t += "\nPlanned but not on disk yet (write them if they are yours per the brief, step 6):\n" + '\n'.join(f'- {i}' for i in miss) + '\n'
    reps = sorted(r for r in v['reports'] if os.path.exists(f'{K}/ref/reports/{r}.md'))
    t += "\nWriters' reports to read (K/ref/reports/<name>.md):\n" + '\n'.join(f'- {r}' for r in reps) + '\n'
    if d == 'world': t += "\nAlso yours, as the editor of the world as a whole: write the new lore page `kivotos_recent_history` (name: \"Recent History of Kivotos\"; `known: { everyone: knows }`): the public chronology. The opening says in a paragraph what every student could tell you happened since Sensei arrived; then one section per stretch of `K/ref/timeline.md` §1 (A to F), each a short account in order of what the PUBLIC knows of each arc and event, linking every arc page from `K/ref/arcs.json` once. Public knowledge only (timeline §3 \"Common knowledge\"); secret arcs are left out or appear only as what was seen from outside. Undated, past tense, no `## History`.\n"
    open(f'{K}/ref/tasks/review-{name}.md', 'w').write(t); tasks.append((name, n, len(reps), len(miss)))
for d, v in D.items():
    n = sum(len(v[k]) for k in ('arcs', 'groups', 'lore', 'places', 'people'))
    if n == 0: continue
    if n > 70:   # split a big domain: institutions and people, then places and arcs
        a = dict(v); b = dict(v)
        a = collections.OrderedDict(arcs=[], groups=v['groups'], lore=v['lore'], places=[], people=v['people'], reports=v['reports'])
        b = collections.OrderedDict(arcs=v['arcs'], groups=[], lore=[], places=v['places'], people=[], reports=v['reports'])
        emit(d + '-institutions', d, a); emit(d + '-events-places', d, b)
    else: emit(d, d, v)
os.makedirs(f'{K}/ref/knowledge/_domains', exist_ok=True)
json.dump([t[0] for t in tasks], open(f'{K}/ref/tasks/_review.json', 'w'))
for t in tasks: print(t)
