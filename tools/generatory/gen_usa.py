# USA civil war: pobór z regionów (decyzja na stan, podświetlenie), zachód USA (drzewko, zjednoczenie, kapitulacje)
# użycie: python -I gen_usa.py "<folder moda>"
import sys, os, re, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdxgen import *

MOD = sys.argv[1]
gfx = Gfx(MOD)
loc = Loc()
FO = Focuses(gfx, loc)
f = FO.f
EV = Events(gfx, loc)
DE = Decisions(gfx, loc)
ID = Ideas(gfx, loc)

# ---------- stany USA (rdzenie USA w historii) ----------
files = {}
for d in (GAME + '/history/states', MOD + '/history/states'):
    for fn in glob.glob(d + '/*.txt'):
        try:
            sid = int(os.path.basename(fn).split('-')[0].strip())
        except ValueError:
            continue
        files[sid] = fn
names = {}
for fn in [GAME + '/localisation/english/state_names_l_english.yml'] + glob.glob(MOD + '/localisation/english/*.yml'):
    for m in re.finditer(r'^\s*STATE_(\d+):\d*\s*"([^"]*)"', open(fn, encoding='utf-8-sig', errors='ignore').read(), re.M):
        names[int(m.group(1))] = m.group(2)
STATES = []
for sid, fn in sorted(files.items()):
    t = open(fn, encoding='utf-8', errors='ignore').read()
    if re.search(r'add_core_of\s*=\s*USA\b', t):
        cat = (re.search(r'state_category\s*=\s*(\w+)', t) or [0, 'rural'])[1]
        mp = int((re.search(r'manpower\s*=\s*(\d+)', t) or [0, '0'])[1])
        if mp < 100000:
            continue
        vp = re.search(r'victory_points\s*=\s*\{\s*(\d+)', t)
        pr = re.search(r'provinces\s*=\s*\{\s*(\d+)', t)
        prov = int((vp or pr).group(1))
        STATES.append((sid, cat, mp, names.get(sid, f'State {sid}'), prov))

CATW = {'wasteland': 0, 'enclave': 0, 'tiny_island': 0, 'pastoral': 1, 'small_island': 1, 'rural': 1, 'town': 2,
        'large_town': 2, 'city': 3, 'large_city': 3, 'metropolis': 4, 'megalopolis': 5}
QUAL = {1: ('Frontier Militia', 0.1, 0.7), 2: ('Town Militia', 0.15, 0.8), 3: ('City Volunteers', 0.25, 0.9),
        4: ('Metro Guard', 0.3, 1.0), 5: ('Megacity Guard', 0.35, 1.0)}

DE.cat('USA_recruitment_category', 'Regional Levies', 'Every state of the old Union still has men, guns and grudges. Each warlord can raise a levy only once in every state they control, but the same state can be drained again by whoever takes it next. Larger and more populous states give more and better troops.',
       'icon = GFX_decision_category_generic_political_actions\nvisible = {\n\thas_global_flag = usa_civil_war_MOD\n\tis_USA_civil_war_warlord = yes\n}')
for sid, cat, mp, nm, prov in STATES:
    w = max(1, CATW.get(cat, 1))
    n = w + (1 if mp > 6000000 else 0) + (1 if mp > 20000000 else 0)
    n = min(n, 6)
    mpw = min(60000, max(3000, int(mp * 0.004 / 1000) * 1000))
    qn, exp, eq = QUAL[w]
    DE.d('USA_recruitment_category', f'USA_levy_{sid}', f'Raise a Levy: {nm}', f'''highlight_states = {{
	highlight_state_targets = {{ state = {sid} }}
}}
visible = {{
	controls_state = {sid}
	NOT = {{ has_country_flag = USA_levied_{sid} }}
}}
available = {{
	controls_state = {sid}
	NOT = {{ has_country_flag = USA_levy_cooldown }}
}}
cost = 10
fire_only_once = no
complete_effect = {{
	set_country_flag = USA_levied_{sid}
	set_country_flag = {{ flag = USA_levy_cooldown days = 30 value = 1 }}
	custom_effect_tooltip = USA_levy_{w}_tt
	add_manpower = {mpw}
	USA_levy_template = yes
	hidden_effect = {{
		# create_unit wymaga zakresu stanu
		{sid} = {{
			create_unit = {{
				division = "name = \\"{qn}\\" division_template = \\"Regional Levy\\" start_experience_factor = {exp} start_equipment_factor = {eq}"
				owner = ROOT
				prioritize_location = {prov}
				count = {n}
			}}
		}}
	}}
}}
ai_will_do = {{
	base = 60
	modifier = {{
		factor = 0.2
		has_war = no
	}}
}}''', desc=f'Raise up to {n} divisions and {mpw} men in {nm}. Every warlord can do this only once here, and the recruiters need 30 days between two levies.', icon='GFX_decision_generic_military')
for w in range(1, 6):
    loc.add(f'USA_levy_{w}_tt', ['', 'A rural state: §Ya few poorly trained militiamen§!.', 'A town state: §Ylocal militia companies§!.', 'A city state: §Ydecent volunteer regiments§!.', 'A metropolis: §Ywell equipped city guards§!.', 'A megalopolis: §Ya small army of urban guards§!.'][w])

