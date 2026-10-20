# Drzewka frakcji polskiej wojny domowej (WSC PLA ZUL PKP BOR DBL)
# python -I gen_polcw.py <folder moda>
# Wynik: common/national_focus/POL_cw_<TAG>.txt, common/ideas/POL_cw_trees.txt,
#        localisation/english/POL_cw_trees_focus_l_english.yml
import sys
MOD = sys.argv[1]

def fac(btype, n):
    return f'''every_owned_state = {{
			limit = {{
				is_core_of = ROOT
				is_fully_controlled_by = ROOT
				free_building_slots = {{
					building = {btype}
					size > 0
					include_locked = yes
				}}
			}}
			random_select_amount = {n}
			add_extra_state_shared_building_slots = 1
			add_building_construction = {{
				type = {btype}
				level = 1
				instant_build = yes
			}}
		}}'''

def capfac(btype, n=1):
    return f'''capital_scope = {{
			add_extra_state_shared_building_slots = {n}
			add_building_construction = {{
				type = {btype}
				level = {n}
				instant_build = yes
			}}
		}}'''

def infra(n):
    return f'''every_owned_state = {{
			limit = {{
				is_core_of = ROOT
				is_fully_controlled_by = ROOT
				free_building_slots = {{
					building = infrastructure
					size > 0
				}}
			}}
			random_select_amount = {n}
			add_building_construction = {{
				type = infrastructure
				level = 1
				instant_build = yes
			}}
		}}'''

def tech(name, bonus, uses, *cats):
    c = '\n'.join(f'\t\t\tcategory = {x}' for x in cats)
    return f'''add_tech_bonus = {{
			name = {name}
			bonus = {bonus}
			uses = {uses}
{c}
		}}'''

def eq(t, n):
    return f'''add_equipment_to_stockpile = {{
			type = {t}
			amount = {n}
		}}'''

def mastery(n):
    return f'''add_mastery = {{
			amount = {n}
			folder = land
		}}'''

def daily_mastery(a, d, name):
    return f'''add_daily_mastery = {{
			amount = {a}
			days = {d}
			name = {name}
			folder = land
		}}'''

def timed(idea, days):
    return f'add_timed_idea = {{ idea = {idea} days = {days} }}'

def opinion(tag, mod='medium_increase'):
    # obie strony lubią się bardziej
    return f'''if = {{
			limit = {{ country_exists = {tag} }}
			add_opinion_modifier = {{ target = {tag} modifier = {mod} }}
			{tag} = {{ add_opinion_modifier = {{ target = ROOT modifier = {mod} }} }}
		}}'''

# rdzenie na wszystkich polskich stanach, które już posiadamy
CORES = '''custom_effect_tooltip = POL_cw_cores_tt
		hidden_effect = {
			every_owned_state = {
				limit = {
					NOT = { is_core_of = ROOT }
					OR = {
						is_core_of = POL
						is_core_of = WSC
						is_core_of = PLA
						is_core_of = ZUL
						is_core_of = PKP
						is_core_of = BOR
						is_core_of = DBL
					}
				}
				add_core_of = ROOT
			}
		}'''

def rail(a, b):
    return f'build_railway = {{ level = 1 start_state = {a} target_state = {b} }}'

WAR_AV = 'POL_cw_fighting = yes'
WIN_AV = 'POL_cw_winner = yes'

F = {}      # tag -> lista fokusów
IDEAS = []  # (id, picture, modifier text, name, desc)
LOC = []    # dodatkowe klucze (tooltipy)

def idea(id, pic, mod, name, desc):
    IDEAS.append((id, pic, mod, name, desc))

def tt(key, text):
    LOC.append((key, text))

def f(T, id, icon, x, y, pre=(), avail='', cost=5, filt='FOCUS_FILTER_POLITICAL', reward='', ai='base = 10', name='', desc=''):
    F.setdefault(T, []).append(dict(id=id, icon=icon, x=x, y=y, pre=pre, avail=avail, cost=cost, filt=filt, reward=reward, ai=ai, name=name, desc=desc))

# wspólny kształt gałęzi
WAR_POS = [(2,0), (1,1), (3,1), (2,2), (1,3), (3,3), (2,4), (1,5), (3,5), (2,6)]
DIP_POS = [(9,0), (8,1), (10,1), (8,2), (10,2), (8,3), (10,3), (8,4), (10,4), (9,5)]
ECO_POS = [(14,0), (13,1), (15,1), (14,2), (14,3)]
MIL_POS = [(18,0), (17,1), (19,1), (18,2), (18,3)]

def war_pre(i, ids):
    return {0: [], 1: [[ids[0]]], 2: [[ids[0]]], 3: [[ids[1], ids[2]]], 4: [[ids[3]]], 5: [[ids[3]]],
            6: [[ids[4]], [ids[5]]], 7: [[ids[6]]], 8: [[ids[6]]], 9: [[ids[7], ids[8]]]}[i]

def dip_pre(i, ids):
    return {0: [], 1: [[ids[0]]], 2: [[ids[0]]], 3: [[ids[1]]], 4: [[ids[2]]], 5: [[ids[3]]],
            6: [[ids[4]]], 7: [[ids[5]]], 8: [[ids[6]]], 9: [[ids[7]], [ids[8]]]}[i]

def small_pre(i, ids):
    return {0: [], 1: [[ids[0]]], 2: [[ids[0]]], 3: [[ids[1]], [ids[2]]], 4: [[ids[3]]]}[i]

def branch(T, items, pos, prefn, avail, cost, filt_default):
    ids = [it[0] for it in items]
    for i, it in enumerate(items):
        id, icon, reward, name, desc = it[:5]
        extra = it[5] if len(it) > 5 else {}
        av = avail + ('\n\t\t\t' + extra['avail'] if 'avail' in extra else '')
        f(T, id, icon, pos[i][0], pos[i][1], pre=prefn(i, ids), avail=av, cost=extra.get('cost', cost),
          filt=extra.get('filt', filt_default), reward=reward, ai=extra.get('ai', 'base = 10'), name=name, desc=desc)

# ======================================================================
# Wspólne nagrody gałęzi wojennej (różne nazwy i opisy dla każdej frakcji)
def war_rewards(T):
    return [
        f'army_experience = 10\n\t\tadd_war_support = 0.05',
        eq('infantry_equipment', 1000),
        f'add_manpower = 15000\n\t\tadd_stability = 0.03',
        f'{timed(T + "_cw_spirit", 180)}',
        tech(T + '_cw_w5', 0.5, 1, 'infantry_weapons') + '\n\t\t' + eq('infantry_equipment', 500),
        eq('support_equipment', 150) + '\n\t\t' + eq('artillery_equipment', 36),
        mastery(50) + '\n\t\tarmy_experience = 15',
        f'add_manpower = 20000\n\t\tadd_war_support = 0.05',
        tech(T + '_cw_w9', 0.5, 1, 'artillery', 'support_tech') + '\n\t\tarmy_experience = 15',
        f'{timed(T + "_cw_last_push", 120)}\n\t\tadd_war_support = 0.1\n\t\t' + eq('infantry_equipment', 1000),
    ]

WAR_ICONS = ['GFX_goal_generic_major_war', 'GFX_goal_generic_small_arms', 'GFX_goal_generic_allies_build_infantry',
             'GFX_goal_generic_propaganda', 'GFX_goal_generic_army_doctrines', 'GFX_goal_generic_army_artillery',
             'GFX_focus_generic_combined_arms', 'GFX_goal_generic_occupy_states_ongoing_war', 'GFX_focus_generic_army_attack',
             'GFX_goal_generic_territory_or_war']
WAR_FILT = ['FOCUS_FILTER_WAR_SUPPORT', 'FOCUS_FILTER_ARMY_XP', 'FOCUS_FILTER_MANPOWER', 'FOCUS_FILTER_WAR_SUPPORT',
            'FOCUS_FILTER_RESEARCH', 'FOCUS_FILTER_ARMY_XP', 'FOCUS_FILTER_ARMY_XP', 'FOCUS_FILTER_MANPOWER',
            'FOCUS_FILTER_RESEARCH', 'FOCUS_FILTER_WAR_SUPPORT']

def war_branch(T, texts):
    # texts: lista 10 (id_suffix, name, desc)
    rw = war_rewards(T)
    items = []
    for i, (suf, name, desc) in enumerate(texts):
        items.append((f'{T}_cw_{suf}', WAR_ICONS[i], rw[i], name, desc, {'filt': WAR_FILT[i]}))
    branch(T, items, WAR_POS, war_pre, WAR_AV, 3, 'FOCUS_FILTER_WAR_SUPPORT')

def eco_branch(T, texts, idea_id):
    rw = [
        capfac('industrial_complex', 1) + '\n\t\t' + infra(2),
        fac('industrial_complex', 2),
        fac('arms_factory', 2),
        tech(T + '_eco_e4', 0.5, 2, 'industry', 'construction_tech'),
        f'add_ideas = {idea_id}\n\t\t' + fac('industrial_complex', 1),
    ]
    icons = ['GFX_focus_generic_economic_recovery', 'GFX_goal_generic_construct_civ_factory', 'GFX_goal_generic_construct_mil_factory',
             'GFX_focus_generic_industrial_experts', 'GFX_goal_generic_production']
    filt = ['FOCUS_FILTER_INDUSTRY', 'FOCUS_FILTER_INDUSTRY', 'FOCUS_FILTER_INDUSTRY', 'FOCUS_FILTER_RESEARCH', 'FOCUS_FILTER_INDUSTRY']
    items = [(f'{T}_eco_{suf}', icons[i], rw[i], name, desc, {'filt': filt[i]}) for i, (suf, name, desc) in enumerate(texts)]
    branch(T, items, ECO_POS, small_pre, WIN_AV, 5, 'FOCUS_FILTER_INDUSTRY')

def mil_branch(T, texts, idea_id):
    rw = [
        'army_experience = 25\n\t\tadd_war_support = 0.03',
        tech(T + '_mil_m2', 0.5, 2, 'infantry_weapons', 'infantry_tech'),
        mastery(75),
        tech(T + '_mil_m4', 0.5, 2, 'artillery', 'armor'),
        f'add_ideas = {idea_id}\n\t\tarmy_experience = 20',
    ]
    icons = ['GFX_goal_generic_army_doctrines', 'GFX_goal_generic_small_arms', 'GFX_goal_generic_army_tanks',
             'GFX_goal_generic_army_tanks', 'GFX_goal_generic_defence']
    filt = ['FOCUS_FILTER_ARMY_XP', 'FOCUS_FILTER_RESEARCH', 'FOCUS_FILTER_ARMY_XP', 'FOCUS_FILTER_RESEARCH', 'FOCUS_FILTER_ARMY_XP']
    items = [(f'{T}_mil_{suf}', icons[i], rw[i], name, desc, {'filt': filt[i]}) for i, (suf, name, desc) in enumerate(texts)]
    branch(T, items, MIL_POS, small_pre, WIN_AV, 5, 'FOCUS_FILTER_ARMY_XP')

