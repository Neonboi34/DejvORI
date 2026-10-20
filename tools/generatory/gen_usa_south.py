# USA civil war: nowe państwa w teatrze CSA (autor 2026-10-20, „Planeta Faktów”)
# Ruch Chestera Stone'a w Tampie (CST, stan 1193), Formacja Harvena (HRV, 1194 Miami),
# Bombelska odnoga Federalnych (BBL, 363 + 1195). Walczą z CSA, FLO, NFR i ze sobą, claim na cały region.
# CST i HRV mają core na Florydę od startu. BBL po wygranej jednoczy się z FED.
# 2026-10-21: Republicane Japlema (JPL, nazizm) w Japlennii (1196, z 365 i 367); idea BBL przeciw CSA,
# CSA -10% na 120 dni, bagna Florydy (366 1193 1194) od startu wojny.
# Wpięcia ręczne: USA_events.txt (USA_civil_war.101 i .104), listy watażków, EUS_civil_war_triggers, USA_civil.txt.
# użycie: python -I gen_usa_south.py "<folder moda>"
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdxgen import *

MOD = sys.argv[1]
M = lambda *p: os.path.join(MOD, *p)
gfx = Gfx(MOD)
loc = Loc()
EV = Events(gfx, loc)
P = NL + NL
HDR = '# wygenerowane przez gen_usa_south.py (generatory), nie edytuj ręcznie\n'


def p(*a):
    return P.join(a)


# tag, plik, nazwa, przymiotnik, DEF, kolor, partia, pod-ideologia, lider, imię lidera, portret, stolica, stany startowe, sprzęt
NEW = [
    ('CST', 'ChesterStone', 'Chester Stone Movement', 'Stonite', 'the Chester Stone Movement', (40, 170, 160),
     'neutrality', 'despotism', 'CST_chester_stone', 'Chester Stone', 'gfx/leaders/USA/Portrait_USA_Generic_1.dds', 1193, [1193], 1000),
    ('HRV', 'HarvenFormation', 'Harven Formation', 'Harvenite', 'the Harven Formation', (190, 60, 140),
     'neutrality', 'oligarchism', 'HRV_harven', 'Harven', 'gfx/leaders/USA/Portrait_USA_Generic_2.dds', 1194, [1194], 1000),
    ('BBL', 'BombelBranch', 'Bombel Branch', 'Bombelian', 'the Bombel Branch', (90, 80, 170),
     'democratic', 'conservatism', 'BBL_bombel', 'Bombel', 'gfx/leaders/USA/Portrait_USA_Generic_3.dds', 363, [363, 1195], 1500),
    ('JPL', 'Japlem', 'Republicane Japlema', 'Japlemian', 'the Republicane Japlema', (105, 45, 35),
     'fascism', 'nazism', 'JPL_japlem', 'Japlem', 'gfx/leaders/USA/Portrait_USA_Generic_land_1.dds', 1196, [1196], 1500),
]
TAGS = [n[0] for n in NEW]
OLD = ['CSA', 'FLO', 'NFR']
FLORIDA = [366, 1193, 1194]
# cały teatr CSA: stany startowe CSA, Floryda, NFR
REGION = [363, 364, 365, 367, 370, 1195, 1196, 366, 1193, 1194, 371, 372]
LONG = {
    'CST': 'Chester Stone Movement',
    'HRV': 'Harven Formation',
    'BBL': 'Bombel Branch of the Federal Government',
    'JPL': 'Republicane Japlema',
}

# ---------- tagi, kolory, nazwy (bloki ze znacznikami, idempotentnie)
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


patch_block(M('common', 'country_tags', '00_countries.txt'), '# >>> gen_usa_south.py: teatr CSA', '# <<< gen_usa_south.py',
            '\n'.join(f'{n[0]} = "countries/{n[1]}.txt"' for n in NEW))
patch_block(M('common', 'countries', 'colors.txt'), '# >>> gen_usa_south.py: teatr CSA', '# <<< gen_usa_south.py',
            '\n'.join(f'{n[0]} = {{\n\tcolor = rgb {{ {n[5][0]} {n[5][1]} {n[5][2]} }}\n\tcolor_ui = rgb {{ {n[5][0]} {n[5][1]} {n[5][2]} }}\n}}' for n in NEW))
