# Afryka 2026: podział SAF na prawdziwe państwa, uśpione (idea blokuje armię i budowanie), bez treści
# użycie: python -I gen_africa.py "<folder moda>"
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portrety import klasyczny  # klasyczne portrety z gry, nie portrety naukowcow
import sys, os, re, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdxgen import *

MOD = sys.argv[1]
# blokada (audyt 2026-10-21): po federacjach generator widzi tylko ERI/SOM i skasowałby przywódców Afryki
if os.environ.get('AFRICA_FORCE') != '1':
    sys.exit('gen_africa.py zablokowany: nadpisalby AFR_leaders.txt, AFR_triggers.txt i AFR loc (ustaw AFRICA_FORCE=1)')
gfx = Gfx(MOD)
loc = Loc()
rloc = Loc()
ID = Ideas(gfx, loc)

# stan -> właściciel (domyślnie pierwszy rdzeń z vanilli)
OVR = {310: 'FRA', 884: 'SSD', 885: 'SSD', 699: 'MOR', 783: 'MOR', 893: 'NMB', 894: 'NMB', 895: 'NMB',
       550: 'ERI', 559: 'SOM', 269: 'SOM', 844: 'SOM'}
FROM_ETH = {550, 559, 269, 844}

# tag: (ideologia, lider, płeć/region portretu, popularność rządzącej)
GOV = {
    'EGY': ('neutrality', 'Abdel Fattah el-Sisi', 'arabia_male_01'),
    'LBA': ('neutrality', 'Abdul Hamid Dbeibah', 'arabia_male_02'),
    'TUN': ('neutrality', 'Kais Saied', 'arabia_male_03'),
    'ALG': ('neutrality', 'Abdelmadjid Tebboune', 'arabia_male_04'),
    'MOR': ('neutrality', 'Mohammed VI', 'arabia_male_05'),
    'MRT': ('democratic', 'Mohamed Ould Ghazouani', 'arabia_male_06'),
    'SEN': ('democratic', 'Bassirou Diomaye Faye', 'africa_male_01'),
    'GAM': ('democratic', 'Adama Barrow', 'africa_male_02'),
    'GNB': ('neutrality', 'Horta Inta-a', 'africa_male_03'),
    'GNA': ('neutrality', 'Mamadi Doumbouya', 'africa_male_04'),
    'SIE': ('democratic', 'Julius Maada Bio', 'africa_male_05'),
    'LIB': ('democratic', 'Joseph Boakai', 'africa_male_06'),
    'IVO': ('democratic', 'Alassane Ouattara', 'africa_male_07'),
    'GHA': ('democratic', 'John Mahama', 'africa_male_08'),
    'TOG': ('neutrality', 'Faure Gnassingbe', 'africa_male_01'),
    'DAH': ('democratic', 'Patrice Talon', 'africa_male_02'),
    'VOL': ('neutrality', 'Ibrahim Traore', 'africa_male_03'),
    'MLI': ('neutrality', 'Assimi Goita', 'africa_male_04'),
    'NGR': ('neutrality', 'Abdourahamane Tchiani', 'africa_male_05'),
    'NGA': ('democratic', 'Bola Tinubu', 'africa_male_06'),
    'CMR': ('neutrality', 'Paul Biya', 'africa_male_07'),
    'CHA': ('neutrality', 'Mahamat Deby', 'africa_male_08'),
    'CAR': ('neutrality', 'Faustin-Archange Touadera', 'africa_male_01'),
    'SUD': ('neutrality', 'Abdel Fattah al-Burhan', 'arabia_male_01'),
    'SSD': ('neutrality', 'Salva Kiir', 'africa_male_02'),
    'EQG': ('neutrality', 'Teodoro Obiang', 'africa_male_03'),
    'GAB': ('neutrality', 'Brice Oligui Nguema', 'africa_male_04'),
    'RCG': ('neutrality', 'Denis Sassou Nguesso', 'africa_male_05'),
    'COG': ('democratic', 'Felix Tshisekedi', 'africa_male_06'),
    'RWA': ('neutrality', 'Paul Kagame', 'africa_male_07'),
    'BRD': ('neutrality', 'Evariste Ndayishimiye', 'africa_male_08'),
    'UGA': ('neutrality', 'Yoweri Museveni', 'africa_male_01'),
    'KEN': ('democratic', 'William Ruto', 'africa_male_02'),
    'TZN': ('neutrality', 'Samia Suluhu Hassan', 'africa_female_01'),
    'MLW': ('democratic', 'Peter Mutharika', 'africa_male_03'),
    'ZAM': ('democratic', 'Hakainde Hichilema', 'africa_male_04'),
    'ZIM': ('neutrality', 'Emmerson Mnangagwa', 'africa_male_05'),
    'MZB': ('neutrality', 'Daniel Chapo', 'africa_male_06'),
    'ANG': ('neutrality', 'Joao Lourenco', 'africa_male_07'),
    'NMB': ('democratic', 'Netumbo Nandi-Ndaitwah', 'africa_female_02'),
    'BOT': ('democratic', 'Duma Boko', 'africa_male_08'),
    'MAD': ('neutrality', 'Michael Randrianirina', 'africa_male_01'),
    'DJI': ('neutrality', 'Ismail Omar Guelleh', 'arabia_male_02'),
    'ERI': ('neutrality', 'Isaias Afwerki', 'africa_male_02'),
    'SOM': ('democratic', 'Hassan Sheikh Mohamud', 'africa_male_03'),
    'SUR': ('democratic', 'Jennifer Geerlings-Simons', 'europe_female_01'),
}
SUBIDE = {'neutrality': 'despotism', 'democratic': 'conservatism'}
NAMES = {  # nowe nazwy dla starych tagów + Sudan Południowy
    'DAH': ('Benin', 'Beninese'), 'VOL': ('Burkina Faso', 'Burkinabe'), 'COG': ('DR Congo', 'Congolese'),
    'RCG': ('Republic of the Congo', 'Congolese'), 'SSD': ('South Sudan', 'South Sudanese'),
    'IVO': ('Ivory Coast', 'Ivorian'), 'ZIM': ('Zimbabwe', 'Zimbabwean'), 'MZB': ('Mozambique', 'Mozambican'),
}

