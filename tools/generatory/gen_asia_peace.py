# wojna na Pacyfiku: skryptowany pokój (CHI pobija pakt albo pakt dzieli Chiny)
# użycie: python -I gen_asia_peace.py "<folder moda>"
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdxgen import *

MOD = sys.argv[1]
gfx = Gfx(MOD)
loc = Loc()
EV = Events(gfx, loc)
DE = Decisions(gfx, loc)
ID = Ideas(gfx, loc)

KOREA = [525, 527, 1028, 1029, 1030, 1031]
JAP_GAINS = [714, 715, 716, 717, 328, 745, 524, 613, 743, 592, 326, 729, 728, 595, 596, 591, 609, 1033, 593]
TIBET = [322, 601, 757, 758]
MON_GAINS = [612, 611, 621, 1043, 1040, 746, 761, 618, 756, 760]
PACT = ['JAP', 'MON', 'RAJ']


def transfer(to, states, frm):
    return '\n'.join(f'if = {{ limit = {{ {s} = {{ is_owned_by = {frm} }} }} {to} = {{ transfer_state = {s} }} }}' for s in states)


chi_wins = f'''# CHI wygrywa: przyjazne rządy w JAP i RAJ, Korea i Mongolia do Chin (scope CHI)
ASIA_peace_chi_wins = {{
	set_global_flag = ASIA_pacific_war_over
	set_global_flag = ASIA_chi_won_pacific_war
	{chr(10).join(f'if = {{ limit = {{ country_exists = {t} has_war_with = {t} }} white_peace = {{ tag = {t} }} }}' for t in PACT)}
	{transfer('CHI', KOREA, 'JAP').replace(chr(10), chr(10) + chr(9))}
	if = {{
		limit = {{ country_exists = MON }}
		annex_country = {{ target = MON transfer_troops = no }}
	}}
	if = {{
		limit = {{ country_exists = JAP }}
		JAP = {{
			if = {{ limit = {{ is_faction_leader = yes }} dismantle_faction = yes }}
			set_politics = {{ ruling_party = democratic elections_allowed = yes }}
			add_ideas = ASIA_friendly_government
			add_opinion_modifier = {{ target = CHI modifier = large_increase }}
		}}
	}}
	if = {{
		limit = {{ country_exists = RAJ }}
		RAJ = {{
			if = {{ limit = {{ is_in_faction = yes }} leave_faction = yes }}
			set_politics = {{ ruling_party = democratic elections_allowed = yes }}
			add_ideas = ASIA_friendly_government
			add_opinion_modifier = {{ target = CHI modifier = large_increase }}
		}}
	}}
	clr_global_flag = ASIA_schizo_JAP
	clr_global_flag = ASIA_schizo_MON
	clr_global_flag = ASIA_schizo_RAJ
	add_stability = 0.1
	add_war_support = 0.05
	every_country = {{ news_event = {{ id = ASIA_peace.1 days = 1 }} }}
}}

# pakt wygrywa: strefy wpływów (scope CHI)
ASIA_peace_pact_wins = {{
	set_global_flag = ASIA_pacific_war_over
	set_global_flag = ASIA_pact_won_pacific_war
	{chr(10).join(f'if = {{ limit = {{ country_exists = {t} has_war_with = {t} }} {t} = {{ white_peace = {{ tag = CHI }} }} }}' for t in PACT)}
	if = {{
		limit = {{ country_exists = JAP }}
		{transfer('JAP', JAP_GAINS, 'CHI').replace(chr(10), chr(10) + chr(9) + chr(9))}
	}}
	if = {{
		limit = {{ country_exists = MON }}
		{transfer('MON', MON_GAINS, 'CHI').replace(chr(10), chr(10) + chr(9) + chr(9))}
	}}
	if = {{
		limit = {{ country_exists = RAJ }}
		{chr(10).join(f'if = {{ limit = {{ {s} = {{ is_owned_by = CHI }} }} {s} = {{ add_core_of = TIB }} RAJ = {{ transfer_state = {s} }} }}' for s in TIBET).replace(chr(10), chr(10) + chr(9) + chr(9))}
		RAJ = {{ release_puppet = TIB }}
		# Tybet w kolorze Indii
		if = {{ limit = {{ country_exists = TIB }} TIB = {{ set_cosmetic_tag = TIB_RAJ }} }}
	}}
	# reszta Chin jako Chongqing State
	set_cosmetic_tag = CHI_CHONGQING
	add_ideas = ASIA_century_of_humiliation
	add_stability = -0.1
	every_country = {{ news_event = {{ id = ASIA_peace.2 days = 1 }} }}
}}
'''

