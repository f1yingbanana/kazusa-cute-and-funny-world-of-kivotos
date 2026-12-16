"""Turn bluearchive.wiki {{Story}} / {{MomoTalk}} wikitext into a compact transcript."""
import re, html

def _templates(text, names):
    """Yield (name, body) for top-level {{name ...}} templates, brace-matched."""
    i = 0
    pat = re.compile(r'\{\{\s*(' + '|'.join(re.escape(n) for n in names) + r')\s*(?=[|}\n])')
    while True:
        m = pat.search(text, i)
        if not m: return
        depth, j = 0, m.start()
        while j < len(text):
            if text.startswith('{{', j): depth += 1; j += 2
            elif text.startswith('}}', j):
                depth -= 1; j += 2
                if depth == 0: break
            else: j += 1
        yield m.group(1), text[m.end():j-2]
        i = j

def _fields(body):
    out = {}
    key = None
    for line in body.split('\n'):
        m = re.match(r'\s*\|\s*([A-Za-z_]*?)(\d+(?:_\d+)?)?\s*=(.*)$', line)
        if m and (m.group(1) or m.group(2)):
            key = (m.group(1), m.group(2) or '')
            out[key] = m.group(3).strip()
        elif key is not None and line.strip():
            out[key] += '\n' + line.strip()
    return out

def clean(t):
    t = html.unescape(t)
    t = re.sub(r'<br\s*/?>', ' ', t)
    t = re.sub(r'</p>\s*<p>', ' ', t)
    t = re.sub(r'<[^>]+>', '', t)
    t = re.sub(r"'{2,}", '', t)
    t = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]', r'\1', t)
    return re.sub(r'\s+', ' ', t).strip()

def top(text):
    for _, body in _templates(text, ['Story/StoryTop']):
        f = {}
        for part in re.split(r'\|\s*(?=[a-z_]+\s*=)', body):
            if '=' in part:
                k, v = part.split('=', 1); f[k.strip()] = clean(v)
        return f
    return {}

def transcript(text):
    lines = []
    last_bg = None
    for name, body in _templates(text, ['Story', 'MomoTalk']):
        f = _fields(body)
        nums = sorted({int(k[1]) for k in f if k[0] == '' and k[1].isdigit()})
        for n in nums:
            s = str(n); typ = f.get(('', s), '').strip()
            g = lambda k: f.get((k, s), '')
            opt = g('option')
            tag = f' [if {opt}]' if opt else ''
            if typ == 'background':
                bg = g('background')
                if bg and bg != last_bg: lines.append(f'[scene: {bg}]'); last_bg = bg
            elif typ in ('sound', 'bgm', 'popup', 'video', 'clear', 'stop-bgm', 'shake'):
                continue
            elif typ == 'reply':
                opts = [clean(v) for k, v in sorted(f.items()) if k[0] == 'option' and k[1].startswith(s + '_')]
                lines.append('Sensei> ' + ' / '.join(o.strip('"') for o in opts))
            elif typ == 'relationship':
                lines.append('--- (a relationship story follows here) ---')
            else:
                txt = clean(g('text'))
                if not txt:
                    continue
                who = clean(g('name'))
                if typ in ('student-text', 'text') and who:
                    lines.append(f'{who}{tag}: {txt}')
                elif typ in ('student-text',):
                    lines.append(f'  …{tag} {txt}')
                elif typ in ('narration', 'info', 'no-speaker', 'location', 'place', 'title', 'episode', 'caption'):
                    lines.append(f'({typ}) {txt}')
                else:
                    lines.append(f'({typ}{" "+who if who else ""}){tag} {txt}')
    return lines

if __name__ == '__main__':
    import sys
    t = open(sys.argv[1]).read()
    print(top(t)); print('\n'.join(transcript(t)))
