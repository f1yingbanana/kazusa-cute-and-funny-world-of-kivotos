#!/usr/bin/env python3
"""Pull every character's voice lines from bluearchive.wiki.

  python3 -I voice.py fetch     download every page in Category:Characters audio
                                (and NPC pages' /audio) to K/src/audio/<title>.wiki
  python3 -I voice.py write     SUPERSEDED (owner, 2026-12-01; do not run): put each agent's non-combat English lines of 4+
                                words on its World Wiki page, in a `## Voice lines`
                                section known only by them (replaced on re-run)
  python3 -I voice.py candidates  per agent, K/ref/voice/candidates/<id>.md: their
                                audio lines (English, 4+ words, no combat, menu or
                                shop lines) and their story lines (5 to 45 words, with
                                who spoke just before), deduplicated, for writers to
                                pick Voice examples from
  python3 -I voice.py parse     parse them into K/ref/voice/<id>.json and a
                                summary K/ref/voice/_index.json

Each audio page is a set of wikitables under `=Section=` headings: a row is a
line name (`Lobby_1`, `Season_Birthday_Player`…), an .ogg file, the Japanese
and the English. A row may hold several <p> paragraphs (spoken pieces). Ids
come from `K/src/_report.json` (template characters, by wiki base name, every
variant) and `K/ref/roster.json` (new cast: its `wiki` bundle name).
"""
import json, os, re, sys, time, urllib.parse, urllib.request, html

K = os.path.expanduser('~/.cache/kazusa-wiki/kivotos-update')
API = 'https://bluearchive.wiki/w/api.php'
AUDIO = os.path.join(K, 'src', 'audio')
OUT = os.path.join(K, 'ref', 'voice')


def get(params):
    params['format'] = 'json'
    url = API + '?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={'User-Agent': 'wiki-reader/1.0'})
    for i in range(5):
        try:
            return json.load(urllib.request.urlopen(req, timeout=60))
        except Exception:
            time.sleep(2 + i * 3)
    raise SystemExit('failed ' + url)


def fname(title):
    return title.replace('/', '__') + '.wiki'


def fetch():
    os.makedirs(AUDIO, exist_ok=True)
    titles, cont = [], {}
    while True:
        p = {'action': 'query', 'list': 'categorymembers', 'cmtitle': 'Category:Characters audio',
             'cmlimit': '500'}
        p.update(cont)
        d = get(p)
        titles += [m['title'] for m in d['query']['categorymembers']]
        if 'continue' not in d: break
        cont = d['continue']
    # NPC audio pages are not always in the category: try <NPC>/audio too.
    rep = json.load(open(os.path.join(K, 'src', '_report.json')))
    titles += [t + '/audio' for t in rep.get('npc', {})]
    titles = sorted(set(t for t in titles if t.endswith('/audio')))
    got = 0
    for i in range(0, len(titles), 50):
        batch = titles[i:i + 50]
        d = get({'action': 'query', 'prop': 'revisions', 'rvprop': 'content', 'rvslots': 'main',
                 'titles': '|'.join(batch)})
        for pg in d['query']['pages'].values():
            if 'revisions' not in pg: continue
            text = pg['revisions'][0]['slots']['main']['*']
            open(os.path.join(AUDIO, fname(pg['title'])), 'w').write(text)
            got += 1
        time.sleep(0.3)
    print(f'{len(titles)} titles tried, {got} audio pages saved to {AUDIO}')


def clean(cell):
    cell = re.sub(r'^\s*lang="\w+"\s*\|', '', cell)
    cell = re.sub(r'<ref[^>]*?/>|<ref[^>]*>.*?</ref>', '', cell, flags=re.S)
    cell = re.sub(r'\[\[(?:File|Image):[^\]]*\]\]', '', cell)
    cell = re.sub(r'\[\[[^\]|]*\|([^\]]*)\]\]', r'\1', cell)
    cell = re.sub(r'\[\[([^\]]*)\]\]', r'\1', cell)
    cell = re.sub(r"'''?", '', cell)
    cell = re.sub(r'\{\{[^{}]*\}\}', '', cell)
    paras = [p for p in re.split(r'</p>\s*<p>|</?p>', cell) if p.strip()] or [cell]
    out = []
    for p in paras:
        p = re.sub(r'<br\s*/?>', ' ', p)
        p = re.sub(r'<[^>]+>', '', p)
        p = html.unescape(re.sub(r'\s+', ' ', p)).strip()
        if p: out.append(p)
    return out


