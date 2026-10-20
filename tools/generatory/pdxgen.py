# wspólne klocki generatorów (fokusy, eventy, decyzje, idee, loc), Ibuki 2026-10-17
import os, re

GAME = os.environ.get('HOI4_GAME', r'C:/Program Files (x86)/Steam/steamapps/common/Hearts of Iron IV')
HERE = os.path.dirname(os.path.abspath(__file__))
NL = chr(92) + 'n'


def _gfx_names(prefix, mod):
    names = set()
    for root in (GAME + '/interface', mod + '/interface'):
        if not os.path.isdir(root):
            continue
        for fn in os.listdir(root):
            if fn.endswith('.gfx'):
                t = open(os.path.join(root, fn), encoding='utf-8', errors='ignore').read()
                names.update(re.findall(r'name\s*=\s*"?(' + prefix + r'[A-Za-z0-9_]+)', t))
    return names


class Gfx:
    def __init__(self, mod):
        self.focus = _gfx_names('GFX_(?:focus|goal)_', mod)
        self.idea = _gfx_names('GFX_idea_', mod)
        self.event = _gfx_names('GFX_(?:report_event|news_event|country_event)_', mod)
        self.decision = _gfx_names('GFX_decision_', mod)


def ascii_txt(s):
    # ’ i ‘ psują font eventów, zwykły ' działa
    tr = str.maketrans('ąćęłńóśźżĄĆĘŁŃÓŚŹŻ’‘', "acelnoszzACELNOSZZ''")
    s = s.translate(tr).replace('"', "'")
    assert '\n' not in s, s[:60]
    return s


class Loc:
    def __init__(self):
        self.rows = []
        self.keys = set()

    def add(self, k, v):
        assert k not in self.keys, ('duplikat loc', k)
        self.keys.add(k)
        self.rows.append(f' {k}: "{ascii_txt(v)}"')

    def write(self, path):
        open(path, 'w', encoding='utf-8-sig', newline='\n').write('l_english:\n' + '\n'.join(self.rows) + '\n')


def write_script(path, text, crlf=False):
    # skrypty bez BOM
    if crlf:
        text = text.replace('\r\n', '\n').replace('\n', '\r\n')
    open(path, 'w', encoding='utf-8', newline='').write(text)


def ind(text, n):
    pad = '\t' * n
    return '\n'.join((pad + l if l.strip() else l) for l in text.strip('\n').split('\n'))


class Focuses:
    def __init__(self, gfx, loc):
        self.F = []
        self.gfx = gfx
        self.loc = loc

    def f(self, id, icon, x, y, pre=(), mx=(), avail='', bypass='', cost=5, filt='FOCUS_FILTER_POLITICAL',
          reward='', ai='base = 10', name='', desc='', allow_branch='', extra='', rel=None):
        assert icon in self.gfx.focus, ('brak ikony', id, icon)
        self.F.append(dict(id=id, icon=icon, x=x, y=y, pre=pre, mx=mx, avail=avail, bypass=bypass, cost=cost,
                           filt=filt, reward=reward, ai=ai, name=name, desc=desc, allow_branch=allow_branch, extra=extra, rel=rel))
        if name is not None:  # None = loc już jest w innym pliku
            self.loc.add(id, name)
            self.loc.add(id + '_desc', desc)

    def block(self, d):
        L = ['\tfocus = {', f'\t\tid = {d["id"]}', f'\t\ticon = {d["icon"]}']
        if d['rel']:
            L.append(f'\t\trelative_position_id = {d["rel"]}')
        L += [f'\t\tx = {d["x"]}', f'\t\ty = {d["y"]}', f'\t\tcost = {d["cost"]}']
        for g in d['pre']:
            L.append('\t\tprerequisite = { ' + ' '.join(f'focus = {p}' for p in g) + ' }')
        if d['mx']:
            L.append('\t\tmutually_exclusive = { ' + ' '.join(f'focus = {p}' for p in d['mx']) + ' }')
        if d['allow_branch']:
            L.append('\t\tallow_branch = {\n' + ind(d['allow_branch'], 3) + '\n\t\t}')
        if d['avail']:
            L.append('\t\tavailable = {\n' + ind(d['avail'], 3) + '\n\t\t}')
        if d['bypass']:
            L.append('\t\tbypass = {\n' + ind(d['bypass'], 3) + '\n\t\t}')
        if d['extra']:
            L.append(ind(d['extra'], 2))
        L.append(f'\t\tsearch_filters = {{ {d["filt"]} }}')
        L.append('\t\tcompletion_reward = {\n' + ind(d['reward'] or 'add_political_power = 25', 3) + '\n\t\t}')
        L.append('\t\tai_will_do = {\n' + ind(d['ai'], 3) + '\n\t\t}')
        L.append('\t}')
        return '\n'.join(L)

    def text(self):
        return '\n\n'.join(self.block(d) for d in self.F)

    def check(self, extra_ids=(), taken=None, gap=2, strict=False):
        ids = {d['id'] for d in self.F} | set(extra_ids)
        pos = dict(taken or {})
        # fokusy w jednym rzędzie bliżej niż gap x nachodzą na siebie
        rows = {}
        for d in self.F:
            if not d['rel']:
                rows.setdefault(d['y'], []).append((d['x'], d['id']))
        for y, r in rows.items():
            r.sort()
            for (x1, a), (x2, b) in zip(r, r[1:]):
                if 0 < x2 - x1 < gap:
                    assert not strict, ('za blisko', a, b, y)
                    print('UWAGA za blisko:', a, b, 'y =', y)
        for d in self.F:
            for g in d['pre']:
                for p in g:
                    assert p in ids, ('brak prereq', d['id'], p)
            for p in d['mx']:
                assert p in ids, ('brak mx', d['id'], p)
            if d['rel']:
                continue
            k = (d['x'], d['y'])
            assert k not in pos, ('kolizja', d['id'], pos.get(k), k)
            pos[k] = d['id']
        return pos


