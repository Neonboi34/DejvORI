# CyberEntropia w Afganistanie (2026-10-20, pomysł autora): ok. 1,5 miesiąca od startu SOV wybiera: wycofać się albo zostać.
# Zostać = kategoria z GUI (3 paski: Autostrady, Kabul, Szura) i na końcu inwazja (Operation Southern Steam).
# użycie: python -I gen_cbe_afg.py "<folder moda>"
# Reguła gry DV_AFG_winner = SOV (gen_ai_rules.py) każe AI zostać i iść do inwazji.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdxgen import *

MOD = sys.argv[1]
gfx = Gfx(MOD)
loc = Loc()
EV = Events(gfx, loc)
DE = Decisions(gfx, loc)
ID = Ideas(gfx, loc)
P = NL + NL
HDR = '# wygenerowane przez gen_cbe_afg.py (generatory), nie edytuj ręcznie\n'


def J(*a):
    return '\n'.join(x for x in a if x)


_tt = set()


def TT(key, text):
    if key not in _tt:
        _tt.add(key)
        loc.add(key, text)
    return f'custom_effect_tooltip = {key}'


TRACKS = {'roads': 'Highways', 'kabul': 'Kabul', 'shura': 'the Shura'}
NEED = 60  # próg każdego paska pod inwazję


def V(track, n):  # zmiana paska (0-100)
    return J(TT(f'CBE_afg_{track}_{n}_tt', f'Control over {TRACKS[track]}: §G+{n}%§!'),
             f'hidden_effect = {{\n\tadd_to_variable = {{ CBE_afg_{track} = {n} }}\n\tclamp_variable = {{ var = CBE_afg_{track} min = 0 max = 100 }}\n}}')


def AI(b, extra=''):
    return J(f'base = {b}', 'modifier = { factor = 5 DV_ai_afg_cbe = yes }', extra)


# =====================================================================
# KATEGORIA
# =====================================================================
DE.cat('CBE_AFG_CATEGORY', 'The Afghan Question',
       'CyberEntropia has advisors in Kabul, trucks on every highway and a very bad feeling about all of it. The Democratic Republic is losing the mountains to a group chat, and Moscow has to decide: pack the routers and go home, or stay and take the whole thing.',
       J('icon = military_operation', 'priority = 98', 'scripted_gui = CBE_afg_gui', 'visible_when_empty = yes',
         'allowed = { original_tag = SOV }',
         'visible = {\n\tdate > 2026.2.14 # ok. półtora miesiąca od startu\n\tNOT = { has_country_flag = CBE_afg_withdrawn }\n\tNOT = { has_country_flag = CBE_afg_invaded }\n}'))

Q_VIS = 'visible = {\n\tNOT = { has_country_flag = CBE_afg_stayed }\n\tNOT = { has_country_flag = CBE_afg_withdrawn }\n}'
# autor 2026-10-20: po wycofaniu SOV autostrady CHW dzielą AFG i MJH
CHW_SPLIT = {1145: 'MJH', 1146: 'MJH', 1147: 'MJH', 1148: 'AFG', 1149: 'AFG', 1150: 'AFG', 1151: 'AFG'}
_split = ['# scope SOV: CHW znika, stany dzielą AFG i MJH (wycofanie z Afganistanu)', 'CBE_afg_split_chw = {', '\tif = {', '\t\tlimit = { country_exists = CHW }']
for _s, _tag in CHW_SPLIT.items():
    _other = 'AFG' if _tag == 'MJH' else 'MJH'
    _split.append(f'\t\tif = {{\n\t\t\tlimit = {{ {_s} = {{ is_owned_by = CHW }} country_exists = {_tag} }}\n\t\t\t{_tag} = {{ transfer_state = {_s} }}\n\t\t}}\n'
                  f'\t\telse_if = {{\n\t\t\tlimit = {{ {_s} = {{ is_owned_by = CHW }} country_exists = {_other} }}\n\t\t\t{_other} = {{ transfer_state = {_s} }}\n\t\t}}')