files = {}
for fn in glob.glob(MOD + '/history/states/*.txt'):
    try:
        files[int(os.path.basename(fn).split('-')[0].strip())] = fn
    except ValueError:
        pass
van = {}
for fn in glob.glob(GAME + '/history/states/*.txt'):
    try:
        van[int(os.path.basename(fn).split('-')[0].strip())] = fn
    except ValueError:
        pass

assign = {}
mp = {}
for sid, fn in sorted(files.items()):
    t = open(fn, encoding='utf-8', errors='ignore').read()
    own = (re.search(r'owner\s*=\s*(\w+)', t) or [0, ''])[1]
    if own != 'SAF' and sid not in FROM_ETH:
        continue
    if own == 'SAF' and sid not in OVR and sid in (893, 894, 895):
        pass
    vt = open(van[sid], encoding='utf-8', errors='ignore').read() if sid in van else ''
    vc = re.findall(r'add_core_of\s*=\s*(\w+)', vt)
    tag = OVR.get(sid) or (vc[0] if vc else None)
    if not tag or tag == 'SAF':
        continue
    assign[sid] = tag
    mp[sid] = int((re.search(r'manpower\s*=\s*(\d+)', t) or [0, '0'])[1])

tags = sorted(set(assign.values()) - {'FRA'})
missing = [t for t in tags if t not in GOV]
assert not missing, missing

# stany: właściciel i rdzenie
changed = 0
for sid, tag in assign.items():
    fn = files[sid]
    raw = open(fn, encoding='utf-8', newline='').read()
    bom = raw.startswith('﻿')
    old = 'ETH' if sid in FROM_ETH else 'SAF'
    t = re.sub(r'(owner\s*=\s*)' + old + r'\b', r'\g<1>' + tag, raw)
    t = re.sub(r'(controller\s*=\s*)' + old + r'\b', r'\g<1>' + tag, t)
    t = re.sub(r'(add_core_of\s*=\s*)' + old + r'\b', r'\g<1>' + tag, t)
    if not re.search(r'add_core_of\s*=\s*' + tag + r'\b', t):
        t = re.sub(r'(owner\s*=\s*' + tag + r'\b)', r'\1\n\t\tadd_core_of = ' + tag, t, count=1)
    if t != raw:
        open(fn, 'w', encoding='utf-8', newline='').write(t)
        changed += 1

# kraje: historia, liderzy
chars = ['# Afryka 2026: przywódcy (gen_africa.py)\ncharacters = {']
for tag in tags:
    ide, leader, por = GOV[tag]
    sts = [s for s, t in assign.items() if t == tag]
    cap = max(sts, key=lambda s: mp[s])
    cid = f'AFR_{tag}_leader'
    chars.append(f'''	{cid} = {{
		name = {cid}
		portraits = {{
			civilian = {{
				large = {klasyczny('africa_' + por if not por.startswith(('africa', 'arabia', 'europe', 'asia')) else por)}
			}}
		}}
		country_leader = {{
			ideology = {SUBIDE[ide]}
			expire = "2150.1.1"
		}}
	}}''')
    loc.add(cid, leader)
    pops = {'democratic': 15, 'fascism': 5, 'communism': 5, 'neutrality': 15}
    pops[ide] += 60
    vfn = [os.path.basename(x) for x in glob.glob(GAME + f'/history/countries/{tag} - *.txt')]
    hfn = vfn[0] if vfn else f'{tag} - {NAMES.get(tag, (tag,))[0]}.txt'
    write_script(MOD + '/history/countries/' + hfn, f'''# Afryka 2026 (gen_africa.py): uśpione państwo, bez armii i treści
capital = {cap}
set_research_slots = 1
set_stability = 0.5
set_war_support = 0.1
set_politics = {{
	ruling_party = {ide}
	last_election = "2025.1.1"
	election_frequency = 60
	elections_allowed = {"yes" if ide == "democratic" else "no"}
}}
set_popularities = {{
	democratic = {pops["democratic"]}
	fascism = {pops["fascism"]}
	communism = {pops["communism"]}
	neutrality = {pops["neutrality"]}
}}
recruit_character = {cid}
add_ideas = AFR_dormant
''')
chars.append('}\n')

