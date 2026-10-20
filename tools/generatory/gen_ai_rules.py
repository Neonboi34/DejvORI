# Custom Game Rules (2026-10-20): buffy krajów (Major Nation Buffs) i reguły AI moda zamiast vanilli
# użycie: python -I gen_ai_rules.py "<folder moda>"
# Wpięcia w inne generatory: gen_dej.py (Prawda), gen_ori.py (Kulkien), gen_union.py (rozpad/federalizacja);
# ręcznie: DEJ_events.txt (DEJ_economy.2), ORI_events.txt (ORI_bop.1), ORI_update_events.txt (ORI_campaign.1), ORI_on_actions.txt (losowanie).
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdxgen import *

MOD = sys.argv[1]
gfx = Gfx(MOD)
loc = Loc()
ID = Ideas(gfx, loc)
for d in ('common/game_rules', 'common/difficulty_settings'):
    os.makedirs(os.path.join(MOD, d), exist_ok=True)

# ---------- Major Nation Buffs (common/difficulty_settings) ----------
BUFFS = [
    ('DEJ', 'Dejvonia'), ('ORI', 'Oritopia'), ('UKR', 'Ukraine'), ('SOV', 'CyberEntropia'), ('TAR', 'Tarnow'),
    ('ONY', 'the Onyx Legion'), ('EUR', 'Aurelistan'), ('CHI', 'Gustaw\'s China'), ('BEL', 'Euro HQ'), ('NSP', 'the NSP'),
    ('FED', 'the Federal Government'), ('CSA', 'the Confederation'), ('CHL', 'Chile'), ('CAL', 'California'),
    ('CAS', 'Cascadia'), ('TEX', 'Texas'), ('KET', 'Kantian East Texas'), ('LEG', 'the Legion'), ('MEX', 'Mexico'),
    ('WEE', 'the Weed Hangar'), ('DET', 'the Detroit\'dan Robot Empire'), ('YUG', 'Balkania'), ('SER', 'Serbia'),
    ('IRF', 'the Iron Front'),
]
diff = ['# Major Nation Buffs w Custom Game Rules (gen_ai_rules.py); nadpisuje 00_difficulty.txt z gry', 'difficulty_settings = {']
for tag, nm in BUFFS:
    key = f'custom_diff_strong_{tag.lower()}'
    diff += ['\tdifficulty_setting = {', f'\t\tkey = "{key}"', '\t\tmodifier = diff_strong_ai_generic',
             f'\t\tcountries = {{ {tag} }}', '\t\tmultiplier = 2.0', '\t}']
    loc.add(key, f'Strengthen {nm}')
diff.append('}')