class Events:
    def __init__(self, gfx, loc):
        self.E = []
        self.gfx = gfx
        self.loc = loc
        self.ns = []

    def namespace(self, n):
        self.ns.append(n)

    def ev(self, id, title='', desc='', options=(), pic='GFX_report_event_generic_rally', kind='country_event',
           hidden=False, immediate='', trigger='', major=False, fire_once=False, mtth=''):
        L = [f'{kind} = {{', f'\tid = {id}']
        if hidden:
            L.append('\thidden = yes')
        else:
            # zdjęcie wybrane przez autora (obrazy\apply_choices.py) ma pierwszeństwo
            dv = 'GFX_news_event_dv_' + id.lower().replace('.', '_')
            if kind == 'news_event' and dv in self.gfx.event:
                pic = dv
            assert pic in self.gfx.event, ('brak obrazka', id, pic)
            L += [f'\ttitle = {id}.t', f'\tdesc = {id}.d', f'\tpicture = {pic}']
            self.loc.add(id + '.t', title)
            self.loc.add(id + '.d', desc)
        if major:
            L.append('\tmajor = yes')
        if mtth:
            L.append('\tmean_time_to_happen = {\n' + ind(mtth, 2) + '\n\t}')
        else:
            L.append('\tis_triggered_only = yes')
        if fire_once:
            L.append('\tfire_only_once = yes')
        if trigger:
            L.append('\ttrigger = {\n' + ind(trigger, 2) + '\n\t}')
        if immediate:
            L.append('\timmediate = {\n' + ind(immediate, 2) + '\n\t}')
        for i, o in enumerate(options):
            name, eff = o[0], o[1]
            ai = o[2] if len(o) > 2 else 'base = 10'
            key = f'{id}.{"abcefghi"[i]}'  # bez d i t: to klucze opisu i tytulu
            self.loc.add(key, name)
            L.append('\toption = {\n\t\tname = ' + key + ('\n' + ind(eff, 2) if eff.strip() else '') +
                     '\n\t\tai_chance = {\n' + ind(ai, 3) + '\n\t\t}\n\t}')
        if hidden and not options:
            pass
        L.append('}')
        self.E.append('\n'.join(L))

    def text(self, header=''):
        return header + '\n'.join(f'add_namespace = {n}' for n in self.ns) + '\n\n' + '\n\n'.join(self.E) + '\n'


class Decisions:
    def __init__(self, gfx, loc):
        self.cats = {}
        self.order = []
        self.gfx = gfx
        self.loc = loc

    def cat(self, name, title, desc, body):
        self.cats[name] = (body, [])
        self.order.append(name)
        self.loc.add(name, title)
        self.loc.add(name + '_desc', desc)

    def d(self, cat, id, name, body, desc=None, icon='GFX_decision_generic_political_discourse'):
        assert icon in self.gfx.decision, ('brak ikony decyzji', id, icon)
        self.cats[cat][1].append(f'\t{id} = {{\n\t\ticon = {icon}\n' + ind(body, 2) + '\n\t}')
        self.loc.add(id, name)
        if desc:
            self.loc.add(id + '_desc', desc)

    def cats_text(self, header=''):
        return header + '\n\n'.join(f'{n} = {{\n' + ind(self.cats[n][0], 1) + '\n}' for n in self.order) + '\n'

    def text(self, header=''):
        out = [header]
        for n in self.order:
            if self.cats[n][1]:
                out.append(f'{n} = {{\n' + '\n\n'.join(self.cats[n][1]) + '\n}\n')
        return '\n'.join(out)


class Ideas:
    def __init__(self, gfx, loc):
        self.I = []
        self.gfx = gfx
        self.loc = loc

    def idea(self, id, pic, mods, name, desc, allowed='', extra=''):
        assert 'GFX_idea_' + pic in self.gfx.idea, ('brak obrazka idei', id, pic)
        L = [f'\t\t{id} = {{', f'\t\t\tpicture = {pic}', '\t\t\tallowed_civil_war = { always = yes }']
        if allowed:
            L.append('\t\t\tallowed = {\n' + ind(allowed, 4) + '\n\t\t\t}')
        if mods:
            L.append('\t\t\tmodifier = {\n' + ind(mods, 4) + '\n\t\t\t}')
        if extra:
            L.append(ind(extra, 3))
        L.append('\t\t}')
        self.I.append('\n'.join(L))
        self.loc.add(id, name)
        self.loc.add(id + '_desc', desc)

    def text(self, header=''):
        return header + 'ideas = {\n\tcountry = {\n' + '\n\n'.join(self.I) + '\n\t}\n}\n'