ID.idea('AFR_dormant', 'generic_disjointed_gov', '''production_speed_buildings_factor = -0.9
industrial_capacity_factory = -0.9
conscription_factor = -0.9
research_speed_factor = -0.9
political_power_factor = -0.5''', 'Waiting for History', 'This country exists, has a government and a lot of problems, but the world is busy watching Olecko. Civil wars, proxy wars and coups will come later. For now, nothing gets built and nobody gets drafted.', extra='cost = 0\nremoval_cost = -1')

trig = 'is_AFR_dormant = {\n\tOR = {\n' + ''.join(f'\t\toriginal_tag = {t}\n' for t in tags) + '\t}\n}\n'
tree = '''# Afryka 2026: puste drzewko uśpionych państw (mniej pracy dla AI), generowane przez gen_africa.py
focus_tree = {
	id = AFR_dormant_tree
	country = {
		factor = 0
		modifier = {
			add = 50
			is_AFR_dormant = yes
		}
	}
	default = no
	continuous_focus_position = { x = 50 y = 400 }

	focus = {
		id = AFR_history_waits
		icon = GFX_focus_generic_africa_liberation
		x = 0
		y = 0
		cost = 70
		search_filters = { FOCUS_FILTER_POLITICAL }
		completion_reward = {
			add_stability = 0.01
		}
		ai_will_do = {
			base = 1
		}
	}
}
'''
loc.add('AFR_history_waits', 'History Is Busy Elsewhere')
loc.add('AFR_history_waits_desc', 'The great powers are fighting over Masurian lakes and Bialystok bridges. Our turn will come.')
for tag, (nm, adj) in NAMES.items():
    for suf in ['', '_neutrality', '_democratic', '_communism', '_fascism']:
        rloc.add(tag + suf, nm)
        rloc.add(tag + suf + '_DEF', nm if tag != 'COG' else 'the Democratic Republic of the Congo')
        rloc.add(tag + suf + '_ADJ', adj)

write_script(MOD + '/common/characters/AFR_leaders.txt', '\n'.join(chars))
write_script(MOD + '/common/ideas/AFR.txt', ID.text('# Afryka 2026 (gen_africa.py)\n'))
write_script(MOD + '/common/scripted_triggers/AFR_triggers.txt', '# Afryka 2026 (gen_africa.py)\n' + trig)
write_script(MOD + '/common/national_focus/AFR_dormant.txt', tree)
# Sudan Południowy: nowy tag
write_script(MOD + '/common/country_tags/03_AFR_countries.txt', '# Afryka 2026\nSSD = "countries/South Sudan.txt"\n')
write_script(MOD + '/common/countries/South Sudan.txt', 'graphical_culture = african_gfx\ngraphical_culture_2d = african_2d\n\ncolor = { 60 120 70 }\n')
loc.write(MOD + '/localisation/english/AFR_l_english.yml')
# nazwy krajów: mod ma własny countries_l_english.yml, więc podmieniamy wartości w nim (bez duplikatów kluczy)
names = {}
for row in rloc.rows:
    m = re.match(r'\s*(\S+):\s*"(.*)"', row)
    names[m.group(1)] = m.group(2)
cp = MOD + '/localisation/english/countries_l_english.yml'
raw = open(cp, encoding='utf-8-sig', newline='').read()
nl = '\r\n' if '\r\n' in raw else '\n'
done = set()
def _sub(m):
    if m.group(2) in names:
        done.add(m.group(2))
        return f'{m.group(1)}{m.group(2)}:{m.group(3)}"{names[m.group(2)]}"'
    return m.group(0)
raw = re.sub(r'(?m)^(\s*)(\S+):(\d*\s*)"[^"\n]*"', _sub, raw)
rest = [k for k in names if k not in done]
if rest and '# Afryka 2026 (gen_africa.py)' not in raw:
    raw = raw.rstrip('\r\n') + nl + ' # Afryka 2026 (gen_africa.py)' + nl + nl.join(f' {k}: "{names[k]}"' for k in rest) + nl
open(cp, 'w', encoding='utf-8-sig', newline='').write(raw)
print(len(tags), 'krajów,', len(assign), 'stanów, zmienione pliki:', changed)
print({t: [s for s, x in assign.items() if x == t] for t in tags})