DE.cat('ASIA_peace_category', 'Peace in the Pacific', 'The war between China and the Pact of Clear Minds cannot last forever. Whoever breaks the other first can dictate the peace.',
       'icon = GFX_decision_category_generic_foreign_policy\nvisible = {\n\thas_global_flag = ASIA_pacific_war_started\n\tNOT = { has_global_flag = ASIA_pacific_war_over }\n\tOR = {\n\t\ttag = CHI\n\t\ttag = JAP\n\t}\n}')
DE.d('ASIA_peace_category', 'ASIA_peace_chi_dictates', 'Dictate Peace to the Pact', '''visible = { tag = CHI }
available = {
	has_war_with = JAP
	custom_trigger_tooltip = {
		tooltip = ASIA_tt_pact_broken
		JAP = { surrender_progress > 0.4 }
	}
	surrender_progress < 0.3
}
cost = 50
fire_only_once = yes
complete_effect = {
	custom_effect_tooltip = ASIA_peace_chi_wins_tt
	hidden_effect = { ASIA_peace_chi_wins = yes }
}
ai_will_do = { base = 100 }''', desc='Japan is on its knees. Gustaw can end the war now: friendly governments in Tokyo and Delhi, Korea and Mongolia under Chinese protection.', icon='GFX_decision_generic_political_discourse')
DE.d('ASIA_peace_category', 'ASIA_peace_pact_dictates', 'Carve Up China', '''visible = { tag = JAP }
available = {
	has_war_with = CHI
	custom_trigger_tooltip = {
		tooltip = ASIA_tt_china_broken
		CHI = { surrender_progress > 0.4 }
	}
	surrender_progress < 0.3
}
cost = 50
fire_only_once = yes
complete_effect = {
	custom_effect_tooltip = ASIA_peace_pact_wins_tt
	hidden_effect = { CHI = { ASIA_peace_pact_wins = yes } }
}
ai_will_do = { base = 100 }''', desc='China is collapsing. The Pact can end the war on its own terms: Manchuria, Taiwan and the coastal cities for Japan, a Tibetan puppet for India, the Mongolian lands for Mongolia.', icon='GFX_decision_generic_political_discourse')

# Japonia: operacja Formosa, żeby AI faktycznie brało Tajwan (524), a nie tylko desantowało gdzie popadnie
DE.d('ASIA_peace_category', 'ASIA_operation_formosa', 'Operation Formosa', '''visible = {
	tag = JAP
	NOT = { has_country_flag = ASIA_formosa_op }
}
available = {
	has_war_with = CHI
	NOT = { 524 = { is_controlled_by = JAP } }
}
cost = 25
fire_only_once = yes
complete_effect = {
	set_country_flag = ASIA_formosa_op
	add_timed_idea = { idea = ASIA_formosa_prep days = 180 }
	524 = {
		add_dynamic_modifier = { modifier = ASIA_formosa_blockade days = 180 }
	}
	custom_effect_tooltip = ASIA_formosa_tt
}
ai_will_do = { base = 200 }''', desc='The admirals have one target on the map and it is not the mainland. Blockade the island, cut the supply ships from Fujian and put every landing craft we have into one operation. Taiwan first, the rest of China later.', icon='GFX_decision_generic_naval')
ID.idea('ASIA_formosa_prep', 'generic_navy_bonus', 'naval_invasion_prep_speed = 0.5\nnaval_invasion_planning_bonus_speed = 0.5\nnaval_invasion_capacity = 20\namphibious_invasion = 0.3', 'Operation Formosa', 'Every landing craft in the Empire has one destination.')
loc.add('ASIA_formosa_tt', '§YTaiwan§! is blockaded for 180 days: its defenders suffer §Rattrition§! and §Rsupply shortages§!.')
loc.add('ASIA_formosa_blockade', 'Blockade of Formosa')
dynmod = '''# Japonia: blokada Tajwanu (decyzja ASIA_operation_formosa, gen_asia_peace.py)
ASIA_formosa_blockade = {
	icon = GFX_modifiers_generic_supply
	attrition_for_controller = 0.15
	local_supplies = -0.5
}
'''
write_script(MOD + '/common/dynamic_modifiers/ASIA_formosa.txt', dynmod)