NAMES = '''	male = {
		names = { James John Robert Michael William David Richard Joseph Thomas Charles Daniel Matthew Anthony Mark
			Steven Paul Andrew Joshua Kevin Brian George Edward Ronald Timothy Jason Jeffrey Ryan Jacob Gary Nicholas
		}
	}
	female = {
		names = { Mary Patricia Jennifer Linda Elizabeth Barbara Susan Jessica Sarah Karen Nancy Lisa Betty Ashley }
	}
	surnames = { Smith Johnson Williams Brown Jones Garcia Miller Davis Rodriguez Martinez Hernandez Lopez Wilson
		Anderson Thomas Taylor Moore Jackson Martin Lee Thompson White Harris Clark Lewis Walker Hall Young King
	}'''
patch_block(M('common', 'names', 'DejvORI_names.txt'), '# >>> gen_usa_south.py: teatr CSA', '# <<< gen_usa_south.py',
            '\n'.join(f'{n[0]} = {{  # jak USA\n{NAMES}\n}}' for n in NEW))

for tag, fname, name, adj, df, col, party, sub, lid, lname, port, cap, states, eq in NEW:
    write_script(M('common', 'countries', fname + '.txt'), HDR + f'graphical_culture = western_european_gfx\ngraphical_culture_2d = western_european_2d\n\ncolor = {{ {col[0]} {col[1]} {col[2]} }}\n')
    pops = {'neutrality': {'democratic': 20, 'communism': 5, 'fascism': 15, 'neutrality': 60},
            'democratic': {'democratic': 55, 'communism': 5, 'fascism': 10, 'neutrality': 30},
            'fascism': {'democratic': 10, 'communism': 5, 'fascism': 70, 'neutrality': 15}}[party]
    open(M('history', 'countries', f'{tag} - {name}.txt'), 'w', encoding='utf-8-sig', newline='\n').write(
        HDR + f'''# teatr CSA w wojnie domowej USA, wypuszczany w USA_south_release
capital = {cap}

set_technology = {{
	infantry_weapons = 1
	infantry_weapons1 = 1
	tech_recon = 1
	tech_support = 1
	tech_engineers = 1
	tech_mountaineers = 1
	tech_trucks = 1
	motorised_infantry = 1
	gw_artillery = 1
	interwar_antiair = 1
	fuel_silos = 1
	synth_oil_experiments = 1
	oil_processing = 1
	fuel_refining = 1
}}

set_grand_doctrine = new_mobile_warfare
set_grand_doctrine = new_convoy_raiding
set_grand_doctrine = new_battlefield_support

set_research_slots = 3
set_convoys = 20
set_stability = 0.6
set_war_support = 0.7

set_politics = {{
	ruling_party = {party}
	last_election = "2024.11.5"
	election_frequency = 48
	elections_allowed = no
}}
set_popularities = {{
	democratic = {pops['democratic']}
	fascism = {pops['fascism']}
	communism = {pops['communism']}
	neutrality = {pops['neutrality']}
}}

recruit_character = {lid}
''')

write_script(M('common', 'characters', 'USA_south.txt'), HDR + '# przywódcy teatru CSA; portrety klasyczne z gry, do podmiany\ncharacters = {\n' + '\n'.join(
    f'\t{lid} = {{\n\t\tname = {lid}\n\t\tportraits = {{\n\t\t\tcivilian = {{\n\t\t\t\tlarge = "{port}"\n\t\t\t}}\n\t\t}}\n'
    f'\t\tcountry_leader = {{\n\t\t\tideology = {sub}\n\t\t\ttraits = {{ }}\n\t\t\texpire = "2150.1.1"\n\t\t}}\n\t}}'
    for tag, fname, name, adj, df, col, party, sub, lid, lname, port, cap, states, eq in NEW) + '\n}\n')