def war_ideas(T, n1, d1, n2, d2):
    idea(T + '_cw_spirit', 'generic_morale_bonus',
         'offence = 0.08\n\t\t\t\tdefence = 0.05\n\t\t\t\tarmy_org_factor = 0.05', n1, d1)
    idea(T + '_cw_last_push', 'generic_infantry_bonus',
         'offence = 0.12\n\t\t\t\tbreakthrough_factor = 0.10\n\t\t\t\tarmy_speed_factor = 0.10', n2, d2)

# ======================================================================
# WSC: War Slop City (Warszawa)
# ======================================================================
T = 'WSC'
war_branch(T, [
    ('content_war', 'The Content War', 'War Slop City does not fight for Poland. It fights for engagement. Every offensive is filmed vertically, captioned in Comic Sans and posted before the shooting stops. The generals check the view count before they check the casualty lists.'),
    ('slop_rifles', 'Rifles From the Slop Pile', 'Somewhere under the Palace of Culture there is a warehouse full of rifles that nobody has counted since the communists left. The quartermasters counted them today. They lost count twice, but the guns are real.'),
    ('mobilise_the_followers', 'Mobilise the Followers', 'Every follower of the official War Slop City account received a push notification: report to the nearest tram depot with warm socks. Ninety thousand people liked the post. Fifteen thousand actually came.'),
    ('algorithm_says_attack', 'The Algorithm Says Attack', 'The high command no longer argues about strategy. They type the situation into a chatbot, it answers "attack, but make it aesthetic", and the tanks roll out. Morale has never been higher.'),
    ('ai_generated_doctrine', 'AI-Generated Doctrine', 'The new field manual has 400 pages, six fingers on every hand in the illustrations and a chapter about a battle that never happened. Surprisingly, the infantry tactics in it actually work.'),
    ('praga_artillery', 'The Praga Batteries', 'The artillery of Praga district is old, loud and parked between two kebab stands. It has never missed a target it could see. The kebab stands have never closed.'),
    ('slop_blitz', 'Slop Blitz', 'Officers studied every war movie on the hard drive of a captured gaming laptop. The result is a doctrine of fast attacks, dramatic music and no retreat, because the retreat scene was cut in the director\'s version.'),
    ('second_wave_of_reposts', 'The Second Wave of Reposts', 'The first mobilisation post went viral. The repost went even more viral. Now there are volunteers from Pruszków, Legionowo and one confused tourist from Norway who thought it was a festival.'),
    ('drone_footage_meta', 'Drone Footage Meta', 'Cheap drones from the electronics market on Wolumen now spot every enemy trench. Half of them also stream the footage live with lo-fi beats. The enemy watches it too, but too late.'),
    ('the_final_upload', 'The Final Upload', 'The last push is coming. The editors are ready, the thumbnails are ready and the soldiers were promised that this time the war will finally go viral for good. Warsaw holds its breath. Then it presses "publish".'),
])
war_ideas(T, 'Viral Warfare', 'Every battle of War Slop City is a content opportunity. Soldiers fight harder when they know their grandma will see it on Facebook.',
          'The Final Upload', 'One last push, one last edit, one last thumbnail with a shocked face.')

idea('WSC_central_ministries', 'generic_political_support',
     'political_power_gain = 0.10\n\t\t\t\tstability_factor = 0.05', 'Central Ministries',
     'Every ministry is back in Warsaw. The paperwork from Radom, Łódź and the Masurian lakes now travels to one building, gets stamped once and gets lost only once.')
idea('WSC_central_ministries_2', 'generic_political_support',
     'political_power_gain = 0.15\n\t\t\t\tstability_factor = 0.08\n\t\t\t\tproduction_speed_buildings_factor = 0.05', 'Warsaw Rules Again',
     'Poland has one capital, one government and one Wi-Fi password. The password is written on a sticky note in the Sejm, but it is the same password for everyone.')
dip = [
    ('WSC_dip_clear_the_rubble', 'GFX_focus_generic_economic_recovery', 'add_stability = 0.05\n\t\tadd_political_power = 50', 'Clear the Rubble',
     'The war is over and Warsaw looks like Warsaw always looks after a war. The good news is that the city has a lot of practice with this. The bad news is that the slop still has not been cleaned from the Vistula boulevards.'),
    ('WSC_dip_capital_returns', 'GFX_goal_generic_national_unity',
     'if = {\n\t\t\tlimit = { 10 = { is_owned_by = ROOT } }\n\t\t\tset_capital = { state = 10 }\n\t\t\t10 = {\n\t\t\t\tadd_building_construction = { type = infrastructure level = 1 instant_build = yes }\n\t\t\t}\n\t\t}\n\t\tadd_political_power = 50',
     'All Roads Lead to Warsaw',
     'Every faction of the civil war had its own capital in its own field. That is over. From today all government buildings, all ministries and all angry citizens with complaints are going back to Warsaw.'),
    ('WSC_dip_call_bialystok', 'GFX_goal_generic_trade', opinion('ORI') + '\n\t\tadd_political_power = 25', 'A Call to Białystok',
     'War Slop City called Oritopia on a landline, because Oritopia still does not trust anything that connects to the internet. The conversation was warm, long and mostly about how bad Dejvonia is.', {'avail': 'country_exists = ORI'}),
    ('WSC_dip_central_ministries', 'GFX_goal_generic_political_pressure', 'add_ideas = WSC_central_ministries', 'Central Ministries',
     'Five governments, five ministries of defence, five ministers of culture who all hate each other. They are now merged into one ministry each. The losers keep their desks, but in the basement.'),
    ('WSC_dip_common_enemy', 'GFX_goal_generic_dangerous_deal', opinion('ORI', 'large_increase') + '\n\t\tadd_war_support = 0.05', 'A Common Enemy',
     'In the north an emperor counts his legions and looks at the map of Poland like a pizza menu. Warsaw and Białystok have very little in common, but they both like being independent more than they like Latin.', {'avail': 'country_exists = ORI'}),
    ('WSC_dip_dismantle_warlords', 'GFX_goal_generic_forceful_treaty', CORES + '\n\t\tadd_stability = 0.05', 'Dismantle the Warlords',
     'Former field commanders of the civil war still run their villages like small kingdoms, with their own taxes and their own anthems. They were invited to Warsaw for a gala dinner. The dinner is still going on, and nobody is allowed to leave.'),
    ('WSC_dip_officer_exchange', 'GFX_focus_generic_military_mission', 'army_experience = 20\n\t\tif = {\n\t\t\tlimit = { country_exists = ORI }\n\t\t\tORI = { army_experience = 10 }\n\t\t}', 'Officer Exchange With Oritopia',
     'Warsaw officers went to Białystok to learn how to defend a city with no budget. Oritopian officers came to Warsaw to learn how to look confident on camera. Both sides learned something.', {'avail': 'country_exists = ORI'}),
    ('WSC_dip_warsaw_rebuilt', 'GFX_goal_generic_construct_civ_factory', capfac('industrial_complex', 2) + '\n\t\tadd_stability = 0.05', 'Warsaw Rebuilt',
     'The cranes are back above the city. New office towers grow next to the old ones, each one with a coffee shop on the ground floor and an empty office above it. It is the most Warsaw thing that ever happened, again.'),
    ('WSC_dip_join_the_front', 'GFX_goal_generic_major_alliance',
     'custom_effect_tooltip = WSC_dip_join_the_front_tt\n\t\thidden_effect = {\n\t\t\tset_country_flag = POL_cw_asked_ORI\n\t\t\tORI = { country_event = { id = POL_cw_tree.1 days = 1 } }\n\t\t}',
     'Join the Anti-Dejvonia Front',
     'The letter is ready. It says that War Slop City wants to stand with Oritopia against the emperor, that Warsaw brings soldiers, factories and a really good social media team. It also says please. Twice.',
     {'avail': 'ORI = { is_faction_leader = yes }\n\t\t\tNOT = { is_in_faction = yes }\n\t\t\tNOT = { has_war_with = ORI }', 'ai': 'base = 50'}),
    ('WSC_dip_one_capital', 'GFX_goal_generic_neutrality_focus',
     'swap_ideas = {\n\t\t\tremove_idea = WSC_central_ministries\n\t\t\tadd_idea = WSC_central_ministries_2\n\t\t}\n\t\tadd_political_power = 100',
     'One Capital, One Poland',
     'Historians will one day write that the civil war ended not with the last battle, but with the first meeting where every ministry showed up on time. In Warsaw. In the same building. Nobody cried, but several people almost did.'),
]
branch(T, dip, DIP_POS, dip_pre, WIN_AV, 5, 'FOCUS_FILTER_POLITICAL')
tt('WSC_dip_join_the_front_tt', '§YOritopia§! receives a request: §YWar Slop City§! wants to join its faction.')
eco_branch(T, [
    ('reopen_the_offices', 'Reopen the Offices', 'The glass towers of the business district were used as sniper nests during the war. They are offices again. The coworking spaces kept the bullet holes as "industrial design".'),
    ('startup_subsidies', 'Startup Subsidies', 'Every young Varsovian with a MacBook and an idea for an app gets a subsidy. Most of the apps deliver food. Some of them deliver food to factories, which counts as industry.'),
    ('zeran_arms_works', 'Żerań Arms Works', 'The old car factory in Żerań builds weapons again. The rifles are heavier than they should be and come in only one colour, but they come in thousands.'),
    ('engineers_from_the_polytechnic', 'Engineers From the Polytechnic', 'The Warsaw University of Technology was closed during the war. The students used the time to build three tanks and a coffee machine. The coffee machine is classified.'),
    ('capital_of_slop', 'Capital of Slop', 'Warsaw makes money the way it always did: by being the place where everything happens and nothing is cheap. The economy runs on rent, overpriced lattes and pure confidence.'),
], 'WSC_eco_idea')
idea('WSC_eco_idea', 'generic_production_bonus', 'production_speed_buildings_factor = 0.10\n\t\t\t\tconsumer_goods_factor = -0.03',
     'Capital of Slop', 'Every company in Poland wants an office in Warsaw. Rent is insane, but the economy grows anyway.')