_split += ['\t\tevery_country = { news_event = { id = CBE_afg.20 hours = 60 } }', '\t}', '}']
SPLIT_EFFECT = '\n'.join(_split) + '\n'
loc.add('CBE_afg_split_tt', 'The §YCyberian Highways§! are dissolved. §YAfghanistan§! and the §YMujahideen§! split the roads between them.')
EV.ev('CBE_afg.20', 'The Highways Change Hands',
      'CyberEntropia has packed its routers and left Afghanistan. The Cyberian Highway Administration, which had a toll booth on every road and a vignette for every goat, was dissolved by email this morning. '
      'The southern and western roads go to Kabul, the northern and eastern ones to the Mujahideen. The toll booths stay. Both sides already argue about who keeps the money in them.',
      [('free roads, finally', '')], kind='news_event', pic='GFX_news_event_generic_road_building' if 'GFX_news_event_generic_road_building' in gfx.event else 'GFX_news_event_generic_rally')
DE.d('CBE_AFG_CATEGORY', 'CBE_afg_withdraw', 'Pack the Routers',
     J('allowed = { original_tag = SOV }', Q_VIS, 'cost = 0', 'fire_only_once = yes',
       'complete_effect = {\n' + ind(J(
           'set_country_flag = CBE_afg_withdrawn',
           'remove_ideas = CBE_afg_quagmire',
           'add_political_power = 75',
           'add_timed_idea = { idea = CBE_afg_peace_dividend days = 365 } # autor 2026-10-21: rok +15% PP',
           'if = {\n\tlimit = { country_exists = AFG AFG = { has_idea = AFG_soviet_advisors } }\n\tAFG = { remove_ideas = AFG_soviet_advisors }\n}',
           'hidden_effect = { CBE_afg_split_chw = yes }',
           'custom_effect_tooltip = CBE_afg_split_tt',
           TT('CBE_afg_withdraw_tt', 'Our advisors leave Kabul. §RCyberEntropia will not be able to take control of Afghanistan.§!')), 1) + '\n}',
       'ai_will_do = {\n' + ind(J('base = 70', 'modifier = { factor = 0 DV_ai_afg_cbe = yes }'), 1) + '\n}'),
     desc='The advisors fly home, the highway tolls stay, and Kabul gets a very polite email about "a change in strategic priorities". The mountains can sort themselves out.',
     icon='GFX_decision_generic_break_treaty')
DE.d('CBE_AFG_CATEGORY', 'CBE_afg_stay', 'We Stay',
     J('allowed = { original_tag = SOV }', Q_VIS, 'cost = 0', 'fire_only_once = yes',
       'complete_effect = {\n' + ind(J(
           'set_country_flag = CBE_afg_stayed',
           'remove_ideas = CBE_afg_quagmire',
           'add_stability = -0.10',
           'add_political_power = -100',
           'set_variable = { CBE_afg_roads = 20 }',
           'set_variable = { CBE_afg_kabul = 20 }',
           'set_variable = { CBE_afg_shura = 0 }',
           TT('CBE_afg_stay_tt', f'Unlocks the §YAfghan Operation§!: take control of the Highways, Kabul and the Shura. At §Y{NEED}%§! on all three, CyberEntropia can invade Afghanistan.')), 1) + '\n}',
       'ai_will_do = {\n' + ind(J('base = 30', 'modifier = { factor = 40 DV_ai_afg_cbe = yes }',
                                  'modifier = { factor = 0 OR = { DV_AFG_winner_AFG = yes DV_AFG_winner_MJH = yes } }'), 1) + '\n}'),
     desc='Every empire that went into Afghanistan said the same thing: this time it is different. CyberEntropia says it too, but with a PowerPoint. The Duma is not happy, the budget is less happy, and somebody has to explain this to Entropia.',
     icon='GFX_decision_generic_military')