# ---------- OOB (prowincje: tylko własne stany)
OOB_LOC = {
    'CST': [7388, 12752, 7388, 12752],
    'HRV': [1843, 1913, 9834, 1843, 1913],
    'BBL': [1019, 1163, 10051, 7045, 9876, 11927, 10047, 4491],
    'JPL': [12325, 12470, 1433, 11942, 860, 7640],
}
TPL = '''division_template = {
	name = "Militia Division"
	regiments = {
		infantry = { x = 0 y = 0 }
		infantry = { x = 0 y = 1 }
		infantry = { x = 0 y = 2 }
		infantry = { x = 0 y = 3 }
	}
}

division_template = {
	name = "Reinforced Militia Division"
	regiments = {
		infantry = { x = 0 y = 0 }
		infantry = { x = 0 y = 1 }
		infantry = { x = 0 y = 2 }
		artillery_brigade = { x = 0 y = 3 }
	}
	support = {
		recon = { x = 0 y = 0 }
	}
}
'''
for tag in TAGS:
    divs = []
    for i, pr in enumerate(OOB_LOC[tag]):
        t = 'Reinforced Militia Division' if i % 2 else 'Militia Division'
        divs.append(f'\tdivision = {{\n\t\tdivision_name = {{\n\t\t\tis_name_ordered = yes\n\t\t\tname_order = {i + 1}\n\t\t}}\n'
                    f'\t\tlocation = {pr}\n\t\tdivision_template = "{t}"\n\t\tstart_experience_factor = 0\n\t\tstart_equipment_factor = 0.7\n\t}}')
    write_script(M('history', 'units', f'{tag}_civil_war.txt'), HDR + TPL + '\nunits = {\n' + '\n\n'.join(divs) + '\n}\n')

# ---------- skrypty
trig = HDR + '''# nowe państwa teatru CSA (gen_usa_south.py)
is_USA_south_newcomer = {
	OR = {
''' + '\n'.join(f'\t\toriginal_tag = {t}' for t in TAGS) + '''
	}
}

# zakres stanu: cały teatr CSA (CSA, FLO, NFR i nowe stany)
is_USA_south_theater_state = {
	OR = {
''' + '\n'.join(f'\t\tstate = {s}' for s in REGION) + '''
	}
}

# zakres kraju: w teatrze CSA nie ma już nikogo poza nami (i FED)
USA_south_bbl_won = {
	NOT = {
		any_country = {
			NOT = { tag = PREV }
			OR = {
''' + '\n'.join(f'\t\t\t\toriginal_tag = {t}' for t in OLD + [x for x in TAGS if x != 'BBL']) + '''
			}
		}
	}
}
'''
write_script(M('common', 'scripted_triggers', 'USA_south_triggers.txt'), trig)

E = [HDR, '# scope USA (USA_civil_war.101): przed resztą release, żeby CSA nie zabrało 363, a FLO Tampy i Miami',
     'USA_south_release = {']
for tag, fname, name, adj, df, col, party, sub, lid, lname, port, cap, states, eq in NEW:
    for s in states:
        E.append(f'\t{s} = {{ add_core_of = {tag} }}')
for tag in TAGS:
    E.append(f'\trelease = {tag}')
E.append('}')
E.append('')
E.append('# scope USA (USA_civil_war.101): po wszystkich release, OOB i claimach')
E.append('USA_south_setup = {')
E.append('\t# Chester Stone i Harven: core na całą Florydę od startu')
for tag in ('CST', 'HRV'):
    for s in FLORIDA:
        E.append(f'\t{s} = {{ add_core_of = {tag} }}')
E.append('\t# każdy z teatru CSA ma claim na cały region')
E.append('\tevery_country = {\n\t\tlimit = {\n\t\t\tOR = {\n'
         + '\n'.join(f'\t\t\t\toriginal_tag = {t}' for t in OLD + TAGS) +
         '\n\t\t\t}\n\t\t}\n\t\tevery_state = {\n\t\t\tlimit = {\n\t\t\t\tis_USA_south_theater_state = yes\n'
         '\t\t\t\tNOT = { is_owned_by = PREV }\n\t\t\t\tNOT = { is_core_of = PREV }\n\t\t\t}\n\t\t\tadd_claim_by = PREV\n\t\t}\n\t}')
for tag, fname, name, adj, df, col, party, sub, lid, lname, port, cap, states, eq in NEW:
    E.append(f'\t{tag} = {{\n\t\tload_oob = "{tag}_civil_war"\n\t\tadd_equipment_to_stockpile = {{\n\t\t\ttype = infantry_equipment\n\t\t\tamount = {eq}\n\t\t\tproducer = USA\n\t\t}}\n'
             f'\t\tadd_ideas = USA_civil_war_minor\n\t\tset_country_flag = USA_south_fighter\n\t}}')
E.append('\t# bagna Florydy: giga debuff walki dla wszystkich (autor 2026-10-21)')
for s in FLORIDA:
    E.append(f'\t{s} = {{ add_dynamic_modifier = {{ modifier = USA_south_florida_swamp }} }}')