# ---------- reguły AI ----------
# (rule, nazwa, opis, [(opcja, tekst, opis)], losowanie z tych opcji)
RULES = [
    ('DV_DEJ_ai_behavior', 'Dejvonia', [
        ('DEJV', "Dejv's Kingdom", 'Dejv keeps the crown and the decisions. Prawda gets no contracts, no board meetings and no ideas.'),
        ('PRAWDA', 'Prawda Incorporated', 'Dejvonia goes urban and signs every contract the furniture company slides across the table. Dejv ends up as Chief Vibes Officer.'),
    ]),
    ('DV_ORI_ai_behavior', 'Oritopia', [
        ('ORI', 'Ori', 'Ori runs every campaign and wins it. Choroszcz governs, Podlasie stays a democracy.'),
        ('KOMI', 'Komi', 'Komi runs for office and the AI pushes the balance towards Hajnowka. Free trams for everyone, eventually.'),
        ('KULKIEN', 'Kulkien', 'Elections end in a tie, the third voice gets louder and Kulkien takes Bialystok. Podlasie forever.'),
    ]),
    # 2026-10-20 (autor): kto wygrywa wojnę ORI vs DEJ, trzecia od góry
    ('DV_ROSPUDA_winner', 'Rospuda Crisis Victor', [
        ('ORI', 'Oritopia', 'The Rospuda holds again. Oritopia is favoured by fate in the war with Dejvonia: strong bonuses while AI controlled, and an AI Dejvonia gets weaker.'),
        ('DEJ', 'Dejvonia', 'Gloria Dejvoniae. Dejvonia is favoured by fate in the war with Oritopia: strong bonuses while AI controlled, and an AI Oritopia gets weaker. OriOver.'),
    ]),
    ('DV_USA_cw_winner', 'American Civil War Winner', [
        (t, n, f'{n} is favoured by fate: while it is AI controlled and fighting other warlords it gets strong combat and production bonuses, and AI warlords at war with it get weaker.')
        for t, n in [('FED', 'Federal Government'), ('CSA', 'Confederation of America'), ('CAL', 'California'), ('CAS', 'Cascadia'),
                     ('TEX', 'Texas'), ('KET', 'Kantian East Texas'), ('LEG', 'Legion'), ('WEE', 'Weed Hangar'),
                     ('DET', "Detroit'dan Robot Empire"), ('IRF', 'Iron Front')]
    ]),
    ('DV_POL_cw_winner', 'Polish Civil War Winner', [
        (t, n, f'{n} is favoured by fate: while it is AI controlled and fighting other factions of the Polish civil war it gets strong bonuses, and AI factions at war with it get weaker.')
        for t, n in [('PLA', 'Plantas'), ('WSC', 'War Slop City'), ('ZUL', 'Zule'), ('PKP', 'PKP Militia'), ('BOR', 'Bobsuki'), ('DBL', 'Doblotyda Uprising')]
    ]),
    ('DV_YUG_south_winner', 'Balkan Battle Royale Winner', [
        (t, n, f'{n} is favoured by fate in the free-for-all in the south of Balkania: strong bonuses while AI controlled, weaker AI rivals.')
        for t, n in [('ALB', 'Albania'), ('MAC', 'Macedonia'), ('BUL', 'Bulgaria'), ('TUK', 'Tukan Rebelion')]
    ]),
    ('DV_YUG_SER_winner', 'Balkania vs Serbia Winner', [
        ('YUG', 'Balkania', 'Belgrade was only temporarily misunderstood. Balkania gets strong bonuses in the war with Serbia while AI controlled.'),
        ('SER', 'Serbia', 'The Discord server with 14 members wins. Serbia gets strong bonuses in the war with Balkania while AI controlled.'),
    ]),
    ('DV_ROM_cw_winner', 'Romanian Civil War Winner', [
        (t, n, f'{n} is favoured by fate in the war for the Carpathians: strong bonuses while AI controlled, weaker AI rivals.')
        for t, n in [('ROM', 'Romania'), ('TRA', 'Transylvania'), ('MOL', 'Moldova'), ('CIG', 'Cigani'),
                     ('BUC', 'Bucovina'), ('EHU', 'Eastern Hungary'), ('ORL', 'Orlen')]
    ]),
    ('DV_UNION_ai_behavior', 'Union of Bartek Lin', [
        ('COLLAPSE', 'Mass Collapse', 'AI members go for sovereignty, sabotage and exit referendums. Cohesion drains faster. Bartek Lin drinks alone.'),
        ('FEDERAL', 'Road to Federation', 'AI members trust Bartek Lin, support the Union and never leave. Cohesion recovers. Somebody finally designs a European football team.'),
    ]),
    # 2026-10-20 (autor): Pacyfik, Nowa Anglia, Birma, Afganistan, Tarnów, Króliś
    ('DV_ASIA_pacific_winner', 'Pacific War Winner', [
        ('CHI', "Gustaw's China", 'Gustaw survives the schizo crusade. China gets strong bonuses in the war with the Clear Minds Pact while AI controlled, and the Pact gets weaker. The vlog continues.'),
        ('PACT', 'Clear Minds Pact', 'Japan, Mongolia and India finally agree on something, and it is that Gustaw has to go. Every AI member of the Pact gets strong bonuses in the war with China.'),
    ]),
    ('DV_NE_winner', 'New England Unifier', [
        (t, n, f'{n} is favoured by fate in the war for New England: strong bonuses against other New England warlords while AI controlled, weaker AI rivals.')
        for t, n in [('IRF', 'Iron Front'), ('KAP', 'Kapitan Army')]
    ]),
    ('DV_BRM_cw_winner', 'Burmese Civil War Winner', [
        (t, n, f'{n} is favoured by fate in the Burmese civil war: strong bonuses while AI controlled, weaker AI rivals.')
        for t, n in [('BRM', 'Burmese Junta'), ('NUG', 'National Unity Government'), ('ARK', 'Arakan Army'),
                     ('NAL', 'Northern Alliance'), ('UWS', 'United Wa State')]
    ]),
    ('DV_AFG_winner', 'Afghan War Winner', [
        ('AFG', 'Kabul', 'The Democratic Republic finally gets the roads to work. Afghanistan gets strong bonuses in the war with the mujahideen while AI controlled.'),
        ('MJH', 'Mujahideen Shura', 'The group chat wins again. The Shura gets strong bonuses in the war with Kabul while AI controlled. Graveyard of empires, now with a pinned message.'),
        ('SOV', 'CyberEntropia', 'An AI CyberEntropia refuses to pack the routers, takes over the highways, Kabul and the Shura, and then sends the steam engines south against both sides. Kabul and the Shura get weaker while fighting it.'),
    ]),
    ('DV_TAR_invasion', 'Onyx Invasion of Tarnow', [
        ('ONY', 'Krakow', 'The Onyx Legion strikes first and takes Tarnow. An AI Krakow is much more eager to invade and gets strong bonuses in the war with Tarnow, and Tarnow gets weaker.'),
        ('TAR', 'Tarnow', 'Tarnow holds. If Krakow invades, an AI Tarnow gets strong bonuses in that war and Krakow gets weaker. Kielce will still be painted black, eventually.'),
    ]),
    ('DV_EUR_krolis', 'Krolis and Aurelistan', [
        ('KROLIS', 'Thix Theven', 'An AI Aurelistan appeases the rabbit, his grip grows faster and the Carrot Coup always succeeds. In the civil war that follows, an AI Krolisia is favoured by fate and its AI rivals get weaker.'),
        ('DEFEATED', 'Aurelistan Stands', 'An AI Aurelistan goes for the rabbit-proof constitution, the National Guard and the concrete. If Krolis tries a coup, it always fails. If a civil war still breaks out, an AI Aurelia is favoured by fate.'),
    ]),
]
OPTS = {r: [o for o, _, _ in opts] for r, _, opts in RULES}