# =====================================================================
# PRZEJMOWANIE KONTROLI
# =====================================================================
OP_VIS = 'visible = {\n\thas_country_flag = CBE_afg_stayed\n\tNOT = { has_country_flag = CBE_afg_invaded }\n}'
OPS = [
    # (id, nazwa, ikona, koszt, cooldown/once, warunek, efekt, ai, opis)
    ('CBE_afg_free_vignettes', 'Free Vignettes for Steam Trucks', 'GFX_decision_generic_construction', 25, 'days_re_enable = 60', 'country_exists = CHW',
     J(V('roads', 15), 'CHW = { add_opinion_modifier = { target = ROOT modifier = medium_increase } }'), AI(20),
     'The Cyberian Highways waive the toll for every truck with a CyberEntropia sticker. Within a week every truck in Central Asia has a CyberEntropia sticker.'),
    ('CBE_afg_salang_depots', 'Steam Depots on the Salang', 'GFX_decision_generic_industry', 50, 'fire_only_once = yes', 'check_variable = { CBE_afg_roads > 29 }',
     J(V('roads', 25), 'army_experience = 10'), AI(30),
     'Coal, water and a very loud whistle every forty kilometres. The steam engines can now climb the Salang Pass. Slowly. With a lot of complaining.'),
    ('CBE_afg_more_advisors', 'More Advisors for Kabul', 'GFX_decision_generic_army_support', 30, 'days_re_enable = 60', 'country_exists = AFG',
     J(V('kabul', 15), 'AFG = { army_experience = 5 }'), AI(20),
     'Another plane of advisors lands in Kabul. They bring manuals, laptops and opinions. The Afghan generals accept two of the three.'),
    ('CBE_afg_kabul_wifi', 'Free Wi-Fi in Kabul', 'GFX_decision_generic_electricity', 40, 'fire_only_once = yes', 'country_exists = AFG',
     J(V('kabul', 20), 'AFG = { add_stability = 0.03 }'), AI(30),
     'The whole capital gets free Wi-Fi. The network is called CYBERENTROPIA_GUEST and the password is printed on every bus. Every packet goes through Moscow first. Nobody reads the terms of service.'),
    ('CBE_afg_firmware', 'Firmware Update for the Afghan Army', 'GFX_decision_generic_intelligence_operation', 50, 'fire_only_once = yes', 'check_variable = { CBE_afg_kabul > 39 }',
     J(V('kabul', 20), 'set_country_flag = CBE_afg_backdoor',
       TT('CBE_afg_backdoor_tt', 'When CyberEntropia invades, the army of §YKabul§! will be §Rcompromised§!.')), AI(30),
     'Every radio, rifle scope and tablet of the Afghan army gets an urgent security update. It fixes three bugs and adds one feature. The feature is not in the changelog.'),
    ('CBE_afg_join_group_chat', 'Join the Shura Group Chat', 'GFX_decision_generic_brainwash', 30, 'days_re_enable = 60', 'country_exists = MJH',
     V('shura', 15), AI(20),
     'Our agent is in. He is muted, he has no admin rights and the chat has four thousand unread messages, but he is in.'),
    ('CBE_afg_steam_drones', 'Steam-Powered Recon Drones', 'GFX_decision_generic_air', 40, 'days_re_enable = 90', 'country_exists = MJH',
     J(V('shura', 20), 'army_experience = 5'), AI(20),
     'They are loud, they leave a white trail and every goat herder can see them from ten kilometres. But they have cameras, and the cameras see the caves.'),
    ('CBE_afg_gigabyte_elders', 'Pay the Elders in Gigabytes', 'GFX_decision_generic_fundraising', 50, 'fire_only_once = yes', 'check_variable = { CBE_afg_shura > 29 }',
     J(V('shura', 25), 'set_country_flag = CBE_afg_elders_paid',
       TT('CBE_afg_elders_tt', 'When CyberEntropia invades, the §YShura§! will be §Rcompromised§!.')), AI(30),
     'The village elders do not want gold. They want unlimited mobile data. CyberEntropia has a lot of mobile data. The deal is signed on a phone with a cracked screen.'),
]
for id, name, icon, cost, cd, cond, eff, a, desc in OPS:
    DE.d('CBE_AFG_CATEGORY', id, name,
         J('allowed = { original_tag = SOV }', OP_VIS, f'available = {{\n\t{cond}\n}}', f'cost = {cost}', cd,
           'complete_effect = {\n' + ind(eff, 1) + '\n}', 'ai_will_do = {\n' + ind(a, 1) + '\n}'),
         desc=desc, icon=icon)