E.append('\tBBL = { add_ideas = BBL_federal_grudge }')
E.append('\tCSA = { add_timed_idea = { idea = CSA_south_shaky_start days = 120 } }')
E.append('\t# Bombelska odnoga to nadal Federalni: dostęp wojskowy w obie strony')
E.append('\tif = {\n\t\tlimit = { country_exists = FED }\n\t\tBBL = {\n\t\t\tgive_military_access = FED\n\t\t\tFED = { give_military_access = BBL }\n\t\t}\n\t}')
E.append('}')
E.append('')
E.append('# scope CSA (USA_civil_war.104): nowe państwa wchodzą do wojny o Południe')
E.append('USA_south_declare = {')
pairs = [(a, b) for i, a in enumerate(TAGS) for b in OLD + TAGS[i + 1:]]
for a, b in pairs:
    if a == 'BBL' and b == 'FED':
        continue
    E.append(f'\tif = {{\n\t\tlimit = {{\n\t\t\tcountry_exists = {a}\n\t\t\tcountry_exists = {b}\n\t\t\t{a} = {{ NOT = {{ has_war_with = {b} }} }}\n\t\t}}\n'
             f'\t\t{a} = {{\n\t\t\tdeclare_war_on = {{\n\t\t\t\ttarget = {b}\n\t\t\t\ttype = annex_everything\n\t\t\t}}\n\t\t}}\n\t}}')
E.append('\tnews_event = { id = USA_south.1 hours = 6 } # major: raz, gra sama pokazuje wszystkim')
E.append('}')
write_script(M('common', 'scripted_effects', 'USA_south_effects.txt'), '\n'.join(E) + '\n')

# ---------- idee i modyfikatory
ID = Ideas(gfx, loc)
ID.idea('BBL_federal_grudge', 'generic_morale_bonus', '',
        'Federal Grudge', 'The Confederation cut the Bombel Branch off from Washington and then laughed about it on local radio. Every Bombelian soldier remembers the broadcast. Most of them have it as a ringtone, to stay angry.',
        allowed='original_tag = BBL',
        extra='targeted_modifier = {\n\ttag = CSA\n\tattack_bonus_against = 0.25\n\tdefense_bonus_against = 0.25\n}')
ID.idea('CSA_south_shaky_start', 'generic_disjointed_gov',
        'army_attack_factor = -0.10\narmy_defence_factor = -0.10\narmy_org_factor = -0.10\nbreakthrough_factor = -0.10\n'
        'industrial_capacity_factory = -0.10\nproduction_speed_buildings_factor = -0.10\nresearch_speed_factor = -0.10\n'
        'stability_factor = -0.10\nwar_support_factor = -0.10\nconscription_factor = -0.10',
        'A Confederation of Group Chats', 'Richmond declared independence, but half of the governors are still arguing in the group chat about the flag, the anthem and who has admin rights. Orders arrive late, in voice messages, sometimes twice.',
        allowed='original_tag = CSA')
write_script(M('common', 'ideas', 'USA_south_ideas.txt'), ID.text(HDR))
# modyfikatory stanu nie zmieniają ataku i obrony, więc ruch, zaopatrzenie i straty
os.makedirs(M('common', 'dynamic_modifiers'), exist_ok=True)
write_script(M('common', 'dynamic_modifiers', 'USA_south_dynamic_modifiers.txt'), HDR + '''# bagna Florydy (366 1193 1194) od startu wojny domowej
USA_south_florida_swamp = {
	enable = { always = yes }
	icon = GFX_modifiers_generic_supply

	army_speed_factor_for_controller = -0.40
	enemy_army_speed_factor = -0.40
	enemy_attrition = 0.30
	supply_factor = -0.40
	truck_attrition_factor = 0.50
	enemy_truck_attrition_factor = 0.50
	local_supply_impact_factor = 0.50
}
''')
loc.add('USA_south_florida_swamp', 'Florida Man Country')
loc.add('USA_south_florida_swamp_desc', 'Swamps, hurricanes, alligators and armed retirees in golf carts. Nobody moves fast here, every truck dies in the mud and the locals shoot at both sides on principle.')

# wygrana Bombla: co tydzień (BBL), cały teatr bez rywali
write_script(M('common', 'on_actions', 'USA_south_on_actions.txt'), HDR + '''# Bombelska odnoga wygrywa teatr CSA i wraca do Federalnych
on_actions = {
	on_weekly = {
		effect = {
			if = {
				limit = {
					original_tag = BBL
					has_global_flag = usa_civil_war_MOD
					NOT = { has_global_flag = USA_south_bbl_victory }
					USA_south_bbl_won = yes
				}
				set_global_flag = USA_south_bbl_victory
				country_event = { id = USA_south.2 }
			}
		}
	}
}
''')