def parse_page(text):
    lines, section = [], ''
    for chunk in re.split(r'\n(?==[^=\n].*=\s*$)', text, flags=re.M):
        m = re.match(r'=+\s*([^=\n]+?)\s*=+', chunk)
        if m: section = m.group(1)
        for row in chunk.split('\n|-'):
            cells = [c for c in re.split(r'\n\|(?![-}+])', row) if c.strip()]
            cells = [c.lstrip('| ').rstrip() for c in cells]
            if len(cells) < 3 or cells[0].startswith('!') or cells[0].startswith('{|'): continue
            name = re.sub(r'<[^>]+>', '', cells[0]).strip()
            if not name or len(name) > 80 or name.startswith('[['): continue
            ja = next((c for c in cells if c.startswith('lang="ja"')), None)
            en = cells[-1] if not cells[-1].startswith('lang=') else ''
            ja_t, en_t = (clean(ja) if ja else []), clean(en)
            if not ja_t and not en_t: continue
            lines.append({'section': section, 'name': name, 'ja': ja_t, 'en': en_t})
    return lines


def id_map():
    rep = json.load(open(os.path.join(K, 'src', '_report.json')))
    m = {}
    for base, c in rep['characters'].items():
        for v in c['variants']: m[v] = c['id']
    for r in json.load(open(os.path.join(K, 'ref', 'roster.json'))):
        w = r.get('wiki') or ''
        stem = os.path.splitext(os.path.basename(w))[0]
        for title in rep.get('npc', {}):
            if re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-') == stem:
                m.setdefault(title, r['id'])
        for lab in r.get('labels', []) + [r['name']]:
            m.setdefault(lab, r['id'])
    # Wiki titles the two maps get wrong or miss.
    m.update({'Shiroko＊Terror': 'shiroko-terror', 'Arona': 'arona', 'Plana': 'plana', 'Rana': 'rana-furuhata'})
    return {k: v for k, v in m.items() if not v.startswith('skip:')}


def parse():
    os.makedirs(OUT, exist_ok=True)
    ids = id_map()
    world = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'workspaces')
    agents = set(os.listdir(world))
    per, unmapped = {}, []
    for f in sorted(os.listdir(AUDIO)):
        title = f[:-5].replace('__', '/')
        variant = title[:-len('/audio')]
        cid = ids.get(variant) or ids.get(re.sub(r'\s*\(.*', '', variant))
        if not cid or cid.startswith('NEW-'):
            unmapped.append(variant); continue
        lines = parse_page(open(os.path.join(AUDIO, f)).read())
        if lines: per.setdefault(cid, []).append({'variant': variant, 'lines': lines})
    index = {}
    for cid, vs in per.items():
        json.dump({'id': cid, 'variants': vs}, open(os.path.join(OUT, cid + '.json'), 'w'), ensure_ascii=False, indent=1)
        index[cid] = {'agent': cid in agents, 'variants': [v['variant'] for v in vs],
                      'lines': sum(len(v['lines']) for v in vs),
                      'en_lines': sum(1 for v in vs for l in v['lines'] if l['en'])}
    json.dump({'characters': index, 'unmapped': unmapped}, open(os.path.join(OUT, '_index.json'), 'w'), ensure_ascii=False, indent=1)
    have = [a for a in agents if a in index]
    print(f'{len(index)} characters with voice lines ({len(have)} of {len(agents)} agents); '
          f'{sum(v["lines"] for v in index.values())} lines; unmapped pages: {len(unmapped)}')
    print('agents without:', sorted(agents - set(index)))
    print('unmapped:', unmapped[:40])



WORLD = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SKIP_SECTIONS = {'Erika Beta Voiceover', 'Unreferenced'}
COMBAT = re.compile(r'^(S2_)?(ExSkill|Formation|Battle|Tactic|CommonSkill|CommonTSASkill|Formchange)', re.I)
OCCASIONS = [  # (heading, name pattern), first match wins; order is the order on the page
    ('Meeting Sensei', r'^Gachaget'),
    ('Greeting Sensei', r'^LogIn'),
    ('Birthdays: mine', r'^Season_Birthday(?!_Player)'),
    ("Birthdays: Sensei's", r'^Season_Birthday_Player'),
    ('New Year', r'^Season_NewYear'),
    ('Halloween', r'^Season_Halloween'),
    ('Christmas', r'^Season_Xmas'),
    ('Alone with Sensei', r'^MemorialLobby'),
    ('Around the office', r'^(Lobby|EventLobby|MiniEventLobby)'),
    ('In the café', r'^Cafe'),
    ('Growing closer to Sensei', r'^(Relationship_Up|Growup|ExWeapon_Get)'),
    ('Errands, events and games', r'.'),
]


def norm(s):
    return re.sub(r'[^a-z0-9]+', ' ', s.lower()).strip()


