"""Turn the plans into explicit work lists for writers. Run: python3 -I assign.py"""
import json, os, re, collections
K = os.path.expanduser('~/.cache/kazusa-wiki/kivotos-update')
T = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
J = lambda f: json.load(open(f'{K}/ref/{f}'))
arcs, roster, places, lore = J('arcs.json'), J('roster.json'), J('places.json'), J('lore.json')
speakers = J('speakers.json')
def chunks(xs, n):
    k = max(1, -(-len(xs) // n)); size = -(-len(xs) // k)
    return [xs[i:i + size] for i in range(0, len(xs), size)]
out = {}
# ---- arcs: group by first school, 4 per writer (main story arcs weigh double)
A = [a for a in arcs if a.get('page') is not False]
by = collections.defaultdict(list)
for a in A: by[(a.get('schools') or ['misc'])[0]].append(a)
arc_tasks = []
for school, xs in sorted(by.items()):
    cur, w = [], 0
    for a in xs:
        wt = sum(2 if u.startswith('main/') else 1 for u in a['units'])
        if cur and w + wt > 6: arc_tasks.append({'label': f'arcs {school} {len(arc_tasks)+1}', 'ids': cur}); cur, w = [], 0
        cur.append(a['id']); w += wt
    if cur: arc_tasks.append({'label': f'arcs {school} {len(arc_tasks)+1}', 'ids': cur})
out['arcs'] = arc_tasks
# ---- schools
D = collections.defaultdict(lambda: {'groups_new': [], 'lore_new': [], 'existing': [], 'places_new': []})
for g in lore['groups_new']: D[g['district']]['groups_new'].append(g['id'])
for g in lore['lore_new']: D[g['district']]['lore_new'].append(g['id'])
arc_ids = {a['id'] for a in arcs}
for g in lore.get('wiki_for_existing', []):
    if g['id'] not in arc_ids and os.path.exists(f"{T}/shared/wiki/concepts/{g['id']}.md"): D[g['district']]['existing'].append(g['id'])
for p in places['new']: D[p['district']]['places_new'].append(p['id'])
school_tasks = []
for d, v in sorted(D.items()):
    pages = [('new group', i) for i in v['groups_new']] + [('new lore', i) for i in v['lore_new']] + [('existing', i) for i in v['existing']]
    parts = chunks(pages, 14) if pages else []
    for n, part in enumerate(parts):
        school_tasks.append({'label': f'{d} pages {n+1}/{len(parts)}', 'district': d, 'pages': part, 'places': [], 'existing_places': False})
    pl = chunks(v['places_new'], 14) if v['places_new'] else [[]]
    for n, part in enumerate(pl):
        school_tasks.append({'label': f'{d} places {n+1}/{len(pl)}', 'district': d, 'pages': [], 'places': part, 'existing_places': n == 0})
out['schools'] = school_tasks
# ---- npcs
cast = [r for r in roster if r['tier'] == 'cast']; page = [r for r in roster if r['tier'] == 'page']
npc_tasks = [{'label': f"npc {r['id']}", 'ids': [r['id']]} for r in cast if r.get('weight') == 'major']
def homekey(r):
    h = r.get('home') or {}
    return (r.get('faction') or r.get('district') or '', h.get('new') or h.get('place') or '')
minor = [r['id'] for r in sorted((r for r in cast if r.get('weight') != 'major'), key=homekey)]
npc_tasks += [{'label': 'npcs ' + ', '.join(c)[:40], 'ids': c} for c in chunks(minor, 3)]
npc_tasks += [{'label': 'pages ' + ', '.join(c)[:40], 'ids': c} for c in chunks([r['id'] for r in page], 4)]
out['npcs'] = npc_tasks
# ---- art
art = json.load(open(f'{K}/ref/npc-art.json'))
out['art_candidates'] = [r['id'] for r in cast]
# ---- sensei
out['sensei'] = [{'label': 'sensei core', 'part': 'core', 'ids': []}, {'label': 'arona', 'part': 'arona', 'ids': []}] + [{'label': f'sensei memories {n+1}', 'part': 'memories', 'ids': c} for n, c in enumerate(chunks([a['id'] for a in A], 9))]
# ---- characters
lines = {k: c for c, k in speakers['cast']}
have = sorted(f[:-3] for f in os.listdir(T + '/shared/wiki/characters') if f[:-3] not in ('sensei', 'arona') and os.path.exists(f'{K}/src/characters/{f[:-3]}.txt'))
def given(i): return {'aris': 'Arisu'}.get(i.split('-')[0], i.split('-')[0].capitalize())
chars = [{'id': i, 'model': 'opus' if lines.get(given(i), 0) >= 650 else 'sonnet', 'lines': lines.get(given(i), 0)} for i in have]
chars.sort(key=lambda c: -c['lines'])
out['characters'] = chars
# ---- story order (for later checkpoint work): unit -> order number and stretch, from timeline.md section 1
tl = open(f'{K}/ref/timeline.md').read()
sec1 = tl[tl.index('## 1. Order'):tl.index('## 2. The present')]
order, stretch = {}, None
for line in sec1.split('\n'):
    m = re.match(r'### ([A-Z])\. (.*)', line)
    if m: stretch = {'key': m.group(1), 'title': m.group(2).strip()}
    m = re.match(r'\s*(\d+)\.\s.*?`?\[([a-z]+/[^\]]+)\]', line)
    if m and stretch: order.setdefault(m.group(2), {'order': int(m.group(1)), 'stretch': stretch['key'], 'stretch_title': stretch['title']})
arc_order = []
for a in arcs:
    os_ = [order[u] for u in a['units'] if u in order]
    first = min(os_, key=lambda o: o['order']) if os_ else None
    last = max(os_, key=lambda o: o['order']) if os_ else None
    arc_order.append({'id': a['id'], 'page': a.get('page') is not False, 'units': a['units'], 'first_order': first and first['order'], 'last_order': last and last['order'], 'stretch': last and last['stretch'], 'stretch_title': last and last['stretch_title']})
arc_order.sort(key=lambda x: (x['last_order'] is None, x['last_order'] or 0))
json.dump({'units': order, 'arcs': arc_order}, open(f'{K}/ref/arc-order.json', 'w'), indent=1)
print('arc-order: units ordered', len(order), 'arcs without order', [x['id'] for x in arc_order if x['last_order'] is None])
json.dump(out, open(f'{K}/ref/assignments.json', 'w'), indent=1)
print('arc writers', len(arc_tasks), 'pages', sum(len(t['ids']) for t in arc_tasks))
print('school writers', len(school_tasks), [(t['label'], len(t['pages']) + len(t['places'])) for t in school_tasks])
print('npc writers', len(npc_tasks), 'cast', len(cast), 'page', len(page))
print('sensei', len(out['sensei']))
print('characters', len(chars), collections.Counter(c['model'] for c in chars), 'missing bundle:', [f[:-3] for f in os.listdir(T + '/shared/wiki/characters') if not os.path.exists(f'{K}/src/characters/{f[:-3]}.txt')])