# inwazja
READY = '\n'.join(f'check_variable = {{ CBE_afg_{t} > {NEED - 1} }}' for t in TRACKS)
loc.add('CBE_afg_ready_tt', f'Control over the Highways, Kabul and the Shura is at least §Y{NEED}%§!')
DE.d('CBE_AFG_CATEGORY', 'CBE_afg_invasion', 'Operation Southern Steam',
     J('allowed = { original_tag = SOV }', OP_VIS,
       'available = {\n' + ind(J('custom_trigger_tooltip = {\n\ttooltip = CBE_afg_ready_tt\n' + ind(READY, 1) + '\n}',
                                 'OR = { country_exists = AFG country_exists = MJH }'), 1) + '\n}',
       'cost = 75', 'fire_only_once = yes',
       'complete_effect = {\n' + ind(J(
           'set_country_flag = CBE_afg_invaded',
           'add_war_support = 0.05',
           'if = {\n\tlimit = { country_exists = AFG NOT = { has_war_with = AFG } AFG = { is_subject = no } }\n\tdeclare_war_on = { target = AFG type = annex_everything }\n}',
           'if = {\n\tlimit = { country_exists = MJH NOT = { has_war_with = MJH } MJH = { is_subject = no } }\n\tdeclare_war_on = { target = MJH type = annex_everything }\n}',
           '# CHW (marionetka) wchodzi do obu wojen',
           'if = {\n\tlimit = { country_exists = CHW CHW = { is_subject_of = ROOT } }\n\tif = {\n\t\tlimit = { has_war_with = AFG }\n\t\tCHW = { add_to_war = { targeted_alliance = ROOT enemy = AFG hostility_reason = asked_to_join } }\n\t}\n\tif = {\n\t\tlimit = { has_war_with = MJH }\n\t\tCHW = { add_to_war = { targeted_alliance = ROOT enemy = MJH hostility_reason = asked_to_join } }\n\t}\n}',
           'add_ai_strategy = { type = conquer id = AFG value = 200 }',
           'add_ai_strategy = { type = conquer id = MJH value = 200 }',
           TT('CBE_afg_annex_tt', 'When Kabul or the Shura capitulates, CyberEntropia §Yannexes it whole§!. No liberated puppets, no neutral leftovers.'),
           'if = {\n\tlimit = { has_country_flag = CBE_afg_backdoor country_exists = AFG }\n\tAFG = { add_timed_idea = { idea = CBE_afg_compromised days = 365 } }\n}',
           'if = {\n\tlimit = { has_country_flag = CBE_afg_elders_paid country_exists = MJH }\n\tMJH = { add_timed_idea = { idea = CBE_afg_compromised days = 365 } }\n}',
           'hidden_effect = { every_country = { news_event = { id = CBE_afg.1 hours = 6 } } }'), 1) + '\n}',
       'ai_will_do = {\n' + ind(J('base = 100', 'modifier = { factor = 0.2 surrender_progress > 0.1 }'), 1) + '\n}'),
     desc='The highways are ours, Kabul runs on our firmware and the Shura cannot post without us reading it first. The steam engines are warm. Entropia gives the order in two words, which is one less than Krolis.',
     icon='GFX_decision_generic_military')

