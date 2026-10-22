# Okno partii Oritopii (autor 2026-10-21, szkic Downloads/partiedlabota.png): przycisk w oknie Political,
# karty 4 partii (poparcie, dominacja w regionach, popieraj/finansuj/sabotuj/rozwiąż) i zakładka History
# z półkolem mandatów. Wybory do Sejmiku są osobne od wyborów Ori/Komi/Kulkien: październik 2027, 2029, 2031...
# Zakładki: Parties (1), Government (2), History (3), All parties (4), Help (5). Mini-poddrzewko Sejmiku w 05_ORI.txt
# (własne znaczniki >>> gen_parties.py, gen_ori.py ich nie rusza) i prosta logika AI w ORI_pty_monthly.
# użycie: python -I gen_parties.py "<folder moda>"
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdxgen import *
from PIL import Image, ImageDraw, ImageFont

MOD = sys.argv[1]
gfx = Gfx(MOD)
loc = Loc()
EV = Events(gfx, loc)
ID = Ideas(gfx, loc)
FO = Focuses(gfx, loc)
HDR = '# wygenerowane przez gen_parties.py (generatory), nie edytuj ręcznie\n'
HERE = os.path.dirname(os.path.abspath(__file__))
IMG = f'{MOD}/gfx/interface/ori_parties'
os.makedirs(IMG, exist_ok=True)


def J(*a):
    return '\n'.join(x for x in a if x)


# =====================================================================
# DANE
# =====================================================================
# klucz, nazwa, kolor, poparcie na start, aktywność na start, flaga sojuszu z fokusów (05_ORI)
PARTIES = [
    ('razem', 'Razem', (160, 70, 165), 41, 55, 'ORI_ally_razem'),
    ('pps', 'PPS', (225, 40, 45), 22, 40, 'ORI_ally_pps'),
    ('palik', 'Ruch Palikota', (190, 190, 190), 30, 45, 'ORI_ally_palikot'),
    ('hejt', 'Hejterzy', (135, 15, 30), 7, 65, ''),
]
IDX = {p[0]: i + 1 for i, p in enumerate(PARTIES)}  # numer partii = klatka kropki w półkolu
CARD_ORDER = ['razem', 'hejt', 'pps', 'palik']  # kolejność kart jak na szkicu
# autor 2026-10-21: liderzy partii są niezależni od liderów państwa (żadna partia nie jest partią Ori/Komi/Kulkiena).
# Partner rządu = partia, którą popierasz (Campaign) albo z sojuszem z fokusów; partnerzy tworzą koalicję w Sejmiku.
# stara wersja (Ori -> Razem, Komi -> PPS, Kulkien -> Hejterzy) wycofana
LEADERS = {
    'razem': 'Adrian Zandberg',
    'pps': 'Wojciech Konieczny',  # autor nie podał, wpisany obecny przewodniczący PPS (do potwierdzenia)
    'palik': 'Janusz Palikot',
    'hejt': 'Soyuz Yuzu',
}


def partner(p, ally):
    return f'OR = {{\n\thas_country_flag = ORI_pty_op_sup_{p}\n' + (f'\thas_country_flag = {ally}\n' if ally else '') + '}'
# regiony: nazwa i premia lokalna partii (dominuje ta z najwyższym poparciem + premia)
REGIONS = [
    ('Bialystok', {'razem': 8}),
    ('Fasty', {'razem': 14}),
    ('Starobojary', {'razem': 10, 'palik': 4}),
    ('Krupniki', {'hejt': 40}),
    ('Choroszcz', {'palik': 30}),
    ('Wasilkow', {'pps': 22}),
    ('Suprasl', {'pps': 8, 'palik': 14}),
]
# obozy rządu (flagi z gen_ori.py): klucz, warunek, portret, nazwa obozu, lider; ostatni = domyślny
GOV = [
    ('kul', 'has_country_flag = ORI_gov_kul', 'gfx/leaders/DV_lore/ORI_kulkien.dds', 'The Podlasie Spirit', 'Kulkien'),
    ('komi', 'has_country_flag = ORI_gov_haj', 'gfx/leaders/DV_lore/ORI_komi.dds', 'The Hajnowka Camp', 'Komi'),
    ('ori', 'NOT = { has_country_flag = ORI_gov_kul has_country_flag = ORI_gov_haj }', 'gfx/leaders/ORI/GFX_portrait_Ori.dds', 'The Choroszcz Camp', 'Ori'),
]
GOV_PORTRAITS = [(g[0], g[2]) for g in GOV]
SEATS = 100
THRESHOLD = 5
HMAX = 12  # wiersze historii
YEARS = list(range(2027, 2063, 2))
COST_SUP = 0.10  # PP/dzień
COST_FUND = 0.02  # dobra konsumpcyjne
COST_SAB = 0.15  # PP/dzień
BAN_PP = 100
BAN_ACT = 40
# strojone symulacją: aktywność wraca do 50 (2%/mies.), poparcie do bazy partii (5%/mies.)
ACT_REV = 0.02
SUP_REV = 0.05
ACT_DIV = 40
# AI: partner wg obozu (Ori -> Razem, Komi -> PPS, Kulkien -> Ruch Palikota), sabotaż Hejterów w tym przedziale poparcia
AI_PARTNER = [('has_country_flag = ORI_gov_kul', 'palik'), ('has_country_flag = ORI_gov_haj', 'pps'), ('always = yes', 'razem')]
AI_SAB_MIN, AI_SAB_MAX = 3, 12
BAR_FR = 21  # paski poparcia co 5%
# losowe wydarzenia partyjne (autor 2026-10-21): 3-4 na kadencję Sejmiku (24 miesiące)
PEV_MAX = 4
PEV_PACE = 0.15  # tyle wydarzeń na miesiąc kadencji; poniżej tempa szansa rośnie
PEV_CHANCE_BEHIND, PEV_CHANCE_AHEAD = 40, 6

# =====================================================================
# GRAFIKA
# =====================================================================
FONT = 'C:/Windows/Fonts/impact.ttf'


def font(n):
    return ImageFont.truetype(FONT, n)


def dark(c, f=0.55):
    return tuple(int(x * f) for x in c)


def logo_hejt(w, h):
    # Hejterzy: dymek komentarza z capsem, rysowany kodem
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    red = (135, 15, 30)
    d.rounded_rectangle((10, 20, w - 10, h - 70), 26, fill=red)
    d.polygon([(40, h - 72), (40, h - 30), (85, h - 72)], fill=red)
    f = font(64)
    t = 'HEJT'
    tw = d.textlength(t, font=f)
    d.text(((w - tw) / 2, 24), t, font=f, fill=(255, 255, 255))
    f2 = font(30)
    t2 = '!!!1!!'
    d.text(((w - d.textlength(t2, font=f2)) / 2, 88), t2, font=f2, fill=(255, 210, 210))
    return im


def card(key, name, col):
    W, H = 230, 400
    im = Image.new('RGBA', (W, H), (22, 20, 26, 245))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((1, 1, W - 2, H - 2), 10, outline=col, width=4)
    f = font(30)
    tc = col if sum(col) > 200 else (200, 60, 70)
    d.text(((W - d.textlength(name.upper(), font=f)) / 2, 8), name.upper(), font=f, fill=tc)
    d.rounded_rectangle((20, 50, W - 20, 278), 14, fill=(238, 236, 240), outline=col, width=3)
    if key == 'hejt':
        lg = logo_hejt(180, 200)
    else:
        lg = Image.open(f'{HERE}/obrazy/partie/{key}.png').convert('RGBA')
    lg.thumbnail((170, 200))
    im.alpha_composite(lg, (int((W - lg.width) / 2), int(164 - lg.height / 2)))
    d.line((20, 286, W - 20, 286), fill=dark(col), width=2)
    im.save(f'{IMG}/card_{key}.png')


def button(fn, col, w, h):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 7, fill=col, outline=dark(col, 0.5), width=2)
    for y in range(3, h // 2):
        d.line((4, y, w - 5, y), fill=tuple(min(255, int(c * 1.12)) for c in col))
    im.save(f'{IMG}/{fn}.png')


def panel(fn, w, h, fill, edge, width=2):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 6, fill=fill, outline=edge, width=width)
    im.save(f'{IMG}/{fn}.png')


DOT = 18
for key, name, col, *_ in PARTIES:
    card(key, name, col)
dots = Image.new('RGBA', (DOT * 5, DOT), (0, 0, 0, 0))
dd = ImageDraw.Draw(dots)
for i, (_, _, col, *_r) in enumerate(PARTIES):
    dd.ellipse((i * DOT + 1, 1, i * DOT + DOT - 2, DOT - 2), fill=col, outline=dark(col, 0.6))
dd.ellipse((4 * DOT + 2, 2, 4 * DOT + DOT - 3, DOT - 3), outline=(110, 110, 110), width=2)
dots.save(f'{IMG}/dots.png')
button('btn_green', (34, 150, 70), 110, 32)
button('btn_red', (190, 30, 35), 110, 32)
panel('open_btn', 236, 28, (32, 26, 38, 235), (160, 70, 165))
panel('row', 340, 30, (34, 31, 40, 230), (80, 75, 92))
panel('row_sel', 340, 30, (0, 0, 0, 0), (200, 120, 205), 3)
panel('portrait_frame', 172, 226, (34, 31, 40, 235), (160, 70, 165), 3)
panel('row_wide', 950, 40, (34, 31, 40, 230), (80, 75, 92))
panel('help_box', 465, 470, (28, 25, 33, 220), (80, 75, 92))
BW, BH = 150, 14
for key, name, col, *_ in PARTIES:
    bar = Image.new('RGBA', (BW * BAR_FR, BH), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bar)
    for fr in range(BAR_FR):
        x0 = fr * BW
        bd.rectangle((x0, 0, x0 + BW - 1, BH - 1), fill=(20, 18, 24, 255), outline=(90, 85, 100))
        if fr:
            bd.rectangle((x0 + 2, 2, x0 + 2 + round((BW - 5) * fr / (BAR_FR - 1)), BH - 3), fill=col)
    bar.save(f'{IMG}/bar_{key}.png')
panel('gov_box', 360, 470, (28, 25, 33, 220), (80, 75, 92))
st = Image.new('RGBA', (220, 220), (0, 0, 0, 0))
sd = ImageDraw.Draw(st)
sd.rectangle((10, 80, 210, 140), outline=(210, 30, 30), width=6)
sd.text((22, 82), 'DISBANDED', font=font(46), fill=(210, 30, 30))
st.rotate(18, resample=Image.BICUBIC).save(f'{IMG}/stamp.png')

GFX = 'spriteTypes = {\n'
for n, f, extra in [('card_' + p[0], 'card_' + p[0], '') for p in PARTIES] + [('bar_' + p[0], 'bar_' + p[0], f'noOfFrames = {BAR_FR}') for p in PARTIES] + [
        ('dots', 'dots', 'noOfFrames = 5'),
        ('btn_green', 'btn_green', 'effectFile = "gfx/FX/buttonstate.lua"'),
        ('btn_red', 'btn_red', 'effectFile = "gfx/FX/buttonstate.lua"'),
        ('open_btn', 'open_btn', 'effectFile = "gfx/FX/buttonstate.lua"'),
        ('row', 'row', 'effectFile = "gfx/FX/buttonstate.lua"'),
        ('row_sel', 'row_sel', ''),
        ('portrait_frame', 'portrait_frame', ''),
        ('row_wide', 'row_wide', ''),
        ('help_box', 'help_box', ''),
        ('gov_box', 'gov_box', ''),
        ('stamp', 'stamp', '')]:
    GFX += f'\tspriteType = {{\n\t\tname = "GFX_ORI_pty_{n}"\n\t\ttexturefile = "gfx/interface/ori_parties/{f}.png"\n' + (f'\t\t{extra}\n' if extra else '') + '\t}\n'
# portrety liderów obozów (zakładka Government)
for n, f in GOV_PORTRAITS:
    GFX += f'\tspriteType = {{\n\t\tname = "GFX_ORI_pty_gov_{n}"\n\t\ttexturefile = "{f}"\n\t}}\n'
GFX += '}\n'

# =====================================================================
# EFEKTY
# =====================================================================
E = []


def eff(name, body):
    E.append(f'{name} = {{\n' + ind(body, 1) + '\n}')


def gone(p):
    return f'has_country_flag = ORI_pty_gone_{p}'


# koszty operacji (zmienne dynamicznego modyfikatora ORI_pty_costs_mod)
_c = ['set_variable = { ORI_pty_cost_pp = 0 }', 'set_variable = { ORI_pty_cost_cg = 0 }']
for p, *_ in PARTIES:
    _c += [f'if = {{ limit = {{ has_country_flag = ORI_pty_op_sup_{p} }} subtract_from_variable = {{ ORI_pty_cost_pp = {COST_SUP} }} }}',
           f'if = {{ limit = {{ has_country_flag = ORI_pty_op_sup_{p} has_country_flag = ORI_pty_cheap_ops }} add_to_variable = {{ ORI_pty_cost_pp = {COST_SUP / 2} }} }}',
           f'if = {{ limit = {{ has_country_flag = ORI_pty_op_fund_{p} }} add_to_variable = {{ ORI_pty_cost_cg = {COST_FUND} }} }}',
           f'if = {{ limit = {{ has_country_flag = ORI_pty_op_sab_{p} }} subtract_from_variable = {{ ORI_pty_cost_pp = {COST_SAB} }} }}']
_c += ['set_variable = { ORI_pty_cost_cg_pct = ORI_pty_cost_cg }', 'multiply_variable = { ORI_pty_cost_cg_pct = 100 }',
       'add_to_variable = { ORI_pty_dirty = 1 }']
_c.insert(-1, 'ORI_pty_calc_coal_now = yes')
eff('ORI_pty_update_costs', J(*_c))