EV.namespace('ASIA_peace')
EV.ev('ASIA_peace.1', 'Gustaw Wins the Pacific War', 'The Pact of Clear Minds has collapsed. New, friendly governments sit in Tokyo and Delhi, Korea and Mongolia have come under Chinese protection, and Gustaw Chiny celebrates with a vlog from the Imperial Palace. Polish culture has never been this popular in Asia.', [('Wow', '')], kind='news_event', pic='GFX_news_event_dv_asia_peace_1')
EV.ev('ASIA_peace.2', 'China Carved Up', 'The Pact of Clear Minds has dictated peace to China. Japan takes Manchuria, Taiwan and the great coastal cities, India sets up a Tibetan puppet and Mongolia reclaims the steppe. What is left of China now answers to Chongqing. Gustaw Chiny records a very sad vlog in an empty village.', [('Joever for Gustaw', '')], kind='news_event', pic='GFX_news_event_dv_asia_peace_2')

ID.idea('ASIA_friendly_government', 'generic_pp_unity_bonus', 'political_power_gain = 0.1\nstability_factor = 0.05', 'Friendly Government', 'Installed after the Pacific War. Very calm, very reasonable, very pro-China.')
ID.idea('ASIA_century_of_humiliation', 'generic_disjointed_gov', 'stability_factor = -0.1\nwar_support_factor = 0.1\nconscription_factor = 0.05', 'Second Century of Humiliation', 'The coast is gone. The people will not forget.')

loc.add('ASIA_tt_pact_broken', 'Japan surrender progress is at least §Y40%§!')
loc.add('ASIA_tt_china_broken', 'China surrender progress is at least §Y40%§!')
loc.add('ASIA_peace_chi_wins_tt', 'White peace with the Pact. §YKorea§! goes to China, §YMongolia§! is annexed, Japan and India get §Yfriendly democratic governments§! and the Pact is dissolved.')
loc.add('ASIA_peace_pact_wins_tt', 'White peace. §YJapan§! takes Manchuria, Taiwan and the coastal cities, §YIndia§! sets up a Tibetan puppet, §YMongolia§! takes the Mongolian lands of China. The rest of China becomes the §YChongqing State§!.')

# cosmetic tagi po rozbiorze (kolory w common/countries/cosmetic.txt)
loc.add('CHI_CHONGQING', 'Chongqing State')
loc.add('CHI_CHONGQING_DEF', 'the Chongqing State')
loc.add('CHI_CHONGQING_ADJ', 'Chongqing')
loc.add('TIB_RAJ', 'Tibet')
loc.add('TIB_RAJ_DEF', 'Tibet')
loc.add('TIB_RAJ_ADJ', 'Tibetan')

write_script(MOD + '/common/scripted_effects/ASIA_peace_effects.txt', chi_wins)
write_script(MOD + '/common/decisions/categories/ASIA_peace_categories.txt', DE.cats_text('# pokój na Pacyfiku (gen_asia_peace.py)\n'))
write_script(MOD + '/common/decisions/ASIA_peace_decisions.txt', DE.text('# pokój na Pacyfiku (generowane przez generatory/gen_asia_peace.py)\n'))
write_script(MOD + '/events/ASIA_peace_events.txt', EV.text('# pokój na Pacyfiku (gen_asia_peace.py)\n'))
write_script(MOD + '/common/ideas/ASIA_peace.txt', ID.text('# pokój na Pacyfiku (gen_asia_peace.py)\n'))
loc.write(MOD + '/localisation/english/ASIA_peace_l_english.yml')
print('ok')