# =====================================================================
# AFGANSKA REPUBLIKA PAROWA (po aneksji calego Afganistanu)
# =====================================================================
loc.add('CBE_afg_all_cores_tt', 'CyberEntropia or the §YCyberian Highways§! own every core state of §YAfghanistan§!')
DE.d('CBE_AFG_CATEGORY', 'CBE_afg_form_republic', 'Proclaim the Afghan Steam Republic',
     J('allowed = { original_tag = SOV }',
       'visible = {\n\thas_country_flag = CBE_afg_invaded\n\tNOT = { has_country_flag = CBE_afg_republic_formed }\n}',
       'available = {\n' + ind(J('NOT = { country_exists = AFG }', 'NOT = { country_exists = MJH }',
                                 'custom_trigger_tooltip = {\n\ttooltip = CBE_afg_all_cores_tt\n\tall_state = {\n\t\tOR = {\n\t\t\tNOT = { is_core_of = AFG }\n\t\t\tis_owned_by = SOV\n\t\t\tis_owned_by = CHW\n\t\t}\n\t}\n}'), 1) + '\n}',
       'cost = 50', 'fire_only_once = yes',
       'complete_effect = {\n' + ind(J(
           'set_country_flag = CBE_afg_republic_formed',
           'set_country_flag = CBE_afg_won',
           'release_puppet = AFG',
           'AFG = {\n\tset_cosmetic_tag = AFG_STEAM\n\tset_politics = { ruling_party = democratic elections_allowed = no }\n\tset_popularities = { democratic = 80 neutrality = 20 communism = 0 fascism = 0 }\n\tadd_ideas = CBE_afg_steam_republic\n\tif = {\n\t\tlimit = { country_exists = CHW }\n\t\tannex_country = { target = CHW transfer_troops = yes }\n\t}\n}',
           TT('CBE_afg_republic_tt', 'The §YAfghan Steam Republic§! is born on every Afghan core state and absorbs the §YCyberian Highways§!. It stays a loyal subject of CyberEntropia.'),
           'hidden_effect = { every_country = { news_event = { id = CBE_afg.3 hours = 6 } } }'), 1) + '\n}',
       'ai_will_do = {\n\tbase = 100\n}'),
     desc='The mountains are quiet, the highways are ours and the Shura group chat has been archived. Now somebody has to run the place. Entropia has a plan: one republic, one boiler, one password for everyone.',
     icon='GFX_decision_generic_nationalism')

# 14 lutego 2026 (przed decyzjami): news o Salangu (DV_news.8, gen_news_bra.py) i debuff, dopóki SOV nie wybierze
ID.idea('CBE_afg_quagmire', 'generic_disjointed_gov',
        'stability_factor = -0.15\nwar_support_factor = -0.10\npolitical_power_gain = -0.5\nproduction_speed_buildings_factor = -0.15\nproduction_factory_max_efficiency_factor = -0.10\narmy_morale_factor = -0.10',
        'Stuck in the Mountains', 'Nine days on the Salang Pass and counting. The boilers are frozen, the advisors are bored and the Duma wants an answer. Until Moscow decides whether to stay or go home, the whole country is stuck on the pass with them.')
ID.idea('CBE_afg_peace_dividend', 'generic_pp_unity_bonus', 'political_power_factor = 0.15',
        'Routers Back Home', 'The advisors are home, the Salang Pass is somebody else\'s problem and the Duma finally has time to argue about things that matter, like the colour of the new steam boilers.')
ID.idea('CBE_afg_steam_republic', 'generic_production_bonus',
        'stability_factor = 0.10\nproduction_speed_infrastructure_factor = 0.25\nlocal_resources_factor = 0.10',
        'The Afghan Steam Republic', 'Every village has a boiler, every road has a toll booth and every elder has unlimited mobile data. It is the most connected mountain range on Earth.')
EV.ev('CBE_afg.2', hidden=True,
      immediate=J('news_event = { id = DV_news.8 } # major = yes: raz dla całego świata',
                  'if = {\n\tlimit = {\n\t\tNOT = { has_country_flag = CBE_afg_withdrawn }\n\t\tNOT = { has_country_flag = CBE_afg_stayed }\n\t}\n\tadd_ideas = CBE_afg_quagmire\n}'))
# kapitulacja AFG/MJH przed SOV: aneksja w całości, bez wyzwalania marionetek
ONA = HDR + '''on_actions = {
	on_startup = {
		effect = {
			# 14 lutego 2026 (start 1 stycznia + 44 dni), dzień przed decyzjami wycofać/zostać
			SOV = { country_event = { id = CBE_afg.2 days = 44 } }
		}
	}
	# ROOT = kapitulujący, FROM = zwycięzca
	on_capitulation = {
		effect = {
			if = {
				limit = {
					OR = { tag = AFG tag = MJH }
					country_exists = SOV
					SOV = { has_country_flag = CBE_afg_invaded has_war_with = ROOT }
				}
				SOV = { annex_country = { target = ROOT transfer_troops = no } }
			}
		}
	}
}
'''