mil_branch(T, [
    ('one_army', 'One Army for Warsaw', 'The militias of the civil war get new uniforms, the same rank system and a group chat with only the generals. It is the first time in years that the army has one chain of command and one meme channel.'),
    ('standard_rifle', 'The Standard Rifle', 'Five factions, eleven kinds of rifles, ammunition that fits three of them. The new standard rifle fits everything, including in a backpack next to a laptop.'),
    ('lessons_of_the_civil_war', 'Lessons of the Civil War', 'Every officer must write an essay about what went wrong in the civil war. The essays were collected, read by an AI and turned into a doctrine. It is very confident.'),
    ('armoured_trams', 'Armoured Trams', 'During the war the best armoured vehicle in Warsaw was a tram with steel plates welded on. The army made it official. Line 17 now has a turret.'),
    ('guardians_of_the_capital', 'Guardians of the Capital', 'Warsaw was burned, rebuilt, burned again and rebuilt again. It does not plan to burn a third time. The garrison is now the best trained army in Poland, or at least the best dressed.'),
], 'WSC_mil_idea')
idea('WSC_mil_idea', 'generic_infantry_bonus', 'army_org_factor = 0.05\n\t\t\t\tdefence = 0.05\n\t\t\t\texperience_gain_army = 0.05',
     'Guardians of the Capital', 'The Warsaw garrison trains every day and posts about it every evening.')

# ======================================================================
# PLA: Plantas
# ======================================================================
T = 'PLA'
war_branch(T, [
    ('grow_an_army', 'Grow an Army', 'Plantas believes that everything can be grown with enough water, sunlight and patience. The war does not have patience, so Plantas skipped to the fertiliser.'),
    ('rifles_from_the_greenhouse', 'Rifles From the Greenhouse', 'The biggest greenhouse in central Poland was hiding more than tomatoes. Under the tomato beds there were crates of rifles, still smelling of compost. Nobody asks who planted them.'),
    ('call_the_gardeners', 'Call the Gardeners', 'Every allotment owner in Łódź got a letter: the motherland needs you, bring your own shovel. The old men of the allotment gardens are the toughest soldiers in Poland. They have fought over fences for forty years.'),
    ('photosynthesis_of_morale', 'Photosynthesis of Morale', 'The soldiers of Plantas are told that every sunny day makes them stronger. Meteorologists are now officers of the general staff. The weather in Poland is the main threat to the war effort.'),
    ('pruning_doctrine', 'The Pruning Doctrine', 'A healthy plant needs pruning. A healthy front line too. Officers cut the weak branches of the army, reorganise the brigades and graft the best regiments onto the worst ones.'),
    ('mortar_and_pestle', 'Mortar and Pestle', 'Plantas has more mortars than artillery, because mortars are easier to hide in a flower shop. They are also easier to explain to the neighbours.'),
    ('creeping_vine_offensive', 'The Creeping Vine Offensive', 'Plantas does not break through. It grows through. Slowly, from every direction, into every gap, until the enemy wakes up surrounded by the army and some very aggressive ivy.'),
    ('volunteers_from_the_allotments', 'Volunteers From the Allotments', 'The second wave of gardeners is younger, angrier and better equipped. They bring their own wheelbarrows. Each wheelbarrow carries ammunition, sandwiches and a thermos of something that is not tea.'),
    ('compost_artillery', 'Compost Artillery', 'Engineers of Plantas found out that compost heaps hide heat signatures. The artillery now hides inside them. It smells horrible, but the enemy reconnaissance drones never find it.'),
    ('harvest_season', 'Harvest Season', 'All that was planted will now be harvested. The final offensive of Plantas begins in the fields, and it will not stop until the last enemy is turned into fertiliser. Metaphorically. Mostly.'),
])
war_ideas(T, 'Green Fury', 'The army of Plantas grows a little every day. Nobody knows how. Nobody wants to look at the soil too closely.',
          'Harvest Season', 'Everything planted in this war is ready to be cut down.')
idea('PLA_eu_paperwork', 'generic_political_support',
     'political_power_gain = 0.05\n\t\t\t\tstability_factor = 0.05\n\t\t\t\tresearch_speed_factor = 0.03', 'European Paperwork',
     'Plantas now fills out every form in three copies, in two languages, with the correct EU logo in the corner. It is slow, but for the first time anybody in Brussels reads it.')
dip = [
    ('PLA_dip_brussels_hotline', 'GFX_focus_generic_the_council_of_europe', 'add_political_power = 50\n\t\t' + opinion('BEL'), 'The Brussels Hotline',
     'There is now a red telephone in the Plantas government office. It connects directly to Euro HQ. So far Euro HQ picked up once and asked if this was the right number for the cafeteria.'),
    ('PLA_dip_eu_funds', 'GFX_goal_generic_construct_civ_factory', fac('industrial_complex', 1) + '\n\t\tadd_political_power = -25', 'Apply for EU Funds',
     'The application has 312 pages and must be submitted in the correct font. The ministry hired six consultants to write it. The consultants cost more than the funds, but at least there is a new factory with a blue sign.'),
    ('PLA_dip_embassy_aurelistan', 'GFX_goal_generic_trade', opinion('EUR'), 'Embassy in Aurelistan',
     'Plantas opens an embassy in Aurelistan. The ambassador was chosen because he speaks good English and has never been involved in any scandal involving Króliś. The second condition was harder.', {'avail': 'country_exists = EUR'}),
    ('PLA_dip_european_standards', 'GFX_goal_generic_political_pressure', 'add_ideas = PLA_eu_paperwork', 'European Standards',
     'Every Plantas office must now follow European standards. The cucumbers must be straight, the bananas must be curved and the soldiers must fill out a form before they shoot.'),
    ('PLA_dip_embassy_euro_hq', 'GFX_focus_generic_monetary_union', opinion('BEL', 'large_increase'), 'Embassy at Euro HQ',
     'The new Plantas embassy at Euro HQ is a small office with a big potted plant. The plant is the most popular diplomat in the building. Delegations from other countries come to water it.', {'avail': 'country_exists = BEL'}),
    ('PLA_dip_erasmus_for_soldiers', 'GFX_focus_generic_education', 'army_experience = 20\n\t\t' + tech('PLA_dip_erasmus', 0.5, 1, 'infantry_tech'), 'Erasmus for Soldiers',
     'Young officers of Plantas go abroad on exchange to European military academies. They come back with new tactics, new friends and a deep, lasting love for Belgian beer.'),
    ('PLA_dip_ask_for_protection', 'GFX_goal_generic_defence',
     'if = {\n\t\t\tlimit = { country_exists = EUR }\n\t\t\tgive_military_access = EUR\n\t\t}\n\t\tif = {\n\t\t\tlimit = { country_exists = BEL }\n\t\t\tgive_military_access = BEL\n\t\t}\n\t\tadd_war_support = 0.05',
     'Open the Border for Europe', 'European troops may now pass through Plantas whenever they want. The locals are not sure if it is an alliance or an occupation with better catering, but the sandwiches are very good.'),
    ('PLA_dip_cohesion_funds', 'GFX_goal_generic_construct_infrastructure', infra(3) + '\n\t\tadd_stability = 0.05', 'Cohesion Funds',
     'New roads, new bike lanes, new blue signs that say the road was paid for by the European Union. The road leads to a field. The field also has a sign.'),
    ('PLA_dip_accession_talks', 'GFX_focus_generic_little_entente', 'add_political_power = 75\n\t\t' + opinion('EUR') + '\n\t\t' + opinion('BEL'), 'Accession Talks',
     'The talks about joining the Union start in a conference room in Brussels with bad air conditioning. Plantas brought cookies. Aurelistan brought a lawyer. Euro HQ brought a 2000-page document called "Chapter One".'),
    ('PLA_dip_join_the_union', 'GFX_goal_generic_major_alliance',
     'custom_effect_tooltip = PLA_dip_join_the_union_tt\n\t\thidden_effect = { country_event = { id = POL_cw_tree.6 days = 1 } }',
     'Join the Union',
     'The day has come. Plantas will become part of Europe. The only question left is under whose flag, exactly: the warriors of Aurelistan or the bureaucrats of Euro HQ. Both sent flowers. Both sent contracts.',
     {'avail': 'OR = {\n\t\t\t\tcountry_exists = EUR\n\t\t\t\tcountry_exists = BEL\n\t\t\t}\n\t\t\tis_subject = no', 'ai': 'base = 50'}),
]
branch(T, dip, DIP_POS, dip_pre, WIN_AV, 5, 'FOCUS_FILTER_POLITICAL')
tt('PLA_dip_join_the_union_tt', '§YPlantas§! chooses who it will join: §YAurelistan§! or §YEuro HQ§!. The chosen country becomes our §Yoverlord§!.')
eco_branch(T, [
    ('replant_the_fields', 'Replant the Fields', 'The fields of central Poland were dug up by trenches and craters. Plantas plants them again. Some of the craters are now very successful ponds.'),
    ('greenhouse_industry', 'Greenhouse Industry', 'The greenhouses that hid rifles during the war now grow vegetables for half of Europe. They also grow factories, which is a sentence that confused every EU inspector.'),
    ('fertiliser_and_munitions', 'Fertiliser and Munitions', 'Fertiliser and explosives are made in very similar factories. Plantas did not invent this fact, but it is very proud of it.'),
    ('agricultural_university', 'The Agricultural University', 'The professors of agriculture are the most respected people in Plantas. They now also teach industrial chemistry, construction and, after a short course, tank maintenance.'),
    ('green_economy', 'The Green Economy', 'Plantas runs on plants: plants for food, plants for factories and a lot of potted plants in every office. The European Union gave it an award. The award is also a plant.'),
], 'PLA_eco_idea')
idea('PLA_eco_idea', 'generic_production_bonus', 'production_speed_industrial_complex_factor = 0.10\n\t\t\t\tstability_factor = 0.03',
     'The Green Economy', 'Everything grows in Plantas, including the GDP.')