GR = ['# reguły AI moda (gen_ai_rules.py); vanilla AI Behavior wyłączone w 00_game_rules.txt']
TRIG = ['# reguły gry AI (gen_ai_rules.py): opcja wybrana albo wylosowana na starcie (flaga globalna)']
ROLL = []
loc.add('DV_RULE_RANDOM_PICK_DESC', 'At the start of the game one of the options above is picked at random and the AI tries to follow it.')
for rule, title, opts in RULES:
    up = rule.upper()
    loc.add(up, title)
    GR += [f'{rule} = {{', f'\tname = "{up}"', '\tgroup = "RULE_GROUP_AI_BEHAVIOR"',
           '\tdefault = {', '\t\tname = DEFAULT', '\t\ttext = "RULE_OPTION_DEFAULT"', '\t\tdesc = "RULE_OPTION_DEFAULT_AI_DESC"', '\t}']
    for o, txt, ds in opts:
        k = f'{up}_{o}'
        loc.add(k, txt)
        loc.add(k + '_DESC', ds)
        GR += ['\toption = {', f'\t\tname = {o}', f'\t\ttext = "{k}"', f'\t\tdesc = "{k}_DESC"', '\t}']
        TRIG += [f'{rule}_{o} = {{', '\tOR = {', f'\t\thas_game_rule = {{ rule = {rule} option = {o} }}', '\t\tAND = {',
                 f'\t\t\thas_game_rule = {{ rule = {rule} option = RANDOM }}', f'\t\t\thas_global_flag = {rule}_{o}', '\t\t}', '\t}', '}']
    GR += ['\toption = {', '\t\tname = RANDOM', '\t\ttext = "RULE_OPTION_RANDOM"', '\t\tdesc = "DV_RULE_RANDOM_PICK_DESC"', '\t}', '}']
    w = 100 // len(opts)
    ROLL += ['\tif = {', f'\t\tlimit = {{ has_game_rule = {{ rule = {rule} option = RANDOM }} }}', '\t\trandom_list = {']
    ROLL += [f'\t\t\t{w} = {{ set_global_flag = {rule}_{o} }}' for o, _, _ in opts]
    ROLL += ['\t\t}', '\t}']

