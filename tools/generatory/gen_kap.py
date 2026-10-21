# Kapitan Army (KAP, watażka w Connecticut): startowe drzewko i postacie (2026-10-20)
# użycie: python -I gen_kap.py "<folder moda>"
# Postacie: Kapitan (przywódca), Miomi (kryształki), Kauczuk, Nikitił, Multi. Autor opisze je później,
# więc teksty są neutralne i bez zaimków (poza Miomim: he/him). Portrety klasyczne z gry, do podmiany.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdxgen import *

MOD = sys.argv[1]
gfx = Gfx(MOD)
loc = Loc()
FO = Focuses(gfx, loc)
ID = Ideas(gfx, loc)


def J(*a):
    return '\n'.join(x for x in a if x)


def ai(b):
    return f'base = {b}'


# (id, nazwa, slot, cecha, portret)
CREW = [
    ('KAP_miomi', 'Miomi', 'political_advisor', 'smooth_talking_charmer', 'gfx/leaders/USA/Portrait_USA_Generic_2.dds'),
    ('KAP_kauczuk', 'Kauczuk', 'political_advisor', 'armaments_organizer', 'gfx/leaders/USA/Portrait_USA_Generic_3.dds'),
    ('KAP_nikitil', 'Nikitil', 'political_advisor', 'silent_workhorse', 'gfx/leaders/USA/Portrait_USA_Generic_land_2.dds'),
    ('KAP_multi', 'Multi', 'political_advisor', 'compassionate_gentleman', 'gfx/leaders/USA/Portrait_USA_Generic_land_3.dds'),
]


def hire(cid):
    return J(f'if = {{\n\tlimit = {{ NOT = {{ has_country_flag = {cid}_recruited }} }}\n\tset_country_flag = {cid}_recruited\n\trecruit_character = {cid}\n}}',
             f'custom_effect_tooltip = {cid}_joins_tt')


def build(state, kind, lvl=1, prov=None):
    pr = f' province = {prov}' if prov else ''
    return f'{state} = {{\n\tif = {{\n\t\tlimit = {{ is_controlled_by = ROOT }}\n\t\tadd_building_construction = {{ type = {kind} level = {lvl}{pr} instant_build = yes }}\n\t}}\n}}'


# =====================================================================
# FOKUSY
# =====================================================================
FO.f('KAP_wake_the_kapitan', 'GFX_focus_generic_coffee', 6, 0, cost=3,
     reward=J('add_political_power = 50', 'add_stability = 0.03'),
     ai=ai(100), name='Wake Up the Kapitan',
     desc='The war for the Turnpike started three days ago. The Kapitan Army only noticed today, because somebody finally knocked on the right door. The Kapitan is awake. Now the real work begins.')
FO.f('KAP_call_miomi', 'GFX_goal_generic_trade', 2, 1, pre=[['KAP_wake_the_kapitan']], cost=5,
     reward=J(hire('KAP_miomi'), 'add_political_power = 25'),
     ai=ai(60), name='Call Miomi',
     desc='Miomi answers on the first ring, which is suspicious. He says he has a plan to finance the whole army. The plan involves a website called fanatical.com and something he calls krysztalki.')
FO.f('KAP_call_kauczuk', 'GFX_goal_generic_small_arms', 4, 1, pre=[['KAP_wake_the_kapitan']], cost=5,
     reward=J(hire('KAP_kauczuk'), 'add_equipment_to_stockpile = { type = infantry_equipment amount = 500 producer = KAP }'),
     ai=ai(60), name='Call Kauczuk',
     desc='Kauczuk arrives with a truck full of rifles and no explanation where they came from. The Kapitan decides not to ask. The rifles work.')
FO.f('KAP_call_nikitil', 'GFX_focus_generic_industrial_experts', 8, 1, pre=[['KAP_wake_the_kapitan']], cost=5,
     reward=J(hire('KAP_nikitil'), 'add_political_power = 25'),
     ai=ai(60), name='Find Nikitil',
     desc='Nobody has seen Nikitil for weeks. The search party finds Nikitil exactly where everybody expected, doing exactly what everybody expected. Nikitil is in.')
FO.f('KAP_call_multi', 'GFX_goal_generic_allies_build_infantry', 10, 1, pre=[['KAP_wake_the_kapitan']], cost=5,
     reward=J(hire('KAP_multi'), 'add_manpower = 3000'),
     ai=ai(60), name='Multi Joins Up',
     desc='Multi signs up on the first day of recruitment and brings friends. Then the friends bring friends. The recruitment office runs out of forms by noon.')
FO.f('KAP_krysztalki', 'GFX_goal_generic_construct_civ_factory', 2, 2, pre=[['KAP_call_miomi']], cost=5, filt='FOCUS_FILTER_INDUSTRY',
     reward=J('add_ideas = KAP_krysztalki_idea', 'add_political_power = 50'),
     ai=ai(40), name='The Krysztalki Economy',
     desc='Miomi has spent the war budget on krysztalki. In return the Kapitan Army received four thousand random game keys. Half of them are farming simulators. Miomi insists this is an investment.')
