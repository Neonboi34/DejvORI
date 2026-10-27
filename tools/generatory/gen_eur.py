# Aurelistan (2026-10-20): Króliś próbuje przejąć władzę ("Thix Theven"), początki upadku Aurelistanu
# użycie: python -I gen_eur.py "<folder moda>"
# Fokusy idą do 05_EUR.txt między znaczniki >>> gen_eur.py / <<< gen_eur.py; reszta do własnych plików EUR_krolis*.
# Portret Królisia: zdjęcie od autora (Downloads\image (15).png), wycinane do 156x210.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdxgen import *
from PIL import Image

MOD = sys.argv[1]
gfx = Gfx(MOD)
loc = Loc()
FO = Focuses(gfx, loc)
EV = Events(gfx, loc)
DE = Decisions(gfx, loc)
ID = Ideas(gfx, loc)
P = NL + NL


def J(*a):
    return '\n'.join(x for x in a if x)


def p(*a):
    return P.join(a)


_tt = set()


def TT(key, text):
    if key not in _tt:
        _tt.add(key)
        loc.add(key, text)
    return f'custom_effect_tooltip = {key}'


def K(n):  # wpływ Królisia (0-100)
    return J(TT(f'EUR_kr_{"plus" if n > 0 else "minus"}_{abs(n)}_tt',
                f'Krolis\'s Grip: {"§R+" if n > 0 else "§G"}{n}§!'),
             f'hidden_effect = {{\n\tadd_to_variable = {{ EUR_krolis = {n} }}\n\tclamp_variable = {{ var = EUR_krolis min = 0 max = 100 }}\n}}')


def ai(b):
    return f'base = {b}'


# reguła gry DV_EUR_krolis: KROLIS = AI ustępuje, DEFEATED = AI walczy z Królisiem
def ai_anti(b):
    return J(f'base = {b}', 'modifier = { factor = 0 DV_ai_eur_krolis = yes }', 'modifier = { factor = 2 DV_ai_eur_no_krolis = yes }')


# fokusy Królisia: lekko mniej niż wcześniej, żeby AI robiło też gałąź ekonomiczną EUR_focus_3 (autor 2026-10-20)
def kr_ai(a):
    return J(a, 'modifier = { factor = 0.7 }')


def ai_pro(b):
    return J(f'base = {b}', 'modifier = { factor = 40 DV_ai_eur_krolis = yes }', 'modifier = { factor = 0 DV_ai_eur_no_krolis = yes }')