# obecna koalicja: mandaty partnerów w obecnym Sejmiku (zakładka Government)
eff('ORI_pty_calc_coal_now', J('set_variable = { ORI_pty_coal_now = 0 }',
                               *[f'if = {{ limit = {{ ORI_pty_partner_{p} = yes NOT = {{ {gone(p)} }} }} add_to_variable = {{ ORI_pty_coal_now = ORI_pty_seats_{p} }} }}' for p, *_ in PARTIES]))

# normalizacja poparcia do 100
_n = ['set_temp_variable = { ori_tot = 0 }']
_n += [f'if = {{ limit = {{ NOT = {{ {gone(p)} }} }} add_to_temp_variable = {{ ori_tot = ORI_pty_sup_{p} }} }}' for p, *_ in PARTIES]
_n.append('if = {\n\tlimit = { check_variable = { ori_tot > 0 } }')
for p, *_ in PARTIES:
    _n.append(ind(f'if = {{\n\tlimit = {{ NOT = {{ {gone(p)} }} }}\n\tmultiply_variable = {{ ORI_pty_sup_{p} = 100 }}\n\tdivide_variable = {{ ORI_pty_sup_{p} = ori_tot }}\n}}\nelse = {{ set_variable = {{ ORI_pty_sup_{p} = 0 }} }}', 1))
_n.append('}')
eff('ORI_pty_normalize', J(*_n))

# dominacja w regionach: ORI_pty_reg_N = numer partii
_r = []
for ri, (rname, bias) in enumerate(REGIONS, 1):
    _r += [f'# {rname}', 'set_temp_variable = { ori_rb = -1 }', 'set_temp_variable = { ori_ri = 0 }']
    for p, *_ in PARTIES:
        b = bias.get(p, 0)
        _r.append(f'if = {{\n\tlimit = {{ NOT = {{ {gone(p)} }} }}\n\tset_temp_variable = {{ ori_rv = ORI_pty_sup_{p} }}\n' +
                  (f'\tadd_to_temp_variable = {{ ori_rv = {b} }}\n' if b else '') +
                  f'\tif = {{ limit = {{ check_variable = {{ ori_rv > ori_rb }} }} set_temp_variable = {{ ori_rb = ori_rv }} set_temp_variable = {{ ori_ri = {IDX[p]} }} }}\n}}')
    _r.append(f'set_variable = {{ ORI_pty_reg_{ri} = ori_ri }}')
_r.append('# paski poparcia (klatka 1-21) w zakładce All parties')
for p, *_ in PARTIES:
    _r += [f'set_variable = {{ ORI_pty_bar_{p} = ORI_pty_sup_{p} }}', f'divide_variable = {{ ORI_pty_bar_{p} = 5 }}', f'round_variable = ORI_pty_bar_{p}',
           f'add_to_variable = {{ ORI_pty_bar_{p} = 1 }}', f'clamp_variable = {{ var = ORI_pty_bar_{p} min = 1 max = {BAR_FR} }}']
eff('ORI_pty_regions', J(*_r))

# mandaty: d'Hondt, próg 5%, 100 miejsc
_s = [f'set_variable = {{ ORI_pty_seats_{p} = 0 }}' for p, *_ in PARTIES]
_l = ['set_temp_variable = { ori_best = -1 }', 'set_temp_variable = { ori_bi = 0 }']
for p, *_ in PARTIES:
    _l.append(f'if = {{\n\tlimit = {{\n\t\tNOT = {{ {gone(p)} }}\n\t\tcheck_variable = {{ ORI_pty_sup_{p} > {THRESHOLD - 0.001} }}\n\t}}\n'
              f'\tset_temp_variable = {{ ori_q = ORI_pty_seats_{p} }}\n\tadd_to_temp_variable = {{ ori_q = 1 }}\n'
              f'\tset_temp_variable = {{ ori_v = ORI_pty_sup_{p} }}\n\tdivide_temp_variable = {{ ori_v = ori_q }}\n'
              f'\tif = {{ limit = {{ check_variable = {{ ori_v > ori_best }} }} set_temp_variable = {{ ori_best = ori_v }} set_temp_variable = {{ ori_bi = {IDX[p]} }} }}\n}}')
for p, *_ in PARTIES:
    _l.append(f'if = {{ limit = {{ check_variable = {{ ori_bi = {IDX[p]} }} }} add_to_variable = {{ ORI_pty_seats_{p} = 1 }} }}')
_s.append(f'for_loop_effect = {{\n\tstart = 0\n\tend = {SEATS}\n\tvalue = ori_si\n' + ind(J(*_l), 1) + '\n}')
eff('ORI_pty_allocate_seats', J(*_s))

# zapis wyborów do historii (ORI_pty_el_year + obecne mandaty/poparcie); po HMAX najstarszy wypada
KEYS = ['year'] + [f'seats_{p}' for p, *_ in PARTIES] + [f'sup_{p}' for p, *_ in PARTIES]


def cur(k):
    return 'ORI_pty_el_year' if k == 'year' else 'ORI_pty_' + k


_h = [f'if = {{\n\tlimit = {{ check_variable = {{ ORI_ph_n > {HMAX - 1} }} }}']
for i in range(1, HMAX):
    for k in KEYS:
        _h.append(f'\tset_variable = {{ ORI_ph_{k}_{i} = ORI_ph_{k}_{i + 1} }}')
_h += [f'\tset_variable = {{ ORI_ph_n = {HMAX - 1} }}', '}', 'add_to_variable = { ORI_ph_n = 1 }']
for i in range(1, HMAX + 1):
    _h.append(f'if = {{\n\tlimit = {{ check_variable = {{ ORI_ph_n = {i} }} }}\n' +
              '\n'.join(f'\tset_variable = {{ ORI_ph_{k}_{i} = {cur(k)} }}' for k in KEYS) + '\n}')
_h.append('set_variable = { ORI_ph_sel = ORI_ph_n }')
_h.append('ORI_pty_select_hist = yes')
eff('ORI_pty_store_hist', J(*_h))

# wybór wiersza historii: kopia do ORI_hs_* i przeliczenie kropek półkola
_sel = []
for i in range(1, HMAX + 1):
    _sel.append(f'if = {{\n\tlimit = {{ check_variable = {{ ORI_ph_sel = {i} }} }}\n' +
                '\n'.join(f'\tset_variable = {{ ORI_hs_{k} = ORI_ph_{k}_{i} }}' for k in KEYS) + '\n}')
_sel.append('set_temp_variable = { ori_c1 = ORI_hs_seats_' + PARTIES[0][0] + ' }')
for i in range(1, len(PARTIES)):
    _sel.append(f'set_temp_variable = {{ ori_c{i + 1} = ori_c{i} }}')
    _sel.append(f'add_to_temp_variable = {{ ori_c{i + 1} = ORI_hs_seats_{PARTIES[i][0]} }}')
for k in range(1, SEATS + 1):
    chain = []
    for i in range(1, len(PARTIES) + 1):
        kw = 'if' if i == 1 else 'else_if'
        chain.append(f'{kw} = {{ limit = {{ check_variable = {{ ori_c{i} > {k - 1} }} }} set_variable = {{ ORI_hc_{k} = {i} }} }}')
    chain.append(f'else = {{ set_variable = {{ ORI_hc_{k} = 5 }} }}')
    _sel += chain
_sel.append('add_to_variable = { ORI_pty_dirty = 1 }')
eff('ORI_pty_select_hist', J(*_sel))

# koalicja rządu po wyborach i duchy Sejmiku
_co = ['set_variable = { ORI_pty_coal = 0 }']
for p, *_ in PARTIES:
    _co.append(f'if = {{\n\tlimit = {{ ORI_pty_partner_{p} = yes }}\n\tadd_to_variable = {{ ORI_pty_coal = ORI_pty_seats_{p} }}\n}}')
_co += ['remove_ideas = ORI_sejmik_majority', 'remove_ideas = ORI_sejmik_hung', 'remove_ideas = ORI_sejmik_opposition', 'remove_ideas = ORI_sejmik_hejterzy',
        'clr_country_flag = ORI_pty_res_maj', 'clr_country_flag = ORI_pty_res_hung', 'clr_country_flag = ORI_pty_res_opp',
        f'if = {{\n\tlimit = {{ check_variable = {{ ORI_pty_coal > {SEATS // 2} }} }}\n\tset_country_flag = ORI_pty_res_maj\n\tadd_ideas = ORI_sejmik_majority\n}}',
        'else_if = {\n\tlimit = { check_variable = { ORI_pty_coal > 39 } }\n\tset_country_flag = ORI_pty_res_hung\n\tadd_ideas = ORI_sejmik_hung\n}',
        'else = {\n\tset_country_flag = ORI_pty_res_opp\n\tadd_ideas = ORI_sejmik_opposition\n}',
        'if = {\n\tlimit = {\n\t\tcheck_variable = { ORI_pty_seats_hejt > 0 }\n\t\tNOT = { ORI_pty_partner_hejt = yes }\n\t}\n\tadd_ideas = ORI_sejmik_hejterzy\n}']
eff('ORI_pty_eval_coalition', J(*_co))

eff('ORI_pty_hold_election', J(
    'set_variable = { ORI_pty_el_year = ORI_pty_next }',
    'ORI_pty_reset_term_events = yes',
    'ORI_pty_allocate_seats = yes',
    'ORI_pty_store_hist = yes',
    'ORI_pty_eval_coalition = yes',
    'ORI_pty_calc_coal_now = yes',
    'add_to_variable = { ORI_pty_next = 2 }',
    'country_event = { id = ORI_parl.1 hours = 2 }'))

_el = []
for i, y in enumerate(YEARS):
    kw = 'if' if i == 0 else 'else_if'
    _el.append(f'{kw} = {{ limit = {{ check_variable = {{ ORI_pty_next = {y} }} date > {y}.10.1 }} ORI_pty_hold_election = yes }}')
eff('ORI_pty_check_elections', J(*_el))

# start: wartości, założycielski Sejmik 2025 (bez duchów), modyfikator kosztów
_i = ['set_country_flag = ORI_pty_init', 'set_variable = { ORI_pty_next = 2027 }', 'set_variable = { ORI_ph_n = 0 }', 'ORI_pty_reset_term_events = yes']
for p, _, _, s, a, _ in PARTIES:
    _i += [f'set_variable = {{ ORI_pty_sup_{p} = {s} }}', f'set_variable = {{ ORI_pty_base_{p} = {s} }}', f'set_variable = {{ ORI_pty_act_{p} = {a} }}']
_i += ['ORI_pty_regions = yes', 'ORI_pty_allocate_seats = yes', 'set_variable = { ORI_pty_el_year = 2025 }', 'ORI_pty_store_hist = yes',
       'add_dynamic_modifier = { modifier = ORI_pty_costs_mod }', 'ORI_pty_update_costs = yes']
eff('ORI_pty_init_all', J(*_i))

# co miesiąc: aktywność, poparcie, regiony, ryzyko sabotażu, wybory
_m = ['if = { limit = { NOT = { has_country_flag = ORI_pty_init } } ORI_pty_init_all = yes }',
      '# AI: partner wg obozu, fundusze dla partnera, sabotaż i rozwiązanie Hejterów',
      'if = { limit = { is_ai = yes } ORI_pty_ai = yes }']
# stara wersja (AI zawsze popiera Razem, potem PPS) zastąpiona przez ORI_pty_ai
_ai = ['set_temp_variable = { ori_aip = 0 }']
for i, (cond, p) in enumerate(AI_PARTNER):
    kw = 'if' if i == 0 else 'else_if'
    _ai.append(f'{kw} = {{\n\tlimit = {{ {cond} NOT = {{ {gone(p)} }} }}\n\tset_temp_variable = {{ ori_aip = {IDX[p]} }}\n}}')
_ai.append('# partii z obozu nie ma: największa z pozostałych (bez Hejterów)')
_fb = ['set_temp_variable = { ori_best = -1 }']
for p, *_ in PARTIES:
    if p == 'hejt':
        continue
    _fb.append(f'if = {{\n\tlimit = {{ NOT = {{ {gone(p)} }} check_variable = {{ ORI_pty_sup_{p} > ori_best }} }}\n'
               f'\tset_temp_variable = {{ ori_best = ORI_pty_sup_{p} }}\n\tset_temp_variable = {{ ori_aip = {IDX[p]} }}\n}}')
_ai.append('if = {\n\tlimit = { check_variable = { ori_aip = 0 } }\n' + ind(J(*_fb), 1) + '\n}')
for p, *_ in PARTIES:
    _ai.append(f'if = {{\n\tlimit = {{ check_variable = {{ ori_aip = {IDX[p]} }} }}\n\tset_country_flag = ORI_pty_op_sup_{p}\n'
               f'\tclr_country_flag = ORI_pty_op_sab_{p}\n'
               f'\tif = {{\n\t\tlimit = {{ check_variable = {{ ORI_pty_act_{p} < 45 }} has_war = no has_stability > 0.5 }}\n\t\tset_country_flag = ORI_pty_op_fund_{p}\n\t}}\n'
               f'\telse_if = {{\n\t\tlimit = {{ OR = {{ check_variable = {{ ORI_pty_act_{p} > 70 }} has_war = yes has_stability < 0.4 }} }}\n\t\tclr_country_flag = ORI_pty_op_fund_{p}\n\t}}\n}}\n'
               f'else = {{\n\tclr_country_flag = ORI_pty_op_sup_{p}\n\tclr_country_flag = ORI_pty_op_fund_{p}\n}}')