# ---------- zachód USA ----------
REG = {
    'coast': ([378, 1137, 1119, 386, 385, 1125], ['CAL', 'SAN', 'CAS'], 'West Coast', 'Pacific Union'),
    'mountain': ([387, 1126, 379, 1130, 377, 380, 1127, 1131], ['ADT', 'LEG', 'TFC'], 'Mountain West', 'Desert Compact'),
    'plains': ([373, 392, 391, 374, 383, 384, 390, 389, 382, 381, 388], ['MID'], 'Great Plains', 'Heartland Republic'),
    'texas': ([375, 376, 1128, 1129, 1132], ['TEX', 'KET'], 'Texas', 'Lone Star Hegemony'),
}
WEST = ['CAL', 'SAN', 'CAS', 'ADT', 'LEG', 'TFC', 'MID', 'TEX', 'KET']
trig = ['# Zachód USA (gen_usa.py): regiony i watażkowie, generowane']
trig.append('is_USW_warlord = {\n\tOR = {\n' + ''.join(f'\t\toriginal_tag = {t}\n' for t in WEST) + '\t}\n}')
for r, (sts, tags, nm, _) in REG.items():
    trig.append(f'is_USW_{r}_state = {{\n\tOR = {{\n' + ''.join(f'\t\tstate = {s}\n' for s in sts) + '\t}\n}')
    trig.append(f'is_USW_{r}_warlord = {{\n\tOR = {{\n' + ''.join(f'\t\toriginal_tag = {t}\n' for t in tags) + '\t}\n}')
    trig.append(f'# scope kraj: ma cały region\nUSW_owns_{r} = {{\n\tNOT = {{\n\t\tany_state = {{\n\t\t\tis_USW_{r}_state = yes\n\t\t\tNOT = {{ is_owned_by = PREV }}\n\t\t}}\n\t}}\n}}')
trig.append('is_USW_state = {\n\tOR = {\n' + ''.join(f'\t\tis_USW_{r}_state = yes\n' for r in REG) + '\t}\n}')
trig.append('USW_owns_my_region = {\n\tOR = {\n' + ''.join(f'\t\tAND = {{ is_USW_{r}_warlord = yes USW_owns_{r} = yes }}\n' for r in REG) + '\t}\n}')
trig.append('USW_owns_west = {\n\tUSW_owns_coast = yes\n\tUSW_owns_mountain = yes\n\tUSW_owns_plains = yes\n}')

claim_region = 'every_state = {\n\tlimit = {\n\t\tNOT = { is_owned_by = ROOT }\n\t\tOR = {\n' + ''.join(
    f'\t\t\tAND = {{ is_USW_{r}_state = yes ROOT = {{ is_USW_{r}_warlord = yes }} }}\n' for r in REG) + '\t\t}\n\t}\n\tadd_claim_by = ROOT\n}'
core_region = claim_region.replace('NOT = { is_owned_by = ROOT }\n\t\t', '').replace('add_claim_by = ROOT', 'add_core_of = ROOT')

f('USW_warlord', 'GFX_focus_generic_attack_usa', 4, 0, cost=3,
  reward='add_political_power = 50\narmy_experience = 10\n' + claim_region,
  ai='base = 100', name='Warlord of the West',
  desc='The Union is gone, Washington is a rumour and the radio only plays static and country music. Out here, whoever holds the roads holds the law. [ROOT.GetLeader] has decided to hold all of them.')
f('USW_militias', 'GFX_focus_AUS_properly_trained_militias', 2, 1, pre=[['USW_warlord']], cost=3, filt='FOCUS_FILTER_MANPOWER',
  reward='add_manpower = 15000\nadd_equipment_to_stockpile = { type = infantry_equipment amount = 1500 producer = ROOT }',
  ai='base = 80', name='Arm the Militias',
  desc='Every gun store, every hunting cabin and every survivalist bunker in the region has been opened. The armouries of the West were always full. Now they are empty, and the militias are not.')
