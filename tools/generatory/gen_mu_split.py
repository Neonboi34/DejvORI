# Podział kontynentu Mu na państwa (autor 2026-10-21). MUU (państwo testowe) znika ze startu.
# Piggian Sailors (PIG, Piggy), Planeta Faktow (PLF, kanał YouTube Top 10), InneMediums (INM, innemedium.pl i Radio Wolne Media),
# New Jaroslaw Suchara (SUC, Suchar), Clown Republic (CLW), Markonia (MRK), Nerwica State (NRW).
# Stany pogrupowane po sąsiedztwie (lad + cieśniny), wielkości wyrównane; podgląd w scratchpadzie (mu_part.py).
# Generatory mapy Mu (mu8_rebuild itd.) biorą stany po MU_TAGS z generatory/mu/common.py.
# użycie: python -I gen_mu_split.py "<folder moda>"
import sys, os, re, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdxgen import *

MOD = sys.argv[1]
M = lambda *p: os.path.join(MOD, *p)
gfx = Gfx(MOD)
loc = Loc()
ID = Ideas(gfx, loc)
HDR = '# wygenerowane przez gen_mu_split.py (generatory), nie edytuj ręcznie\n'

# tag, plik, nazwa, DEF, ADJ, kolor, partia, pod-ideologia, lider (id, imię, portret), stolica, stany
NEW = [
    ('PIG', 'PiggianSailors', 'Piggian Sailors', 'the Piggian Sailors', 'Piggian', (240, 150, 175), 'democratic', 'liberalism',
     ('PIG_piggy', 'Captain Piggy', 'gfx/leaders/Asia/Portrait_Asia_Generic_navy_1.dds'), 734,
     [633, 636, 638, 639, 642, 643, 645, 646, 684, 725, 734, 1071, 1170, 1175, 1192]),
    ('SUC', 'NewJaroslaw', 'New Jaroslaw of Suchar', 'the New Jaroslaw of Suchar', 'Jaroslavian', (205, 95, 35), 'neutrality', 'despotism',
     ('SUC_suchar', 'Suchar', 'gfx/leaders/Asia/Portrait_Asia_Generic_1.dds'), 1190,
     [631, 632, 1154, 1161, 1169, 1174, 1176, 1187, 1190, 1191]),
    ('INM', 'InneMediums', 'InneMediums', 'the InneMediums', 'InneMedial', (120, 60, 150), 'neutrality', 'moderatism',
     ('INM_editor', 'The Editor-in-Chief', 'gfx/leaders/Asia/Portrait_Asia_Generic_2.dds'), 1159,
     [630, 641, 726, 727, 1072, 1152, 1153, 1159, 1177, 1180]),
    ('PLF', 'PlanetaFaktow', 'Planeta Faktow', 'the Planeta Faktow', 'Factual', (245, 205, 40), 'neutrality', 'oligarchism',
     ('PLF_narrator', 'The Narrator', 'gfx/leaders/Asia/Portrait_Asia_Generic_3.dds'), 1155,
     [1155, 1160, 1162, 1163, 1166]),
    ('MRK', 'Markonia', 'Markonia', 'Markonia', 'Markonian', (40, 140, 90), 'neutrality', 'despotism',
     ('MRK_markon', 'Markon I', 'gfx/leaders/Asia/Portrait_Asia_Generic_land_1.dds'), 1183,
     [629, 1171, 1172, 1178, 1179, 1183, 1184, 1185]),
    ('NRW', 'NerwicaState', 'Nerwica State', 'the Nerwica State', 'Nerwican', (100, 110, 145), 'neutrality', 'oligarchism',
     ('NRW_overthinker', 'The Overthinker', 'gfx/leaders/Asia/Portrait_Asia_Generic_land_2.dds'), 1164,
     [1164, 1165, 1167, 1168, 1181, 1189]),
    ('CLW', 'ClownRepublic', 'Clown Republic', 'the Clown Republic', 'Clownish', (215, 40, 60), 'democratic', 'liberalism',
     ('CLW_ringmaster', 'The Ringmaster', 'gfx/leaders/Asia/Portrait_Asia_Generic_land_3.dds'), 1156,
     [948, 1156, 1157, 1158, 1173, 1182, 1186, 1188]),
]
TAGS = [n[0] for n in NEW]
# duch na start: (obrazek, modyfikatory, nazwa, opis)
SPIRIT = {
    'PIG': ('generic_navy_bonus', 'navy_max_range_factor = 0.15\nnaval_speed_factor = 0.10\nsupply_consumption_factor = 0.05',
            'Snack Locker Fleet', 'Every ship of the Piggian Sailors has a snack locker bigger than its ammunition locker. Captain Piggy says it is the most important part of naval logistics and laughs at his own belly before anyone else can. The crews eat well, sail far and spend every free evening in Marvel Rivals.'),
    'SUC': ('generic_morale_bonus', 'political_power_factor = 0.10\nstability_factor = -0.05\nresearch_speed_factor = 0.05',
            'The Ciompek Doctrine', 'In New Jaroslaw every official decision begins with a meme nobody else understands. Suchar calls his critics ciompki and his ministers too. Foreign diplomats need a translator for the dialect and a second one for the memes.'),
    'INM': ('generic_radio_concern', 'stability_factor = 0.05\nenemy_justify_war_goal_time = 0.15\nresearch_speed_factor = -0.05',
            'Radio Wolne Media', 'Free music for businesses on channel one, broadcasts about goblins on channel two and a donation drive on every channel. The InneMediums trust nothing they did not read on their own portal, which makes them strangely hard to convince of anything, including invasions.'),
    'PLF': ('generic_research_bonus', 'political_power_factor = 0.15\nwar_support_factor = 0.05\nstability_factor = -0.05',
            'Top 10 Facts About Our Nation', 'Number 7 will shock you. Every law of the Planeta Faktow is announced as a countdown with dramatic music, and the citizens watch all of them to the end because the best part is always at number one. Nobody has checked if any of the facts are true.'),
    'MRK': ('generic_production_bonus', 'industrial_capacity_factory = 0.05\nconscription_factor = 0.05',
            'Markonian Order', 'Markonia is the most organised country on Mu. Nobody outside Markonia knows what it is organised around, and Markon I prefers it that way.'),
    'NRW': ('generic_disjointed_gov', 'army_defence_factor = 0.10\nstability_factor = -0.05\nplanning_speed = 0.10',
            'National Anxiety', 'The Nerwica State plans for every possible disaster, twice, and then lies awake thinking about the third time. Its army is always ready to defend, because it is always sure that something is coming.'),
    'CLW': ('generic_morale_bonus', 'war_support_factor = 0.10\npolitical_power_factor = -0.05\narmy_morale_factor = 0.05',
            'Honk Democracy', 'Elections in the Clown Republic are held in a big tent, the parliament arrives in one tiny car and every bill gets a pie to the face before it becomes law. Foreign observers call it a circus. The Ringmaster calls it the only honest government on Mu.'),
}