_ai += [f'if = {{\n\tlimit = {{\n\t\tNOT = {{ {gone("hejt")} }}\n\t\tNOT = {{ ORI_pty_partner_hejt = yes }}\n\t\tcheck_variable = {{ ORI_pty_sup_hejt > {AI_SAB_MIN} }}\n'
        f'\t\tcheck_variable = {{ ORI_pty_sup_hejt < {AI_SAB_MAX} }}\n\t\thas_political_power > 80\n\t}}\n\tset_country_flag = ORI_pty_op_sab_hejt\n}}',
        f'else_if = {{\n\tlimit = {{ OR = {{ has_political_power < 30 check_variable = {{ ORI_pty_sup_hejt < {AI_SAB_MIN} }} {gone("hejt")} }} }}\n\tclr_country_flag = ORI_pty_op_sab_hejt\n}}',
        'if = {\n\tlimit = { ORI_pty_can_ban_hejt = yes has_political_power > 150 }\n\trandom = {\n\t\tchance = 25\n\t\tORI_pty_ban_hejt = yes\n\t}\n}',
        'ORI_pty_update_costs = yes']
eff('ORI_pty_ai', J(*_ai))
_m += ['set_temp_variable = { ori_asum = 0 }', 'set_temp_variable = { ori_acnt = 0 }']
for p, *_ in PARTIES:
    _m.append(f'if = {{\n\tlimit = {{ NOT = {{ {gone(p)} }} }}\n'
              f'\tif = {{ limit = {{ has_country_flag = ORI_pty_op_fund_{p} }} add_to_variable = {{ ORI_pty_act_{p} = 1 }} }}\n'
              f'\tif = {{ limit = {{ has_country_flag = ORI_pty_op_sab_{p} }} subtract_from_variable = {{ ORI_pty_act_{p} = 1 }} }}\n'
              f'\tset_temp_variable_to_random = {{ var = ori_rn min = -1 max = 1 }}\n'
              f'\tadd_to_variable = {{ ORI_pty_act_{p} = ori_rn }}\n'
              f'\tset_temp_variable = {{ ori_rv = 50 }}\n\tsubtract_from_temp_variable = {{ ori_rv = ORI_pty_act_{p} }}\n'
              f'\tmultiply_temp_variable = {{ ori_rv = {ACT_REV} }}\n\tadd_to_variable = {{ ORI_pty_act_{p} = ori_rv }}\n'
              f'\tclamp_variable = {{ var = ORI_pty_act_{p} min = 0 max = 100 }}\n'
              f'\tadd_to_temp_variable = {{ ori_asum = ORI_pty_act_{p} }}\n'
              f'\tadd_to_temp_variable = {{ ori_acnt = 1 }}\n}}')
_m += ['set_temp_variable = { ori_aavg = 50 }',
       'if = {\n\tlimit = { check_variable = { ori_acnt > 0 } }\n\tset_temp_variable = { ori_aavg = ori_asum }\n\tdivide_temp_variable = { ori_aavg = ori_acnt }\n}']
for p, _, _, _, _, ally in PARTIES:
    body = [f'set_temp_variable = {{ ori_d = ORI_pty_act_{p} }}', 'subtract_from_temp_variable = { ori_d = ori_aavg }',
            f'divide_temp_variable = {{ ori_d = {ACT_DIV} }}',
            f'set_temp_variable = {{ ori_rv = ORI_pty_base_{p} }}', f'subtract_from_temp_variable = {{ ori_rv = ORI_pty_sup_{p} }}',
            f'multiply_temp_variable = {{ ori_rv = {SUP_REV} }}', 'add_to_temp_variable = { ori_d = ori_rv }',
            f'if = {{ limit = {{ has_country_flag = ORI_pty_op_sup_{p} }} add_to_temp_variable = {{ ori_d = 1 }} }}']
    if ally:
        body.append(f'if = {{ limit = {{ has_country_flag = {ally} }} add_to_temp_variable = {{ ori_d = 0.25 }} }}')
    body.append(f'if = {{ limit = {{ has_country_flag = ORI_pty_mandate ORI_pty_partner_{p} = yes }} add_to_temp_variable = {{ ori_d = 0.5 }} }}')
    body += [f'if = {{ limit = {{ check_variable = {{ ORI_pty_reg_{ri} = {IDX[p]} }} }} add_to_temp_variable = {{ ori_d = 0.1 }} }}' for ri in range(1, len(REGIONS) + 1)]
    body += ['set_temp_variable_to_random = { var = ori_rn min = -0.5 max = 0.5 }', 'add_to_temp_variable = { ori_d = ori_rn }',
             f'add_to_variable = {{ ORI_pty_sup_{p} = ori_d }}', f'clamp_variable = {{ var = ORI_pty_sup_{p} min = 0.5 max = 100 }}']
    _m.append(f'if = {{\n\tlimit = {{ NOT = {{ {gone(p)} }} }}\n' + ind(J(*body), 1) + '\n}')
_m += ['ORI_pty_normalize = yes', 'ORI_pty_regions = yes', '# sabotaż może wyjść na jaw', 'set_temp_variable = { ori_sabn = 0 }']
_m += [f'if = {{ limit = {{ has_country_flag = ORI_pty_op_sab_{p} }} add_to_temp_variable = {{ ori_sabn = 1 }} }}' for p, *_ in PARTIES]
_m.append('if = {\n\tlimit = { check_variable = { ori_sabn > 0 } is_ai = no }\n\trandom = {\n\t\tchance = 6\n\t\tcountry_event = ORI_parl.3\n\t}\n}')
_m += ['ORI_pty_check_elections = yes', 'ORI_pty_calc_coal_now = yes', 'ORI_pty_roll_event = yes', 'add_to_variable = { ORI_pty_dirty = 1 }']
eff('ORI_pty_monthly', J(*_m))

# rozwiązanie partii (opcja eventu ORI_parl.1x)
for p, name, *_ in PARTIES:
    eff(f'ORI_pty_ban_{p}', J(
        f'add_political_power = -{BAN_PP}', 'add_stability = -0.02',
        'hidden_effect = {',
        ind(J(f'set_country_flag = ORI_pty_gone_{p}', f'clr_country_flag = ORI_pty_op_sup_{p}', f'clr_country_flag = ORI_pty_op_fund_{p}',
              f'clr_country_flag = ORI_pty_op_sab_{p}', f'set_variable = {{ ORI_pty_sup_{p} = 0 }}', f'set_variable = {{ ORI_pty_act_{p} = 0 }}',
              'ORI_pty_normalize = yes', 'ORI_pty_regions = yes', 'ORI_pty_allocate_seats = yes', 'ORI_pty_update_costs = yes',
              'if = { limit = { check_variable = { ORI_pty_seats_hejt < 1 } } remove_ideas = ORI_sejmik_hejterzy }' if p == 'hejt' else ''), 1),
        '}'))

# =====================================================================
# TRIGGERY
# =====================================================================
TRG = HDR + '\n'.join(f'ORI_pty_partner_{p} = {{\n' + ind(partner(p, ally), 1) + '\n}' for p, _, _, _, _, ally in PARTIES) + '\n'
for p, *_ in PARTIES:
    TRG += f'ORI_pty_active_partner_{p} = {{\n\tNOT = {{ {gone(p)} }}\n\tORI_pty_partner_{p} = yes\n}}\n'
TRG += 'ORI_pty_three_partners = {\n\tcount_triggers = {\n\t\tamount = 3\n' + ''.join(f'\t\tORI_pty_active_partner_{p} = yes\n' for p, *_ in PARTIES) + '\t}\n}\n'
for p, *_ in PARTIES:
    TRG += (f'ORI_pty_can_ban_{p} = {{\n\tNOT = {{ {gone(p)} }}\n\tNOT = {{ ORI_pty_partner_{p} = yes }}\n'
            f'\tcheck_variable = {{ ORI_pty_sup_{p} < {THRESHOLD} }}\n\tcheck_variable = {{ ORI_pty_act_{p} < {BAN_ACT} }}\n\thas_political_power > {BAN_PP - 1}\n}}\n')

# =====================================================================
# EVENTY
# =====================================================================
EV.namespace('ORI_parl')
res_lines = NL.join(f'{n}: [?ORI_pty_sup_{p}|1]% - §Y[?ORI_pty_seats_{p}|0]§! seats' for p, n, *_ in PARTIES)
EV.ev('ORI_parl.1', 'The Sejmik Is Elected',
      f'The counting is over, the recounting is over, and the recounting of the recount, demanded by three different group chats, is also over. The new Sejmik of [Root.GetName] takes its {SEATS} seats, split by the d\'Hondt method with a {THRESHOLD}% threshold that somebody always forgets about.{NL}{NL}{res_lines}{NL}{NL}[ORI_pty_coal_txt]',
      [('The people have spoken. Mostly online.', '')], pic='GFX_report_event_election_vote')
EV.ev('ORI_parl.3', 'The Sabotage Leaks',
      'A screenshot. It is always a screenshot. Somebody in the ministry forgot which account they were logged into, and now half of Bialystok knows that the government has been quietly kneecapping a rival party. Every operation is shut down before the next screenshot drops.',
      [('Deny everything, delete the account.', J('add_stability = -0.03', 'hidden_effect = {', ind(J(*[f'clr_country_flag = ORI_pty_op_sab_{p}' for p, *_ in PARTIES], 'ORI_pty_update_costs = yes'), 1), '}', 'custom_effect_tooltip = ORI_pty_sab_stop_tt')),
       ('Blame Dejvonian bots. It is always Dejvonian bots.', J('add_political_power = -30', 'add_war_support = 0.02', 'hidden_effect = {', ind(J(*[f'clr_country_flag = ORI_pty_op_sab_{p}' for p, *_ in PARTIES], 'ORI_pty_update_costs = yes'), 1), '}', 'custom_effect_tooltip = ORI_pty_sab_stop_tt'))],
      pic='GFX_report_event_generic_riot')
loc.add('ORI_pty_sab_stop_tt', 'All §Rsabotage§! operations are cancelled.')
BAN_TXT = {
    'razem': 'The Electoral Commission has received a motion to dissolve Razem. Razem has received it too, and has already scheduled a 4-hour assembly to discuss it, followed by a vote on whether to vote. If we sign this, the purple flags come down and the manifesto goes into the archive, footnotes and all.',
    'pps': 'The motion to dissolve the PPS lies on the desk. The oldest party in the country has survived the partitions, two world wars and the 1990s, but it has never survived a ministry with a stamp and a free afternoon. The hammer goes into a museum, the handshake into a meme.',
    'palik': 'Ruch Palikota is down to the regulars from the Choroszcz bar and a very confident press officer. One signature and the movement stops moving. Its founder will be fine; he has a vodka label to fall back on.',
    'hejt': 'The Hejterzy are below the threshold and running out of steam, or at least out of caps lock. One signature and the party is gone. The accounts will not be: they will just move to another platform and complain about this decision there, at length.',
}
for k, (p, name, *_) in enumerate(PARTIES):
    EV.ev(f'ORI_parl.1{k}', f'Disband {name}?', BAN_TXT[p],
          [('Sign it. Dissolve the party.', f'ORI_pty_ban_{p} = yes'), ('Not today.', '')], pic='GFX_report_event_generic_parliament')

# ---------- losowe wydarzenia partyjne (ORI_parl.20+)
def psup(p, n):
    k = f'ORI_pev_sup_{p}_{n}'.replace('-', 'm')
    if k not in loc.keys:
        loc.add(k, f'{PARTIES[IDX[p] - 1][1]}: support §{"G" if n > 0 else "R"}{n:+}%§!')
    return J(f'custom_effect_tooltip = {k}', f'hidden_effect = {{ if = {{ limit = {{ NOT = {{ {gone(p)} }} }} add_to_variable = {{ ORI_pty_sup_{p} = {n} }} clamp_variable = {{ var = ORI_pty_sup_{p} min = 0.5 max = 100 }} }} }}')


def pact(p, n):
    k = f'ORI_pev_act_{p}_{n}'.replace('-', 'm')
    if k not in loc.keys:
        loc.add(k, f'{PARTIES[IDX[p] - 1][1]}: activity §{"G" if n > 0 else "R"}{n:+}§!')
    return J(f'custom_effect_tooltip = {k}', f'hidden_effect = {{ if = {{ limit = {{ NOT = {{ {gone(p)} }} }} add_to_variable = {{ ORI_pty_act_{p} = {n} }} clamp_variable = {{ var = ORI_pty_act_{p} min = 0 max = 100 }} }} }}')