f('USW_factories', 'GFX_goal_generic_construct_mil_factory', 6, 1, pre=[['USW_warlord']], cost=4, filt='FOCUS_FILTER_INDUSTRY',
  reward='''every_owned_state = {
	limit = {
		is_fully_controlled_by = ROOT
		free_building_slots = {
			building = arms_factory
			size > 0
			include_locked = yes
		}
	}
	random_select_amount = 2
	add_extra_state_shared_building_slots = 1
	add_building_construction = {
		type = arms_factory
		level = 1
		instant_build = yes
	}
}''',
  ai='base = 80', name='Requisition the Factories',
  desc='Car plants become tank plants, tractor plants become artillery plants and one very confused toy factory now makes grenades. The workers were not asked. They were paid, which in this economy is better.')
f('USW_plains', 'GFX_focus_generic_combined_arms', 1, 2, pre=[['USW_militias']], cost=4,
  reward='add_timed_idea = { idea = USW_open_country idea_days = 0 days = 240 }'.replace(' idea_days = 0', ''),
  ai='base = 70', name='Doctrine of the Open Country',
  desc='The West is big, flat and empty. Trenches are pointless when the enemy can just drive around them. The new doctrine is simple: pickup trucks, machine guns and the horizon.')
f('USW_fortify', 'GFX_goal_fortify_the_westwall', 3, 2, pre=[['USW_militias']], cost=4,
  reward='capital_scope = {\n\tadd_building_construction = {\n\t\ttype = bunker\n\t\tlevel = 2\n\t\tprovince = { all_provinces = yes }\n\t\tinstant_build = yes\n\t}\n}\nadd_war_support = 0.05',
  ai='base = 50', name='Dig In on the Ridge',
  desc='Some warlords charge, others wait. The engineers have turned the hills around the capital into a maze of trenches, sandbags and old shipping containers.')
f('USW_supply', 'GFX_focus_generic_supply_line', 5, 2, pre=[['USW_factories']], cost=4,
  reward='add_ideas = USW_convoys',
  ai='base = 60', name='Convoys Across the Desert',
  desc='Supply in the West moves on eighteen wheels. Truckers who used to haul frozen chicken now haul shells, and they drive through no man land at night with their lights off and the radio on.')
f('USW_radio', 'GFX_focus_generic_radio_communication', 7, 2, pre=[['USW_factories']], cost=3,
  reward='add_war_support = 0.1\nadd_stability = 0.05',
  ai='base = 50', name='Radio Free [ROOT.GetName]',
  desc='A stolen transmitter on a mountain top now broadcasts the truth, as defined by [ROOT.GetLeader], to every car radio within three hundred miles. Between speeches it plays classic rock, which is why people listen.')
f('USW_stalemate', 'GFX_focus_generic_army_attack', 2, 3, pre=[['USW_plains', 'USW_fortify']], cost=4,
  reward='add_timed_idea = { idea = USW_break_stalemate days = 150 }\narmy_experience = 25',
  ai='base = 90', name='Break the Stalemate',
  desc='The front has not moved in months. Both sides know every ditch and every ruined gas station. Enough. Every reserve, every truck and every bullet goes into one push that will end this.')
f('USW_legacy', 'GFX_focus_usa_reestablish_the_gold_standard', 6, 3, pre=[['USW_supply', 'USW_radio']], cost=4,
  reward='add_stability = 0.1\nadd_political_power = 75',
  ai='base = 60', name='Claim the Legacy of the Union',
  desc='[ROOT.GetLeader] has found an old flag, a copy of the Constitution and a portrait of George Washington in a gas station. Together they make a very convincing government building.')
f('USW_region', 'GFX_focus_generic_annex_country', 4, 4, pre=[['USW_stalemate'], ['USW_legacy']], cost=5,
  avail='custom_trigger_tooltip = {\n\ttooltip = USW_tt_owns_region\n\tUSW_owns_my_region = yes\n}',
  reward=core_region + '\nadd_ideas = USW_regional_power\nset_country_flag = USW_region_united',
  ai='base = 100', name='Masters of the Region',
  desc='The region is ours from border to border. The rival warlords are gone, their flags burned and their radio stations playing our songs. Now the real question begins: what lies beyond the next mountain range?')