# czytelne skróty używane w drzewkach i eventach
ALIAS = {
    'DV_ai_dej_prawda': 'DV_DEJ_ai_behavior_PRAWDA = yes',
    'DV_ai_dej_no_prawda': 'DV_DEJ_ai_behavior_DEJV = yes',
    'DV_ai_ori_ori': 'DV_ORI_ai_behavior_ORI = yes',
    'DV_ai_ori_komi': 'DV_ORI_ai_behavior_KOMI = yes',
    'DV_ai_ori_kul': 'DV_ORI_ai_behavior_KULKIEN = yes',
    'DV_ai_union_collapse': 'DV_UNION_ai_behavior_COLLAPSE = yes',
    'DV_ai_union_federal': 'DV_UNION_ai_behavior_FEDERAL = yes',
    'DV_ai_eur_krolis': 'DV_EUR_krolis_KROLIS = yes',
    'DV_ai_eur_no_krolis': 'DV_EUR_krolis_DEFEATED = yes',
    'DV_ai_tar_onyx': 'DV_TAR_invasion_ONY = yes',
    'DV_ai_afg_cbe': 'DV_AFG_winner_SOV = yes',
}
TRIG.append('\n# skróty (scope dowolny)')
for k, v in ALIAS.items():
    TRIG.append(f'{k} = {{ {v} }}')
TRIG.append('# ORI bez Kulkiena: wybrana ścieżka Ori albo Komi')
TRIG.append('DV_ai_ori_no_kul = {\n\tOR = {\n\t\tDV_ai_ori_ori = yes\n\t\tDV_ai_ori_komi = yes\n\t}\n}')

# ---------- faworyt wojny domowej ----------
ID.idea('DV_ai_fated_winner', 'victory_or_death_spirit',
        'army_attack_factor = 0.3\narmy_defence_factor = 0.3\narmy_org_factor = 0.15\nindustrial_capacity_factory = 0.2\nconscription_factor = 0.2',
        'Fated to Win', 'The game rules have spoken. Somewhere a man in the lobby clicked a dropdown, and now this army cannot lose.',
        extra='cancel = { has_war = no }')
ID.idea('DV_ai_fated_loser', 'generic_disjointed_gov',
        'army_attack_factor = -0.15\narmy_defence_factor = -0.15\narmy_morale_factor = -0.15',
        'Doomed by the Lobby', 'Our generals have read the game rules. They did not like what they saw.',
        extra='cancel = { has_war = no }')

# (rule, {opcja: tagi}, warunek wojny: ROOT walczy z kimś z tej samej wojny)
def solo(rule):
    return {o: [o] for o in OPTS[rule]}


def anyof(*tags):
    return 'any_enemy_country = { OR = { ' + ' '.join(f'original_tag = {x}' for x in tags) + ' } }'


