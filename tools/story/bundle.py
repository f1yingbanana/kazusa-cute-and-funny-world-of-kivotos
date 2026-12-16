"""Build per-unit source bundles from the downloaded wiki. Run: python3 -I bundle.py"""
import json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from storyparse import transcript, top, clean, _templates
HOME = os.path.expanduser('~')
W = HOME + '/.cache/kazusa-wiki/bluearchive.wiki'
K = HOME + '/.cache/kazusa-wiki/kivotos-update'
T = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = json.load(open(W + '/_pages.json'))
BY = {p['title']: p for p in P}
def fpath(t):
    safe = t.replace(':', '_').replace('?', '_').replace('*', '_').replace('"', '_')
    return os.path.join(W, 'pages', *safe.split('/')) + '.wiki'
def raw(t):
    try: return open(fpath(t)).read()
    except FileNotFoundError: return ''
def slug(s):
    s = s.lower().replace('＊', ' ').replace('&', ' and ')
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')
def natkey(t):
    return [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', t)]
def write(rel, text):
    f = os.path.join(K, 'src', rel); os.makedirs(os.path.dirname(f), exist_ok=True)
    open(f, 'w').write(text); return len(text)

def infobox(text, name='Character'):
    for _, body in _templates(text, [name]):
        out = []
        for line in body.split('\n'):
            m = re.match(r'\s*\|\s*(\w+)\s*=\s*(.*)', line)
            if m and m.group(2).strip(): out.append((m.group(1), clean(m.group(2))))
        return out
    return []
KEEP = {'PersonalNameEn','FamilyNameEn','PersonalNameJp','FamilyNameJp','Variant','School','Club','Age','Birthday','Height','Hobbies','WeaponType','Voice','ReleaseDate','SchoolYear','Role','Position','CombatClass'}
def section(text, title):
    m = re.search(r'^=+\s*' + re.escape(title) + r'\s*=+\s*$(.*?)(?=^=[^=]|\Z)', text, re.S | re.M)
    return m.group(1).strip() if m else ''
def prose(wt):
    """Wikitext prose → plain text; drops tables/templates of game data."""
    wt = re.sub(r'<ref[^>]*>.*?</ref>|<ref[^>]*/>', '', wt, flags=re.S)
    wt = re.sub(r'<!--.*?-->', '', wt, flags=re.S)
    for _ in range(4): wt = re.sub(r'\{\{[^{}]*\}\}', '', wt)
    wt = re.sub(r'\{\|.*?\|\}', '', wt, flags=re.S)
    wt = re.sub(r'\[\[(?:File|Category):[^\]]*\]\]', '', wt)
    out = []
    for line in wt.split('\n'):
        line = clean(line)
        if line: out.append(line)
    return '\n'.join(out)
def entext(text):
    m = re.search(r'\|\s*ENText\s*=\s*(.*?)\n\|\s*JPText', text, re.S)
    return clean(m.group(1)) if m else ''
def audio_lines(text):
    out = []
    for row in text.split('\n|-'):
        cells = [c for c in re.split(r'\n\|', row) if c.strip()]
        if len(cells) >= 3 and not cells[-1].lstrip().startswith('lang='):
            name = clean(cells[0].lstrip('| '))
            en = clean(cells[-1])
            if en and not en.startswith('[[File') and name and len(name) < 60: out.append(f'{name}: {en}')
    return out
def episode(title):
    t = raw(title)
    if '{{Story' not in t and '{{MomoTalk' not in t: return ''
    h = top(t); lines = transcript(t)
    head = f"\n### {title}" + (f" — {h.get('title')}" if h.get('title') else '')
    if h.get('summary'): head += f"\n(wiki summary) {h['summary']}"
    return head + '\n' + '\n'.join(lines) + '\n'
def children(prefix):
    return sorted([p['title'] for p in P if p['title'].startswith(prefix + '/')], key=natkey)

report = collections.OrderedDict()
# ---- characters ----
have = sorted(f[:-3] for f in os.listdir(T + '/shared/wiki/characters'))
first = {h.split('-')[0]: h for h in have}
ALIAS = {'arisu': 'aris'}
chars = [p['title'] for p in P if 'Characters' in p['cats']]
groups = collections.defaultdict(list)
for c in chars:
    base = re.sub(r'\s*\(.*', '', c).replace('＊Terror', '')
    groups[base].append(c)
COLLAB = {'Hatsune Miku', 'Misaka Mikoto', 'Saten Ruiko', 'Shokuhou Misaki'}
cmap = {}
for base, variants in sorted(groups.items()):
    if base in COLLAB: continue
    key = ALIAS.get(base.lower(), base.lower())
    tid = first.get(key) or ('NEW-' + slug(base))
    variants.sort(key=lambda v: (v != base, v))
    parts = [f'# Wiki source bundle: {base} → template id {tid}\n']
    for v in variants:
        t = raw(v)
        parts.append(f'\n## Page "{v}"\n' + '\n'.join(f'- {k}: {val}' for k, val in infobox(t) if k in KEEP))
        bg = entext(t)
        if bg: parts.append(f'\nProfile text: {bg}')
        for sec in ('Trivia', 'Personality', 'Appearance', 'Background', 'Story', 'Notes'):
            s = prose(section(t, sec)) if sec != 'Background' else ''
            if s: parts.append(f'\n### {sec}\n{s}')
        w = re.search(r'\{\{UniqueWeapon(.*?)\n\}\}', t, re.S)
        if w:
            wf = dict(re.findall(r'\|\s*(\w+)\s*=\s*([^\n]*)', w.group(1)))
            parts.append('\n### Weapon\n' + '; '.join(f'{k}: {clean(wf[k])}' for k in ('NameEN', 'DescriptionEN') if wf.get(k)))
    for v in variants:
        eps = [t for t in children(v + '/Relationship Story')]
        if eps: parts.append(f'\n## Relationship story of "{v}" (private scenes between this character and Sensei)')
        for e in eps: parts.append(episode(e))
    for v in variants:
        m = raw(v + '/MomoTalk')
        if m: parts.append(f'\n## MomoTalk of "{v}" (text messages with Sensei)\n' + '\n'.join(transcript(m)))
    for v in variants:
        a = audio_lines(raw(v + '/audio'))
        if a: parts.append(f'\n## Voice lines of "{v}" (English)\n' + '\n'.join(a))
    n = write(f'characters/{tid}.txt', '\n'.join(parts))
    cmap[base] = {'id': tid, 'variants': variants, 'bytes': n}
report['characters'] = cmap
# ---- NPCs ----
npcs = {}
for p in P:
    if 'NPC' in p['cats']:
        t = raw(p['title'])
        body = [f"# NPC wiki page: {p['title']}", '\n'.join(f'- {k}: {v}' for k, v in infobox(t, 'NPC') + infobox(t, 'Character')), prose(re.sub(r'^\{\{(NPC|Character)\b.*?\n\}\}', '', t, flags=re.S))]
        a = audio_lines(raw(p['title'] + '/audio'))
        if a: body.append('## Voice lines\n' + '\n'.join(a))
        npcs[p['title']] = write(f"npc/{slug(p['title'])}.txt", '\n\n'.join(body))
report['npc'] = npcs
# ---- stories ----
def story_unit(rel, title, intro, eps, limit=260_000):
    texts = [episode(e) for e in eps]; texts = [t for t in texts if t]
    if not texts: return None
    chunks, cur = [], ''
    for t in texts:
        if cur and len(cur) + len(t) > limit: chunks.append(cur); cur = ''
        cur += t
    chunks.append(cur)
    files = []
    for i, c in enumerate(chunks):
        name = rel + (f'.part{i+1}' if len(chunks) > 1 else '') + '.txt'
        write(name, f'# {title}' + (f' (part {i+1} of {len(chunks)})' if len(chunks) > 1 else '') + '\n' + (intro if i == 0 else '') + c)
        files.append({'file': name, 'bytes': len(c)})
    return files
main = collections.defaultdict(list)
for p in P:
    if 'Main story episodes' in p['cats']:
        main['/'.join(p['title'].split('/')[:3])].append(p['title'])
st = {}
for unit, eps in sorted(main.items(), key=lambda kv: natkey(kv[0])):
    eps.sort(key=natkey)
    intro = prose(raw('/'.join(unit.split('/')[:2])))[:3000] + '\n'
    st[unit] = story_unit('story/main/' + slug(unit.replace('Main Story/', '')), unit, '', eps)
report['main'] = st
ev = {}
for p in P:
    if 'Event stories' in p['cats']:
        name = p['title'].rsplit('/Story', 1)[0]
        eps = [t for t in children(p['title'])]
        intro = '\n## Event page (wiki prose)\n' + prose(raw(name))[:6000] + '\n'
        r = story_unit('story/event/' + slug(name)[:60], 'Event: ' + name, intro, eps)
        if r: ev[name] = r
report['event'] = ev
gs = {}
for p in P:
    if 'Club story pages' in p['cats']:
        r = story_unit('story/group/' + slug(p['title'].split('/')[1]), p['title'], '\n' + prose(raw(p['title']))[:2000] + '\n', children(p['title']))
        if r: gs[p['title']] = r
report['group'] = gs
# anything else holding a story transcript
used = set()
for d in (st, ev, gs):
    for v in d.values():
        pass
covered = set()
for p in P:
    c = p['cats']
    if any(x in c for x in ('Main story episodes', 'Event story episodes', 'Group story episodes', 'Relationship story episodes')): covered.add(p['title'])
other = {}
for p in P:
    if p['title'] in covered or '/MomoTalk' in p['title']: continue
    t = raw(p['title'])
    if '{{Story\n' in t or '{{Story|' in t:
        other[p['title']] = len(t)
report['other_story_pages'] = other
# ---- lore pages ----
LORE_CATS = ['Schools', 'Student councils', 'Story', 'Raid boss'] + [c for c in {x for p in P for x in p['cats']} if c.endswith(' clubs')]
LORE_TITLES = ['Kivotos', 'General Student Council', 'Gematria', 'Schale', 'Sensei', 'Shittim Chest', 'Seven Prisoners', 'Sanctum Tower', 'Students', 'Tyrant Emperor', 'Angel 24', 'Peep Syndicate', 'Nephthys Private Middle School', 'Decagrammaton', 'Characters trivia list', 'Blue Archive The Animation', 'Momo Friends', 'Kaiser Corporation', 'A.R.O.N.A', 'Princess', 'Schemata', 'Decagrammaton (disambiguation)', 'Group Story', 'Main Story', 'Eden Treaty', 'Events']
lore = {}
for p in P:
    if p['title'] in LORE_TITLES or any(c in p['cats'] for c in LORE_CATS):
        if '/' in p['title'] and not p['title'].startswith('Main Story'): continue
        t = raw(p['title']); body = prose(t)
        if len(body) > 200: lore[p['title']] = write(f"lore/{slug(p['title'])}.txt", f"# Wiki page: {p['title']}\n" + '\n'.join(f'- {k}: {v}' for k, v in infobox(t, 'School') + infobox(t, 'Club')) + '\n\n' + body)
for p in P:
    if re.match(r'Main Story/(Volume [^/]+|Act 2/Volume [^/]+)(/Chapter \d+)?$', p['title']) and p['title'] not in main:
        body = prose(raw(p['title']))
        if len(body) > 200: lore[p['title']] = write(f"lore/{slug(p['title'])}.txt", f"# Wiki page: {p['title']}\n\n" + body)
report['lore'] = lore
json.dump(report, open(K + '/src/_report.json', 'w'), ensure_ascii=False, indent=1)
tot = lambda d: sum(x['bytes'] for v in d.values() if v for x in v)
print('characters', len(cmap), sum(v['bytes'] for v in cmap.values()), 'new:', [v['id'] for v in cmap.values() if v['id'].startswith('NEW')])
print('npc', len(npcs), sum(npcs.values()))
print('main', len(st), tot(st), 'event', len(ev), tot(ev), 'group', len(gs), tot(gs))
print('other story pages', len(other), list(other)[:40])
print('lore', len(lore), sum(lore.values()))