f('USW_destiny', 'GFX_focus_generic_attack_usa', 4, 5, pre=[['USW_region']], cost=5,
  reward='every_state = {\n\tlimit = {\n\t\tis_USW_state = yes\n\t\tNOT = { is_owned_by = ROOT }\n\t}\n\tadd_claim_by = ROOT\n}\nadd_war_support = 0.1',
  ai='base = 100', name='Manifest Destiny 2.0',
  desc='Go west, young man. Or east, or north, wherever the next warlord is. The whole West belongs to whoever is strong enough to hold it, and we are getting stronger every week.')
f('USW_one', 'GFX_focus_usa_focus_on_europe', 4, 6, pre=[['USW_destiny']], cost=7,
  avail='custom_trigger_tooltip = {\n\ttooltip = USW_tt_owns_west\n\tUSW_owns_west = yes\n}',
  reward='every_state = {\n\tlimit = { is_USW_state = yes }\n\tadd_core_of = ROOT\n}\nswap_ideas = { remove_idea = USW_regional_power add_idea = USW_western_hegemon }\nset_global_flag = USW_west_united\nevery_country = {\n\tlimit = { is_USA_civil_war_warlord = yes }\n\tnews_event = { id = USW.2 }\n}',
  ai='base = 100', name='The West Is One',
  desc='From the Pacific beaches to the corn of the Great Plains, one flag flies over the West. The civil war is not over. But for the first time since it began, somebody is clearly winning it.')

I = ID.idea
I('USW_open_country', 'generic_logistics', 'army_speed_factor = 0.1\narmy_attack_factor = 0.05', 'Doctrine of the Open Country', 'Pickup trucks, machine guns and the horizon.')
I('USW_convoys', 'generic_supply_lines', 'supply_consumption_factor = -0.1\nattrition = -0.1', 'Convoys Across the Desert', 'Eighteen wheels and no headlights.')
I('USW_break_stalemate', 'generic_infantry_bonus', 'army_attack_factor = 0.15\narmy_speed_factor = 0.05\narmy_org_factor = 0.05', 'Breaking the Stalemate', 'One push to end it.')
I('USW_regional_power', 'generic_pp_unity_bonus', 'stability_factor = 0.1\nconscription_factor = 0.1\narmy_core_defence_factor = 0.1', 'Regional Power', 'The region answers to one flag.')
I('USW_western_hegemon', 'generic_pp_unity_bonus', 'stability_factor = 0.15\nconscription_factor = 0.15\narmy_attack_factor = 0.1\nindustrial_capacity_factory = 0.1', 'Hegemon of the West', 'From the Pacific to the Plains.')

# unikalne decyzje watażków
DE.cat('USW_category', 'Warlords of the West', 'The West is carved up between rival warlords. Whoever unites their region first will decide the fate of the whole continent.',
       'icon = GFX_decision_category_generic_formable_nations\nvisible = {\n\thas_global_flag = usa_civil_war_MOD\n\tis_USW_warlord = yes\n}')
for r, (sts, tags, nm, title) in REG.items():
    if r == 'texas':
        continue  # Teksas ma TX_unite_texas
    if r == 'plains':
        continue  # MID ma od startu całe równiny, zamiast tego MID_march_east
    DE.d('USW_category', f'USW_unite_{r}', f'Unite the {nm}', f'''highlight_states = {{
	highlight_states_trigger = {{ is_USW_{r}_state = yes }}
}}
visible = {{
	is_USW_{r}_warlord = yes
	NOT = {{ has_country_flag = USW_{r}_united }}
}}
available = {{
	custom_trigger_tooltip = {{
		tooltip = USW_tt_owns_{r}
		USW_owns_{r} = yes
	}}
}}
cost = 25
fire_only_once = yes
complete_effect = {{
	set_country_flag = USW_{r}_united
	every_state = {{
		limit = {{ is_USW_{r}_state = yes }}
		add_core_of = ROOT
	}}
	if = {{
		limit = {{ NOT = {{ has_idea = USW_regional_power }} NOT = {{ has_idea = USW_western_hegemon }} }}
		add_ideas = USW_regional_power
	}}
	add_political_power = 50
	hidden_effect = {{
		every_country = {{
			limit = {{ is_USA_civil_war_warlord = yes }}
			news_event = {{ id = USW.3 }}
		}}
	}}
}}
ai_will_do = {{ base = 100 }}''', desc=f'Own every state of the {nm} (highlighted) to proclaim the {title}.', icon='GFX_decision_generic_form_nation')
    loc.add(f'USW_tt_owns_{r}', f'Owns every state of the §Y{nm}§!')