# =====================================================================
# IDEA I NEWS
# =====================================================================
ID.idea('CBE_afg_compromised', 'generic_disjointed_gov',
        'army_defence_factor = -0.15\narmy_org_factor = -0.10\nenemy_operative_detection_chance_factor = -0.25',
        'Compromised by CyberEntropia', 'Our radios update themselves at night. Our maps show roads that do not exist. Somewhere in Moscow, a server room knows where our army is before we do.')

EV.namespace('CBE_afg')
EV.ev('CBE_afg.1', 'The Steam Rolls South',
      P.join(['CyberEntropia has invaded Afghanistan. Columns of steam trucks are climbing the Salang Pass, drones with white trails are circling the caves, and the Kabul government found out about the war from a push notification.',
              'Analysts all over the world agree that this will end like every other invasion of Afghanistan. CyberEntropia agrees too, but says it has a better wifi plan.']),
      [('graveyard of empires, now with free wifi', '', 'base = 100')], kind='news_event', pic='GFX_news_event_soldiers_marching')
EV.ev('CBE_afg.3', 'The Afghan Steam Republic',
      P.join(['Afghanistan has a new government, and for the first time in decades it controls every valley, every pass and every highway. The Afghan Steam Republic was proclaimed in Kabul from the roof of a steam locomotive, with free Wi-Fi for everyone who attended.',
              'The Cyberian Highway Administration has been dissolved into the new state. Its toll booths stay. Analysts are already calling it the first empire to leave the graveyard alive. CyberEntropia calls it "a successful deployment".']),
      [('the graveyard has wifi now', 'trigger = { NOT = { tag = SOV } }'), ('Deployment successful.', 'trigger = { tag = SOV }')],
      kind='news_event', pic='GFX_news_event_soldiers_marching')

# =====================================================================
# GUI (3 paski) i scripted loc
# =====================================================================
SL = [HDR + '# paski kontroli w GUI Afghan Operation (10 kresek)']
for i in range(11):
    loc.add(f'CBE_afg_bar_{i}', '§G' + '|' * (2 * i) + '§!§g' + '|' * (20 - 2 * i) + '§!')
for t in TRACKS:
    SL.append('defined_text = {\n\tname = CBE_GetAfgBar_' + t)
    for i in range(10, 0, -1):
        SL.append(f'\ttext = {{\n\t\ttrigger = {{ check_variable = {{ CBE_afg_{t} > {i * 10 - 1} }} }}\n\t\tlocalization_key = CBE_afg_bar_{i}\n\t}}')
    SL.append('\ttext = {\n\t\tlocalization_key = CBE_afg_bar_0\n\t}\n}')
SL.append('defined_text = {\n\tname = CBE_GetAfgReady\n\ttext = {\n\t\ttrigger = {\n' + ind(READY, 3) +
          '\n\t\t}\n\t\tlocalization_key = CBE_afg_ready_yes\n\t}\n\ttext = {\n\t\tlocalization_key = CBE_afg_ready_no\n\t}\n}')
loc.add('CBE_afg_ready_yes', '§GOperation Southern Steam is ready.§!')
loc.add('CBE_afg_ready_no', f'Invasion needs §Y{NEED}%§! on all three.')
loc.add('CBE_AFG_GUI_TITLE', 'AFGHAN OPERATION')
loc.add('CBE_AFG_GUI_ROADS', '[CHW.GetName]: [CBE_GetAfgBar_roads] §Y[?CBE_afg_roads|0]%§!')
loc.add('CBE_AFG_GUI_KABUL', 'Kabul: [CBE_GetAfgBar_kabul] §Y[?CBE_afg_kabul|0]%§!')
loc.add('CBE_AFG_GUI_SHURA', '[MJH.GetName]: [CBE_GetAfgBar_shura] §Y[?CBE_afg_shura|0]%§!')
loc.add('CBE_AFG_GUI_FOOTER', '[CBE_GetAfgReady]')