AFTER = 'hidden_effect = { ORI_pty_normalize = yes ORI_pty_regions = yes add_to_variable = { ORI_pty_dirty = 1 } }'
# (id, tytuł, opis, partie wymagane do losowania, opcje, obrazek)
PEV = [
    ('The Purple Livestream', 'Razem streams a six-hour panel about rent in Bialystok, a metropole where millions live and all of them pay too much. Nobody expected anyone to watch. Forty thousand people watched. The chat spammed purple hearts and one guy asked about the footnotes for three hours straight.',
     ['razem'], [('Share it from every government account.', J(psup('razem', 3), pact('razem', 5), psup('hejt', 1)), 'base = 50'),
                 ('Let it trend on its own.', psup('razem', 1), 'base = 50')], 'GFX_report_event_generic_rally'),
    ('The Comment Section Strikes', 'Every post of the government, including the one about bus timetables, now has four thousand replies in caps lock. The Hejterzy call it "civic engagement". The ministry calls it Tuesday.',
     ['hejt'], [('Reply to them. Point by point.', J(psup('hejt', 3), 'add_stability = -0.01'), 'base = 30'),
                ('Mute, block, touch grass.', J(pact('hejt', -10), 'add_political_power = -15'), 'base = 70')], 'GFX_report_event_generic_riot'),
    ('The Oldest Party Throws a Party', 'The PPS celebrates another anniversary. There is a brass band, a cake shaped like a hammer and a speech about 1892 that somehow also covers the price of coal today. The veterans want the government in the front row.',
     ['pps'], [('Sit in the front row and clap.', J(psup('pps', 3), 'add_political_power = -10'), 'base = 50'),
               ('Send flowers and a nice card.', psup('pps', 1), 'base = 50')], 'GFX_report_event_generic_parliament'),
    ('A New Bar in Choroszcz', 'Ruch Palikota opens a bar in Choroszcz with a party office in the back room. The first meeting is in the bar, because the back room is full of crates. Membership applications are written on beer mats and they are, legally speaking, valid.',
     ['palik'], [('Cut the ribbon. Have one.', J(psup('palik', 3), 'add_stability = -0.01'), 'base = 50'),
                 ('Send the health inspection.', J(pact('palik', -10), psup('palik', -2), 'add_political_power = -10'), 'base = 50')], 'GFX_report_event_generic_read_write'),
    ('The War of the Comma', 'Razem and the PPS were supposed to sign a joint statement on workers\' rights. They agree on every word. They do not agree on one comma. The negotiations are in their third week and both sides have published a 20-page position paper on punctuation.',
     ['razem', 'pps'], [('Side with Razem: the comma stays.', J(psup('razem', 2), psup('pps', -2)), 'base = 40'),
                        ('Side with the PPS: the comma goes.', J(psup('pps', 2), psup('razem', -2)), 'base = 40'),
                        ('Stay out of it.', J(psup('razem', -1), psup('pps', -1)), 'base = 20')], 'GFX_report_event_generic_parliament'),
    ('A Group Chat Leaks', 'Somebody forwarded a screenshot. It is always a screenshot. The ministry now holds the complete internal chat of a rival party, including the memes, the polls about pizza toppings and a voice message that should never have been recorded.',
     ['hejt', 'palik'], [('Leak the Hejterzy chat.', J(psup('hejt', -3), pact('hejt', 5), 'add_political_power = -20'), 'base = 40'),
                         ('Leak the Ruch Palikota chat.', J(psup('palik', -3), 'add_political_power = -20'), 'base = 20'),
                         ('Delete it. We are better than this.', 'add_stability = 0.01', 'base = 40')], 'GFX_report_event_generic_read_write'),
    ('Student Elections at the University', 'The student union of the University of Bialystok elects its board. Purple flyers on one side, a meme page on the other, and a canteen that has become the most contested ground in Podlasie since the Rospuda.',
     ['razem', 'hejt'], [('Fund the student debates.', J(psup('razem', 2), psup('hejt', -1), 'add_political_power = -25'), 'base = 50'),
                         ('Let the kids fight it out.', psup('hejt', 2), 'base = 50')], 'GFX_report_event_election_vote'),
    ('The Village Tour', 'Summer in Podlasie means every party rents a bus and tours the villages. The PPS brings a brass band and a speech about coal. Ruch Palikota brings a festival stage and free sausages. The villages are deciding which bus to wave at.',
     ['pps', 'palik'], [('Pay for the PPS bus.', J(psup('pps', 2), pact('pps', 10), 'add_political_power = -20'), 'base = 50'),
                        ('Pay for the festival stage.', J(psup('palik', 2), pact('palik', 10), 'add_political_power = -20'), 'base = 50')], 'GFX_report_event_generic_rally'),
]
PEV_IDS = []
for i, (title, desc, need, opts, pic) in enumerate(PEV):
    eid = f'ORI_parl.{20 + i}'
    PEV_IDS.append((eid, need))
    EV.ev(eid, title, desc + f'{NL}{NL}§HParty events this Sejmik term: [?ORI_pty_ev_n|0] of up to {PEV_MAX}.§!',
          [(o[0], J(o[1], AFTER), o[2]) for o in opts], pic=pic)

eff('ORI_pty_reset_term_events', J('set_variable = { ORI_pty_ev_n = 0 }', 'set_variable = { ORI_pty_ev_months = 0 }',
                                   *[f'clr_country_flag = ORI_pty_ev_done_{i}' for i in range(len(PEV))]))
_rl = []
for i, (eid, need) in enumerate(PEV_IDS):
    _rl.append(f'10 = {{\n\tmodifier = {{ factor = 0 has_country_flag = ORI_pty_ev_done_{i} }}\n'
               + ''.join(f'\tmodifier = {{ factor = 0 {gone(q)} }}\n' for q in need)
               + f'\tset_country_flag = ORI_pty_ev_done_{i}\n\tcountry_event = {{ id = {eid} days = 1 }}\n}}')
eff('ORI_pty_roll_event', J(
    'add_to_variable = { ORI_pty_ev_months = 1 }',
    '# tempo: ok. 3,5 wydarzenia na 24 miesiące; poniżej tempa szansa rośnie',
    'set_temp_variable = { ori_pev_target = ORI_pty_ev_months }',
    f'multiply_temp_variable = {{ ori_pev_target = {PEV_PACE} }}',
    f'set_temp_variable = {{ ori_pev_chance = {PEV_CHANCE_AHEAD} }}',
    f'if = {{ limit = {{ check_variable = {{ ORI_pty_ev_n < ori_pev_target }} }} set_temp_variable = {{ ori_pev_chance = {PEV_CHANCE_BEHIND} }} }}',
    f'set_temp_variable_to_random = {{ var = ori_pev_roll min = 0 max = 100 }}',
    'if = {\n\tlimit = {\n\t\tcheck_variable = { ORI_pty_ev_n < ' + str(PEV_MAX) + ' }\n\t\tcheck_variable = { ori_pev_roll < ori_pev_chance }\n\t}\n'
    '\tadd_to_variable = { ORI_pty_ev_n = 1 }\n\trandom_list = {\n' + ind(J(*_rl), 2) + '\n\t}\n}'))

# =====================================================================
# IDEE i MODYFIKATOR KOSZTÓW
# =====================================================================
ID.idea('ORI_sejmik_majority', 'generic_pp_unity_bonus', 'stability_factor = 0.05\npolitical_power_factor = 0.10', 'Sejmik: Working Majority',
        'The government has the votes. Laws pass on the first try, the opposition sulks in the cafeteria, and nobody has to call Fox at 3 a.m. to count heads.')
ID.idea('ORI_sejmik_hung', 'generic_democratic_opposition', 'political_power_factor = -0.05', 'Sejmik: Hung Parliament',
        'No one has a majority. Every bill becomes a negotiation, every negotiation becomes a group chat, every group chat becomes a schism.')
ID.idea('ORI_sejmik_opposition', 'gre_political_instability', 'stability_factor = -0.05\npolitical_power_factor = -0.15', 'Sejmik: Hostile Chamber',
        'The government governs, the Sejmik vetoes, and the evening news has stopped pretending to be surprised.')
ID.idea('ORI_sejmik_hejterzy', 'ARG_anti_american_propaganda', 'stability_factor = -0.02\nwar_support_factor = 0.02', 'Hejterzy in the Sejmik',
        'They made it past the threshold. Every session now opens with a quote-tweet read aloud from the rostrum. Everyone is angrier, which is technically good for war support.')
DYN = HDR + ('ORI_pty_costs_mod = {\n\ticon = GFX_idea_generic_pp_unity_bonus\n\tenable = { always = yes }\n'
             '\tpolitical_power_gain = ORI_pty_cost_pp\n\tconsumer_goods_factor = ORI_pty_cost_cg\n}\n')
loc.add('ORI_pty_costs_mod', 'Party Operations')

# =====================================================================
# PODDRZEWKO SEJMIKU (05_ORI.txt, żółta strefa: x 7-15, y 13-17, przesunięcie SEJM_DX/DY niżej)
# =====================================================================
def need(key, text, trig):
    if key not in loc.keys:
        loc.add(key, text)
    return f'custom_trigger_tooltip = {{\n\ttooltip = {key}\n' + ind(trig, 1) + '\n}'


def pname(p):
    return PARTIES[IDX[p] - 1][1]


def base(p, n):
    k = f'ORI_sejm_base_{p}_{n}'.replace('-', 'm')
    loc.add(k, f'{pname(p)}: base support §{"G" if n > 0 else "R"}{n:+}%§! (support drifts towards it)')
    return J(f'add_to_variable = {{ ORI_pty_base_{p} = {n} }}', f'clamp_variable = {{ var = ORI_pty_base_{p} min = 1 max = 80 }}', f'custom_effect_tooltip = {k}')


def act(p, n):
    k = f'ORI_sejm_act_{p}_{n}'
    loc.add(k, f'{pname(p)}: activity §G+{n}§!')
    return J(f'add_to_variable = {{ ORI_pty_act_{p} = {n} }}', f'clamp_variable = {{ var = ORI_pty_act_{p} min = 0 max = 100 }}', f'custom_effect_tooltip = {k}')


# manifest frontu (ORI_fd_manifesto w gen_ori.py): lewica w górę, Hejterzy żyją z przypisów
MANIFESTO = {'razem': (3, 10), 'pps': (2, 10), 'palik': (2, 10), 'hejt': (3, 15)}  # premia do bazy poparcia, aktywność
_mf = ['if = { limit = { NOT = { has_country_flag = ORI_pty_init } } ORI_pty_init_all = yes }']
for p, (b, a) in MANIFESTO.items():
    _mf.append(f'if = {{\n\tlimit = {{ NOT = {{ {gone(p)} }} }}\n\tadd_to_variable = {{ ORI_pty_base_{p} = {b} }}\n\tclamp_variable = {{ var = ORI_pty_base_{p} min = 1 max = 80 }}\n'
               f'\tadd_to_variable = {{ ORI_pty_sup_{p} = {b} }}\n\tadd_to_variable = {{ ORI_pty_act_{p} = {a} }}\n\tclamp_variable = {{ var = ORI_pty_act_{p} min = 0 max = 100 }}\n}}')
_mf += ['ORI_pty_normalize = yes', 'ORI_pty_regions = yes', 'ORI_pty_calc_coal_now = yes', 'add_to_variable = { ORI_pty_dirty = 1 }']
eff('ORI_pty_manifesto', J(*_mf))
loc.add('ORI_pty_manifesto_tt', '§HSejmik:§! the manifesto gets read in every party office.' + ''.join(
    f'{NL}{pname(p)}: support and base support §G+{b}%§!, activity §G+{a}§!' for p, (b, a) in MANIFESTO.items() if p != 'hejt')
    + f'{NL}{pname("hejt")}: support and base support §R+{MANIFESTO["hejt"][0]}%§!, activity §R+{MANIFESTO["hejt"][1]}§! (they read the footnotes)')


def partners(eff_fn, key, text):
    loc.add(key, text)
    return J(f'custom_effect_tooltip = {key}', 'hidden_effect = {',
             ind(J(*[f'if = {{ limit = {{ ORI_pty_active_partner_{p} = yes }}\n' + ind(eff_fn(p), 1) + '\n}' for p, *_ in PARTIES]), 1), '}')


def sup_need(p, n):
    return need(f'ORI_sejm_need_sup_{p}', f'§Y{pname(p)}§! has at least §Y{n}%§! support (now [?ORI_pty_sup_{p}|1]%)',
                f'NOT = {{ {gone(p)} }}\ncheck_variable = {{ ORI_pty_sup_{p} > {n - 0.001} }}')


def seat_need(p, n):
    return need(f'ORI_sejm_need_seats_{p}', f'§Y{pname(p)}§! holds at least §Y{n}§! seats in the Sejmik (now [?ORI_pty_seats_{p}|0])',
                f'NOT = {{ {gone(p)} }}\ncheck_variable = {{ ORI_pty_seats_{p} > {n - 1} }}')


def coal_need(n):
    return need(f'ORI_sejm_need_coal_{n}', f'Your coalition holds at least §Y{n}§! of {SEATS} seats (now [?ORI_pty_coal_now|0])',
                f'check_variable = {{ ORI_pty_coal_now > {n - 1} }}')


SEJM_AI = 'base = 10'
FO.f('ORI_sejm_count_heads', 'GFX_focus_generic_vote', 47, 10, cost=5,
     reward=J('add_political_power = 30', partners(lambda p: f'add_to_variable = {{ ORI_pty_act_{p} = 5 }}', 'ORI_sejm_count_heads_tt', 'Every partner party: activity §G+5§!')),
     ai='base = 15', name='Count the Heads',
     desc='Before you can rule the Sejmik you have to know who sits in it. Fox goes row by row with a notebook. Three councillors are asleep, one is streaming, and one turns out to be a cardboard cutout left over from the 2025 campaign.')
FO.f('ORI_sejm_purple_deal', 'GFX_focus_SWE_socialist_reforms', 43, 11, pre=[['ORI_sejm_count_heads']], cost=5, avail=sup_need('razem', 30),
     reward=J(base('razem', 4), 'add_tech_bonus = { name = ORI_sejm_purple_deal bonus = 0.5 uses = 1 category = industry }'),
     ai=SEJM_AI, name='The Purple Deal',
     desc='Razem agrees to vote with the government in exchange for a 140-page programme, of which the government has to read at least the footnotes. Somebody actually reads them. Turns out there is a decent plan for the factories in there.')
FO.f('ORI_sejm_fifty_plus_one', 'GFX_focus_AFG_parliamentary_democracy', 47, 11, pre=[['ORI_sejm_count_heads']], cost=5, avail=coal_need(51),
     reward=J('add_political_power = 50', 'set_country_flag = ORI_pty_cheap_ops', 'ORI_pty_update_costs = yes',
              f'custom_effect_tooltip = ORI_sejm_cheap_ops_tt'),
     ai=SEJM_AI, name='Fifty Plus One',
     desc='Fifty-one hands in the air. Fox counts them twice, then a third time on the livestream replay. It holds. For the first time since the founding Sejmik, nobody has to bribe the guy from Krupniki with pierogi.')
loc.add('ORI_sejm_cheap_ops_tt', f'§GCampaigning§! for a party costs half as much: §G{COST_SUP / 2:.2f}§! PP per day.')
FO.f('ORI_sejm_pps_union', 'GFX_focus_ITA_workers_unions', 51, 11, pre=[['ORI_sejm_count_heads']], cost=5, avail=seat_need('pps', 15),
     reward=J(base('pps', 3), act('pps', 10), 'army_experience = 20'),
     ai=SEJM_AI, name='130 Years of Grievances',
     desc='The PPS opens its archive: every grudge since 1892, alphabetised. Half of the old members turn out to be reservists who still remember how to dig a trench, and they are very eager to tell you about it.')