FLAV = [
    ('CAL', 'Hollywood War Studios', 'Every studio in Los Angeles now films war movies about [ROOT.GetLeader]. The explosions are real. The budget is not.', 'add_war_support = 0.1\nadd_political_power = 25'),
    ('CAS', 'Coffee and Rain Logistics', 'Cascadian supply runs on coffee and moves best in the rain. Fortunately it always rains.', 'add_timed_idea = { idea = USW_convoys days = 365 }'),
    ('SAN', 'Grove Street Families', 'The streets of San Andreas know how to fight. Ah shit, here we go again.', 'add_manpower = 20000\narmy_experience = 10'),
    ('LEG', 'Discipline of the Legion', 'The Legion does not retreat, does not surrender and does not take weekends off.', 'add_timed_idea = { idea = USW_break_stalemate days = 120 }'),
    ('ADT', 'Ask the Aliens for Help', 'A strange craft landed near Deseret. It left behind blueprints, a probe and a very confused cow.', 'add_tech_bonus = { name = USW_aliens bonus = 1 uses = 1 category = electronics category = industry }'),
    ('TFC', 'Raid Night', 'Team Forteca does what it does best: logs in at night and raids whoever is offline.', 'army_experience = 30\nadd_timed_idea = { idea = USW_open_country days = 120 }'),
    ('MID', 'The Corn Reserve', 'The silos of the Midwest are full. An army marches on its stomach and ours has a lot of corn.', 'add_stability = 0.1\nadd_manpower = 10000'),
    ('TEX', 'Everything Is Bigger in Texas', 'Bigger guns, bigger trucks, bigger divisions. Texas does not do small.', 'add_manpower = 25000'),
    ('KET', 'The Categorical Mobilisation', 'Act only according to that maxim by which you can at the same time will that everyone joins the army.', 'add_war_support = 0.1\nadd_manpower = 10000'),
]
for t, nm, ds, eff in FLAV:
    DE.d('USW_category', f'USW_flavor_{t}', nm, f'''visible = {{ original_tag = {t} }}
available = {{ has_war = yes }}
cost = 50
fire_only_once = yes
complete_effect = {{
{ind(eff, 1)}
}}
ai_will_do = {{ base = 30 }}''', desc=ds, icon='GFX_decision_generic_political_rally')
loc.add('USW_aliens', 'Alien Blueprints')
loc.add('USW_tt_owns_region', 'Owns every state of its home region')
loc.add('USW_tt_owns_west', 'Owns every state of the §YWest Coast§!, §YMountain West§! and §YGreat Plains§!')

# ---------- wojna z neutralnym rywalem z regionu ----------
# rywal w pokoju potrafi zablokować zjednoczenie regionu (np. SAN przy CAS), więc każdy watażka może go zaatakować
WARLORDS = ['CHG', 'FED', 'CAS', 'CAL', 'SAN', 'LEG', 'ADT', 'MID', 'TEX', 'KET', 'NFR', 'WEE', 'FLO', 'CSA', 'DET',
            'ALM', 'NWE', 'NEY', 'VER', 'CHV', 'FRG', 'HRD', 'IRF', 'KAP', 'NRU', 'TFC', 'CST', 'HRV', 'BBL', 'JPL']
REGION_OF_ROOT = [(f'is_USW_{r}_state', f'is_USW_{r}_warlord = yes') for r in REG] + [
    ('is_EUS_state', 'OR = { is_EUS_warlord = yes has_country_flag = MID_march_east }'),
    ('is_NE_east_state', 'is_NE_east_warlord = yes'),
    ('is_NE_north_state', 'is_NE_north_warlord = yes'),
    ('is_NE_west_state', 'is_NE_west_warlord = yes'),
]
trig.append('# scope kraj: TEX albo KET zjednoczył Teksas (wtedy może go zaatakować każdy watażka)\nUSW_texas_unifier = {\n\tis_USW_texas_warlord = yes\n\tOR = {\n\t\tUSW_owns_texas = yes\n\t\thas_country_flag = USW_region_united\n\t}\n}')
trig.append('# scope stan, ROOT = watażka: stan leży w regionie ROOT\nUSA_state_in_root_region = {\n\tOR = {\n' + ''.join(
    f'\t\tAND = {{ {s} = yes ROOT = {{ {w} }} }}\n' for s, w in REGION_OF_ROOT) + '\t}\n}')