mil_branch(T, [
    ('gardeners_militia', 'From Gardeners to Soldiers', 'The allotment veterans of the civil war become the core of the new army. They are slow, stubborn and refuse to leave any position they dug themselves. Perfect soldiers.'),
    ('european_rifles', 'European Rifles', 'The new standard rifle of Plantas is built to European norms. It comes with a manual in 24 languages and a sticker that says it is recyclable.'),
    ('nato_manuals', 'Western Manuals', 'Plantas officers read Western military manuals at night, with a highlighter. The most highlighted sentence: "do not attack in the rain". It rains in Poland a lot.'),
    ('tractor_tanks', 'Tractor Tanks', 'The best tank of the civil war was an Ursus tractor with steel plates and a machine gun. The engineers improved the design. It is still a tractor, but it is a very angry tractor.'),
    ('rooted_defence', 'Rooted Defence', 'A tree does not move when the storm comes. Neither does the army of Plantas. The new doctrine is simple: dig in, grow roots and wait for the enemy to get tired.'),
], 'PLA_mil_idea')
idea('PLA_mil_idea', 'generic_infantry_bonus', 'defence = 0.08\n\t\t\t\tmax_dig_in_factor = 0.15\n\t\t\t\tarmy_org_factor = 0.03',
     'Rooted Defence', 'The soldiers of Plantas are very hard to move. Even for their own officers.')

# ======================================================================
# ZUL: Zule
# ======================================================================
T = 'ZUL'
war_branch(T, [
    ('war_of_the_benches', 'War of the Benches', 'Every bench in the park was a fortress of the Zule long before the civil war. Now the benches are official military positions. The pigeons have been mobilised as scouts.'),
    ('bottles_into_bullets', 'Bottles Into Bullets', 'The deposit system finally paid off. Every returned bottle in the Masurian towns now buys a box of ammunition at the local Żabka. The front has never been so well supplied, or so well recycled.'),
    ('everyone_from_the_bench', 'Everyone From the Bench', 'The recruitment officers walked around every park, every bus stop and every staircase in the region. They found more soldiers than expected. Some of them were already sitting there since 2009.'),
    ('liquid_courage', 'Liquid Courage', 'Morale is rationed in small bottles, distributed every morning at the field kitchen. The soldiers of Zule fear nothing. They also remember nothing, which helps with trauma.'),
    ('alley_tactics', 'Alley Tactics', 'Nobody knows the back alleys, the dark staircases and the shortcut behind the Biedronka better than the Zule. The doctrine of alley warfare is now taught in every unit.'),
    ('cheap_artillery', 'Cheap Artillery', 'The artillery of Zule was bought for the price of three cases of beer from a man in Ełk who asked no questions. It fires. It fires at least sometimes.'),
    ('the_great_stagger', 'The Great Stagger', 'The enemy cannot predict the movements of Zule troops because the Zule troops cannot predict them either. The great stagger forward is the most chaotic offensive in the history of Masuria.'),
    ('the_hangover_reserves', 'The Hangover Reserves', 'The reserves woke up late, but they woke up angry. Thousands of them are marching to the front with sunglasses, a lot of water and a deep hatred for loud noises.'),
    ('scrap_metal_tech', 'Scrap Metal Technology', 'The Zule have always known how to turn scrap metal into money. Now they turn it into weapons. The process is the same, only the buyer is different.'),
    ('last_round', 'The Last Round', 'The bartender rang the bell. The last round is on the house. After that, the Zule go to war for real, one more time, and this time nobody goes home before the enemy does.'),
])
war_ideas(T, 'Bench Warriors', 'The Zule do not retreat. They just sit down for a moment and then attack again.',
          'The Last Round', 'One more round and then we take Poland.')
idea('ZUL_purges', 'generic_secret_police',
     'stability_factor = -0.05\n\t\t\t\tpolitical_power_gain = 0.15\n\t\t\t\twar_support_factor = 0.05', 'The Great Purge of the Straż Miejska',
     'The city guard handed out fines to the Zule for twenty years: for sitting on benches, for drinking in the park, for sleeping in the bus shelter. Now it is the Zule who hand out the fines. And the fines are very creative.')
idea('ZUL_purges_done', 'generic_secret_police',
     'stability_factor = 0.05\n\t\t\t\tpolitical_power_gain = 0.10\n\t\t\t\twar_support_factor = 0.05', 'A Country Without Fines',
     'There is no city guard anymore. No speed cameras, no parking wardens, no tickets for public drinking. The parks are full. The benches are full. The state is happy.')
dip = [
    ('ZUL_dip_new_order', 'GFX_goal_generic_political_pressure', 'add_political_power = 50\n\t\tadd_stability = 0.03', 'The New Order of the Bench',
     'The Zule won the civil war. Nobody expected it, least of all the Zule. The first meeting of the new government took place on the bench in front of the liquor store, as tradition requires.'),
    ('ZUL_dip_list_of_enemies', 'GFX_goal_generic_propaganda', 'add_political_power = 75\n\t\tadd_war_support = 0.05', 'The List of Enemies',
     'The government wrote down every enemy of the state on the back of a receipt. The receipt is very long. At the top of the list, underlined three times: the city guard.'),
    ('ZUL_dip_letter_to_the_emperor', 'GFX_goal_generic_trade', opinion('DEJ'), 'A Letter to the Emperor',
     'The letter to Emperor Dejv was written on the nicest paper in Masuria and sealed with a bottle cap. In it the Zule praise his empire, his legions and his excellent taste in pompous titles.', {'avail': 'country_exists = DEJ'}),
    ('ZUL_dip_purge_the_straz', 'GFX_goal_generic_forceful_treaty', 'add_ideas = ZUL_purges\n\t\tadd_political_power = 50', 'Purge the Straż Miejska',
     'At dawn the Zule militia raided every city guard station in the country. The guards were taken out in their reflective vests. Their little white cars were confiscated and painted in camouflage. Revenge is a dish served with a free fine.'),
    ('ZUL_dip_latin_lessons', 'GFX_focus_generic_education', opinion('DEJ', 'large_increase') + '\n\t\tadd_stability = 0.03', 'Latin Lessons',
     'To impress Dejvonia every minister must now learn one Latin sentence per week. So far the cabinet knows "Gloria Dejvoniae", "carpe diem" and one phrase from a bottle of vodka that is probably not Latin.', {'avail': 'country_exists = DEJ'}),
    ('ZUL_dip_melt_the_speed_cameras', 'GFX_goal_generic_small_arms', eq('infantry_equipment', 1000) + '\n\t\tadd_stability = 0.03', 'Melt the Speed Cameras',
     'Every speed camera and every ticket machine in the country was torn down, melted and turned into rifles. The rifles are not very good, but each one of them shoots at the memory of a parking fine.'),
    ('ZUL_dip_gifts_for_dejv', 'GFX_goal_generic_military_deal', 'add_political_power = -50\n\t\tif = {\n\t\t\tlimit = { country_exists = DEJ }\n\t\t\tDEJ = { add_political_power = 50 }\n\t\t\tadd_opinion_modifier = { target = DEJ modifier = large_increase }\n\t\t\tDEJ = { add_opinion_modifier = { target = ROOT modifier = large_increase } }\n\t\t}',
     'Gifts for Emperor Dejv', 'A convoy of gifts left for Dejvonia: a golden bench, a crate of the best Masurian beer and a city guard hat as a trophy. The emperor reportedly laughed for ten minutes and then put the hat in a museum.', {'avail': 'country_exists = DEJ'}),
    ('ZUL_dip_purge_the_rest', 'GFX_goal_generic_national_unity',
     'swap_ideas = {\n\t\t\tremove_idea = ZUL_purges\n\t\t\tadd_idea = ZUL_purges_done\n\t\t}\n\t\tadd_stability = 0.05',
     'A Country Without Fines', 'The last parking warden was found hiding in a bus shelter in Giżycko. He was given a fair trial on the bench, a last beer and a one-way ticket to the Dejvonian border. The purge is complete.'),
    ('ZUL_dip_join_korki_dejva', 'GFX_goal_generic_major_alliance',
     'custom_effect_tooltip = ZUL_dip_join_korki_dejva_tt\n\t\thidden_effect = {\n\t\t\tset_country_flag = POL_cw_asked_DEJ\n\t\t\tDEJ = { country_event = { id = POL_cw_tree.4 days = 1 } }\n\t\t}',
     'Knock on the Emperor\'s Door', 'The ambassadors of Zule put on their only suits and went north. They will ask Emperor Dejv to accept them into his alliance. They brought a gift, a speech in broken Latin and a backup bottle in case the speech fails.',
     {'avail': 'DEJ = { is_faction_leader = yes }\n\t\t\tNOT = { is_in_faction = yes }\n\t\t\tNOT = { has_war_with = DEJ }', 'ai': 'base = 50'}),
    ('ZUL_dip_province_of_the_empire', 'GFX_goal_generic_military_sphere', 'army_experience = 20\n\t\tadd_political_power = 100\n\t\tadd_war_support = 0.05',
     'The Southern Bench of the Empire', 'Zule now proudly calls itself the southern bench of the Dejvonian empire. It is not an official title. Dejvonia does not know about it yet. The Zule are sure the emperor will love it.'),
]
branch(T, dip, DIP_POS, dip_pre, WIN_AV, 5, 'FOCUS_FILTER_POLITICAL')
tt('ZUL_dip_join_korki_dejva_tt', '§YDejvonia§! receives a request: §YZule§! wants to join its faction.')
eco_branch(T, [
    ('reopen_the_liquor_stores', 'Reopen the Liquor Stores', 'The first decree of the new economy: every liquor store in the country opens again, 24 hours a day. The tax income is incredible. Nobody in the ministry of finance is sober enough to count it.'),
    ('deposit_economy', 'The Deposit Economy', 'The deposit system is the backbone of the Zule state. Bottles are money, money is bottles. The new factories are paid for in empties, which the construction companies accept with suspicion.'),
    ('scrap_yard_arsenal', 'The Scrap Yard Arsenal', 'Every scrap yard in Masuria is now a weapons factory. They were already half weapons factories before, only illegal.'),
    ('engineers_from_the_pub', 'Engineers From the Pub', 'The best engineers in the country were always sitting in the pub, explaining to strangers how they would fix everything. Now the state pays them to actually do it. Some of them even do.'),
    ('bench_economy', 'The Bench Economy', 'The economy of Zule is simple: buy cheap, sell cheap, drink the difference. Economists from the whole world come to study it. None of them leave the pub before closing time.'),
], 'ZUL_eco_idea')
idea('ZUL_eco_idea', 'generic_production_bonus', 'production_speed_arms_factory_factor = 0.10\n\t\t\t\tconsumer_goods_factor = -0.03',
     'The Bench Economy', 'The economy works, nobody knows why, and nobody is going to ask.')