# ---------- eventy
EV.namespace('USA_south')
EV.ev('USA_south.1', 'Florida Has Opinions',
      p('Nobody in Richmond planned for this. While the Confederation was busy fighting New France and the Republic of Florida, four more flags went up in the South. In Tampa the Chester Stone Movement took the harbour and the local TV station. In Miami the Harven Formation took everything else. Between Georgia and Alabama the Republicane Japlema proclaimed the pure and eternal state of Japlennia, which so far consists of ten counties, one radio tower and a lot of very bad uniforms.',
        'Further north, a piece of the Federal Government got cut off in the Carolinas and decided to keep going anyway. They call themselves the Bombel Branch and still answer the phone with "Washington, how can we help". Everyone in the South now claims the whole South. Cartographers have stopped coming to work.'),
      [('The South will be won by whoever is left.', '')], pic='GFX_news_event_generic_rally_3', kind='news_event', major=True)
EV.ev('USA_south.2', 'The Branch Rejoins the Tree',
      p('Richmond is quiet, New Orleans is quiet, Japlennia has run out of uniforms and nobody in Florida is shouting anymore. The Bombel Branch is the last flag standing in the South. Bombel spent the whole war telling everyone that this was just a temporary office of the Federal Government.',
        'Now it is time to prove it. The Federals in Washington are on the line, and they want their branch back.'),
      [('Return to the Federal Government', '''trigger = { country_exists = FED }
# gracz przechodzi na FED, jeśli to FED jest AI
if = {
	limit = {
		is_ai = no
		FED = { is_ai = yes }
	}
	FED = { change_tag_from = ROOT }
}
every_owned_state = { add_core_of = FED }
FED = {
	# news od FED, bo BBL zaraz znika
	news_event = { id = USA_south.3 hours = 6 }
	annex_country = {
		target = ROOT
		transfer_troops = yes
	}
}''', 'base = 100'),
       ('Washington is gone. We are the Federal Government now.', '''trigger = { NOT = { country_exists = FED } }
every_state = {
	limit = {
		is_core_of = FED
		NOT = { is_owned_by = ROOT }
	}
	add_claim_by = ROOT
}
every_owned_state = {
	limit = { is_USA_south_theater_state = yes }
	add_core_of = ROOT
}
add_war_support = 0.1''', 'base = 100')], pic='GFX_report_event_generic_rally')
EV.ev('USA_south.3', 'The Bombel Branch Returns',
      p('After months of war in the South, the Bombel Branch has handed everything it won to the Federal Government. The Carolinas, Florida and the old Confederation now officially answer to Washington again.',
        'Federal officials thanked Bombel for "keeping the lights on". When asked what exactly they did down there, the official answer was "a lot of paperwork, and also the war".'),
      [('The Feds are back in the South.', '')], pic='GFX_news_event_generic_parliament', kind='news_event', major=True)
write_script(M('events', 'USA_south_events.txt'), EV.text(HDR))

# ---------- loc
for tag, fname, name, adj, df, col, party, sub, lid, lname, port, cap, states, eq in NEW:
    loc.add(tag, name)
    loc.add(tag + '_DEF', df)
    loc.add(tag + '_ADJ', adj)
    for ideo in ('democratic', 'communism', 'fascism', 'neutrality'):
        loc.add(f'{tag}_{ideo}', LONG[tag])
        loc.add(f'{tag}_{ideo}_DEF', 'the ' + LONG[tag])
    loc.add(lid, lname)
loc.add('STATE_1193', 'Tampa Bay')
loc.add('STATE_1194', 'Miami')
loc.add('STATE_1195', 'Pee Dee')
loc.add('STATE_1196', 'Japlennia')
loc.add('VICTORY_POINTS_12325', 'Japlem City')
loc.add('VICTORY_POINTS_7388', 'Tampa')
loc.add('VICTORY_POINTS_1572', 'Jacksonville')
loc.add('VICTORY_POINTS_10047', 'Myrtle Beach')
loc.write(M('localisation', 'english', 'USA_south_l_english.yml'))
print('ok', len(loc.rows), 'kluczy')