FO.f('ORI_sejm_palikot_show', 'GFX_focus_generic_printing_press', 43, 12, pre=[['ORI_sejm_purple_deal']], cost=5, avail=sup_need('palik', 25),
     reward=J('add_timed_idea = { idea = ORI_sejm_palikot_idea days = 180 }', act('palik', 10)),
     ai=SEJM_AI, name='The Palikot Show',
     desc='Ruch Palikota gets prime time on regional TV. Two hours of shouting, one pig\'s head, a vodka sponsor and a "medicinal" garden tour of Choroszcz. Ratings are through the roof. So is the smoke over the studio.')
FO.f('ORI_sejm_supermajority', 'GFX_focus_CHL_endorse_the_constitution', 47, 12, pre=[['ORI_sejm_fifty_plus_one']], cost=7, avail=coal_need(67),
     reward=J('add_ideas = ORI_sejm_constitution', partners(lambda p: f'add_to_variable = {{ ORI_pty_base_{p} = 2 }}', 'ORI_sejm_super_tt', 'Every partner party: base support §G+2%§!')),
     ai=SEJM_AI, name='Constitutional Majority',
     desc='Two thirds of the Sejmik. The government can now amend the charter of Oritopia, which it immediately does: article 1 gets a typo fixed, article 2 gets a meme. The opposition files a complaint with the Discord moderators.')
FO.f('ORI_sejm_mute_hejt', 'GFX_focus_HUN_outlaw_the_party_of_national_will', 51, 12, pre=[['ORI_sejm_pps_union']], cost=5,
     avail=need('ORI_sejm_need_no_hejt', '§YHejterzy§! hold no seats in the Sejmik or no longer exist',
                f'OR = {{\n\t{gone("hejt")}\n\tcheck_variable = {{ ORI_pty_seats_hejt < 1 }}\n}}'),
     reward=J('remove_ideas = ORI_sejmik_hejterzy', base('hejt', -3), 'add_stability = 0.04', 'add_war_support = -0.02'),
     ai=SEJM_AI, name='Mute the Comment Section',
     desc='The Sejmik meets without a single quote-tweet read from the rostrum. It is eerily quiet. Somebody asks whether the microphones are broken. Stability rises, war support dips: it turns out anger was doing a lot of the heavy lifting.')
FO.f('ORI_sejm_rainbow', 'GFX_focus_CZE_coalition_building', 45, 13, pre=[['ORI_sejm_palikot_show', 'ORI_sejm_supermajority']], mx=['ORI_sejm_one_party'], cost=7,
     avail=need('ORI_sejm_need_three', 'At least §Y3§! parties are your partners in the Sejmik', 'ORI_pty_three_partners = yes'),
     reward=J('add_ideas = ORI_sejm_rainbow_idea', partners(lambda p: f'add_to_variable = {{ ORI_pty_base_{p} = 2 }}', 'ORI_sejm_rainbow_tt', 'Every partner party: base support §G+2%§!')),
     ai=SEJM_AI, name='The Rainbow Sejmik',
     desc='Purple, red and whatever colour Palikot is this week, all on one side of the chamber. Every vote passes, eventually, after a three-hour meeting, a poll in the group chat and a vote on whether the poll counts.')
FO.f('ORI_sejm_one_party', 'GFX_focus_ARG_keep_it_in_the_party', 49, 13, pre=[['ORI_sejm_supermajority', 'ORI_sejm_mute_hejt']], mx=['ORI_sejm_rainbow'], cost=7,
     avail=need('ORI_sejm_need_lone', 'A single partner party holds more than half of the seats',
                'OR = {\n' + ind(J(*[f'AND = {{ ORI_pty_active_partner_{p} = yes check_variable = {{ ORI_pty_seats_{p} > {SEATS // 2} }} }}' for p, *_ in PARTIES]), 1) + '\n}'),
     reward=J('add_ideas = ORI_sejm_one_party_idea',
              partners(lambda p: f'if = {{ limit = {{ check_variable = {{ ORI_pty_seats_{p} > {SEATS // 2} }} }} add_to_variable = {{ ORI_pty_base_{p} = 5 }} }}',
                       'ORI_sejm_one_party_tt', 'The partner party with the majority: base support §G+5%§!')),
     ai=SEJM_AI, name='One Party, One Sejmik',
     desc='Why negotiate with three parties when one will do? The coalition agreement fits on a sticky note. The sticky note is laminated, framed and hung in the Bialystok city hall, next to the fire extinguisher.')
FO.f('ORI_sejm_mandate', 'GFX_focus_GER_defender_of_democracy', 47, 14, pre=[['ORI_sejm_rainbow', 'ORI_sejm_one_party']], cost=10,
     avail=J(coal_need(51), need('ORI_sejm_need_election', 'At least one Sejmik election has been held since the founding Sejmik of 2025',
                                 'check_variable = { ORI_pty_el_year > 2025 }')),
     reward=J('set_country_flag = ORI_pty_mandate', 'custom_effect_tooltip = ORI_sejm_mandate_tt', 'add_political_power = 100', 'add_stability = 0.05'),
     ai=SEJM_AI, name='Mandate of Bialystok',
     desc='The voters of Bialystok, a metropole where millions live, have spoken twice and said the same thing both times. The government stops asking the Sejmik for permission and starts asking it for opinions. It answers anyway.')
# układ drzewka ORI (autor 2026-10-22): Sejmik w żółtej strefie pod drzewkiem Ori (było x 43-51, y 10-14)
SEJM_DX, SEJM_DY = -36, 3
for d in FO.F:
    if d['id'].startswith('ORI_sejm_'):
        d['x'] += SEJM_DX
        d['y'] += SEJM_DY
loc.add('ORI_sejm_mandate_tt', 'Every partner party gains §G+0.5%§! support every month.')
ID.idea('ORI_sejm_palikot_idea', 'JAP_press_association_idea', 'stability_factor = 0.04\nconsumer_goods_factor = -0.02', 'The Palikot Show',
        'Two hours of prime time every week. Nobody admits to watching it, everybody quotes it on Monday.')
ID.idea('ORI_sejm_constitution', 'POL_april_constitution', 'political_power_factor = 0.10\nstability_factor = 0.05', 'Constitutional Majority',
        'Two thirds of the Sejmik and a charter with one typo less. The opposition can still complain, but only in the comments.')
ID.idea('ORI_sejm_rainbow_idea', 'CHL_liberal_party_in_power', 'stability_factor = 0.08\npolitical_power_factor = -0.05', 'Rainbow Sejmik',
        'Everyone is on board, which means everyone has to be consulted. The bills pass, slowly, with footnotes.')
ID.idea('ORI_sejm_one_party_idea', 'CHL_communist_party_in_power', 'political_power_factor = 0.15\nstability_factor = -0.03', 'One Party, One Sejmik',
        'One party, one agenda, one laminated sticky note. Fast, efficient and slightly unnerving.')

# =====================================================================
# ON_ACTIONS
# =====================================================================
ONA = HDR + '''on_actions = {
	on_startup = {
		effect = {
			if = {
				limit = { country_exists = ORI }
				ORI = {
					if = {
						limit = { NOT = { has_country_flag = ORI_pty_init } }
						ORI_pty_init_all = yes
					}
				}
			}
		}
	}
	on_monthly_ORI = {
		effect = {
			ORI_pty_monthly = yes
		}
	}
}
'''

# =====================================================================
# SCRIPTED LOC
# =====================================================================
SL = []


def sl(name, cases, default):
    t = [f'defined_text = {{\n\tname = {name}']
    for trig, key in cases:
        t.append(f'\ttext = {{\n\t\ttrigger = {{\n' + ind(trig, 3) + f'\n\t\t}}\n\t\tlocalization_key = {key}\n\t}}')
    t.append(f'\ttext = {{\n\t\tlocalization_key = {default}\n\t}}\n}}')
    SL.append('\n'.join(t))


loc.add('ORI_PTY_EMPTY', '')
sl('ORI_pty_title', [('has_country_flag = ORI_gov_kul', 'ORI_PTY_TITLE_KUL'), ('has_country_flag = ORI_gov_haj', 'ORI_PTY_TITLE_KOMI')], 'ORI_PTY_TITLE_ORI')
loc.add('ORI_PTY_TITLE_ORI', 'Oritopian Parties')
loc.add('ORI_PTY_TITLE_KOMI', 'Komigrad Parties')
loc.add('ORI_PTY_TITLE_KUL', 'Kulkien Parties')
sl('ORI_pty_coal_txt', [('has_country_flag = ORI_pty_res_maj', 'ORI_PTY_COAL_MAJ'), ('has_country_flag = ORI_pty_res_hung', 'ORI_PTY_COAL_HUNG')], 'ORI_PTY_COAL_OPP')
loc.add('ORI_PTY_COAL_MAJ', 'The parties the government works with (allies and parties it campaigns for) hold §G[?ORI_pty_coal|0]§! seats: a working majority.')
loc.add('ORI_PTY_COAL_HUNG', 'The parties the government works with (allies and parties it campaigns for) hold §Y[?ORI_pty_coal|0]§! seats: nobody has a majority.')
loc.add('ORI_PTY_COAL_OPP', 'The parties the government works with (allies and parties it campaigns for) hold only §R[?ORI_pty_coal|0]§! seats: the chamber is hostile.')
for ri, (rname, _) in enumerate(REGIONS, 1):
    loc.add(f'ORI_PTY_REG_{ri}', rname)
    loc.add(f'ORI_PTY_REG_{ri}_NEXT', ', ' + rname)
loc.add('ORI_PTY_REG_NONE', 'nowhere')
for p, name, *_ in PARTIES:
    k = IDX[p]
    # pierwszy region bez przecinka, kolejne z przecinkiem
    none = '\n'.join(f'NOT = {{ check_variable = {{ ORI_pty_reg_{ri} = {k} }} }}' for ri in range(1, len(REGIONS) + 1))
    sl(f'ORI_pty_dom_{p}_0', [(none, 'ORI_PTY_REG_NONE')], 'ORI_PTY_EMPTY')
    for ri in range(1, len(REGIONS) + 1):
        earlier = '\n'.join(f'check_variable = {{ ORI_pty_reg_{rj} = {k} }}' for rj in range(1, ri))
        cases = []
        if earlier:
            cases.append((f'check_variable = {{ ORI_pty_reg_{ri} = {k} }}\nOR = {{\n' + ind(earlier, 1) + '\n}', f'ORI_PTY_REG_{ri}_NEXT'))
        cases.append((f'check_variable = {{ ORI_pty_reg_{ri} = {k} }}', f'ORI_PTY_REG_{ri}'))
        sl(f'ORI_pty_dom_{p}_{ri}', cases, 'ORI_PTY_EMPTY')
    sl(f'ORI_pty_suptxt_{p}', [(gone(p), 'ORI_PTY_SUP_GONE')], f'ORI_PTY_SUP_{p}')
    loc.add(f'ORI_PTY_SUP_{p}', f'[?ORI_pty_sup_{p}|1]% support')
    roles = []
    if PARTIES[k - 1][5]:
        roles.append((f'has_country_flag = {PARTIES[k - 1][5]}', 'ORI_PTY_ROLE_ALLY'))
    roles.append((f'has_country_flag = ORI_pty_op_sup_{p}', 'ORI_PTY_ROLE_BACKED'))
    sl(f'ORI_pty_role_{p}', roles, 'ORI_PTY_ROLE_HOSTILE' if p == 'hejt' else 'ORI_PTY_EMPTY')
    for op in ('sup', 'fund', 'sab'):
        sl(f'ORI_pty_st_{op}_{p}', [(f'has_country_flag = ORI_pty_op_{op}_{p}', 'ORI_PTY_ON')], 'ORI_PTY_EMPTY')
loc.add('ORI_PTY_SUP_GONE', '§RDisbanded§!')
loc.add('ORI_PTY_ROLE_BACKED', '§Y(partner)§!')
loc.add('ORI_PTY_ROLE_ALLY', '§G(ally)§!')
loc.add('ORI_PTY_ROLE_HOSTILE', '§R(hostile)§!')
loc.add('ORI_PTY_ON', ' §G[ON]§!')

# =====================================================================
# GUI
# =====================================================================
W, H = 1000, 620
CARD_W, CARD_H, GAP = 230, 400, 15
X0 = (W - 4 * CARD_W - 3 * GAP) // 2


def tb(name, x, y, text, w, h, f='hoi_16mbs', fmt='left', multi='no', tip=''):
    return (f'instantTextBoxType = {{\n\tname = "{name}"\n\tposition = {{ x = {x} y = {y} }}\n\tfont = "{f}"\n\tborderSize = {{ x = 0 y = 0 }}\n'
            f'\ttext = "{text}"\n\tmaxWidth = {w}\n\tmaxHeight = {h}\n\tformat = {fmt}\n\tmultiline = {multi}\n'
            + (f'\tpdx_tooltip = "{tip}"\n' if tip else '\talwaystransparent = yes\n') + '}')


def icon(name, sprite, x, y, frame=0, tip=''):
    return (f'iconType = {{\n\tname = "{name}"\n\tspriteType = "{sprite}"\n\tposition = {{ x = {x} y = {y} }}\n'
            + (f'\tframe = {frame}\n' if frame else '') + (f'\tpdx_tooltip = "{tip}"\n' if tip else '\talwaystransparent = yes\n') + '}')


def btn(name, sprite, x, y, text, tip, f='hoi_16mbs', quad=False):
    st = 'quadTextureSprite' if quad else 'spriteType'
    return (f'buttonType = {{\n\tname = "{name}"\n\tposition = {{ x = {x} y = {y} }}\n\t{st} = "{sprite}"\n\tbuttonText = "{text}"\n'
            f'\tbuttonFont = "{f}"\n' + (f'\tpdx_tooltip = "{tip}"\n' if tip else '') + '\tclicksound = click_default\n\toversound = ui_menu_over\n}')