mil_branch(T, [
    ('the_bench_army', 'The Bench Army', 'The army is reorganised around the old units of the civil war: the Park Battalion, the Bus Stop Regiment and the elite Night Shop Guards.'),
    ('better_bottles', 'Better Bottles', 'The new hand grenade of Zule is a bottle. Not a joke anymore: a real, engineered, very heavy bottle with a fuse. The soldiers trust it because it looks familiar.'),
    ('dejvonian_instructors', 'Instructors From the North', 'The Zule asked for military advisors from the north. The advisors came, looked at the army and asked for a raise. They teach Latin commands and a lot of marching.'),
    ('pickup_truck_cavalry', 'Pickup Truck Cavalry', 'Every pickup truck in the country now has a machine gun in the back. It is not a tank, but it is faster than a tank and it can carry a cooler.'),
    ('never_sober_never_retreat', 'Never Sober, Never Retreat', 'The official motto of the Zule army. The second half is the important one. The first half is mostly tradition.'),
], 'ZUL_mil_idea')
idea('ZUL_mil_idea', 'generic_infantry_bonus', 'offence = 0.05\n\t\t\t\tarmy_morale_factor = 0.10\n\t\t\t\trecruitable_population_factor = 0.05',
     'Never Sober, Never Retreat', 'The soldiers of Zule feel no fear. They feel mostly thirst.')

# ======================================================================
# PKP: PKP Militia
# ======================================================================
T = 'PKP'
war_branch(T, [
    ('the_war_timetable', 'The War Timetable', 'The PKP Militia does not fight battles. It runs a timetable. The offensive towards Warsaw departs at 6:42 from platform 3. The offensive is delayed by 40 minutes.'),
    ('armoury_in_the_depot', 'The Armoury in the Depot', 'In the old locomotive depot behind the station the conductors found crates of rifles marked as "spare parts". They are very spare and very much parts of rifles.'),
    ('conscript_the_passengers', 'Conscript the Passengers', 'Every passenger without a valid ticket is offered a choice: pay the fine or join the militia. Ninety percent of the army are now former fare dodgers. They are excellent at hiding.'),
    ('mind_the_gap', 'Mind the Gap', 'The soldiers of PKP are trained to always mind the gap: between the platform and the train, between the trenches and between the enemy divisions. Especially between the enemy divisions.'),
    ('railway_doctrine', 'The Railway Doctrine', 'The army moves only where the tracks go. The tracks go everywhere. The enemy has to guess which line the next attack comes on, and the timetable is a state secret.'),
    ('armoured_train', 'The Armoured Train', 'The pride of the militia is an armoured train made of an old EN57 unit, sheet steel and a lot of optimism. It has two cannons, a machine gun and a WARS buffet carriage. The buffet is the most fortified part.'),
    ('express_offensive', 'The Express Offensive', 'Unlike all other PKP trains, the express offensive is on time. Nobody knows how. The conductors refuse to explain. Some say they sold their souls to the timetable.'),
    ('call_the_conductors', 'Call Every Conductor', 'Every conductor, every ticket inspector and every station announcer in the country gets a rifle. The announcers are especially dangerous. Nobody can understand their orders, including the enemy.'),
    ('signals_and_switches', 'Signals and Switches', 'The engineers of PKP control the switches. Enemy trains now arrive at the wrong station, in the wrong town, sometimes in the wrong country. Logistics of the enemy are in total chaos, which is normal for Polish railways.'),
    ('last_stop', 'Last Stop', 'Ladies and gentlemen, this is the last stop. All enemy factions are kindly asked to leave the train. The train will not continue its journey until they do.'),
])
war_ideas(T, 'The War Timetable', 'The army of PKP moves on schedule. The schedule is wrong, but everyone follows it.',
          'Last Stop', 'Everybody out. This train goes to Warsaw.')
idea('PKP_rail_network', 'generic_production_bonus',
     'production_speed_rail_way_factor = 0.50\n\t\t\t\tproduction_speed_supply_node_factor = 0.30\n\t\t\t\tproduction_speed_infrastructure_factor = 0.15', 'The National Rail Plan',
     'The plan is to rebuild every railway line in Poland, then build some new ones, then finally make the trains arrive on time. The first two parts are going well.')
dip = [
    ('PKP_dip_the_new_timetable', 'GFX_goal_generic_political_pressure', 'add_political_power = 50\n\t\tadd_stability = 0.05', 'The New Timetable',
     'The war is over. The first decree of the new government is a new timetable for the whole country. It is printed on a poster at every station. Nobody can read it, but it looks very official.'),
    ('PKP_dip_rail_plan', 'GFX_goal_generic_construct_infrastructure', 'add_ideas = PKP_rail_network', 'The National Rail Plan',
     'The engineers of PKP present the national rail plan: a map of Poland with so many lines on it that it looks like a plate of spaghetti. The government approves it immediately.'),
    ('PKP_dip_ticket_inspectors', 'GFX_goal_generic_propaganda', 'add_stability = 0.05\n\t\tadd_political_power = 50', 'The Ticket Inspectors Return',
     'The ticket inspectors are back and they are now the secret police. They walk through every train and every town, asking for papers. Nobody likes them. Everybody has a ticket.'),
    ('PKP_dip_line_warsaw', 'GFX_goal_generic_construct_infrastructure', rail(1103, 10) + '\n\t\t' + rail(10, 1116) + '\n\t\t' + rail(1116, 87), 'Rebuild the Warsaw Line',
     'The line from Łochów to Warsaw and further to Kutno and Łódź is rebuilt. For the first time since the war the Warsaw train arrives in Łódź. It is only two hours late, which counts as a record.'),
    ('PKP_dip_wars_buffet', 'GFX_goal_generic_consumer_goods', 'add_stability = 0.05\n\t\tadd_war_support = 0.03', 'The WARS Buffet Returns',
     'The legendary buffet carriage is back on every long-distance train. The coffee is terrible and costs as much as a ticket. The nation cried with joy.'),
    ('PKP_dip_line_south', 'GFX_goal_generic_construct_infrastructure', rail(10, 1104) + '\n\t\t' + rail(1104, 90), 'The Southern Line',
     'The line from Warsaw through Radom to the south is rebuilt. Radom finally has a train again. Radom did not notice, but the rest of the country did.'),
    ('PKP_dip_line_west_north', 'GFX_goal_generic_construct_infrastructure', rail(87, 1102) + '\n\t\t' + rail(10, 98), 'The Western and Northern Lines',
     'Two more lines: west to Ostrów Wielkopolski and north to the Masurian lakes. The tourists are coming back to Masuria by train. The trains are full, the toilets are not working, the vibe is immaculate.'),
    ('PKP_dip_supply_hubs', 'GFX_goal_generic_construction', infra(4) + '\n\t\t' + capfac('industrial_complex', 1), 'Station Hubs',
     'Every big station gets a warehouse, a loading ramp and a new kebab stand. The warehouses are for the army. The kebab stands are for the conductors, who are now the most important workers in the country.'),
    ('PKP_dip_eastern_survey', 'GFX_goal_generic_scientific_exchange', 'set_country_flag = PKP_eastern_line_surveyed\n\t\tadd_political_power = 50\n\t\tcustom_effect_tooltip = PKP_dip_eastern_survey_tt', 'Survey the Eastern Line',
     'A small expedition of surveyors left the last station in the east with a map, a theodolite and three weeks of sandwiches. Their task: find out how far a Polish train could go. The answer seems to be "very, very far north-east".'),
    ('PKP_dip_trans_komi_express', 'GFX_goal_generic_trade', 'set_country_flag = PKP_komi_express_ready\n\t\tadd_political_power = 100\n\t\tadd_stability = 0.05\n\t\tcustom_effect_tooltip = PKP_dip_trans_komi_express_tt', 'The Trans-Komi Express',
     'The engineers have a dream: a train from Warsaw to the forests of Komi, through the whole of the east, on time. They have already printed the tickets. Somewhere beyond the Urals someone is waiting for the first PKP train. It will be late.'),
]
branch(T, dip, DIP_POS, dip_pre, WIN_AV, 5, 'FOCUS_FILTER_INDUSTRY')
tt('PKP_dip_eastern_survey_tt', 'The surveyors marked the route to the east. §YThis will matter later.§!')
tt('PKP_dip_trans_komi_express_tt', 'The Trans-Komi Express is ready to depart. A future friendship with §YKomi§! is waiting at the end of the line. §G(in development)§!')
eco_branch(T, [
    ('reopen_the_workshops', 'Reopen the Railway Workshops', 'The great railway workshops reopen. They were made to fix trains, but they can fix anything. Last week they fixed a tram, two tractors and a Ministry.'),
    ('station_shopping_malls', 'Station Shopping Malls', 'Every big station gets a shopping mall, because that is what Polish stations are for. The trains are an afterthought, but the shopping is excellent.'),
    ('rolling_stock_factories', 'Rolling Stock Factories', 'The rolling stock factories build new trains, new wagons and, in the back hall, new tanks. The tanks have very good brakes.'),
    ('railway_academy', 'The Railway Academy', 'The new academy teaches everything a railway state needs: engineering, logistics, construction and the ancient art of announcing a delay without apologising.'),
    ('on_time_economy', 'The On-Time Economy', 'For the first time in history, the trains in Poland are on time. The economy grows because people actually get to work. Economists call it "the PKP miracle". Passengers call it suspicious.'),
], 'PKP_eco_idea')
idea('PKP_eco_idea', 'generic_production_bonus', 'production_speed_buildings_factor = 0.08\n\t\t\t\tsupply_node_range = 0.10',
     'The On-Time Economy', 'The trains are on time. Nobody understands how. Nobody wants to jinx it.')
mil_branch(T, [
    ('the_railway_army', 'The Railway Army', 'The militia becomes the national army, but it keeps its railway uniforms. Every general has a conductor\'s cap and a whistle. The whistle is used for real orders.'),
    ('conductor_rifles', 'Conductor Rifles', 'The new standard rifle has a built-in ticket punch. Engineers say it is useless. Soldiers say it is the best feature.'),
    ('logistics_first', 'Logistics First', 'Amateurs talk about tactics, professionals talk about logistics, and PKP talks only about logistics. Every officer must pass an exam in timetables before he can lead a company.'),
    ('railway_guns', 'Railway Guns', 'The engineers of PKP built the biggest guns in Poland and put them on wheels, because everything in PKP is on wheels. They are slow, loud and nobody wants to be on the other end.'),
    ('defenders_of_the_line', 'Defenders of the Line', 'The army of PKP defends the most important thing in the country: the railway. Every bridge, every station and every switch is guarded day and night.'),
], 'PKP_mil_idea')
idea('PKP_mil_idea', 'generic_infantry_bonus', 'army_speed_factor = 0.05\n\t\t\t\tout_of_supply_factor = -0.10\n\t\t\t\tdefence = 0.05',
     'Defenders of the Line', 'The railway is the army and the army is the railway.')