# autor 2026-10-21: to tylko wyjście awaryjne (wojna utknęła w pokoju); pary z własnymi decyzjami w USA_civil.txt są wyłączone
DE.cat('USA_region_war_category', 'Settling Old Scores', 'Not every warlord joined the war. Some sit quietly behind their borders, waiting for the others to bleed. When the proper channels for starting a war have all been used up, there is always the improper one.',
       'icon = GFX_decision_category_generic_crisis\nvisible = {\n\thas_global_flag = usa_civil_war_MOD\n\tis_USA_civil_war_warlord = yes\n\tNOT = { USA_at_war_with_warlord = yes }\n}')
DE.d('USA_region_war_category', 'USA_region_war', 'Attack [From.GetName]', f"""allowed = {{
	is_USA_civil_war_warlord = yes
}}
targets = {{ {' '.join(WARLORDS)} }}
target_root_trigger = {{
	# najpierw wojny ze scenariusza (USA_civil_war.103-.108, do ok. 21 dni), dopiero potem AI wybiera wojny regionalne
	has_global_flag = {{ flag = usa_civil_war_MOD days > 25 }}
	is_USA_civil_war_warlord = yes
	# awaryjnie: tylko gdy nie walczymy z żadnym watażką
	NOT = {{ USA_at_war_with_warlord = yes }}
}}
target_trigger = {{
	FROM = {{
		is_USA_civil_war_warlord = yes
		OR = {{
			any_owned_state = {{ USA_state_in_root_region = yes }}
			USW_texas_unifier = yes
			# autor 2026-10-21: Cascadia (wybrzeże) i Legion (góry) mogą się bić mimo różnych regionów
			AND = {{ original_tag = LEG ROOT = {{ original_tag = CAS }} }}
			AND = {{ original_tag = CAS ROOT = {{ original_tag = LEG }} }}
		}}
	}}
	# BBL i IRF to odnogi FED, nie biją się z nim; Chicago FED bierze przez FED_annex_CHG
	NOT = {{ AND = {{ original_tag = FED FROM = {{ OR = {{ original_tag = BBL original_tag = IRF original_tag = CHG }} }} }} }}
	NOT = {{ AND = {{ FROM = {{ original_tag = FED }} OR = {{ original_tag = BBL original_tag = IRF }} }} }}
	# Nowa Anglia ma własne inwazje (NE_invade_*, EUS_invade_new_england)
	NOT = {{ AND = {{ is_EUS_warlord = yes FROM = {{ is_NE_warlord = yes }} }} }}
	# WEE i DET: sojusz zrywa tylko nóż w plecy, Chicago przez *_invade_CHG
	NOT = {{
		AND = {{
			OR = {{ original_tag = WEE original_tag = DET }}
			FROM = {{ OR = {{ original_tag = WEE original_tag = DET original_tag = CHG }} }}
		}}
	}}
	# północ idzie na Południe dopiero po upadku WEE i DET (zwykle robi to EUS_invade_south)
	NOT = {{
		AND = {{
			is_EUS_north_warlord = yes
			FROM = {{
				OR = {{
					original_tag = CSA
					original_tag = FLO
					original_tag = NFR
					is_USA_south_newcomer = yes
				}}
			}}
			any_country = {{
				NOT = {{ tag = ROOT }}
				OR = {{ original_tag = WEE original_tag = DET }}
			}}
		}}
	}}
	# CSA na FED, WEE i DET ma własne decyzje (CSA_war_*), dostępne po zjednoczeniu Południa
	NOT = {{ AND = {{ original_tag = CSA FROM = {{ OR = {{ original_tag = FED original_tag = WEE original_tag = DET }} }} }} }}
	# CSA najpierw kończy Południe, potem północ (autor 2026-10-21: CSA atakowało CHG na starcie)
	NOT = {{
		AND = {{
			original_tag = CSA
			FROM = {{ is_EUS_north_warlord = yes }}
			any_country = {{
				OR = {{
					original_tag = NFR
					original_tag = FLO
					is_USA_south_newcomer = yes
				}}
			}}
		}}
	}}
}}
visible = {{
	NOT = {{ tag = FROM }}
	NOT = {{ has_war_with = FROM }}
	NOT = {{ is_in_faction_with = FROM }}
	NOT = {{ is_subject_of = FROM }}
	NOT = {{ FROM = {{ is_subject_of = ROOT }} }}
}}
available = {{
	NOT = {{ has_country_flag = USA_region_war_cooldown }}
}}
cost = 25
fire_only_once = no
complete_effect = {{
	set_country_flag = {{ flag = USA_region_war_cooldown days = 30 value = 1 }}
	FROM = {{
		every_owned_state = {{
			limit = {{
				OR = {{
					USA_state_in_root_region = yes
					AND = {{
						is_USW_texas_state = yes
						PREV = {{ USW_texas_unifier = yes }}
					}}
				}}
			}}
			add_claim_by = ROOT
		}}
	}}
	declare_war_on = {{
		target = FROM
		type = annex_everything
	}}
	FROM = {{ country_event = {{ id = USW.4 }} }}
}}
ai_will_do = {{
	base = 20
	modifier = {{
		factor = 0
		USA_at_war_with_warlord = yes
	}}
	modifier = {{
		factor = 3
		FROM = {{ num_of_controlled_states < 3 }}
	}}
	modifier = {{
		factor = 0.3 # Teksas daleko: tylko sąsiedzi chętnie
		FROM = {{ USW_texas_unifier = yes }}
		NOT = {{ is_neighbor_of = FROM }}
	}}
}}""", desc='[From.GetName] holds land in our region and refuses to pick a side, or has swallowed all of Texas and is getting ideas. Neutrality is a luxury for countries that still exist. Declare war on them, claim their part of the region and finish what the civil war started.', icon='GFX_decision_generic_military')