def win(name, x, y, w, h, body, bg='', extra=''):
    return (f'containerWindowType = {{\n\tname = "{name}"\n\tposition = {{ x = {x} y = {y} }}\n\tsize = {{ width = {w} height = {h} }}\n'
            + (f'\tbackground = {{ name = "{name}_bg" quadTextureSprite = "{bg}" }}\n' if bg else '') + (ind(extra, 1) + '\n' if extra else '')
            + ind(body, 1) + '\n}')


GUI = []
# przycisk w oknie Political (żółte pole na szkicu partie.png)
GUI.append(win('ORI_pty_button_container', 205, 9, 240, 30,
               btn('ORI_pty_open', 'GFX_ORI_pty_open_btn', 0, 0, 'ORI_PTY_OPEN_BTN', 'ORI_PTY_OPEN_TT')))
loc.add('ORI_PTY_OPEN_BTN', '[ORI_pty_title]')
loc.add('ORI_PTY_OPEN_TT', 'Open the parties window: support, sabotage and the history of the Sejmik.')

main = [
    btn('ORI_pty_tab1', 'GFX_strategic_air_sort', 20, 16, 'ORI_PTY_TAB1', '', 'hoi_18mbs', quad=True),
    btn('ORI_pty_tab2', 'GFX_strategic_air_sort', 150, 16, 'ORI_PTY_TAB2', '', 'hoi_18mbs', quad=True),
    btn('ORI_pty_tab4', 'GFX_strategic_air_sort', 280, 16, 'ORI_PTY_TAB4', '', 'hoi_18mbs', quad=True),
    btn('ORI_pty_tab3', 'GFX_strategic_air_sort', 410, 16, 'ORI_PTY_TAB3', '', 'hoi_18mbs', quad=True),
    btn('ORI_pty_tab5', 'GFX_strategic_air_sort', 540, 16, 'ORI_PTY_TAB5', '', 'hoi_18mbs', quad=True),
    tb('ORI_pty_title_txt', 670, 14, 'ORI_PTY_WIN_TITLE', 280, 26, 'hoi_24header', 'right'),
    tb('ORI_pty_subtitle_txt', 670, 40, 'ORI_PTY_WIN_SUB', 280, 20, 'hoi_16mbs', 'right'),
    f'buttonType = {{\n\tname = "ORI_pty_close"\n\tposition = {{ x = {W - 40} y = 10 }}\n\tquadTextureSprite = "GFX_closebutton"\n\tclicksound = click_close\n\tshortcut = "ESCAPE"\n}}',
]
loc.add('ORI_PTY_TAB1', 'Parties and support')
loc.add('ORI_PTY_TAB2', 'Government')
loc.add('ORI_PTY_TAB3', 'History')
loc.add('ORI_PTY_TAB4', 'All parties')
loc.add('ORI_PTY_TAB5', 'Help')
loc.add('ORI_PTY_WIN_TITLE', '§H[ORI_pty_win_title]§!')
loc.add('ORI_PTY_WIN_SUB', '[ORI_pty_win_sub]')
TAB_TITLES = {
    1: ('[ORI_pty_adj] Parties', 'Parties support window!'),
    2: ('[ORI_pty_adj] Government', 'Government window!'),
    3: ('[ORI_pty_adj] Party History', 'History window!'),
    4: ('All [ORI_pty_adj] Parties', 'All parties window!'),
    5: ('[ORI_pty_adj] Parties: Help', 'Help window!'),
}
for part, idx in (('title', 0), ('sub', 1)):
    sl(f'ORI_pty_win_{part}', [(f'check_variable = {{ ORI_pty_tab = {t} }}', f'ORI_PTY_WIN_{part.upper()}_{t}') for t in (2, 3, 4, 5)], f'ORI_PTY_WIN_{part.upper()}_1')
    for t, v in TAB_TITLES.items():
        loc.add(f'ORI_PTY_WIN_{part.upper()}_{t}', v[idx])
sl('ORI_pty_adj', [('has_country_flag = ORI_gov_kul', 'ORI_PTY_ADJ_KUL'), ('has_country_flag = ORI_gov_haj', 'ORI_PTY_ADJ_KOMI')], 'ORI_PTY_ADJ_ORI')
loc.add('ORI_PTY_ADJ_ORI', 'Oritopian')
loc.add('ORI_PTY_ADJ_KOMI', 'Komigrad')
loc.add('ORI_PTY_ADJ_KUL', 'Kulkien')
GUI.append(win('ORI_pty_window', 0, 0, W, H, J(*main), 'GFX_tiled_window_2b_border',
               'orientation = center\norigo = center\nmoveable = yes\nclipping = no'))

# zakładka 1: karty partii
cards = []
for ci, p in enumerate(CARD_ORDER):
    x = X0 + ci * (CARD_W + GAP)
    name = PARTIES[IDX[p] - 1][1]
    cards += [
        icon(f'ORI_pty_card_{p}', f'GFX_ORI_pty_card_{p}', x, 10, tip=f'ORI_PTY_DESC_{p}'),
        icon(f'ORI_pty_stamp_{p}', 'GFX_ORI_pty_stamp', x + 5, 60),
        tb(f'ORI_pty_sup_{p}', x + 12, 291, f'ORI_PTY_CARD_SUP_{p}', CARD_W - 24, 26, 'hoi_24header'),
        tb(f'ORI_pty_info_{p}', x + 12, 318, f'ORI_PTY_CARD_INFO_{p}', CARD_W - 24, 90, 'hoi_16mbs', multi='yes'),
        btn(f'ORI_pty_{p}_sup', 'GFX_ORI_pty_btn_green', x + 3, 418, f'ORI_PTY_BTN_SUP_{p}', 'ORI_PTY_TT_SUP'),
        btn(f'ORI_pty_{p}_fund', 'GFX_ORI_pty_btn_green', x + CARD_W - 113, 418, f'ORI_PTY_BTN_FUND_{p}', 'ORI_PTY_TT_FUND'),
        btn(f'ORI_pty_{p}_sab', 'GFX_ORI_pty_btn_red', x + 3, 456, f'ORI_PTY_BTN_SAB_{p}', 'ORI_PTY_TT_SAB'),
        btn(f'ORI_pty_{p}_ban', 'GFX_ORI_pty_btn_red', x + CARD_W - 113, 456, 'ORI_PTY_BTN_BAN', 'ORI_PTY_TT_BAN'),
    ]
    loc.add(f'ORI_PTY_CARD_SUP_{p}', f'[ORI_pty_suptxt_{p}]')
    loc.add(f'ORI_PTY_CARD_INFO_{p}', f'Leader: §H{LEADERS[p]}§!{NL}Seats:§Y[?ORI_pty_seats_{p}|0]§!/{SEATS}  Activity: §Y[?ORI_pty_act_{p}|0]%§! [ORI_pty_role_{p}]{NL}Dominates in: '
            + ''.join(f'[ORI_pty_dom_{p}_{ri}]' for ri in range(0, len(REGIONS) + 1)))
    loc.add(f'ORI_PTY_BTN_SUP_{p}', f'Campaign[ORI_pty_st_sup_{p}]')
    loc.add(f'ORI_PTY_BTN_FUND_{p}', f'Fund[ORI_pty_st_fund_{p}]')
    loc.add(f'ORI_PTY_BTN_SAB_{p}', f'Sabotage[ORI_pty_st_sab_{p}]')
loc.add('ORI_PTY_BTN_BAN', 'Disband')
loc.add('ORI_PTY_TT_SUP', f'§HPolitical support§!{NL}Rallies, endorsements and retweets from every government account.{NL}§G+1% support per month§!{NL}Cost: §R-{COST_SUP:.2f} political power per day§!{NL}Parties you campaign for count as your partners in the Sejmik.{NL}Click again to stop. Not possible while sabotaging the same party.')
loc.add('ORI_PTY_TT_FUND', f'§HFinancial support§!{NL}Offices, printers, a van with a loudspeaker.{NL}§G+1 party activity per month§! (active parties gain support over time){NL}Cost: §R+{int(COST_FUND * 100)}% consumer goods§!{NL}Click again to stop. Not possible while sabotaging the same party.')
loc.add('ORI_PTY_TT_SAB', f'§HSabotage§!{NL}Leaked chats, lost permits, a mysteriously cancelled venue.{NL}§R-1 party activity per month§!{NL}Cost: §R-{COST_SAB:.2f} political power per day§!{NL}Each month there is a §R6%§! chance it leaks.{NL}Not possible against an allied party or a party you support.')
loc.add('ORI_PTY_TT_BAN', f'§HDisband the party§!{NL}Requires: support below §Y{THRESHOLD}%§!, activity below §Y{BAN_ACT}§!, §Y{BAN_PP}§! political power, and it cannot be an ally or a party you campaign for.{NL}The party is gone for good: its voters scatter to the others.')
loc.add('ORI_PTY_FOOTER', f'Next Sejmik elections: §Yoctober [?ORI_pty_next|0]§! (every 2 years, separate from the leadership vote).  {SEATS} seats, d\'Hondt, {THRESHOLD}% threshold.{NL}Running operations: §R[?ORI_pty_cost_pp|2]§! political power per day, §R+[?ORI_pty_cost_cg_pct|0]%§! consumer goods.')
cards.append(tb('ORI_pty_footer', 20, 500, 'ORI_PTY_FOOTER', W - 40, 44, 'hoi_16mbs', 'center', 'yes'))
DESC = {
    'razem': 'Razem: the party the whole Front quietly roots for, and everyone who ever said "we should unionize this Discord server". Purple, polite and chronically underfunded. The manifesto is 140 pages long and has footnotes.',
    'pps': 'PPS: the oldest party in the room, and it will remind you. A hammer, a handshake and 130 years of grievances, all of them still on file.',
    'palik': 'Ruch Palikota: very loud in 2011 and very loud again, mostly in Choroszcz. Anticlerical, pro-weed, pro-whatever-polls-well. The founder pivoted to vodka; the voters pivoted with him.',
    'hejt': 'Hejterzy: not so much a party as a comment section with a registered address. Against everything, mostly in caps lock. Nobody admits to voting for them, and somehow they always clear the threshold.',
}
for p in CARD_ORDER:
    loc.add(f'ORI_PTY_DESC_{p}', DESC[p])
GUI.append(win('ORI_pty_tab_parties', 0, 60, W, H - 60, J(*cards)))

# zakładka 2: obecny rząd (obóz, lider, partia rządząca, koalicja w Sejmiku)
gov = [tb('ORI_gov_head', 20, 4, 'ORI_GOV_HEAD', 560, 28, 'hoi_24header'),
       icon('ORI_gov_frame', 'GFX_ORI_pty_portrait_frame', 30, 44)]
for g in GOV:
    gov.append(icon(f'ORI_gov_portrait_{g[0]}', f'GFX_ORI_pty_gov_{g[0]}', 38, 52))
gov += [tb('ORI_gov_leader', 10, 278, 'ORI_GOV_LEADER', 212, 26, 'hoi_18mbs', 'center'),
        tb('ORI_gov_camp', 10, 304, 'ORI_GOV_CAMP', 212, 22, 'hoi_16mbs', 'center'),
        tb('ORI_gov_info', 240, 50, 'ORI_GOV_INFO', 340, 130, 'hoi_18mbs', multi='yes'),
        tb('ORI_gov_desc', 240, 190, 'ORI_GOV_DESC', 340, 160, 'hoi_16mbs', multi='yes'),
        tb('ORI_gov_foot', 20, 370, 'ORI_GOV_FOOT', 560, 110, 'hoi_16mbs', multi='yes'),
        icon('ORI_gov_box', 'GFX_ORI_pty_gov_box', 610, 10),
        tb('ORI_gov_sejm_head', 625, 20, 'ORI_GOV_SEJM_HEAD', 330, 26, 'hoi_24header', 'center')]
loc.add('ORI_GOV_HEAD', '§HCurrent Government§!')
loc.add('ORI_GOV_LEADER', '§H[Root.GetLeader]§!')
loc.add('ORI_GOV_CAMP', '[ORI_pty_gov_camp]')
loc.add('ORI_GOV_INFO', f'Leading camp: §Y[ORI_pty_gov_camp]§!{NL}Ruling party: §Y[Root.GetRulingParty]§!{NL}Ideology: §Y[Root.GetRulingIdeology]§!{NL}'
        f'Next Sejmik elections: §Yoctober [?ORI_pty_next|0]§!')
loc.add('ORI_GOV_DESC', '[ORI_pty_gov_desc]')
loc.add('ORI_GOV_FOOT', f'The government and the Sejmik are elected separately. The leader comes out of the Choroszcz-Hajnowka struggle; the Sejmik comes out of the ballot box every 2 years.{NL}'
        'Partners are allies from the focus tree and every party the government campaigns for. Nobody else is obliged to vote with you, and nobody else will.')
GOV_DESC = {
    'ori': 'Ori runs the country from Choroszcz with a planner, a thermos and a serious face. Everything is on schedule except the parties, which never were.',
    'komi': 'Komi governs from Hajnowka, and every cabinet meeting starts with the bus timetable. The parties are tolerated as long as they arrive on time.',
    'kul': 'Kulkien took the wheel in the name of the Podlasie Spirit. The Sejmik still sits, mostly because nobody has told it to stop yet.',
}
sl('ORI_pty_gov_camp', [(g[1], f'ORI_PTY_GOV_CAMP_{g[0]}') for g in GOV[:-1]], f'ORI_PTY_GOV_CAMP_{GOV[-1][0]}')
sl('ORI_pty_gov_desc', [(g[1], f'ORI_PTY_GOV_DESC_{g[0]}') for g in GOV[:-1]], f'ORI_PTY_GOV_DESC_{GOV[-1][0]}')
for g in GOV:
    loc.add(f'ORI_PTY_GOV_CAMP_{g[0]}', f'{g[3]} ({g[4]})')
    loc.add(f'ORI_PTY_GOV_DESC_{g[0]}', GOV_DESC[g[0]])