# ======================================================================
# BOR: Bobsuki
# ======================================================================
T = 'BOR'
war_branch(T, [
    ('bobr_kurwa', 'Bóbr Kurwa', 'The war cry of Bobsuki echoes through the forests. The soldiers scream it before every attack. The enemy has no idea what it means, but it sounds terrifying.'),
    ('logs_and_rifles', 'Logs and Rifles', 'The beaver lodges along the rivers were hiding weapons all along. The beavers did not build them, but they did not complain either. Bobsuki took the rifles and left the beavers some apples.'),
    ('call_the_lodge', 'Call the Lodge', 'Every family in the river valleys sends one son to the army. The Bobsuki soldiers are known for big teeth, flat tails and a stubborn refusal to retreat across any river.'),
    ('dam_the_front', 'Dam the Front', 'The Bobsuki engineers build dams on every river near the front. The valleys flood, the enemy columns get stuck in the mud and the Bobsuki troops paddle around them in small boats.'),
    ('gnawing_doctrine', 'The Gnawing Doctrine', 'A beaver does not cut down a tree in one strike. It gnaws, slowly, from every side, until the tree falls. The new doctrine of Bobsuki works exactly like that. The enemy is the tree.'),
    ('timber_artillery', 'Timber Artillery', 'Not every gun of Bobsuki is made of steel. Some of them are made of very hard oak. Engineers say they are safe to fire up to three times. The fourth time is a surprise.'),
    ('river_crossing_masters', 'River Crossing Masters', 'Nobody crosses rivers better than Bobsuki. While other armies wait for bridges, Bobsuki swims. Somewhere in the regiments there is a real beaver with a rank of sergeant.'),
    ('badger_volunteers', 'Badger Volunteers', 'Volunteers from Tarnów arrive at the front. They are badgers, not beavers, but they dig, they bite and they fight. The two armies understand each other perfectly without words.'),
    ('sawmill_workshops', 'Sawmill Workshops', 'The sawmills of the valleys now build gun carriages, ammunition crates and support equipment. Everything smells of fresh wood. The soldiers say it is relaxing.'),
    ('the_great_flood', 'The Great Flood', 'The last dam is ready. When it breaks, the river will carry the Bobsuki army straight into the heart of the enemy. Then the whole of Poland will know the name. Bóbr. Kurwa.'),
])
war_ideas(T, 'Bóbr Fury', 'Never get between a beaver and its river.',
          'The Great Flood', 'The dam is broken. Everything goes downstream.')
idea('BOR_burrow_pact', 'generic_neutrality_drift_bonus',
     'defence = 0.05\n\t\t\t\tstability_factor = 0.05\n\t\t\t\tpolitical_power_gain = 0.05', 'The Burrow Pact',
     'Beavers and badgers are not the same animal, but they both live in holes they dug themselves and they both hate being disturbed. The pact between Bobsuki and Tarnów is built on this deep understanding.')
dip = [
    ('BOR_dip_rebuild_the_dams', 'GFX_focus_generic_economic_recovery', 'add_stability = 0.05\n\t\tadd_political_power = 50', 'Rebuild the Dams',
     'The dams were blown up during the war, on purpose and by accident. Rebuilding them is the first job of the new state. The beavers help. The beavers are faster than the construction companies.'),
    ('BOR_dip_letter_to_tarnow', 'GFX_goal_generic_trade', opinion('TAR'), 'A Letter to Tarnów',
     'The government of Bobsuki writes to Tarnów. The letter is short: "thank you for the help in the war, you are the only ones who were there, let us stay friends." It is signed with a paw print.', {'avail': 'country_exists = TAR'}),
    ('BOR_dip_one_river_one_people', 'GFX_goal_generic_national_unity', CORES + '\n\t\tadd_stability = 0.03', 'One River, One People',
     'All rivers of Poland flow into the same sea, and so all Poles now belong to Bobsuki. The logic is hydrological and impossible to argue with.'),
    ('BOR_dip_beaver_badger_summit', 'GFX_focus_generic_little_entente', opinion('TAR', 'large_increase') + '\n\t\tadd_political_power = 50', 'The Beaver-Badger Summit',
     'The leaders of Bobsuki and Tarnów meet on a river bank halfway between their countries. They talk about art, about rivers and about the people who wanted to destroy them both. The summit lasts until sunset.', {'avail': 'country_exists = TAR'}),
    ('BOR_dip_wood_economy', 'GFX_goal_generic_construct_civ_factory', fac('industrial_complex', 1) + '\n\t\tadd_political_power = 25', 'The Wood Economy',
     'Bobsuki has a lot of wood. Bobsuki has always had a lot of wood. Now the wood is turned into furniture, paper and plywood, which is exported to the whole of Poland and some of Europe.'),
    ('BOR_dip_wood_for_paint', 'GFX_goal_generic_trade', 'add_political_power = 50\n\t\tif = {\n\t\t\tlimit = { country_exists = TAR }\n\t\t\tTAR = { add_political_power = 50 }\n\t\t}\n\t\t' + opinion('TAR'), 'Wood for Paint',
     'The first trade deal: Bobsuki sends timber for frames and easels, Tarnów sends paint and brushes. Both sides think they are getting the better deal. Both sides are right.', {'avail': 'country_exists = TAR'}),
    ('BOR_dip_open_the_border', 'GFX_goal_generic_defence', 'give_military_access = TAR\n\t\tadd_ideas = BOR_burrow_pact', 'The Burrow Pact',
     'Tarnów troops may now enter Bobsuki whenever they want. The army of Bobsuki will defend every badger burrow as if it were its own lodge. It is not an alliance yet, but it smells like one.', {'avail': 'country_exists = TAR\n\t\t\tNOT = { has_war_with = TAR }'}),
    ('BOR_dip_joint_drills', 'GFX_focus_generic_military_mission', 'army_experience = 20\n\t\tif = {\n\t\t\tlimit = { country_exists = TAR }\n\t\t\tTAR = { army_experience = 15 }\n\t\t}', 'Joint Drills',
     'Beavers and badgers train together. The badgers teach the beavers how to dig trenches. The beavers teach the badgers how to cross rivers. Nobody teaches anybody how to march in a straight line.', {'avail': 'country_exists = TAR'}),
    ('BOR_dip_union_referendum', 'GFX_goal_generic_propaganda', 'add_stability = 0.05\n\t\tadd_political_power = 75', 'The Union Referendum',
     'The people of Bobsuki vote: should the beavers and badgers live in one state? The answer is yes, by a huge majority. The only "no" votes came from a village where they confused badgers with raccoons.'),
    ('BOR_dip_propose_the_union', 'GFX_goal_generic_major_alliance',
     'custom_effect_tooltip = BOR_dip_propose_the_union_tt\n\t\thidden_effect = { TAR = { country_event = { id = POL_cw_tree.5 days = 1 } } }',
     'Propose the Union', 'The proposal is sent to Tarnów: one country, from the beaver rivers to the badger hills. The flag would have both animals. The anthem would have both languages, even though both languages are Polish.',
     {'avail': 'country_exists = TAR\n\t\t\tNOT = { has_war_with = TAR }\n\t\t\tis_subject = no', 'ai': 'base = 50'}),
]
branch(T, dip, DIP_POS, dip_pre, WIN_AV, 5, 'FOCUS_FILTER_POLITICAL')
tt('BOR_dip_propose_the_union_tt', '§YTarnów§! receives our proposal of a union. It can §Gannex us§! as one big burrow, take us as a §Ysubject§! or refuse.')
eco_branch(T, [
    ('reopen_the_sawmills', 'Reopen the Sawmills', 'The sawmills of the river valleys start working again. The smell of fresh sawdust replaces the smell of gunpowder. Everybody agrees it is an improvement.'),
    ('plywood_boom', 'The Plywood Boom', 'Plywood is the future, says the minister of economy, holding a piece of plywood. Nobody argues. New factories open everywhere to make more of it.'),
    ('the_beaver_arsenal', 'The Beaver Arsenal', 'The weapons factories of Bobsuki are built next to the rivers, for the water power and for the beavers, who have become the national mascots of industry.'),
    ('hydro_engineers', 'Hydro Engineers', 'The dam builders are now the most respected engineers in Poland. They build power plants, bridges and, when nobody watches, very beautiful dams just for fun.'),
    ('the_lodge_economy', 'The Lodge Economy', 'The economy of Bobsuki is built like a beaver lodge: from many small pieces, stuck together with mud, impossible to destroy. Foreign investors find it charming.'),
], 'BOR_eco_idea')
idea('BOR_eco_idea', 'generic_production_bonus', 'production_speed_buildings_factor = 0.08\n\t\t\t\tproduction_speed_infrastructure_factor = 0.15',
     'The Lodge Economy', 'Built from small pieces, held together with mud, impossible to break.')
mil_branch(T, [
    ('the_river_army', 'The River Army', 'The army of Bobsuki is reorganised around the rivers. Every division has its own river, its own boats and its own beaver mascot.'),
    ('oak_stocks', 'Oak Stocks', 'The new rifles have stocks of solid oak. They are heavy, but they never break. In close combat they work also as a club.'),
    ('lessons_of_the_flood', 'Lessons of the Flood', 'The officers of Bobsuki study the great flood of the civil war. The conclusion: water is a weapon, mud is a weapon, and the enemy hates both.'),
    ('amphibious_tanks', 'Amphibious Tanks', 'If the soldiers can swim, why not the tanks? The engineers of Bobsuki built the first tank that floats. It floats badly, but it floats.'),
    ('the_lodge_defence', 'The Lodge Defence', 'A beaver lodge has one entrance, under water, and very thick walls. The defence doctrine of Bobsuki is the same. The enemy can try to break in. The enemy will get wet.'),
], 'BOR_mil_idea')
idea('BOR_mil_idea', 'generic_infantry_bonus', 'defence = 0.08\n\t\t\t\tarmy_org_factor = 0.05\n\t\t\t\tattrition = -0.05',
     'The Lodge Defence', 'Thick walls, one entrance, under water.')