# ---------- MID: marsz na wschód ----------
DE.d('USW_category', 'MID_march_east', 'The Heartland Marches East', """visible = {
	original_tag = MID
	NOT = { has_country_flag = MID_march_east }
}
available = {
	custom_trigger_tooltip = {
		tooltip = USW_tt_owns_plains
		USW_owns_plains = yes
	}
}
cost = 25
fire_only_once = yes
complete_effect = {
	set_country_flag = MID_march_east
	custom_effect_tooltip = MID_march_east_tt
	hidden_effect = {
		every_state = {
			limit = {
				is_EUS_state = yes
				NOT = { is_owned_by = ROOT }
			}
			add_claim_by = ROOT
		}
	}
}
ai_will_do = { base = 100 }""", desc='The Great Plains were ours on the first day of the war, so there is nothing left to unite at home. The corn is planted, the silos are full and the road to Chicago, Detroit and Washington is flat all the way.', icon='GFX_decision_generic_nationalism')
DE.d('USW_category', 'MID_unite_east', 'From the Plains to the Atlantic', """highlight_states = {
	highlight_states_trigger = {
		OR = {
			is_EUS_state = yes
			is_USW_plains_state = yes
		}
	}
}
visible = {
	original_tag = MID
	has_country_flag = MID_march_east
	NOT = { has_country_flag = EUS_united }
}
available = {
	custom_trigger_tooltip = {
		tooltip = USW_tt_owns_plains
		USW_owns_plains = yes
	}
	custom_trigger_tooltip = {
		tooltip = EUS_tt_owns_region
		EUS_owns_region = yes
	}
}
cost = 50
fire_only_once = yes
complete_effect = {
	set_country_flag = EUS_united
	every_state = {
		limit = {
			OR = {
				is_EUS_state = yes
				is_USW_plains_state = yes
			}
		}
		add_core_of = ROOT
	}
	if = {
		limit = { NOT = { has_idea = USW_regional_power } NOT = { has_idea = USW_western_hegemon } }
		add_ideas = USW_regional_power
	}
	custom_effect_tooltip = EUS_claim_usa_tt
	hidden_effect = {
		every_state = {
			limit = {
				NOT = { is_owned_by = ROOT }
				OR = {
					is_core_of = USA
					OWNER = { is_USA_civil_war_warlord = yes }
				}
			}
			add_claim_by = ROOT
		}
		save_global_event_target_as = EAST_unifier
		news_event = { id = USA_civil_war.21 }
	}
}
ai_will_do = { base = 100 }""", desc='Own the Great Plains and the whole eastern region (highlighted) to rule the old heart of the Union from the corn fields to the Atlantic.', icon='GFX_decision_generic_form_nation')
loc.add('USW_tt_owns_plains', 'Owns every state of the §YGreat Plains§!')
loc.add('MID_march_east_tt', 'Gain §Yclaims§! on every state of the eastern region. The §YAttack§! decisions now also work against eastern warlords.')