for ci, p in enumerate(CARD_ORDER):
    y = 64 + ci * 56
    ally = PARTIES[IDX[p] - 1][5]
    gov += [icon(f'ORI_gov_sw_{p}', 'GFX_ORI_pty_dots', 630, y + 3, IDX[p]),
            tb(f'ORI_gov_row_{p}', 656, y, f'ORI_GOV_ROW_{p}', 300, 50, 'hoi_18mbs', multi='yes')]
    loc.add(f'ORI_GOV_ROW_{p}', f'{PARTIES[IDX[p] - 1][1]}: §Y[?ORI_pty_seats_{p}|0]§! seats{NL}[ORI_pty_govrole_{p}]')
    roles = [(gone(p), 'ORI_PTY_GOVROLE_GONE')]
    if ally:
        roles.append((f'has_country_flag = {ally}', 'ORI_PTY_GOVROLE_ALLY'))
    roles.append((f'has_country_flag = ORI_pty_op_sup_{p}', 'ORI_PTY_GOVROLE_BACKED'))
    sl(f'ORI_pty_govrole_{p}', roles, 'ORI_PTY_GOVROLE_OPP')
loc.add('ORI_PTY_GOVROLE_GONE', '§RDisbanded§!')
loc.add('ORI_PTY_GOVROLE_ALLY', '§GCoalition (ally)§!')
loc.add('ORI_PTY_GOVROLE_BACKED', '§GCoalition (campaign)§!')
loc.add('ORI_PTY_GOVROLE_OPP', '§ROpposition§!')
gov += [tb('ORI_gov_coal', 625, 300, 'ORI_GOV_COAL', 330, 50, 'hoi_18mbs', 'center', 'yes'),
        tb('ORI_gov_last', 625, 360, 'ORI_GOV_LAST', 330, 110, 'hoi_16mbs', 'center', 'yes')]
sl('ORI_pty_coal_now_txt', [(f'check_variable = {{ ORI_pty_coal_now > {SEATS // 2} }}', 'ORI_PTY_COALNOW_MAJ'),
                            ('check_variable = { ORI_pty_coal_now > 39 }', 'ORI_PTY_COALNOW_HUNG')], 'ORI_PTY_COALNOW_OPP')
loc.add('ORI_GOV_SEJM_HEAD', 'Sejmik [?ORI_pty_el_year|0]')
loc.add('ORI_GOV_COAL', 'Coalition today: [ORI_pty_coal_now_txt]')
loc.add('ORI_PTY_COALNOW_MAJ', f'§G[?ORI_pty_coal_now|0]§!/{SEATS} seats, a majority')
loc.add('ORI_PTY_COALNOW_HUNG', f'§Y[?ORI_pty_coal_now|0]§!/{SEATS} seats, no majority')
loc.add('ORI_PTY_COALNOW_OPP', f'§R[?ORI_pty_coal_now|0]§!/{SEATS} seats, a hostile chamber')
loc.add('ORI_GOV_LAST', 'After the last election: [ORI_pty_coal_txt]')
GUI.append(win('ORI_pty_tab_gov', 0, 60, W, H - 60, J(*gov)))

# zakładka 3: historia + półkole
hist = []
for i in range(1, HMAX + 1):
    y = 10 + (i - 1) * 36
    hist += [icon(f'ORI_ph_sel_{i}', 'GFX_ORI_pty_row_sel', 20, y),
             btn(f'ORI_ph_row_{i}', 'GFX_ORI_pty_row', 20, y, f'ORI_PH_ROW_{i}', 'ORI_PH_ROW_TT', 'hoi_16mbs')]
    short = {'razem': 'Razem', 'pps': 'PPS', 'palik': 'RP', 'hejt': 'Hejt'}
    loc.add(f'ORI_PH_ROW_{i}', f'§Y[?ORI_ph_year_{i}|0]§!   ' + '  '.join(f'{short[p]} [?ORI_ph_seats_{p}_{i}|0]' for p, *_ in PARTIES))
loc.add('ORI_PH_ROW_TT', 'Show the seat distribution of this election.')
CX, CY, R_IN, R_OUT, ROWS = 690, 300, 110, 250, 6
radii = [R_IN + (R_OUT - R_IN) * r / (ROWS - 1) for r in range(ROWS)]
counts = [round(SEATS * r / sum(radii)) for r in radii]
counts[-1] += SEATS - sum(counts)
seats = []
for r, n in zip(radii, counts):
    for j in range(n):
        th = math.pi * (1 - j / (n - 1))
        seats.append((th, r, CX + r * math.cos(th), CY - r * math.sin(th)))
seats.sort(key=lambda s: (-round(s[0], 6), s[1]))
for k, (_, _, x, y) in enumerate(seats, 1):
    hist.append(icon(f'ORI_hc_dot_{k}', 'GFX_ORI_pty_dots', round(x - DOT / 2), round(y - DOT / 2), 5))
hist += [tb('ORI_hs_title', 380, 10, 'ORI_HS_TITLE', 600, 26, 'hoi_24header', 'center'),
         tb('ORI_hs_total', CX - 80, CY - 66, 'ORI_HS_TOTAL', 160, 40, 'hoi_36header', 'center'),
         tb('ORI_hs_seats_lbl', CX - 80, CY - 26, 'ORI_HS_SEATS', 160, 20, 'hoi_16mbs', 'center')]