WARS = [
    ('DV_USA_cw_winner', solo('DV_USA_cw_winner'), 'any_enemy_country = { is_USA_civil_war_warlord = yes }'),
    ('DV_POL_cw_winner', solo('DV_POL_cw_winner'), 'any_enemy_country = { is_POL_civil_war_faction = yes }'),
    ('DV_YUG_south_winner', solo('DV_YUG_south_winner'), anyof('ALB', 'MAC', 'BUL', 'TUK')),
    ('DV_YUG_SER_winner', solo('DV_YUG_SER_winner'), anyof('YUG', 'SER')),
    ('DV_ASIA_pacific_winner', {'CHI': ['CHI'], 'PACT': ['JAP', 'MON', 'RAJ']}, anyof('CHI', 'JAP', 'MON', 'RAJ')),
    ('DV_NE_winner', solo('DV_NE_winner'), 'any_enemy_country = { is_NE_warlord = yes }'),
    ('DV_BRM_cw_winner', solo('DV_BRM_cw_winner'), anyof('BRM', 'NUG', 'ARK', 'NAL', 'UWS')),
    ('DV_AFG_winner', solo('DV_AFG_winner'), anyof('AFG', 'MJH', 'SOV')),
    ('DV_TAR_invasion', solo('DV_TAR_invasion'), anyof('ONY', 'TAR')),
    ('DV_ROSPUDA_winner', solo('DV_ROSPUDA_winner'), anyof('ORI', 'DEJ')),
    ('DV_ROM_cw_winner', solo('DV_ROM_cw_winner'), 'any_enemy_country = { is_ROM_cw_faction = yes }'),
    ('DV_EUR_krolis', {'KROLIS': ['KRS'], 'DEFEATED': ['EUR']}, 'any_enemy_country = { has_country_flag = EUR_cw_fighter }'),
]
# SOV bez bonusu i bez kary (idee działałyby też na froncie z UKR), tylko osłabia AFG i MJH
NO_IDEAS = {('DV_AFG_winner', 'SOV')}
weekly = {}
for rule, sides, war in WARS:
    for o, tags in sides.items():
        others = [(c, x) for c, xs in sides.items() if c != o for x in xs]
        fav_enemy = ' '.join(f'AND = {{ {rule}_{c} = yes country_exists = {x} has_war_with = {x} }}' for c, x in others)
        for t in tags:
            if (rule, t) in NO_IDEAS:
                continue
            win = '' if (rule, o) in NO_IDEAS else f'''if = {{
	limit = {{
		is_ai = yes
		{rule}_{o} = yes
		{war}
	}}
	if = {{ limit = {{ NOT = {{ has_idea = DV_ai_fated_winner }} }} add_ideas = DV_ai_fated_winner }}
}}
else_'''
            weekly.setdefault(t, []).append(f'''# {rule}
{win}if = {{
	limit = {{
		is_ai = yes
		OR = {{ {fav_enemy} }}
	}}
	if = {{ limit = {{ NOT = {{ has_idea = DV_ai_fated_loser }} }} add_ideas = DV_ai_fated_loser }}
}}''')

# wyłączone (autor 2026-10-20): inwazję SOV robi teraz kategoria Afghan Operation z gen_cbe_afg.py (AI ma wagi pod DV_ai_afg_cbe)
# # ---------- Afganistan: AI CyberEntropia wchodzi do wojny, gdy reguła = SOV ----------
# weekly.setdefault('SOV', []).append('''# DV_AFG_winner = SOV: po roku impasu SOV atakuje obie strony
# if = {
# 	limit = {
# 		is_ai = yes
# 		DV_ai_afg_cbe = yes
# 		date > 2027.1.1
# 		NOT = { has_country_flag = DV_ai_afg_cbe_invaded }
# 		country_exists = AFG
# 		country_exists = MJH
# 		AFG = { has_war_with = MJH }
# 	}
# 	set_country_flag = DV_ai_afg_cbe_invaded
# 	if = {
# 		limit = { NOT = { has_war_with = AFG } AFG = { is_subject = no } }
# 		declare_war_on = { target = AFG type = annex_everything }
# 	}
# 	if = {
# 		limit = { NOT = { has_war_with = MJH } MJH = { is_subject = no } }
# 		declare_war_on = { target = MJH type = annex_everything }
# 	}
# }''')