# BOR: zemsta za Tarnów (autor 2026-10-20), odblokowana, gdy Kraków (ONY) pokona Tarnów (flaga ONY_beat_TAR z BOR_ony_on_actions.txt)
ONY_AV = 'has_global_flag = ONY_beat_TAR'
ony = [
    ('BOR_ony_the_badgers_are_gone', 'GFX_goal_generic_major_war',
     'add_war_support = 0.10\n\t\tadd_political_power = 50\n\t\tevery_state = {\n\t\t\tlimit = {\n\t\t\t\tis_core_of = TAR\n\t\t\t\tNOT = { is_owned_by = ROOT }\n\t\t\t}\n\t\t\tadd_claim_by = ROOT\n\t\t}',
     'The Badgers Are Gone',
     'Tarnow has fallen. The burrows are empty, the paintings are in Krakow and the Onyx flag hangs over the town hall. The badgers were the only ones who came when Bobsuki needed help. Bobsuki remembers.'),
    ('BOR_ony_dam_the_dunajec', 'GFX_goal_generic_defence',
     'every_owned_state = {\n\t\t\tlimit = {\n\t\t\t\tany_neighbor_state = { is_owned_by = ONY }\n\t\t\t}\n\t\t\tadd_building_construction = {\n\t\t\t\ttype = bunker\n\t\t\t\tlevel = 2\n\t\t\t\tinstant_build = yes\n\t\t\t\tprovince = {\n\t\t\t\t\tall_provinces = yes\n\t\t\t\t\tlimit_to_border = yes\n\t\t\t\t}\n\t\t\t}\n\t\t}',
     'Dam the Dunajec',
     'If Krakow comes for us next, it will have to cross the rivers first. Every river on the border now has a dam, and every dam has a machine gun on top of it. The beavers approve of the first part.'),
    ('BOR_ony_badger_refugees', 'GFX_goal_generic_national_unity',
     'add_manpower = 20000\n\t\tadd_ideas = BOR_ony_badger_refugees_idea',
     'Badger Refugees',
     'Thousands of people from Tarnow crossed the border with nothing but their brushes and a lot of anger. Bobsuki gave them a roof. They gave Bobsuki a new army regiment.'),
    ('BOR_ony_beaver_engineers', 'GFX_focus_generic_military_mission',
     'army_experience = 20\n\t\tadd_ideas = BOR_ony_beaver_engineers_idea',
     'Beaver Engineers',
     'The Krakow army has never fought in a flooded valley. The Bobsuki engineers are going to give it the experience, free of charge.'),
    ('BOR_ony_lumber_for_rifles', 'GFX_goal_generic_construct_civ_factory',
     'add_equipment_to_stockpile = { type = infantry_equipment amount = 2000 producer = ROOT }\n\t\tadd_equipment_to_stockpile = { type = artillery_equipment amount = 150 producer = ROOT }\n\t\tadd_equipment_to_stockpile = { type = support_equipment amount = 150 producer = ROOT }',
     'Lumber for Rifles',
     'The whole timber export of the year goes abroad in one shipment. In exchange the trains bring back rifles, guns and a very confused arms dealer who expected to be paid in money.'),
    ('BOR_ony_avenge_tarnow', 'GFX_goal_generic_major_war',
     'declare_war_on = {\n\t\t\ttarget = ONY\n\t\t\ttype = annex_everything\n\t\t}\n\t\tadd_timed_idea = { idea = BOR_ony_vengeance days = 365 }',
     'Avenge Tarnow',
     'Bobr. Kurwa. Krakow took Tarnow, and now Krakow will learn what happens when you get between a beaver and its friends.',
     {'avail': 'country_exists = ONY\n\t\t\tNOT = { has_war_with = ONY }\n\t\t\tis_subject = no', 'ai': 'base = 100'}),
    ('BOR_ony_free_tarnow', 'GFX_goal_generic_major_alliance',
     'if = {\n\t\t\tlimit = { NOT = { country_exists = TAR } }\n\t\t\trelease_puppet = TAR\n\t\t}\n\t\telse = {\n\t\t\tevery_owned_state = {\n\t\t\t\tlimit = { is_core_of = TAR }\n\t\t\t\tTAR = { transfer_state = PREV }\n\t\t\t}\n\t\t}\n\t\tadd_stability = 0.05\n\t\tTAR = { add_opinion_modifier = { target = ROOT modifier = large_increase } }',
     'Free Tarnow',
     'The badgers come home. The burrows are dug again, the paintings return from Krakow in slightly worse condition and the first decree of the new Tarnow government is a thank-you letter. It is signed with a paw print.',
     {'avail': 'owns_state = 1099', 'ai': 'base = 100'}),
]
ONY_POS = [(24, 0), (22, 1), (26, 1), (22, 2), (26, 2), (24, 3), (24, 4)]
def ony_pre(i, ids):
    return {0: [], 1: [[ids[0]]], 2: [[ids[0]]], 3: [[ids[1]]], 4: [[ids[2]]], 5: [[ids[3], ids[4]]], 6: [[ids[5]]]}[i]
branch(T, ony, ONY_POS, ony_pre, ONY_AV, 5, 'FOCUS_FILTER_POLITICAL')
idea('BOR_ony_badger_refugees_idea', 'generic_manpower_bonus', 'conscription = 0.02\n\t\t\t\tresearch_speed_factor = 0.03',
     'Badger Refugees', 'The artists of Tarnow paint our propaganda posters now. They are the best posters in Poland.')
idea('BOR_ony_beaver_engineers_idea', 'generic_fortify_the_borders', 'river_crossing_factor = -0.25\n\t\t\t\tarmy_defence_factor = 0.10',
     'Beaver Engineers', 'No river stops a beaver. Minus is a bonus here.')
idea('BOR_ony_vengeance', 'generic_morale_bonus', 'army_attack_factor = 0.15\n\t\t\t\tarmy_morale_factor = 0.10\n\t\t\t\twar_support_factor = 0.10',
     'Vengeance for Tarnow', 'Every soldier of Bobsuki has a badger patch on the sleeve.')

# ======================================================================
# DBL: Doblotyda Uprising (Kutno), dodane 2026-10-20
# ======================================================================
T = 'DBL'
war_branch(T, [
    ('the_kutno_uprising', 'The Kutno Uprising', 'It started at the Kutno railway station, which was voted the ugliest station in Poland for years. Somebody decided that if the country was falling apart anyway, Kutno might as well fall apart on its own terms. Doblotyda agreed.'),
    ('station_armoury', 'The Station Armoury', 'The lockers of the old station hid a surprising amount of rifles. Nobody remembers who left them there. The receipts say "luggage".'),
    ('every_train_stops_here', 'Every Train Stops Here', 'Kutno is the railway junction of Poland. Every train between Warsaw, Poznan, Lodz and the coast passes through it. Now every train also leaves a few volunteers.'),
    ('the_rose_banner', 'The Rose Banner', 'Kutno is the City of Roses. The uprising marches under a crimson banner with a single rose in the middle. It looks very romantic until it charges at you.'),
    ('lessons_of_the_bzura', 'Lessons of the Bzura', 'In 1939 the biggest battle of the September campaign was fought right here, on the Bzura river. The officers of the uprising have read every book about it. Twice.'),
    ('sugar_factory_shells', 'Sugar Factory Shells', 'The old sugar factory now makes artillery shells. They smell faintly of caramel. The enemy finds this deeply confusing.'),
    ('the_centre_of_poland', 'The Centre of Poland', 'The geometric centre of Poland is in Piatek, a short ride from Kutno. Doblotyda says this is not a coincidence. Whoever holds the centre, holds everything around it.'),
    ('volunteers_from_the_villages', 'Volunteers from the Villages', 'Farmers from Leczyca, Gostynin and Zychlin arrive with tractors, pitchforks and very strong opinions about Warsaw. All of them are welcome.'),
    ('junction_logistics', 'Junction Logistics', 'The uprising can move a division from one end of its front to the other in one night, because every railway line meets in Kutno. The other factions have to use buses.'),
    ('bloom', 'Bloom', 'The roses are in full bloom. The last offensive leaves Kutno with music, flowers on every rifle and the whole railway network behind it. Poland is about to learn the name Doblotyda.'),
])
war_ideas(T, 'The Rose Fury', 'Every rose has its thorns. This one has bayonets.',
          'Bloom', 'The whole railway network is pushing in one direction.')