# =====================================================================
# PORTRET
# =====================================================================
SRC = os.environ.get('KROLIS_IMG', r'C:/Users/MSI/Downloads/image (15).png')
DST = os.path.join(MOD, 'gfx/leaders/EUR/GFX_portrait_EUR_krolis.tga')
if os.path.exists(SRC):
    im = Image.open(SRC).convert('RGBA')
    w, h = im.size
    cw = int(h * 156 / 210)
    left = max(0, (w - cw) // 2)
    im = im.crop((left, 0, left + cw, h)).resize((156, 210), Image.LANCZOS)
    os.makedirs(os.path.dirname(DST), exist_ok=True)
    im.save(DST)
    assert open(DST, 'rb').read()[17] & 0x20 == 0, 'TGA origin top-left'
assert os.path.exists(DST), 'brak portretu Królisia'

# =====================================================================
# FOKUSY: kryzys Królisia (tu x 33-41, przy zapisie +8, bo drzewko Unii u EUR zajmuje x 27-34)
# =====================================================================
FO.f('EUR_kr_who_is_krolis', 'GFX_focus_generic_coffee', 37, 1, cost=5,
     reward=J(TT('EUR_kr_ignore_warn_tt', 'If Aurelistan ignores this until §Y1 June 2026§!, it happens anyway: §RCaught Off Guard§! for 180 days (§R-20%§! political power, §R-5%§! stability) and §RKrolis\'s Grip +15§!.'),
              'set_country_flag = EUR_krolis_revealed', 'add_political_power = 50',
              'hidden_effect = {\n\tset_global_flag = DV_news_5_done\n\tnews_event = { id = DV_news.5 days = 2 } # major = yes: raz dla świata (every_country dawał kopię na każdy kraj)\n}',
              TT('EUR_kr_reveal_tt', 'Reveals §YKrolis\'s Grip§! on Aurelistan and unlocks §YThe Krolis Question§! decisions.')),
     ai=kr_ai(ai(60)), name='Who Is Krolis?',
     desc='The intelligence report is three pages long. Page one: a photo of a small rabbit with a very serious face. Page two: the same photo, zoomed in. Page three: "he is behind everything". The cabinet laughs. The head of intelligence does not.')
FO.f('EUR_kr_garden_patrols', 'GFX_goal_fortify_the_westwall', 35, 2, pre=[['EUR_kr_who_is_krolis']], cost=5,
     reward=J(K(-10), 'add_ideas = EUR_kr_patrols_idea'),
     ai=kr_ai(ai_anti(50)), name='Garden Patrols',
     desc='Every allotment garden in Krotoszyn gets a night watchman. The watchmen get torches, thermoses and a laminated photo of the suspect. Most of them have never seen a rabbit this angry.')
FO.f('EUR_kr_thix_theven', 'GFX_focus_JAP_propaganda', 39, 2, pre=[['EUR_kr_who_is_krolis']], cost=5,
     reward=J(K(-5), 'add_tech_bonus = { name = EUR_kr_thix_studies bonus = 0.5 uses = 1 category = electronics }'),
     ai=kr_ai(ai(40)), name='What Does "Thix Theven" Mean?',
     desc='Linguists, cryptographers and one very tired professor from Poznan try to decode the phrase that appears on every wall: THIX THEVEN. Theory one: a threat. Theory two: a lisp. Theory three: both.')
FO.f('EUR_kr_falconers', 'GFX_goal_generic_secret_weapon', 33, 3, pre=[['EUR_kr_garden_patrols']], cost=5,
     reward=J('set_country_flag = EUR_kr_falconers_open', TT('EUR_kr_falconers_tt', 'Unlocks the decision §YHire Falconers§!.')),
     ai=kr_ai(ai_anti(40)), name='The Falconry Programme',
     desc='The Ministry of Defence orders twelve falcons, two eagles and one owl that was on sale. The birds are very professional. The rabbit is not impressed.')
FO.f('EUR_kr_rabbit_proof', 'GFX_focus_generic_improve_the_administration', 35, 3, pre=[['EUR_kr_garden_patrols']], mx=['EUR_kr_appease'], cost=7,
     reward=J(K(-10), 'add_stability = 0.05', 'add_ideas = EUR_kr_rabbit_proof_idea'),
     ai=kr_ai(ai_anti(60)), name='A Rabbit-Proof Constitution',
     desc='Article 1: Aurelistan is a democracy. Article 2: no lagomorph may hold public office. Article 3: this means you, Krolis. Constitutional lawyers call it the most specific amendment in European history.')
FO.f('EUR_kr_burrows', 'GFX_focus_generic_forest_brothers', 39, 3, pre=[['EUR_kr_thix_theven']], cost=5,
     reward=J(K(-10), 'add_political_power = 50'),
     ai=kr_ai(ai_anti(40)), name='Map the Burrows',
     desc='The burrows under Krotoszyn go deeper than anyone thought. One of them ends in the basement of the Ministry of Finance. Another one ends in the Ministry of Agriculture, next to the carrot reserve.')
FO.f('EUR_kr_appease', 'GFX_goal_generic_political_pressure', 37, 3, pre=[['EUR_kr_thix_theven']], mx=['EUR_kr_rabbit_proof'], cost=5,
     reward=J(K(15), 'add_political_power = 150', 'add_stability = 0.05', 'set_country_flag = EUR_kr_appeased',
              TT('EUR_kr_appease_tt', '§RKrolis will remember this. A coup against an appeasing government cannot be stopped.§!')),
     ai=kr_ai(ai_pro(5)), name='Thix Theven, Fine',
     desc='The government decides to compromise. Krolis gets a seat on the agricultural committee, an office with a view of the park and unlimited lettuce. In return he promises to stop. He does not say what he promises to stop.')
FO.f('EUR_kr_national_guard', 'GFX_goal_generic_army_doctrines', 34, 4, pre=[['EUR_kr_falconers'], ['EUR_kr_rabbit_proof']], cost=7, filt='FOCUS_FILTER_ARMY_XP',
     reward=J('set_country_flag = EUR_kr_coup_proof', 'army_experience = 20',
              TT('EUR_kr_coup_proof_tt', 'If §YKrolis§! attempts a coup, the §YNational Guard§! will stop it.')),
     ai=kr_ai(ai_anti(60)), name='The National Guard Stands Ready',
     desc='The National Guard trains for one scenario only: a coup led by a small, fluffy, extremely determined rabbit. The training ground has a lot of lettuce on it. Nobody asks why.')
FO.f('EUR_kr_cracks', 'GFX_focus_generic_self_management', 37, 4, pre=[['EUR_kr_appease']], cost=5,
     reward=J(K(10), 'add_political_power = 100', 'add_war_support = 0.05'),
     ai=kr_ai(ai_pro(5)), name='Cracks in Krotoszyn',
     desc='The ministries stop talking to each other. Krolis\'s people are in every building, wearing small ears on their hats. The newspapers call it "a period of cooperation". The newspapers are owned by Krolis now.')
FO.f('EUR_kr_end_of_the_burrows', 'GFX_goal_generic_national_unity', 38, 6, pre=[['EUR_kr_national_guard'], ['EUR_kr_burrows']], cost=10,
     reward=J(K(-25), 'remove_ideas = EUR_kr_unrest', 'add_stability = 0.05', 'add_ideas = EUR_kr_free_idea'),
     ai=kr_ai(ai_anti(100)), name='The End of the Burrows',
     desc='The last burrow under Krotoszyn is filled with concrete. Krolis is still out there, somewhere, but Aurelistan is standing. For now. The rabbit has been seen near the border, writing something on a wall. Two words.')

# =====================================================================
# IDEE
# =====================================================================
ID.idea('EUR_kr_caught_off_guard', 'generic_disjointed_gov', 'political_power_factor = -0.20\nstability_factor = -0.05', 'Caught Off Guard',
        'Nobody read the intelligence report about the rabbit. Now the rabbit is on the evening news and the cabinet is reading it out loud, page by page, very slowly.')
ID.idea('EUR_kr_patrols_idea', 'generic_fortify_the_borders', 'stability_factor = 0.03\nconsumer_goods_factor = 0.01', 'Garden Patrols',
        'Torches, thermoses and a laminated photo of a rabbit.')
ID.idea('EUR_kr_rabbit_proof_idea', 'generic_research_bonus', 'stability_factor = 0.05\npolitical_power_factor = 0.05', 'A Rabbit-Proof Constitution',
        'Article 3: this means you, Krolis.')
ID.idea('EUR_kr_free_idea', 'generic_morale_bonus', 'stability_factor = 0.05\nwar_support_factor = 0.03\nproduction_speed_buildings_factor = 0.05', 'Aurelistan Stands',
        'The burrows are full of concrete. The walls still say THIX THEVEN.')
ID.idea('EUR_kr_unrest', 'generic_disjointed_gov', 'stability_factor = -0.08\npolitical_power_factor = -0.10', 'Thix Theven Rallies',
        'Every evening, thousands of people in tiny rabbit ears march through Krotoszyn chanting two words nobody can spell.')
ID.idea('EUR_kr_regime', 'generic_disjointed_gov', 'stability_factor = -0.15\npolitical_power_factor = -0.10\nwar_support_factor = 0.10\nconscription_factor = 0.05',
        'The Beginning of the End', 'Krolis rules Aurelistan. The ministries are burrows now, the budget is lettuce and nobody knows how long this can last.')

# =====================================================================
# EVENTY
# =====================================================================
EV.namespace('EUR_krolis')
EV.ev('EUR_krolis.1', 'THIX THEVEN',
      p('It appeared overnight on the wall of the Krotoszyn town hall, in letters two metres tall: THIX THEVEN. By the morning it was on the bus station, the cathedral, the Rogal bakery and the side of a police car that was parked in front of the police station.',
        'Nobody knows what it means. Everybody knows who wrote it. A small rabbit with a very serious face was seen leaving the scene, holding a spray can in its paws.'),
      [("paint over it", J(K(-3), 'add_political_power = -25'), ai_anti(60)),
       ("it is just graffiti", K(5), ai_pro(40))],
      pic='GFX_report_event_journalists_speech')
EV.ev('EUR_krolis.2', 'The Rabbit Wants a Ministry',
      p('Krolis has sent a letter to the government. It is written on a lettuce leaf and contains three demands: a ministry, a car with a driver, and the immediate legalisation of eating the parliament flower beds.',
        'His supporters are gathering in front of the chancellery. Some of them wear rabbit ears. All of them are chanting THIX THEVEN.'),
      [("give him the Ministry of Agriculture", J(K(10), 'add_stability = 0.03'), ai_pro(20)),
       ("absolutely not", J(K(-5), 'add_stability = -0.05'), ai_anti(80))],
      pic='GFX_report_event_generic_parliament')
EV.ev('EUR_krolis.3', 'Thix Theven in the Streets',
      p('The rallies are no longer small. Tens of thousands of people march through Krotoszyn, Kalisz and Ostrow every evening, chanting two words nobody can spell and waving pictures of a rabbit with a very serious face.',
        'The police report that the crowd is peaceful, organised and suspiciously well supplied with carrots. The army reports that some of its officers have been seen wearing small ears under their caps.'),
      [("this is how it starts", 'add_ideas = EUR_kr_unrest', 'base = 100')],
      pic='GFX_report_event_generic_rally')
EV.ev('EUR_krolis.4', 'The Carrot Coup Fails',
      p('At dawn, Krolis and his followers stormed the chancellery in Krotoszyn. They had a plan, a map of the burrows and a very large carrot as a battering ram. They did not have a plan for the National Guard.',
        'By noon the coup was over. The followers were arrested, the carrot was confiscated and Krolis vanished into a burrow nobody knew existed. On the wall of the chancellery someone found two fresh words.'),
      [("Aurelistan stands", J('set_variable = { EUR_krolis = 40 }', TT('EUR_kr_set_40_tt', 'Krolis\'s Grip falls to §G40§!.'),
                               'remove_ideas = EUR_kr_unrest', 'add_stability = 0.05', 'add_war_support = 0.05'), 'base = 100')],
      pic='GFX_report_event_generic_parliament')
EV.ev('EUR_krolis.5', 'The Carrot Coup',
      p('At dawn, Krolis and his followers stormed the chancellery in Krotoszyn. Nobody stopped them. The guards had already switched sides, the ministers were hiding in the basement and the President was found in the garden, negotiating with a rabbit.',
        'Krolis gave his speech from the balcony. It lasted eleven seconds and consisted of two words. Then the phones started ringing: Silesia and Gdansk are leaving the Union, Szczecin, Nowosolna and Lusatia have their own governments, and the loyal ministers are regrouping in Poznan. Aurelistan is not falling. It is exploding.'),
      [("Aurelia fights on", J('EUR_cw_start = yes', TT('EUR_cw_start_tt', 'The §RAurelistani Civil War§! begins. We continue as §YAurelia§! in Poznan.')), 'base = 100'),
       ("THIX THEVEN (play as Krolisia)", J('EUR_cw_start = yes', 'KRS = { change_tag_from = ROOT }',
                                          TT('EUR_cw_krs_tt', 'The §RAurelistani Civil War§! begins. §YWe continue as Krolisia§!.')), 'base = 0'),
       ],
      pic='GFX_report_event_generic_rally')
EV.ev('EUR_krolis.6', 'Krolis Takes Aurelistan',
      p('The government of Aurelistan has fallen. A small rabbit with a very serious face now rules the country, and his first decree was a single phrase that every ministry has to print on its letterhead: THIX THEVEN.',
        'Brussels has called an emergency summit. Bartek Lin was seen leaving it early, carrying a carrot and muttering something about the end of Europe.'),
      [("what does it even mean", ''), ], kind='news_event', pic='GFX_news_event_gathering_protest')
# drobne wieści (losowane w on_monthly)
SMALL = [
    ('EUR_krolis.10', 'Krolis on Live TV', 'During the evening news, the camera zoomed in on a small rabbit sitting in the studio audience. It stared into the lens for nine seconds without blinking. The ratings were the highest in a decade.', 5),
    ('EUR_krolis.11', 'The Parliament Flower Beds', 'Every tulip in front of the parliament has been eaten overnight. Only the stems are left, arranged on the lawn to spell two words. The gardeners refuse to say which two.', 4),
    ('EUR_krolis.12', 'A Lisp or a Threat?', 'A famous linguist goes on TV to explain that "Thix Theven" is probably just "this, seven" said by someone with a lisp. The next morning the linguist\'s car is full of hay. The linguist withdraws the theory.', 3),
    ('EUR_krolis.13', 'Ears in the Ministry', 'An official at the Ministry of Finance was caught wearing small rabbit ears under her hat during a budget meeting. She claims they are for warmth. Three other officials immediately take off their hats.', 4),
]
for eid, title, desc, n in SMALL:
    EV.ev(eid, title, desc, [("THIX THEVEN?", K(n), 'base = 100')], pic='GFX_report_event_journalists_speech')
SMALL_GOOD = ('EUR_krolis.14', 'Krolis Spotted Napping', 'Krolis was photographed asleep in a sunny spot in the park, completely defenceless and very cute. The photo goes viral. For one day, nobody in Aurelistan is afraid of him.', -6)
EV.ev(SMALL_GOOD[0], SMALL_GOOD[1], SMALL_GOOD[2], [("aww", K(SMALL_GOOD[3]), 'base = 100')], pic='GFX_report_event_journalists_speech')

# =====================================================================
# DECYZJE
# =====================================================================
DE.cat('EUR_krolis_cat', 'The Krolis Question',
       'Krolis\'s Grip on Aurelistan: [?EUR_krolis|0]/100.' + NL + 'At §Y25§! the walls start talking, at §Y50§! he wants a ministry, at §Y75§! the streets are his, and at §R100§! he comes for the chancellery. THIX THEVEN.',
       'icon = GFX_decision_category_power_struggle\nallowed = { original_tag = EUR }\nvisible = { has_country_flag = EUR_krolis_revealed NOT = { has_country_flag = EUR_krolis_rules } NOT = { has_country_flag = EUR_krolis_cw } NOT = { has_country_flag = EUR_krolis_gone } }\nvisible_when_empty = yes')
KD = [('EUR_kr_fence', 'Fence the Vegetable Gardens', 25, 'days_re_enable = 60', '', K(-5), ai(30),
       'Chicken wire around every allotment in the country. Krolis has to dig. Digging takes time.'),
      ('EUR_kr_carrot_ban', 'Carrot Embargo', 50, 'days_re_enable = 120', '', J(K(-10), 'add_stability = -0.02'), ai(20),
       'No carrots, no support. The farmers are furious, the rabbit is hungry and the black market price of carrots triples overnight.'),
      ('EUR_kr_ask_brussels', 'Ask Brussels for Help', 40, 'days_re_enable = 90', 'has_idea = Europa_union',
       K(-8), ai(20),
       'Bartek Lin promises to send experts. The experts arrive, look at the photo of Krolis, and ask for a bigger budget.'),
      ('EUR_kr_ban_phrase', 'Ban the Phrase', 30, 'days_re_enable = 90', '', J(K(-6), 'add_war_support = -0.02'), ai(15),
       'Writing, saying or humming "Thix Theven" is now a misdemeanour. Sales of spray paint go up by 400 percent.'),
      ('EUR_kr_hire_falconers', 'Hire Falconers', 75, 'fire_only_once = yes', 'has_country_flag = EUR_kr_falconers_open', J(K(-15), 'add_war_support = 0.03'), ai(50),
       'Twelve falcons over Krotoszyn. Krolis stays underground for weeks. The pigeons are also very unhappy.')]
for id, name, cost, cd, vis, eff, a, desc in KD:
    DE.d('EUR_krolis_cat', id, name,
         J('allowed = { original_tag = EUR }', f'visible = {{ {vis} }}' if vis else '',
           'available = { check_variable = { EUR_krolis > 0 } }', f'cost = {cost}', cd,
           'complete_effect = {\n' + ind(eff, 1) + '\n}',
           'ai_will_do = {\n' + ind(J(a, 'modifier = { factor = 3 check_variable = { EUR_krolis > 59 } }',
                                        'modifier = { factor = 0 DV_ai_eur_krolis = yes }', 'modifier = { factor = 2 DV_ai_eur_no_krolis = yes }'), 1) + '\n}'),
         desc=desc, icon='GFX_decision_generic_political_discourse' if id != 'EUR_kr_hire_falconers' else 'GFX_decision_generic_military')

# =====================================================================
# EFEKTY I ON_ACTIONS
# =====================================================================
HDR = '# wygenerowane przez gen_eur.py (generatory), nie edytuj ręcznie\n'
EFF = HDR + '''# Króliś przejmuje Aurelistan (EUR_krolis.5): początek upadku, dalszy ciąg w przyszłym kontencie
EUR_krolis_takeover = {
	set_country_flag = EUR_krolis_rules
	clr_country_flag = EUR_krolis_revealed
	if = {
		limit = { NOT = { has_country_flag = EUR_krolis_recruited } }
		set_country_flag = EUR_krolis_recruited
		recruit_character = EUR_krolis
	}
	set_politics = { ruling_party = fascism elections_allowed = no }
	add_popularity = { ideology = fascism popularity = 0.5 }
	promote_character = EUR_krolis
	remove_ideas = EUR_kr_unrest
	add_ideas = EUR_kr_regime
	# Króliś jest neutralny w polskiej wojnie domowej
	if = { limit = { has_idea = POL_cw_volunteers } remove_ideas = POL_cw_volunteers }
	if = { limit = { country_exists = PLA } recall_volunteers_from = PLA }
	# Unia traci Aurelistan (gen_union.py)
	if = {
		limit = { has_idea = Europa_union }
		UNION_leave_effect = yes
		UNION_announce_exit = yes
	}
	every_country = { news_event = { id = EUR_krolis.6 hours = 12 } }
}

# co miesiąc (scope EUR): wzrost wpływu Królisia i progi
EUR_krolis_monthly = {
	# autor 2026-10-21: AI omijało gałąź Królisia, więc "Who Is Krolis?" robi się samo po 5 miesiącach
	if = {
		limit = {
			date > 2026.6.1
			NOT = { has_completed_focus = EUR_kr_who_is_krolis }
			NOT = { has_country_flag = EUR_kr_auto_reveal } # raz: przy innym drzewku fokus nigdy nie byłby ukończony
		}
		set_country_flag = EUR_kr_auto_reveal
		complete_national_focus = EUR_kr_who_is_krolis
		# kara za przespanie sprawy: tymczasowy debuff polityczny i mocniejszy Króliś na start
		add_timed_idea = { idea = EUR_kr_caught_off_guard days = 180 }
		add_to_variable = { EUR_krolis = 15 }
		clamp_variable = { var = EUR_krolis min = 0 max = 100 }
	}
	if = {
		limit = {
			NOT = { has_country_flag = EUR_krolis_rules }
			NOT = { has_country_flag = EUR_krolis_cw }
			NOT = { has_country_flag = EUR_krolis_gone }
		}
		add_to_variable = { EUR_krolis = 1 }
		if = { limit = { check_variable = { global.union_cohesion < 50 } } add_to_variable = { EUR_krolis = 1 } }
		if = { limit = { has_stability < 0.5 } add_to_variable = { EUR_krolis = 1 } }
		if = { limit = { has_global_flag = EUR_crisis_happend } add_to_variable = { EUR_krolis = 1 } }
		if = { limit = { has_country_flag = EUR_kr_appeased } add_to_variable = { EUR_krolis = 1 } }
		if = { limit = { has_idea = EUR_kr_patrols_idea } add_to_variable = { EUR_krolis = -1 } }
		if = { limit = { has_idea = EUR_kr_free_idea } add_to_variable = { EUR_krolis = -2 } }
		# reguła gry KROLIS: AI szybciej traci kontrolę
		if = { limit = { is_ai = yes DV_ai_eur_krolis = yes } add_to_variable = { EUR_krolis = 2 } }
		clamp_variable = { var = EUR_krolis min = 0 max = 100 }
		# drobne wieści: teraz z fokusów Aurelii (KR_FOCUS_EVENTS w gen_eur.py), losowanie wyłączone
		if = {
			limit = { always = no NOT = { has_country_flag = EUR_krolis_news_cd } }
			random_list = {
				75 = { }
				5 = { country_event = { id = EUR_krolis.10 days = 3 } set_country_flag = { flag = EUR_krolis_news_cd days = 90 value = 1 } }
				5 = { country_event = { id = EUR_krolis.11 days = 3 } set_country_flag = { flag = EUR_krolis_news_cd days = 90 value = 1 } }
				5 = { country_event = { id = EUR_krolis.12 days = 3 } set_country_flag = { flag = EUR_krolis_news_cd days = 90 value = 1 } }
				5 = { country_event = { id = EUR_krolis.13 days = 3 } set_country_flag = { flag = EUR_krolis_news_cd days = 90 value = 1 } }
				5 = { country_event = { id = EUR_krolis.14 days = 3 } set_country_flag = { flag = EUR_krolis_news_cd days = 90 value = 1 } }
			}
		}
		if = {
			limit = { check_variable = { EUR_krolis > 24 } NOT = { has_country_flag = EUR_krolis_t25 } }
			set_country_flag = EUR_krolis_t25
			country_event = { id = EUR_krolis.1 days = 1 }
		}
		if = {
			limit = { check_variable = { EUR_krolis > 49 } NOT = { has_country_flag = EUR_krolis_t50 } }
			set_country_flag = EUR_krolis_t50
			country_event = { id = EUR_krolis.2 days = 2 }
		}
		if = {
			limit = { check_variable = { EUR_krolis > 74 } NOT = { has_country_flag = EUR_krolis_t75 } }
			set_country_flag = EUR_krolis_t75
			country_event = { id = EUR_krolis.3 days = 2 }
		}
		# zamach: Gwardia albo stabilność > 55% go zatrzyma, chyba że rząd poszedł na ustępstwa
		if = {
			limit = { check_variable = { EUR_krolis > 99 } NOT = { has_country_flag = EUR_krolis_coup_cd } }
			set_country_flag = { flag = EUR_krolis_coup_cd days = 60 value = 1 }
			# reguła gry: AI ma wynik z góry
			if = {
				limit = { is_ai = yes DV_ai_eur_krolis = yes }
				country_event = { id = EUR_krolis.5 days = 3 }
			}
			else_if = {
				limit = { is_ai = yes DV_ai_eur_no_krolis = yes }
				country_event = { id = EUR_krolis.4 days = 3 }
			}
			else_if = {
				limit = {
					NOT = { has_country_flag = EUR_kr_appeased }
					OR = {
						has_country_flag = EUR_kr_coup_proof
						has_stability > 0.55
					}
				}
				country_event = { id = EUR_krolis.4 days = 3 }
			}
			else = {
				country_event = { id = EUR_krolis.5 days = 3 }
			}
		}
	}
}
'''
ONA = HDR + '''on_actions = {
	on_startup = {
		effect = {
			EUR = { set_variable = { EUR_krolis = 10 } }
		}
	}
	on_monthly_EUR = {
		effect = {
			EUR_krolis_monthly = yes
		}
	}
}
'''
CHAR = HDR + '''characters = {
	EUR_krolis = {
		name = EUR_krolis
		portraits = {
			civilian = {
				large = GFX_portrait_EUR_krolis
			}
		}
		country_leader = {
			ideology = fascism_ideology
			traits = { dictator }
			expire = "2150.1.1"
		}
	}
}
'''
GFXF = '''spriteTypes = {
	# Króliś: zdjęcie od autora (gen_eur.py)
	spriteType = {
		name = "GFX_portrait_EUR_krolis"
		texturefile = "gfx/leaders/EUR/GFX_portrait_EUR_krolis.tga"
	}
}
'''
loc.add('EUR_krolis', 'Krolis')
loc.add('EUR_kr_thix_studies', 'Thix Theven Studies')

# =====================================================================
# ZAPIS
# =====================================================================
# drzewko Unii u EUR leży w x 27-34 (offset 26 w gen_union.py), więc gałąź Królisia od x 41
for d in FO.F:
    d['x'] += 8
pos = FO.check(strict=True)
BEGIN, END = '\t# >>> gen_eur.py (nie edytuj ręcznie)\n', '\t# <<< gen_eur.py\n'
path = f'{MOD}/common/national_focus/05_EUR.txt'
raw = open(path, encoding='utf-8', newline='').read()
crlf = '\r\n' in raw
t = raw.replace('\r\n', '\n')
if BEGIN in t:
    a, b = t.index(BEGIN), t.index(END) + len(END)
    t = t[:a] + t[b:]
k = t.rstrip().rfind('}')
t = t[:k].rstrip('\n') + '\n\n' + BEGIN + FO.text() + '\n' + END + '}\n'

# drobne eventy Królisia przypięte do fokusów Aurelii (2026-10-20, autor); wstawiane na początek completion_reward
KR_FOCUS_EVENTS = {
    'EUR_focus_13': 'EUR_krolis.14',  # Second Shift at the Rogal Bakery -> Krolis Spotted Napping
    'EUR_focus_44': 'EUR_krolis.11',  # Good Governance Package -> The Parliament Flower Beds
    'EUR_focus_51': 'EUR_krolis.13',  # Cohesion Funds Flow -> Ears in the Ministry
    'EUR_focus_52': 'EUR_krolis.10',  # Aurelistani Economic Miracle -> Krolis on Live TV
    'EUR_focus_55': 'EUR_krolis.12',  # Institute of Advanced Something -> A Lisp or a Threat?
}
for fid, eid in KR_FOCUS_EVENTS.items():
    a = t.index(f'id = {fid}\n')
    b = t.index('completion_reward = {', a)
    line = f'\n\t\t\tcountry_event = {{ id = {eid} days = 3 }} # gen_eur.py'
    e = b + len('completion_reward = {')
    if not t[e:e + len(line)] == line:
        t = t[:e] + line + t[e:]
# EUR_focus_19 (pomoc dla PLA) i jego poddrzewko: nie dla Królisia
a = t.index('id = EUR_focus_19\n')
b = t.index('available = {', a)
line = '\n\t\tNOT = { has_country_flag = EUR_krolis_rules } # Króliś neutralny w wojnie POL (gen_eur.py)'
e = b + len('available = {')
if not t[e:e + len(line)] == line:
    t = t[:e] + line + t[e:]
if crlf:
    t = t.replace('\n', '\r\n')
open(path, 'w', encoding='utf-8', newline='').write(t)

write_script(f'{MOD}/common/ideas/EUR_krolis.txt', ID.text(HDR))
write_script(f'{MOD}/events/EUR_krolis_events.txt', EV.text(HDR))
write_script(f'{MOD}/common/decisions/EUR_krolis_decisions.txt', DE.text(HDR))
write_script(f'{MOD}/common/decisions/categories/EUR_krolis_categories.txt', DE.cats_text(HDR))
write_script(f'{MOD}/common/scripted_effects/EUR_krolis_effects.txt', EFF)
write_script(f'{MOD}/common/on_actions/EUR_krolis_on_actions.txt', ONA)
write_script(f'{MOD}/common/characters/EUR_krolis.txt', CHAR)
write_script(f'{MOD}/interface/EUR_krolis.gfx', GFXF)
loc.write(f'{MOD}/localisation/english/EUR_krolis_l_english.yml')
print('fokusy', len(FO.F), '| eventy', len(EV.E))