def patch_block(path, begin, end, body, crlf=None):
    raw = open(path, encoding='utf-8', newline='').read()
    c = ('\r\n' in raw) if crlf is None else crlf
    t = raw.replace('\r\n', '\n')
    if begin in t:
        a, b = t.index(begin), t.index(end) + len(end)
        t = t[:a].rstrip('\n') + '\n' + t[b:].lstrip('\n')
    t = t.rstrip('\n') + '\n' + begin + '\n' + body.rstrip('\n') + '\n' + end + '\n'
    if c:
        t = t.replace('\n', '\r\n')
    open(path, 'w', encoding='utf-8', newline='').write(t)


patch_block(M('common', 'country_tags', '04_MU_countries.txt'), '# >>> gen_mu_split.py: państwa Mu', '# <<< gen_mu_split.py',
            '\n'.join(f'{n[0]} = "countries/{n[1]}.txt"' for n in NEW))
patch_block(M('common', 'countries', 'colors.txt'), '# >>> gen_mu_split.py: państwa Mu', '# <<< gen_mu_split.py',
            '\n'.join(f'{n[0]} = {{\n\tcolor = rgb {{ {n[5][0]} {n[5][1]} {n[5][2]} }}\n\tcolor_ui = rgb {{ {n[5][0]} {n[5][1]} {n[5][2]} }}\n}}' for n in NEW))

# ---------- stany: właściciel i core
owner_of = {s: n[0] for n in NEW for s in n[10]}
done = set()
for fn in glob.glob(M('history', 'states', '*.txt')):
    m = re.match(r'\s*(\d+)', os.path.basename(fn))
    if not m or int(m.group(1)) not in owner_of:
        continue
    sid = int(m.group(1))
    raw = open(fn, encoding='utf-8', newline='').read()
    pat = r'\b(owner|add_core_of)\s*=\s*(MUU|' + '|'.join(TAGS) + r')\b'
    assert re.search(pat, raw), ('stan bez MUU', fn)
    raw = re.sub(pat, lambda mo: f'{mo.group(1)} = {owner_of[sid]}', raw)
    open(fn, 'w', encoding='utf-8', newline='').write(raw)
    done.add(sid)
assert done == set(owner_of), ('brak plików stanów', set(owner_of) - done)

# MUU bez ziemi: OOB wyłączone
hp = M('history', 'countries', 'MUU - Mu.txt')
h = open(hp, encoding='utf-8').read()
if '\noob = "MUU_2026"' in h:
    h = h.replace('\noob = "MUU_2026"', '\n# oob = "MUU_2026" # wyłączone: Mu podzielone na państwa (gen_mu_split.py)')
    h = h.replace('# Mu: panstwo testowe na kontynencie Mu, pozniej podzial na kraje',
                  '# Mu: panstwo testowe na kontynencie Mu; od 2026-10-21 bez ziemi, Mu podzielone na panstwa (gen_mu_split.py)')
    open(hp, 'w', encoding='utf-8').write(h)