dip = [
    ('DBL_dip_capital_kutno', 'GFX_focus_generic_economic_recovery', 'add_stability = 0.05\n\t\tadd_political_power = 50', 'Capital: Kutno',
     'The new government stays in Kutno. Warsaw is too big, Krakow is too proud, Lodz is too busy. Kutno is exactly the right size, and every train already goes there.'),
    ('DBL_dip_new_station', 'GFX_focus_generic_railroad', 'add_political_power = 25\n\t\t' + infra(2), 'A Station Nobody Hates',
     'The first project of the new state: a railway station in Kutno that is not the ugliest in Poland. Architects from the whole country compete. The winning design has a roof that does not leak.'),
    ('DBL_dip_one_junction_one_people', 'GFX_goal_generic_national_unity', CORES + '\n\t\tadd_stability = 0.03', 'One Junction, One People',
     'Every railway line in Poland leads to Kutno, so every Pole is, technically, a passenger of the Doblotyda Uprising. The logic is impossible to argue with, mostly because the argument is a timetable.'),
    ('DBL_dip_rose_festival', 'GFX_goal_generic_propaganda', 'add_stability = 0.05\n\t\tadd_war_support = 0.03', 'The Rose Festival',
     'The Kutno Rose Festival returns, bigger than ever. There are parades, concerts, a rose queen and a very tense moment when somebody brings a tulip.'),
    ('DBL_dip_amnesty', 'GFX_focus_generic_self_management', 'add_stability = 0.05\n\t\tadd_manpower = 10000', 'Amnesty at the Platform',
     'Soldiers of every former faction may come home, on one condition: they have to buy a ticket. Thousands of them queue at the ticket office. The ticket office is overwhelmed.'),
    ('DBL_dip_regional_councils', 'GFX_focus_generic_improve_the_administration', 'add_political_power = 75', 'Regional Councils',
     'Every voivodeship gets a council. Every council meets in its own capital. Every capital has a direct train to Kutno, which is where the decisions are actually made.'),
    ('DBL_dip_trade_with_neighbours', 'GFX_goal_generic_trade', fac('industrial_complex', 1) + '\n\t\tadd_political_power = 25', 'Trade with the Neighbours',
     'Polish trains start running abroad again. The neighbours are surprised to learn that the new capital of Poland is Kutno. Several of them have to look it up.'),
    ('DBL_dip_the_garden_state', 'GFX_goal_generic_construct_civ_factory', fac('industrial_complex', 1) + '\n\t\tadd_stability = 0.03', 'The Garden State',
     'Rose gardens in every town square, greenhouses in every old factory. Poland becomes the flower shop of Europe. The economists call it a niche. The florists call it a revolution.'),
    ('DBL_dip_national_reconciliation', 'GFX_goal_generic_major_alliance', 'add_stability = 0.08\n\t\tadd_political_power = 50', 'National Reconciliation',
     'War Slop City, Plantas, Zule, the PKP Militia and Bobsuki are now history lessons. Their old soldiers sit together in the Kutno station bar and argue about who would have won if the trains had been on time.'),
    ('DBL_dip_the_rose_republic', 'GFX_goal_generic_national_unity', 'add_stability = 0.05\n\t\tadd_political_power = 100', 'The Rose Republic',
     'The uprising becomes a state, the state gets a constitution, and the constitution starts with a rose. Doblotyda signs it on the new platform in Kutno. The train behind arrives exactly on time, for once.'),
]
branch(T, dip, DIP_POS, dip_pre, WIN_AV, 5, 'FOCUS_FILTER_POLITICAL')
eco_branch(T, [
    ('reopen_the_sugar_factory', 'Reopen the Sugar Factory', 'The sugar factory goes back to making sugar instead of shells. The whole town smells of caramel again, and nobody complains.'),
    ('the_junction_economy', 'The Junction Economy', 'Everything that moves in Poland passes through Kutno, and everything that passes through Kutno pays a small fee. The treasury has never been this full.'),
    ('arsenal_on_the_bzura', 'Arsenal on the Bzura', 'New weapons factories rise along the Bzura river, right where the old battlefield was. The workers say they can still hear the history at night.'),
    ('railway_engineers', 'Railway Engineers', 'The best railway engineers in Poland all studied in Kutno, because there was nowhere else to practise on so many tracks at once.'),
    ('the_rose_economy', 'The Rose Economy', 'Trains, sugar and roses. Nobody would have planned an economy like this, and yet it works better than anything Warsaw ever tried.'),
], 'DBL_eco_idea')
idea('DBL_eco_idea', 'generic_production_bonus', 'production_speed_buildings_factor = 0.08\n\t\t\t\tproduction_speed_infrastructure_factor = 0.15',
     'The Rose Economy', 'Trains, sugar and roses. It should not work. It does.')
mil_branch(T, [
    ('the_railway_army', 'The Railway Army', 'Every division of the new army is assigned to a railway line. If the line goes there, the division goes there. If it does not, the engineers build it.'),
    ('station_rifles', 'Station Rifles', 'The new standard rifle is produced in the old station workshops. It is reliable, cheap and has a small rose engraved on the stock.'),
    ('lessons_of_the_uprising', 'Lessons of the Uprising', 'The officers study the civil war: how one town with one junction beat five armies. The answer, they conclude, is timetables.'),
    ('armoured_trains', 'Armoured Trains', 'Poland had armoured trains in 1939. The Rose Republic has them again, painted crimson, with a rose on the front. They are terrifying and very punctual.'),
    ('the_junction_defence', 'The Junction Defence', 'Kutno has never been the strongest place in Poland. It has always been the place everyone has to pass through. The new doctrine makes sure nobody passes without permission.'),
], 'DBL_mil_idea')
idea('DBL_mil_idea', 'generic_infantry_bonus', 'defence = 0.06\n\t\t\t\tarmy_speed_factor = 0.05\n\t\t\t\tsupply_consumption_factor = -0.05',
     'The Junction Defence', 'Everybody has to pass through Kutno. Nobody passes without a ticket.')

# ======================================================================
def block(d):
    lines = [f'\tfocus = {{', f'\t\tid = {d["id"]}', f'\t\ticon = {d["icon"]}', f'\t\tx = {d["x"]}', f'\t\ty = {d["y"]}', f'\t\tcost = {d["cost"]}']
    for g in d['pre']:
        lines.append('\t\tprerequisite = { ' + ' '.join(f'focus = {p}' for p in g) + ' }')
    if d['avail']:
        lines.append('\t\tavailable = {\n\t\t\t' + d['avail'] + '\n\t\t}')
    lines.append(f'\t\tsearch_filters = {{ {d["filt"]} }}')
    lines.append('')
    lines.append('\t\tcompletion_reward = {\n\t\t' + d['reward'] + '\n\t\t}')
    lines.append('')
    lines.append('\t\tai_will_do = {\n\t\t\t' + d['ai'] + '\n\t\t}')
    lines.append('\t}')
    return '\n'.join(lines)

# po wygranej: ostatni fokus każdej gałęzi zdejmuje swój debuff z eventu POL_cw_victory.1
RUIN = {DIP_POS[-1]: 'POL_cw_ruined_politics', ECO_POS[-1]: 'POL_cw_ruined_economy', MIL_POS[-1]: 'POL_cw_ruined_army'}
for T, fl in F.items():
    for d in fl:
        r = RUIN.get((d['x'], d['y']))
        if r:
            d['reward'] += f'\n\t\tif = {{\n\t\t\tlimit = {{ has_idea = {r} }}\n\t\t\tremove_ideas = {r}\n\t\t}}'
tt('POL_cw_ruined_politics', 'Ruined Politics')
tt('POL_cw_ruined_politics_desc', 'We won the civil war. Now we have to govern a country where half of the ministries burned down and the other half are still on strike. Finish the §Ypolitical§! branch to fix it.')
tt('POL_cw_ruined_economy', 'Ruined Economy')
tt('POL_cw_ruined_economy_desc', 'The factories are rubble, the banks are memes and the only working industry is selling scrap metal from tanks. Finish the §Yeconomic§! branch to fix it.')
tt('POL_cw_ruined_army', 'Exhausted Army')
tt('POL_cw_ruined_army_desc', 'The army won, but it is tired, hungover and half of it went home without asking. Finish the §Ymilitary§! branch to fix it.')

# WSC dostaje wspólne drzewko Anti-Dejvonian Front (ORI_front_joint.txt)
SHARED = {'WSC': '\n\tshared_focus = ADF_charter # wspólne drzewko frontu ORI\n'}
NAMES = {'WSC': 'War Slop City', 'PLA': 'Plantas', 'ZUL': 'Zule', 'PKP': 'PKP Militia', 'BOR': 'Bobsuki', 'DBL': 'Doblotyda Uprising'}
for T, fl in F.items():
    head = f'''# {NAMES[T]} ({T}): drzewko frakcji polskiej wojny domowej
# generowane przez Documents/ibuki modding/generatory/gen_polcw.py (zmiany rób tam)
# Gałęzie: wojna domowa (x 1-3, flaga POL_cw_fighter), dyplomacja po wygranej (x 8-10),
# gospodarka (x 13-15) i wojsko (x 17-19) po wygranej (flaga POL_cw_winner)
focus_tree = {{
	id = {T}_cw_focus_tree

	country = {{
		factor = 0
		modifier = {{
			add = 10
			original_tag = {T}
		}}
	}}

	default = no
	continuous_focus_position = {{ x = 50 y = 1100 }}
{SHARED.get(T, '')}
'''
    body = '\n\n'.join(block(d) for d in fl)
    open(f'{MOD}/common/national_focus/POL_cw_{T}.txt', 'w', encoding='utf-8', newline='\n').write(head + body + '\n}\n')

# idee
TAGS_OF = lambda i: i.split('_')[0]
out = ['# Idee z drzewek frakcji polskiej wojny domowej (generator: ibuki modding/generatory/gen_polcw.py)', 'ideas = {', '\tcountry = {']
for (id, pic, mod, name, desc) in IDEAS:
    out.append(f'''		{id} = {{
			picture = {pic}
			allowed = {{ original_tag = {TAGS_OF(id)} }}
			allowed_civil_war = {{ always = yes }}
			removal_cost = -1
			modifier = {{
				{mod}
			}}
		}}
''')
out.append('\t}\n}\n')
open(f'{MOD}/common/ideas/POL_cw_trees.txt', 'w', encoding='utf-8', newline='\n').write('\n'.join(out))

# lokalizacja
loc = ['﻿l_english:', ' # generowane przez gen_polcw.py', '']
loc.append(' POL_cw_cores_tt: "Every §YPolish§! state we own becomes our §Ycore state§!."')
for T, fl in F.items():
    loc.append(f' # {T}')
    for d in fl:
        n = d['name'].replace('"', "'")
        ds = d['desc'].replace('"', "'")
        loc.append(f' {d["id"]}: "{n}"')
        loc.append(f' {d["id"]}_desc: "{ds}"')
loc.append(' # idee')
for (id, pic, mod, name, desc) in IDEAS:
    loc.append(f' {id}: "{name}"')
    loc.append(f' {id}_desc: "{desc}"')
loc.append(' # tooltipy')
for k, v in LOC:
    loc.append(f' {k}: "{v}"')
# nazwy bonusów do technologii
for T, fl in F.items():
    for d in fl:
        import re
        for m in re.findall(r'name = (\w+_(?:cw_w\d|eco_e\d|mil_m\d|dip_\w+))\n', d['reward']):
            loc.append(f' {m}: "{d["name"].replace(chr(34), chr(39))}"')
# gra nie ma polskich znaków w czcionce
PL = str.maketrans('ąćęłńóśźżĄĆĘŁŃÓŚŹŻ', 'acelnoszzACELNOSZZ')
open(f'{MOD}/localisation/english/POL_cw_trees_focus_l_english.yml', 'w', encoding='utf-8', newline='\n').write(('\n'.join(loc) + '\n').translate(PL))

# kontrola: id, prereq, pozycje
for T, fl in F.items():
    ids = {d['id'] for d in fl}
    assert len(ids) == len(fl), T
    pos = set()
    for d in fl:
        for g in d['pre']:
            for p in g:
                assert p in ids, (d['id'], p)
        assert (d['x'], d['y']) not in pos, d['id']
        pos.add((d['x'], d['y']))
    print(T, len(fl), 'fokusów')
print('idee:', len(IDEAS))