# ---------- ORI: AI ciągnie BoP w stronę wybranej ścieżki ----------
BOP = 'ORI_political_balance'
ori_weekly = f'''# wybory ORI (AI): BoP w stronę wylosowanego wyniku, flagi z DV_ai_ori_roll_election
if = {{
	limit = {{
		is_ai = yes
		has_power_balance = {{ id = {BOP} }}
		NOT = {{ has_country_flag = ORI_gov_kul }}
	}}
	if = {{
		limit = {{ has_country_flag = DV_ori_elect_ORI power_balance_value = {{ id = {BOP} value > -0.9 }} }}
		add_power_balance_value = {{ id = {BOP} value = -0.02 tooltip_side = ORI_bop_left_side }}
	}}
	else_if = {{
		limit = {{ has_country_flag = DV_ori_elect_KOMI power_balance_value = {{ id = {BOP} value < 0.9 }} }}
		add_power_balance_value = {{ id = {BOP} value = 0.02 tooltip_side = ORI_bop_right_side }}
	}}
	else_if = {{
		limit = {{ has_country_flag = DV_ori_elect_TIE power_balance_value = {{ id = {BOP} value > 0.05 }} }}
		add_power_balance_value = {{ id = {BOP} value = -0.03 tooltip_side = ORI_bop_left_side }}
	}}
	else_if = {{
		limit = {{ has_country_flag = DV_ori_elect_TIE power_balance_value = {{ id = {BOP} value < -0.05 }} }}
		add_power_balance_value = {{ id = {BOP} value = 0.03 tooltip_side = ORI_bop_right_side }}
	}}
}}'''
weekly.setdefault('ORI', []).append(ori_weekly)