# ---------- VP stolic (na OOB)
def capital_vp(sid):
    for fn in glob.glob(M('history', 'states', f'{sid}-*.txt')):
        t = re.sub(r'#[^\n]*', '', open(fn, encoding='utf-8-sig').read())
        m = re.search(r'victory_points\s*=\s*\{\s*(\d+)', t)
        if m:
            return int(m.group(1))
        return int(re.search(r'provinces\s*=\s*\{\s*(\d+)', t).group(1))


TECH = '''set_technology = {
	infantry_weapons = 1
	infantry_weapons1 = 1
	tech_support = 1
	tech_engineers = 1
	tech_recon = 1
	gw_artillery = 1
	tech_trucks = 1
	fuel_silos = 1
	early_fighter = 1
}'''
POPS = {'democratic': (55, 5, 5, 35), 'neutrality': (15, 5, 5, 75)}
TPL = '''division_template = {
	name = "Sun Guard"
	regiments = {
		infantry = { x = 0 y = 0 }
		infantry = { x = 0 y = 1 }
		infantry = { x = 0 y = 2 }
		infantry = { x = 1 y = 0 }
		infantry = { x = 1 y = 1 }
		infantry = { x = 1 y = 2 }
	}
	support = {
		engineer = { x = 0 y = 0 }
		recon = { x = 0 y = 1 }
	}
}
'''
chars = []
for tag, fname, name, df, adj, col, party, sub, (lid, lname, port), cap, states in NEW:
    write_script(M('common', 'countries', fname + '.txt'), HDR + f'graphical_culture = asian_gfx\ngraphical_culture_2d = asian_2d\n\ncolor = {{ {col[0]} {col[1]} {col[2]} }}\n')
    d, c, f, n = POPS[party]
    open(M('history', 'countries', f'{tag} - {name}.txt'), 'w', encoding='utf-8-sig', newline='\n').write(
        HDR + f'''# państwo na kontynencie Mu
capital = {cap}
oob = "{tag}_2026"
set_research_slots = 3
set_stability = 0.6
set_war_support = 0.2
{TECH}
set_politics = {{
	ruling_party = {party}
	last_election = "2025.1.1"
	election_frequency = 60
	elections_allowed = {'yes' if party == 'democratic' else 'no'}
}}
set_popularities = {{
	democratic = {d}
	fascism = {f}
	communism = {c}
	neutrality = {n}
}}
add_ideas = {tag}_spirit
recruit_character = {lid}
''')
    vp = capital_vp(cap)
    ndiv = 3 if tag == 'PLF' else 2
    divs = '\n'.join(f'\tdivision = {{\n\t\tname = "{i + 1}. {adj} Guard"\n\t\tlocation = {vp}\n\t\tdivision_template = "Sun Guard"\n'
                     f'\t\tstart_experience_factor = 0.2\n\t\tstart_equipment_factor = 1\n\t}}' for i in range(ndiv))
    write_script(M('history', 'units', f'{tag}_2026.txt'), HDR + TPL + '\nunits = {\n' + divs + '\n}\n\ninstant_effect = {\n\tadd_equipment_to_stockpile = {\n\t\ttype = infantry_equipment_1\n\t\tamount = 600\n\t\tproducer = ' + tag + '\n\t}\n}\n')
    chars.append(f'\t{lid} = {{\n\t\tname = {lid}\n\t\tportraits = {{\n\t\t\tcivilian = {{\n\t\t\t\tlarge = "{port}"\n\t\t\t}}\n\t\t}}\n'
                 f'\t\tcountry_leader = {{\n\t\t\tideology = {sub}\n\t\t\ttraits = {{ }}\n\t\t\texpire = "2150.1.1"\n\t\t}}\n\t}}')
    pic, mods, sname, sdesc = SPIRIT[tag]
    ID.idea(f'{tag}_spirit', pic, mods, sname, sdesc, allowed=f'original_tag = {tag}')
    loc.add(tag, name)
    loc.add(tag + '_DEF', df)
    loc.add(tag + '_ADJ', adj)
    loc.add(lid, lname)
write_script(M('common', 'characters', 'MU_states.txt'), HDR + '# przywódcy państw Mu; portrety klasyczne z gry, do podmiany\ncharacters = {\n' + '\n'.join(chars) + '\n}\n')
write_script(M('common', 'ideas', 'MU_states_ideas.txt'), ID.text(HDR))
loc.write(M('localisation', 'english', 'MU_states_l_english.yml'))
print('ok', len(owner_of), 'stanow,', len(loc.rows), 'kluczy')