loc.add('ORI_HS_TITLE', 'Sejmik [?ORI_hs_year|0]: distribution of seats')
loc.add('ORI_HS_TOTAL', str(SEATS))
loc.add('ORI_HS_SEATS', 'SEATS')
for i, (p, name, *_) in enumerate(PARTIES):
    x = 400 + (i % 2) * 300
    y = CY + 30 + (i // 2) * 34
    hist += [icon(f'ORI_hs_sw_{p}', 'GFX_ORI_pty_dots', x, y + 2, IDX[p]),
             tb(f'ORI_hs_row_{p}', x + 26, y, f'ORI_HS_ROW_{p}', 270, 24, 'hoi_18mbs')]
    loc.add(f'ORI_HS_ROW_{p}', f'{name}: [?ORI_hs_sup_{p}|1]%  §Y[?ORI_hs_seats_{p}|0]§! seats')
hist.append(tb('ORI_hs_note', 400, CY + 104, 'ORI_HS_NOTE', 580, 60, 'hoi_16mbs', 'center', 'yes'))
loc.add('ORI_HS_NOTE', f'{SEATS} seats split by the d\'Hondt method. Parties under §Y{THRESHOLD}%§! get nothing and say it was rigged.{NL}The 2025 founding Sejmik predates the war, the Front and most of the group chats.')
GUI.append(win('ORI_pty_tab_history', 0, 60, W, H - 60, J(*hist)))
# zakładka 4: wszystkie partie w tabeli + regiony
allp = [tb('ORI_all_h_party', 64, 8, 'ORI_ALL_H_PARTY', 160, 22, 'hoi_18mbs'),
        tb('ORI_all_h_leader', 230, 8, 'ORI_ALL_H_LEADER', 180, 22, 'hoi_18mbs'),
        tb('ORI_all_h_sup', 420, 8, 'ORI_ALL_H_SUP', 220, 22, 'hoi_18mbs'),
        tb('ORI_all_h_seats', 640, 8, 'ORI_ALL_H_SEATS', 70, 22, 'hoi_18mbs'),
        tb('ORI_all_h_act', 715, 8, 'ORI_ALL_H_ACT', 80, 22, 'hoi_18mbs'),
        tb('ORI_all_h_role', 800, 8, 'ORI_ALL_H_ROLE', 170, 22, 'hoi_18mbs')]
for ci, p in enumerate(CARD_ORDER):
    y = 36 + ci * 46
    allp += [icon(f'ORI_all_bg_{p}', 'GFX_ORI_pty_row_wide', 25, y),
             icon(f'ORI_all_sw_{p}', 'GFX_ORI_pty_dots', 38, y + 11, IDX[p]),
             tb(f'ORI_all_name_{p}', 64, y + 9, f'ORI_ALL_NAME_{p}', 160, 24, 'hoi_18mbs'),
             tb(f'ORI_all_leader_{p}', 230, y + 10, f'ORI_ALL_LEADER_{p}', 180, 24, 'hoi_16mbs'),
             icon(f'ORI_all_bar_{p}', f'GFX_ORI_pty_bar_{p}', 420, y + 13),
             tb(f'ORI_all_sup_{p}', 578, y + 10, f'ORI_ALL_SUP_{p}', 60, 24, 'hoi_16mbs'),
             tb(f'ORI_all_seats_{p}', 640, y + 10, f'ORI_ALL_SEATS_{p}', 70, 24, 'hoi_16mbs'),
             tb(f'ORI_all_act_{p}', 715, y + 10, f'ORI_ALL_ACT_{p}', 80, 24, 'hoi_16mbs'),
             tb(f'ORI_all_role_{p}', 800, y + 2, f'ORI_ALL_ROLE_{p}', 170, 40, 'hoi_16mbs', multi='yes')]
    name = PARTIES[IDX[p] - 1][1]
    loc.add(f'ORI_ALL_NAME_{p}', f'§H{name}§!')
    loc.add(f'ORI_ALL_LEADER_{p}', LEADERS[p])
    loc.add(f'ORI_ALL_SUP_{p}', f'[?ORI_pty_sup_{p}|1]%')
    loc.add(f'ORI_ALL_SEATS_{p}', f'§Y[?ORI_pty_seats_{p}|0]§!')
    loc.add(f'ORI_ALL_ACT_{p}', f'[?ORI_pty_act_{p}|0]%')
    loc.add(f'ORI_ALL_ROLE_{p}', f'[ORI_pty_govrole_{p}]{NL}[ORI_pty_opn_sup_{p}][ORI_pty_opn_fund_{p}][ORI_pty_opn_sab_{p}]')
    for op, txt in (('sup', '§GCampaign§! '), ('fund', '§GFund§! '), ('sab', '§RSabotage§!')):
        sl(f'ORI_pty_opn_{op}_{p}', [(f'has_country_flag = ORI_pty_op_{op}_{p}', f'ORI_PTY_OPN_{op}')], 'ORI_PTY_EMPTY')
        if ci == 0:
            loc.add(f'ORI_PTY_OPN_{op}', txt)
loc.add('ORI_ALL_H_PARTY', '§HParty§!')
loc.add('ORI_ALL_H_LEADER', '§HLeader§!')
loc.add('ORI_ALL_H_SUP', '§HSupport§!')
loc.add('ORI_ALL_H_SEATS', '§HSeats§!')
loc.add('ORI_ALL_H_ACT', '§HActivity§!')
loc.add('ORI_ALL_H_ROLE', '§HRole / operations§!')
allp.append(tb('ORI_all_reg_head', 30, 232, 'ORI_ALL_REG_HEAD', 440, 26, 'hoi_24header'))
loc.add('ORI_ALL_REG_HEAD', '§HRegions§!')
for ri, (rname, _) in enumerate(REGIONS, 1):
    y = 264 + (ri - 1) * 30
    allp += [icon(f'ORI_all_reg_dot_{ri}', 'GFX_ORI_pty_dots', 34, y + 2, 1),
             tb(f'ORI_all_reg_{ri}', 60, y, f'ORI_ALL_REG_{ri}', 400, 24, 'hoi_18mbs')]
    loc.add(f'ORI_ALL_REG_{ri}', f'{rname}: §Y[ORI_pty_regname_{ri}]§!')
    sl(f'ORI_pty_regname_{ri}', [(f'check_variable = {{ ORI_pty_reg_{ri} = {IDX[p]} }}', f'ORI_PTY_PNAME_{p}') for p, *_ in PARTIES], 'ORI_PTY_REG_NONE')
for p, name, *_ in PARTIES:
    loc.add(f'ORI_PTY_PNAME_{p}', name)
allp += [tb('ORI_all_tot_head', 520, 232, 'ORI_ALL_TOT_HEAD', 440, 26, 'hoi_24header'),
         tb('ORI_all_tot', 520, 264, 'ORI_ALL_TOT', 440, 220, 'hoi_16mbs', multi='yes')]
loc.add('ORI_ALL_TOT_HEAD', '§HSejmik at a glance§!')
loc.add('ORI_ALL_TOT', f'Sejmik elected in: §Y[?ORI_pty_el_year|0]§!{NL}Coalition today: [ORI_pty_coal_now_txt]{NL}Next Sejmik elections: §Yoctober [?ORI_pty_next|0]§!{NL}{NL}'
        f'Running operations: §R[?ORI_pty_cost_pp|2]§! political power per day, §R+[?ORI_pty_cost_cg_pct|0]%§! consumer goods.{NL}{NL}'
        'Each region goes to the party with the most support plus its local bonus. Holding a region adds a little support every month, so the big get bigger and the small get loud.')
GUI.append(win('ORI_pty_tab_all', 0, 60, W, H - 60, J(*allp)))

# zakładka 5: pomoc
HELP_L = (f'§HSupport and activity§!{NL}Every party has §Ysupport§! (all of them add up to 100%) and §Yactivity§!. Support drifts back to the party\'s base, '
          f'activity drifts back to 50. A party more active than the others slowly gains support, a sleepy one loses it.{NL}{NL}'
          f'§HRegions§!{NL}Seven regions, each with a local favourite. Whoever leads a region gets a small monthly boost.{NL}{NL}'
          f'§HOperations§!{NL}§GCampaign§!: +1% support per month, costs §R{COST_SUP:.2f}§! PP per day. Parties you campaign for are your partners.{NL}'
          f'§GFund§!: +1 activity per month, costs §R+{int(COST_FUND * 100)}%§! consumer goods.{NL}'
          f'§RSabotage§!: -1 activity per month, costs §R{COST_SAB:.2f}§! PP per day, and every month there is a §R6%§! chance somebody screenshots it.{NL}'
          f'§RDisband§!: only below §Y{THRESHOLD}%§! support and §Y{BAN_ACT}§! activity, costs §R{BAN_PP}§! PP. Gone for good.')
HELP_R = (f'§HThe Sejmik§!{NL}Elected every 2 years in October, starting in 2027, separately from the Choroszcz-Hajnowka leadership vote. '
          f'{SEATS} seats, d\'Hondt method, {THRESHOLD}% threshold.{NL}{NL}'
          f'§HCoalition§!{NL}Your partners are allies from the focus tree and the parties you campaign for. After every election their seats decide the Sejmik spirit: '
          f'§Gworking majority§! (over {SEATS // 2}), §Yhung parliament§! (40-{SEATS // 2}) or §Rhostile chamber§!. '
          f'Hejterzy in the Sejmik and not on your side add their own spirit.{NL}{NL}'
          f'§HSejmik Politics focuses§!{NL}A small branch of the national focus tree. Its focuses unlock only when the right parties are strong enough: '
          f'support, seats, or the size of the whole coalition.{NL}{NL}'
          f'§HParty events§!{NL}About {PEV_MAX - 1}-{PEV_MAX} random events per Sejmik term help or hurt particular parties.{NL}{NL}'
          f'§HTabs§!{NL}Government shows who rules and who votes with them, All parties is the full table, History keeps the last {HMAX} elections.')
helpw = [icon('ORI_help_box_l', 'GFX_ORI_pty_help_box', 25, 10), icon('ORI_help_box_r', 'GFX_ORI_pty_help_box', 510, 10),
         tb('ORI_help_l', 40, 22, 'ORI_HELP_L', 435, 450, 'hoi_16mbs', multi='yes'),
         tb('ORI_help_r', 525, 22, 'ORI_HELP_R', 435, 450, 'hoi_16mbs', multi='yes')]
loc.add('ORI_HELP_L', HELP_L)
loc.add('ORI_HELP_R', HELP_R)
GUI.append(win('ORI_pty_tab_help', 0, 60, W, H - 60, J(*helpw)))

GUI_TXT = HDR + 'guiTypes = {\n' + ind('\n\n'.join(GUI), 1) + '\n}\n'

# =====================================================================
# SCRIPTED GUI
# =====================================================================
DIRTY = 'add_to_variable = { ORI_pty_dirty = 1 }'
sg_eff = []
sg_trg = []
for p, *_ in PARTIES:
    for op in ('sup', 'fund'):
        sg_eff.append(f'ORI_pty_{p}_{op}_click = {{\n\tif = {{ limit = {{ has_country_flag = ORI_pty_op_{op}_{p} }} clr_country_flag = ORI_pty_op_{op}_{p} }}\n'
                      f'\telse = {{ set_country_flag = ORI_pty_op_{op}_{p} }}\n\tORI_pty_update_costs = yes\n}}')
        sg_trg.append(f'ORI_pty_{p}_{op}_click_enabled = {{\n\tNOT = {{ {gone(p)} }}\n\tNOT = {{ has_country_flag = ORI_pty_op_sab_{p} }}\n}}')
    sg_eff.append(f'ORI_pty_{p}_sab_click = {{\n\tif = {{ limit = {{ has_country_flag = ORI_pty_op_sab_{p} }} clr_country_flag = ORI_pty_op_sab_{p} }}\n'
                  f'\telse = {{ set_country_flag = ORI_pty_op_sab_{p} }}\n\tORI_pty_update_costs = yes\n}}')
    sg_trg.append(f'ORI_pty_{p}_sab_click_enabled = {{\n\tNOT = {{ {gone(p)} }}\n\tNOT = {{ ORI_pty_partner_{p} = yes }}\n'
                  f'\tNOT = {{ has_country_flag = ORI_pty_op_sup_{p} }}\n\tNOT = {{ has_country_flag = ORI_pty_op_fund_{p} }}\n}}')
    sg_eff.append(f'ORI_pty_{p}_ban_click = {{\n\tcountry_event = ORI_parl.1{IDX[p] - 1}\n}}')
    sg_trg.append(f'ORI_pty_{p}_ban_click_enabled = {{ ORI_pty_can_ban_{p} = yes }}')
    sg_trg.append(f'ORI_pty_stamp_{p}_visible = {{ {gone(p)} }}')
h_eff, h_trg = [], []
for i in range(1, HMAX + 1):
    h_eff.append(f'ORI_ph_row_{i}_click = {{\n\tset_variable = {{ ORI_ph_sel = {i} }}\n\tORI_pty_select_hist = yes\n}}')
    h_trg += [f'ORI_ph_row_{i}_visible = {{ check_variable = {{ ORI_ph_n > {i - 1} }} }}',
              f'ORI_ph_sel_{i}_visible = {{ check_variable = {{ ORI_ph_sel = {i} }} check_variable = {{ ORI_ph_n > {i - 1} }} }}']
gov_trg = [f'ORI_gov_portrait_{g[0]}_visible = {{ {g[1]} }}' for g in GOV]
all_props = '\n'.join([f'ORI_all_bar_{p} = {{ frame = ORI_pty_bar_{p} }}' for p, *_ in PARTIES] +
                       [f'ORI_all_reg_dot_{ri} = {{ frame = ORI_pty_reg_{ri} }}' for ri in range(1, len(REGIONS) + 1)])
props = '\n'.join(f'ORI_hc_dot_{k} = {{ frame = ORI_hc_{k} }}' for k in range(1, SEATS + 1))

SG = HDR + f'''scripted_gui = {{
	# przycisk w oknie Political
	ORI_pty_button = {{
		context_type = player_context
		window_name = "ORI_pty_button_container"
		parent_window_token = politics_tab
		ai_enabled = {{ always = no }}
		visible = {{ original_tag = ORI }}
		effects = {{
			ORI_pty_open_click = {{
				if = {{
					limit = {{ has_country_flag = ORI_pty_open }}
					clr_country_flag = ORI_pty_open
				}}
				else = {{
					set_country_flag = ORI_pty_open
					if = {{ limit = {{ NOT = {{ has_variable = ORI_pty_tab }} }} set_variable = {{ ORI_pty_tab = 1 }} }}
				}}
				{DIRTY}
			}}
		}}
	}}

	ORI_pty_window = {{
		context_type = player_context
		window_name = "ORI_pty_window"
		dirty = ORI_pty_dirty
		ai_enabled = {{ always = no }}
		visible = {{ original_tag = ORI has_country_flag = ORI_pty_open is_ai = no }}
		effects = {{
			ORI_pty_tab1_click = {{ set_variable = {{ ORI_pty_tab = 1 }} {DIRTY} }}
			ORI_pty_tab2_click = {{ set_variable = {{ ORI_pty_tab = 2 }} {DIRTY} }}
			ORI_pty_tab3_click = {{ set_variable = {{ ORI_pty_tab = 3 }} {DIRTY} }}
			ORI_pty_tab4_click = {{ set_variable = {{ ORI_pty_tab = 4 }} {DIRTY} }}
			ORI_pty_tab5_click = {{ set_variable = {{ ORI_pty_tab = 5 }} {DIRTY} }}
			ORI_pty_close_click = {{ clr_country_flag = ORI_pty_open {DIRTY} }}
		}}
		triggers = {{
			ORI_pty_tab1_click_enabled = {{ NOT = {{ check_variable = {{ ORI_pty_tab = 1 }} }} }}
			ORI_pty_tab2_click_enabled = {{ NOT = {{ check_variable = {{ ORI_pty_tab = 2 }} }} }}
			ORI_pty_tab3_click_enabled = {{ NOT = {{ check_variable = {{ ORI_pty_tab = 3 }} }} }}
			ORI_pty_tab4_click_enabled = {{ NOT = {{ check_variable = {{ ORI_pty_tab = 4 }} }} }}
			ORI_pty_tab5_click_enabled = {{ NOT = {{ check_variable = {{ ORI_pty_tab = 5 }} }} }}
		}}
	}}

	ORI_pty_tab_parties = {{
		context_type = player_context
		window_name = "ORI_pty_tab_parties"
		parent_window_name = "ORI_pty_window"
		dirty = ORI_pty_dirty
		ai_enabled = {{ always = no }}
		visible = {{ has_country_flag = ORI_pty_open NOT = {{ check_variable = {{ ORI_pty_tab > 1 }} }} }}
		effects = {{
{ind(chr(10).join(sg_eff), 3)}
		}}
		triggers = {{
{ind(chr(10).join(sg_trg), 3)}
		}}
	}}

	ORI_pty_tab_gov = {{
		context_type = player_context
		window_name = "ORI_pty_tab_gov"
		parent_window_name = "ORI_pty_window"
		dirty = ORI_pty_dirty
		ai_enabled = {{ always = no }}
		visible = {{ has_country_flag = ORI_pty_open check_variable = {{ ORI_pty_tab = 2 }} }}
		triggers = {{
{ind(chr(10).join(gov_trg), 3)}
		}}
	}}

	ORI_pty_tab_all = {{
		context_type = player_context
		window_name = "ORI_pty_tab_all"
		parent_window_name = "ORI_pty_window"
		dirty = ORI_pty_dirty
		ai_enabled = {{ always = no }}
		visible = {{ has_country_flag = ORI_pty_open check_variable = {{ ORI_pty_tab = 4 }} }}
		properties = {{
{ind(all_props, 3)}
		}}
	}}

	ORI_pty_tab_help = {{
		context_type = player_context
		window_name = "ORI_pty_tab_help"
		parent_window_name = "ORI_pty_window"
		ai_enabled = {{ always = no }}
		visible = {{ has_country_flag = ORI_pty_open check_variable = {{ ORI_pty_tab = 5 }} }}
	}}

	ORI_pty_tab_history = {{
		context_type = player_context
		window_name = "ORI_pty_tab_history"
		parent_window_name = "ORI_pty_window"
		dirty = ORI_pty_dirty
		ai_enabled = {{ always = no }}
		visible = {{ has_country_flag = ORI_pty_open check_variable = {{ ORI_pty_tab = 3 }} }}
		effects = {{
{ind(chr(10).join(h_eff), 3)}
		}}
		triggers = {{
{ind(chr(10).join(h_trg), 3)}
		}}
		properties = {{
{ind(props, 3)}
		}}
	}}
}}
'''

# =====================================================================
# ZAPIS
# =====================================================================
write_script(f'{MOD}/interface/ORI_parties.gfx', HDR + GFX)
write_script(f'{MOD}/interface/ORI_parties.gui', GUI_TXT)
write_script(f'{MOD}/common/scripted_guis/ORI_parties_gui.txt', SG)
write_script(f'{MOD}/common/scripted_localisation/ORI_parties_scripted_loc.txt', HDR + '\n\n'.join(SL) + '\n')
write_script(f'{MOD}/common/scripted_effects/ORI_parties_effects.txt', HDR + '\n\n'.join(E) + '\n')
write_script(f'{MOD}/common/scripted_triggers/ORI_parties_triggers.txt', TRG)
write_script(f'{MOD}/common/dynamic_modifiers/ORI_parties.txt', DYN)
write_script(f'{MOD}/common/ideas/ORI_parties.txt', ID.text(HDR))
write_script(f'{MOD}/common/on_actions/ORI_parties_on_actions.txt', ONA)
write_script(f'{MOD}/events/ORI_parties_events.txt', EV.text(HDR))
loc.write(f'{MOD}/localisation/english/ORI_parties_l_english.yml')

# wstawka do 05_ORI.txt przed blokiem gen_ori.py (albo przed końcem drzewka)
FPATH = f'{MOD}/common/national_focus/05_ORI.txt'
raw = open(FPATH, encoding='utf-8', newline='').read()
crlf = '\r\n' in raw
t = raw.replace('\r\n', '\n')
FB, FE = '\t# >>> gen_parties.py (nie edytuj ręcznie)\n', '\t# <<< gen_parties.py\n'
gen = FB + '\t# poddrzewko Sejmiku: warunki to poparcie, mandaty partii i mandaty koalicji\n' + FO.text() + '\n' + FE
if FB in t:
    t = t[:t.index(FB)] + gen + t[t.index(FE) + len(FE):]
elif '\t# >>> gen_ori.py' in t:
    k = t.index('\t# >>> gen_ori.py')
    t = t[:k] + gen + t[k:]
else:
    k = t.rstrip().rfind('}')
    t = t[:k] + gen + t[k:]
# kontrola: pozycje nowych fokusów nie mogą się pokrywać z resztą drzewka
import re as _re
_pos = {}
for m in _re.finditer(r'\n\tfocus = \{\n\t\tid = (\w+)\n(.*?)\n\t\}', t, _re.S):
    b = '\n' + m.group(2)
    if 'relative_position_id' in b:
        continue
    x, y = _re.search(r'\n\t\tx = (-?\d+)', b), _re.search(r'\n\t\ty = (-?\d+)', b)
    if x and y:
        _pos.setdefault((int(x.group(1)), int(y.group(1))), []).append(m.group(1))
for d in FO.F:
    who = _pos.get((d['x'], d['y']), [])
    assert who == [d['id']], ('kolizja w 05_ORI', d['id'], who)
    for dx in (-1, 1):
        assert not _pos.get((d['x'] + dx, d['y'])), ('za blisko w 05_ORI', d['id'], _pos.get((d['x'] + dx, d['y'])))
FO.check()
open(FPATH, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n') if crlf else t)
print('fokusy Sejmiku', len(FO.F), '| partie', len(PARTIES), '| regiony', len(REGIONS), '| kropki', len(seats), counts, '| eventy', len(EV.E))