EFF = '''# reguły gry AI (gen_ai_rules.py): losowanie opcji RANDOM, raz na grę
# wołane z on_startup tutaj i z ORI_on_actions.txt (przed ORI_bop.1)
DV_ai_rules_roll = {
	if = {
		limit = { NOT = { has_global_flag = DV_ai_rules_rolled } }
		set_global_flag = DV_ai_rules_rolled
''' + ind('\n'.join(ROLL), 1) + '''
	}
}

# wybory ORI (AI): wynik losowany przy wyborze kandydata (ORI_bop.1, ORI_campaign.1)
# Default, pierwsze wybory: 34% Ori, 33% Komi, 33% remis -> Kulkien (po upadku Kulkiena pół na pół)
# Default, kolejne: rząd zwykle zostaje (80%, przy stabilności > 60% 90%, przy kryzysie albo przegrywanej wojnie 65%)
DV_ai_ori_roll_election = {
	if = {
		limit = { is_ai = yes }
		if = {
			limit = { DV_ai_ori_ori = yes }
			clr_country_flag = DV_ori_elect_KOMI
			clr_country_flag = DV_ori_elect_TIE
			set_country_flag = DV_ori_elect_ORI
		}
		else_if = {
			limit = { DV_ai_ori_komi = yes }
			clr_country_flag = DV_ori_elect_ORI
			clr_country_flag = DV_ori_elect_TIE
			set_country_flag = DV_ori_elect_KOMI
		}
		else_if = {
			limit = { DV_ai_ori_kul = yes }
			clr_country_flag = DV_ori_elect_ORI
			clr_country_flag = DV_ori_elect_KOMI
			clr_country_flag = DV_ori_elect_TIE
			if = {
				limit = { has_country_flag = ORI_kul_fallen }
				set_country_flag = DV_ori_elect_ORI
			}
			else = {
				set_country_flag = DV_ori_elect_TIE
			}
		}
		else_if = {
			limit = { has_country_flag = DV_ori_elect_ORI }
			if = {
				limit = { has_stability > 0.6 }
				random_list = {
					90 = { }
					10 = {
						clr_country_flag = DV_ori_elect_ORI
						if = {
							limit = { has_country_flag = ORI_kul_fallen }
							set_country_flag = DV_ori_elect_KOMI
						}
						else = {
							random_list = {
								50 = { set_country_flag = DV_ori_elect_KOMI }
								50 = { set_country_flag = DV_ori_elect_TIE }
							}
						}
					}
				}
			}
			else_if = {
				limit = { OR = { has_stability < 0.4 surrender_progress > 0.3 } }
				random_list = {
					65 = { }
					35 = {
						clr_country_flag = DV_ori_elect_ORI
						if = {
							limit = { has_country_flag = ORI_kul_fallen }
							set_country_flag = DV_ori_elect_KOMI
						}
						else = {
							random_list = {
								50 = { set_country_flag = DV_ori_elect_KOMI }
								50 = { set_country_flag = DV_ori_elect_TIE }
							}
						}
					}
				}
			}
			else = {
				random_list = {
					80 = { }
					20 = {
						clr_country_flag = DV_ori_elect_ORI
						if = {
							limit = { has_country_flag = ORI_kul_fallen }
							set_country_flag = DV_ori_elect_KOMI
						}
						else = {
							random_list = {
								50 = { set_country_flag = DV_ori_elect_KOMI }
								50 = { set_country_flag = DV_ori_elect_TIE }
							}
						}
					}
				}
			}
		}
		else_if = {
			limit = { has_country_flag = DV_ori_elect_KOMI }
			if = {
				limit = { has_stability > 0.6 }
				random_list = {
					90 = { }
					10 = {
						clr_country_flag = DV_ori_elect_KOMI
						if = {
							limit = { has_country_flag = ORI_kul_fallen }
							set_country_flag = DV_ori_elect_ORI
						}
						else = {
							random_list = {
								50 = { set_country_flag = DV_ori_elect_ORI }
								50 = { set_country_flag = DV_ori_elect_TIE }
							}
						}
					}
				}
			}
			else_if = {
				limit = { OR = { has_stability < 0.4 surrender_progress > 0.3 } }
				random_list = {
					65 = { }
					35 = {
						clr_country_flag = DV_ori_elect_KOMI
						if = {
							limit = { has_country_flag = ORI_kul_fallen }
							set_country_flag = DV_ori_elect_ORI
						}
						else = {
							random_list = {
								50 = { set_country_flag = DV_ori_elect_ORI }
								50 = { set_country_flag = DV_ori_elect_TIE }
							}
						}
					}
				}
			}
			else = {
				random_list = {
					80 = { }
					20 = {
						clr_country_flag = DV_ori_elect_KOMI
						if = {
							limit = { has_country_flag = ORI_kul_fallen }
							set_country_flag = DV_ori_elect_ORI
						}
						else = {
							random_list = {
								50 = { set_country_flag = DV_ori_elect_ORI }
								50 = { set_country_flag = DV_ori_elect_TIE }
							}
						}
					}
				}
			}
		}
		# pierwsze wybory albo po remisie/Kulkienie: losowanie od zera
		else = {
			clr_country_flag = DV_ori_elect_TIE
			if = {
				limit = { has_country_flag = ORI_kul_fallen }
				random_list = {
					50 = { set_country_flag = DV_ori_elect_ORI }
					50 = { set_country_flag = DV_ori_elect_KOMI }
				}
			}
			else = {
				random_list = {
					34 = { set_country_flag = DV_ori_elect_ORI }
					33 = { set_country_flag = DV_ori_elect_KOMI }
					33 = { set_country_flag = DV_ori_elect_TIE }
				}
			}
		}
	}
}

# wybory ORI (AI): przed liczeniem głosów BoP trafia w strefę wylosowanego wyniku (ORI_resolve_elections)
DV_ai_ori_force_result = {
	if = {
		limit = {
			is_ai = yes
			has_country_flag = DV_ori_elect_ORI
			power_balance_value = { id = ORI_political_balance value > -0.3 }
		}
		set_power_balance = { id = ORI_political_balance left_side = ORI_bop_left_side right_side = ORI_bop_right_side set_value = -0.5 }
	}
	else_if = {
		limit = {
			is_ai = yes
			has_country_flag = DV_ori_elect_KOMI
			power_balance_value = { id = ORI_political_balance value < 0.3 }
		}
		set_power_balance = { id = ORI_political_balance left_side = ORI_bop_left_side right_side = ORI_bop_right_side set_value = 0.5 }
	}
	else_if = {
		limit = {
			is_ai = yes
			has_country_flag = DV_ori_elect_TIE
			OR = {
				power_balance_value = { id = ORI_political_balance value < -0.2 }
				power_balance_value = { id = ORI_political_balance value > 0.2 }
			}
		}
		set_power_balance = { id = ORI_political_balance left_side = ORI_bop_left_side right_side = ORI_bop_right_side set_value = 0 }
	}
}
'''