def write():
    index = json.load(open(os.path.join(OUT, '_index.json')))['characters']
    done = 0
    for cid, info in sorted(index.items()):
        page = os.path.join(WORLD, 'shared', 'wiki', 'characters', cid + '.md')
        if not info['agent'] or not os.path.exists(page): continue
        d = json.load(open(os.path.join(OUT, cid + '.json')))
        text = open(page).read()
        text = re.sub(r'\n## Voice lines\n\nKnown by: [^\n]+\n.*?(?=\n## |\Z)', '\n', text, flags=re.S).rstrip() + '\n'
        have = norm(text)
        seen, groups = set(), {h: [] for h, _ in OCCASIONS}
        for v in d['variants']:
            outfit = re.search(r'\(([^)]+)\)', v['variant'])
            tag = f'({outfit.group(1)}) ' if outfit else ''
            for l in v['lines']:
                if l['section'] in SKIP_SECTIONS or COMBAT.match(l['name']) or not l['en']: continue
                line = ' '.join(l['en']).replace('[USERNAME] ', '').replace('[USERNAME]', 'Sensei').strip()
                if '|' in line or 'Category:' in line or len(line.split()) < 4: continue
                k = norm(line)
                if k in seen or k in have: continue
                seen.add(k)
                head = next(h for h, pat in OCCASIONS if re.search(pat, l['name']))
                groups[head].append(f'- {tag}{line}')
        if not seen: continue
        parts = ['', '## Voice lines', '', f'Known by: {cid}', '',
                 'Things I have really said, by occasion. They show how I talk; I need not repeat them.']
        for h, _ in OCCASIONS:
            if groups[h]: parts += ['', f'**{h}**', ''] + groups[h]
        open(page, 'w').write(text + '\n'.join(parts) + '\n')
        done += 1
    print(f'wrote voice lines on {done} pages')



UI = re.compile(r'^(Title|Event(Shop|Mission|Location)|Shop|BoxShop|Boxshop|MiniEvent(Shop|BoxShop)|Card|Omikuji|Minigame|CardGame|Gachaget|Raid|Academy|Default_TTS|UI)', re.I)


def speakers(cid):
    page = open(os.path.join(WORLD, 'shared', 'wiki', 'characters', cid + '.md')).read()
    fm = page.split('---')[1]
    name = re.search(r'^name:\s*(.+)$', fm, re.M).group(1).strip().strip('"')
    al = re.search(r'^aliases:\s*\[(.*)\]', fm, re.M)
    names = {name, name.split()[0]}
    if al: names |= {a.strip().strip('"\'') for a in al.group(1).split(',') if a.strip()}
    for r in json.load(open(os.path.join(K, 'ref', 'roster.json'))):
        if r['id'] == cid: names |= set(r.get('labels', [])) | {r['name']}
    return {n for n in names if n and not re.search(r'[぀-ヿ一-鿿]', n)}


def candidates():
    out = os.path.join(OUT, 'candidates'); os.makedirs(out, exist_ok=True)
    stories = []
    for d, _, fs in os.walk(os.path.join(K, 'src', 'story')):
        for f in sorted(fs): stories.append(os.path.join(d, f))
    lines_by_speaker = {}
    for f in stories:
        prev, unit = '', os.path.relpath(f, os.path.join(K, 'src', 'story'))[:-4]
        for line in open(f):
            m = re.match(r'^([^:\[\(#;][^:]{0,40}): (.+)$', line.rstrip('\n'))
            if not m: continue
            who, said = m.group(1).strip(), m.group(2).strip()
            lines_by_speaker.setdefault(who, []).append((unit, prev, said))
            prev = who
    agents = sorted(a for a in os.listdir(os.path.join(WORLD, 'workspaces')) if a not in ('sensei', '.DS_Store'))
    stats = {}
    for cid in agents:
        seen, audio, story = set(), [], []
        vf = os.path.join(OUT, cid + '.json')
        if os.path.exists(vf):
            for v in json.load(open(vf))['variants']:
                for l in v['lines']:
                    if l['section'] in SKIP_SECTIONS or COMBAT.match(l['name']) or UI.match(l['name']) or not l['en']: continue
                    s = ' '.join(l['en']).replace('[USERNAME] ', '').strip()
                    if '|' in s or 'Category:' in s or len(s.split()) < 4: continue
                    k = norm(s)
                    if k in seen: continue
                    seen.add(k); audio.append(f"- [{re.sub(r'_?\\d+$', '', l['name'])}] {s}")
        for who in speakers(cid):
            for unit, prev, said in lines_by_speaker.get(who, []):
                n = len(said.split())
                if n < 5 or n > 45: continue
                k = norm(said)
                if k in seen: continue
                seen.add(k); story.append(f'- [{unit}; after {prev or "nobody"}] {said}')
        with open(os.path.join(out, cid + '.md'), 'w') as fh:
            fh.write(f'# Voice candidates: {cid}\n\nNames matched in stories: {", ".join(sorted(speakers(cid)))}\n')
            fh.write(f'\n## Game voice lines ({len(audio)}; mostly spoken to Sensei; [line type])\n\n' + '\n'.join(audio) + '\n')
            fh.write(f'\n## Story lines ({len(story)}; [story; who spoke just before])\n\n' + '\n'.join(story) + '\n')
        stats[cid] = (len(audio), len(story))
    none = [c for c, (a, s) in stats.items() if a + s == 0]
    print(f'{len(stats)} candidate files; no lines at all: {none}')
    big = sorted(stats.items(), key=lambda x: -x[1][1])[:5]
    print('most story lines:', big)


if __name__ == '__main__':
    {'fetch': fetch, 'parse': parse, 'write': write, 'candidates': candidates}[sys.argv[1]]()