def txt(name, x, y, key, w=440, font='hoi_16mbs', fmt='left'):
    return f'''		instantTextBoxType = {{
			name = "{name}"
			position = {{ x = {x} y = {y} }}
			font = "{font}"
			borderSize = {{ x = 0 y = 0 }}
			text = "{key}"
			maxWidth = {w}
			maxHeight = 22
			format = {fmt}
			multiline = no
			vertical_alignment = center
			alwaystransparent = yes
		}}
'''


def flag(name, y):
    return f'''		iconType = {{
			name = "{name}"
			spriteType = "GFX_flag_small"
			position = {{ x = 10 y = {y} }}
			Orientation = "UPPER_LEFT"
			alwaystransparent = yes
		}}
'''


GUI = ('# GUI Afghan Operation (CyberEntropia), wzorowane na CBE_repository.gui; gen_cbe_afg.py\nguiTypes = {\n\tcontainerWindowType = {\n'
       '\t\tname = "CBE_afg_gui"\n\t\tsize = { width = 502 height = 150 }\n\t\torientation = upper_left\n\n'
       + txt('CBE_afg_title', 10, 5, 'CBE_AFG_GUI_TITLE', 482, 'hoi_18b', 'center')
       + flag('chw_flag', 40) + txt('CBE_afg_roads', 40, 36, 'CBE_AFG_GUI_ROADS')
       + flag('afg_flag', 66) + txt('CBE_afg_kabul', 40, 62, 'CBE_AFG_GUI_KABUL')
       + flag('mjh_flag', 92) + txt('CBE_afg_shura', 40, 88, 'CBE_AFG_GUI_SHURA')
       + txt('CBE_afg_footer', 10, 120, 'CBE_AFG_GUI_FOOTER', 482, 'hoi_16mbs', 'center')
       + '\t}\n}\n')
SG = HDR + '''scripted_gui = {
	CBE_afg_gui = {
		context_type = decision_category
		window_name = "CBE_afg_gui"

		visible = {
			has_country_flag = CBE_afg_stayed
		}

		properties = {
			chw_flag = {
				image = [CHW.GetFlag]
			}
			afg_flag = {
				image = [AFG.GetFlag]
			}
			mjh_flag = {
				image = [MJH.GetFlag]
			}
		}
	}
}
'''

# =====================================================================
# ZAPIS
# =====================================================================
write_script(f'{MOD}/common/decisions/CBE_afg_decisions.txt', DE.text(HDR))
write_script(f'{MOD}/common/decisions/categories/CBE_afg_categories.txt', DE.cats_text(HDR))
write_script(f'{MOD}/common/ideas/CBE_afg.txt', ID.text(HDR))
write_script(f'{MOD}/events/CBE_afg_events.txt', EV.text(HDR))
write_script(f'{MOD}/common/scripted_localisation/CBE_afg_scripted_loc.txt', '\n\n'.join(SL) + '\n')
write_script(f'{MOD}/common/scripted_guis/CBE_afg_gui.txt', SG)
write_script(f'{MOD}/interface/CBE_afg.gui', GUI)
write_script(f'{MOD}/common/on_actions/CBE_afg_on_actions.txt', ONA)
write_script(f'{MOD}/common/scripted_effects/CBE_afg_effects.txt', HDR + SPLIT_EFFECT)
loc.add('AFG_STEAM', 'Afghan Steam Republic')
loc.add('AFG_STEAM_ADJ', 'Afghan')
loc.add('AFG_STEAM_DEF', 'the Afghan Steam Republic')
# flaga republiki = kopia AFG_communism z gry (do podmiany)
import shutil
for sub in ('', 'medium/', 'small/'):
    dst = f'{MOD}/gfx/flags/{sub}AFG_STEAM.tga'
    if not os.path.exists(dst):
        shutil.copy(f'{GAME}/gfx/flags/{sub}AFG_communism.tga', dst)
loc.write(f'{MOD}/localisation/english/CBE_afg_l_english.yml')
print('decyzje', 2 + len(OPS) + 1, '| eventy', len(EV.E))