FO.f('KAP_the_army', 'GFX_goal_generic_army_doctrines', 6, 2, pre=[['KAP_call_kauczuk'], ['KAP_call_nikitil']], cost=7, filt='FOCUS_FILTER_ARMY_XP',
     reward=J('army_experience = 25', 'add_ideas = KAP_army_idea'),
     ai=ai(60), name='The Kapitan Army',
     desc='For the first time the Kapitan Army looks like an army: uniforms, ranks, a flag and a morning roll call that starts only slightly late.')
FO.f('KAP_fortress_connecticut', 'GFX_goal_fortify_the_westwall', 10, 2, pre=[['KAP_call_multi']], cost=5,
     # bunkier to budynek prowincjonalny: bez prowincji gra go nie stawiała (error.log: Incorrect province: 0)
     reward=J(build(1143, 'bunker', 2, '{ all_provinces = yes }'), build(1143, 'anti_air_building', 1)),
     ai=ai(40), name='Fortress Connecticut',
     desc='Connecticut is small, which means it is easy to defend. Multi\'s volunteers fill every road with sandbags. The insurance companies of Hartford watch in silence.')
FO.f('KAP_turnpike', 'GFX_focus_generic_army_attack', 8, 3, pre=[['KAP_the_army'], ['KAP_fortress_connecticut']], cost=7,
     reward=J('add_war_support = 0.05', 'army_experience = 15', 'add_political_power = 50'),
     ai=ai(50), name='The Turnpike Is Ours',
     desc='Whoever holds the Mass Pike holds the south-east. The Iron Front has tanks, the New Russian State has speeches. The Kapitan Army has a crew that finally knows what it is doing.')
FO.f('KAP_the_crew', 'GFX_goal_generic_major_alliance', 5, 4, pre=[['KAP_krysztalki'], ['KAP_the_army'], ['KAP_call_multi']], cost=7,
     reward=J('add_ideas = KAP_crew_idea', 'add_stability = 0.05'),
     ai=ai(80), name='The Whole Crew',
     desc='The Kapitan, Miomi, Kauczuk, Nikitil and Multi sit at one table for the first time. Nobody agrees on anything, but everybody agrees on the most important thing: the Kapitan Army is not going anywhere.')

ID.idea('KAP_krysztalki_idea', 'generic_foreign_capital', 'political_power_factor = 0.05\nconsumer_goods_factor = 0.02\nresearch_speed_factor = 0.02', 'Krysztalki',
        'Four thousand game keys and counting. Miomi says the next one will be the good one.')
ID.idea('KAP_army_idea', 'generic_army_war_college', 'army_org_factor = 0.05\nexperience_gain_army_factor = 0.05', 'The Kapitan Army',
        'Uniforms, ranks, a flag and a roll call that starts only slightly late.')
ID.idea('KAP_crew_idea', 'generic_morale_bonus', 'stability_factor = 0.05\nwar_support_factor = 0.05\nproduction_speed_buildings_factor = 0.05', 'The Whole Crew',
        'Five people, one table, zero agreement, one army.')

for cid, nm, _, _, _ in CREW:
    loc.add(cid, nm)
    loc.add(cid + '_joins_tt', f'§Y{nm}§! joins the Kapitan Army and can be appointed as an advisor.')
loc.add('KAP_kapitan', 'Kapitan')

# =====================================================================
# POSTACIE I DRZEWKO
# =====================================================================
HDR = '# wygenerowane przez gen_kap.py (generatory), nie edytuj ręcznie\n'
chars = ['characters = {', '''	KAP_kapitan = {
		name = KAP_kapitan
		portraits = {
			civilian = {
				large = "gfx/leaders/DV_lore/KAP_kapitan.dds"
			}
		}
		country_leader = {
			ideology = despotism
			traits = { }
			expire = "2150.1.1"
		}
	}''']
for cid, nm, slot, trait, port in CREW:
    chars.append(f'''	{cid} = {{
		name = {cid}
		portraits = {{
			civilian = {{
				large = "{port}"
				small = "{port}"
			}}
		}}
		advisor = {{
			slot = {slot}
			idea_token = {cid}_advisor
			allowed = {{ original_tag = KAP }}
			traits = {{ {trait} }}
			cost = 100
			ai_will_do = {{ factor = 1 }}
		}}
	}}''')
chars.append('}')
FO.check(strict=True)
tree = HDR + '''focus_tree = {
	id = KAP_focus_tree
	country = {
		factor = 0
		modifier = {
			add = 30
			original_tag = KAP
		}
	}
	default = no
	continuous_focus_position = { x = 50 y = 800 }

''' + FO.text() + '\n}\n'

write_script(f'{MOD}/common/national_focus/KAP.txt', tree)
write_script(f'{MOD}/common/characters/KAP.txt', HDR + '\n'.join(chars) + '\n')
write_script(f'{MOD}/common/ideas/KAP.txt', ID.text(HDR))
loc.write(f'{MOD}/localisation/english/KAP_l_english.yml')

# przywódca w historii KAP (raz)
hp = f'{MOD}/history/countries/KAP - KapitanArmy.txt'
h = open(hp, encoding='utf-8', newline='').read()
if 'KAP_kapitan' not in h:
    nl = '\r\n' if '\r\n' in h else '\n'
    h = h.rstrip() + nl + nl + '# przywódca (gen_kap.py)' + nl + 'recruit_character = KAP_kapitan' + nl
    open(hp, 'w', encoding='utf-8', newline='').write(h)
print('fokusy', len(FO.F))