ON = ['# reguły gry AI (gen_ai_rules.py)', 'on_actions = {', '\ton_startup = {', '\t\teffect = {', '\t\t\trandom_country = { DV_ai_rules_roll = yes } # on_startup nie ma scope kraju', '\t\t}', '\t}']
for t, blocks in weekly.items():
    ON += [f'\ton_weekly_{t} = {{', '\t\teffect = {', ind('\n'.join(blocks), 3), '\t\t}', '\t}']
ON.append('}')

# ---------- vanilla 00_game_rules.txt bez AI Behavior ----------
van = open(GAME + '/common/game_rules/00_game_rules.txt', encoding='utf-8-sig', errors='ignore').read().replace('\r\n', '\n').split('\n')
a = next(i for i, l in enumerate(van) if l.startswith('GER_ai_behavior = {'))
b = next(i for i, l in enumerate(van) if l.startswith('americas_colonization_status = {'))
while not van[b - 1].startswith('}'):  # banner przed kolonizacją zostaje
    b -= 1
out = ['# DejvORI (gen_ai_rules.py): kopia pliku gry, sekcja AI Behavior zakomentowana; reguły AI moda w DV_ai_rules.txt'] + van[:a]
out += ['# --- vanilla AI Behavior wyłączone (DejvORI) ---'] + [('#' + l if l.strip() else l) for l in van[a:b]] + van[b:]
# Game Setup (kolonizacja, rozbicia krajów) niepotrzebne w modzie (autor 2026-10-20): całe reguły zakomentowane
i = setup = 0
while i < len(out):
    if re.match(r'^[A-Za-z_]+ = \{', out[i]):
        j, depth = i, 0
        while True:
            code = out[j].split('#')[0]
            depth += code.count('{') - code.count('}')
            if depth == 0:
                break
            j += 1
        if any('RULE_GROUP_GAME_SETUP' in l for l in out[i:j + 1]):
            out[i:j + 1] = [('#' + l if l.strip() else l) for l in out[i:j + 1]]
            setup += 1
        i = j
    i += 1
print('Game Setup zakomentowane:', setup)

write_script(MOD + '/common/game_rules/00_game_rules.txt', '\n'.join(out))
write_script(MOD + '/common/game_rules/DV_ai_rules.txt', '\n'.join(GR) + '\n')
write_script(MOD + '/common/difficulty_settings/00_difficulty.txt', '\n'.join(diff) + '\n')
write_script(MOD + '/common/scripted_triggers/DV_ai_rules_triggers.txt', '\n'.join(TRIG) + '\n')
write_script(MOD + '/common/scripted_effects/DV_ai_rules_effects.txt', EFF)
write_script(MOD + '/common/on_actions/DV_ai_rules_on_actions.txt', '\n'.join(ON) + '\n')
write_script(MOD + '/common/ideas/DV_ai_rules.txt', ID.text('# reguły gry AI (gen_ai_rules.py)\n'))
os.makedirs(MOD + '/localisation/english/replace', exist_ok=True)
# replace/: klucze custom_diff_strong_* nadpisują teksty gry (duplikaty w text.log)
loc.write(MOD + '/localisation/english/replace/DV_ai_rules_l_english.yml')
print('buffy', len(BUFFS), '| reguly', len(RULES), '| on_weekly', len(weekly), '| vanilla AI linie', b - a)