EV.namespace('USW')
EV.ev('USW.1', '[USW_victor.GetName] Offers Terms', 'Our army is broken, our last towns are under siege and the radio has gone silent. [USW_victor.GetName] offers terms: lay down our arms, and our soldiers can go home. It is the end of [Root.GetName].', [
    # AI walczy w 90% (autor 2026-10-20: CAL dostawał to na starcie wojny); po kapitulacji poddaje się w 90%
    ('Surrender', 'event_target:USW_victor = { annex_country = { target = ROOT transfer_troops = yes } }', 'base = 10\nmodifier = {\n\tfactor = 9\n\thas_capitulated = yes\n}'),
    ('Fight to the last man', 'add_war_support = 0.1\nset_country_flag = { flag = USW_refused_terms days = 60 }', 'base = 90\nmodifier = {\n\tfactor = 0.11\n\thas_capitulated = yes\n}')], pic='GFX_report_event_generic_sign_treaty1')
EV.ev('USW.2', 'The West Is One', '[From.GetName] now controls everything from the Pacific coast to the Great Plains. The other warlords watch nervously. The second American civil war has a frontrunner.', [('Uh oh', '')], kind='news_event', pic='GFX_news_event_dv_usw_2')
EV.ev('USW.3', 'A New Power in the West', '[From.GetName] has united its home region. Its flag now flies over every town and every highway between its borders. The neighbours are already sharpening their knives.', [('Noted', '')], kind='news_event', pic='GFX_news_event_dv_usw_3')
EV.ev('USW.4', '[From.GetName] Declares War', 'We kept our heads down, our borders shut and our radio neutral. It did not help. [From.GetName] says the region needs one flag, and it has decided that the flag will not be ours.', [('Then we fight', 'add_war_support = 0.05')], pic='GFX_report_event_chinese_soldiers_running')

effects = '''# USA civil war (gen_usa.py): szablon poboru
USA_levy_template = {
	if = {
		limit = { NOT = { has_country_flag = USA_levy_template_made } }
		set_country_flag = USA_levy_template_made
		division_template = {
			name = "Regional Levy"
			regiments = {
				infantry = { x = 0 y = 0 }
				infantry = { x = 0 y = 1 }
				infantry = { x = 0 y = 2 }
				infantry = { x = 1 y = 0 }
				infantry = { x = 1 y = 1 }
				infantry = { x = 1 y = 2 }
			}
		}
	}
}
'''
onact = '''# USA civil war (gen_usa.py): rozbity watażka zachodu dostaje ofertę kapitulacji, żeby wojna nie stała w miejscu
on_actions = {
	on_weekly = {
		effect = {
			if = {
				limit = {
					has_global_flag = usa_civil_war_MOD
					is_USW_warlord = yes
					has_war = yes
					NOT = { has_country_flag = USW_refused_terms }
					OR = {
						has_capitulated = yes
						num_of_controlled_states < 2
					}
					any_enemy_country = {
						is_USA_civil_war_warlord = yes
						num_of_controlled_states > 2
					}
				}
				random_enemy_country = {
					limit = {
						is_USA_civil_war_warlord = yes
						num_of_controlled_states > 2
					}
					# FROM w evencie byłby ROOT (sam siebie anektował), więc zwycięzca przez event target
					save_event_target_as = USW_victor
					ROOT = { country_event = { id = USW.1 } }
				}
			}
		}
	}
}
'''

tree_head = '''# Zachód USA: wspólne drzewko watażków (generowane przez generatory/gen_usa.py)
focus_tree = {
	id = USW_west_warlord_tree
	country = {
		factor = 0
		modifier = {
			add = 20
			is_USW_warlord = yes
		}
	}
	default = no
	continuous_focus_position = { x = 50 y = 1000 }

'''
FO.check()
write_script(MOD + '/common/national_focus/USW_west_warlords.txt', tree_head + FO.text() + '\n}\n')
write_script(MOD + '/common/scripted_triggers/USW_civil_war_triggers.txt', '\n\n'.join(trig) + '\n')
write_script(MOD + '/common/ideas/USW.txt', ID.text('# Zachód USA (gen_usa.py)\n'))
write_script(MOD + '/common/decisions/categories/USA_recruitment_categories.txt', DE.cats_text('# USA civil war: pobór i zachód (gen_usa.py)\n'))
write_script(MOD + '/common/decisions/USA_recruitment_decisions.txt', DE.text('# USA civil war: pobór z regionów i zachód USA (generowane przez generatory/gen_usa.py)\n'))
write_script(MOD + '/common/scripted_effects/USA_recruitment_effects.txt', effects)
write_script(MOD + '/common/on_actions/USW_on_actions.txt', onact)
write_script(MOD + '/events/USW_events.txt', EV.text('# Zachód USA (gen_usa.py)\n'))
loc.write(MOD + '/localisation/english/USW_l_english.yml')
print(len(STATES), 'stanów poboru,', len(FO.F), 'fokusów')
