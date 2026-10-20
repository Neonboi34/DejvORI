import sys
MOD = sys.argv[1]

cats = '''# CyberEntropia (SOV)
CBE_REPOSITORY_CATEGORY = {
	icon = generic_political_actions
	priority = 120
	scripted_gui = CBE_repository_gui
	visible_when_empty = yes
	allowed = { original_tag = SOV }
}

# kategorie widoczne od startu, akcje odblokowują fokusy
CBE_ESCALATION_CATEGORY = {
	icon = military_operation
	priority = 115
	visible_when_empty = yes
	allowed = { original_tag = SOV }
	visible = {
		country_exists = UKS
	}
}

CBE_TRIM_CATEGORY = {
	icon = generic_foreign_policy
	priority = 110
	visible_when_empty = yes
	allowed = { original_tag = SOV }
}

CBE_OSD_CATEGORY = {
	icon = generic_foreign_policy
	priority = 105
	visible_when_empty = yes
	allowed = { original_tag = SOV }
}

# wsparcie z daleka: Bałtyk vs DEJ, Serbia, Bałkany, Rumunia
CBE_PROXY_CATEGORY = {
	icon = generic_foreign_policy
	priority = 100
	visible_when_empty = yes
	allowed = { original_tag = SOV }
}
'''
open(MOD + '/common/decisions/categories/CBE_categories.txt', 'w', encoding='utf-8', newline='\n').write(cats)

out = ['# CyberEntropia (SOV): Repozytorium Republik, eskalacja z UKR, raporty Trima\n# kategorie w categories/CBE_categories.txt, zmienne w scripted_effects/CBE_effects.txt\n\nCBE_REPOSITORY_CATEGORY = {\n']


def act(R, key, icon, cost, days, dc, dd, visible, extra_avail='', extra_eff='', ai=''):
    # fokus w available, nie w visible: gracz widzi akcję od startu
    req = f'\n\t\t\t{visible}' if visible else ''
    return f'''
	CBE_{key}_{R} = {{
		icon = {icon}
		cost = {cost}
		days_re_enable = {days}
		available = {{
			has_completed_focus = CBE_repository_of_republics{req}
			country_exists = {R}
			NOT = {{ has_war_with = {R} }}{extra_avail}
		}}
		complete_effect = {{
			custom_effect_tooltip = CBE_{key}_{R}_tt
			hidden_effect = {{
				set_temp_variable = {{ cbe_dc = {dc} }}
				set_temp_variable = {{ cbe_dd = {dd} }}
				CBE_repo_apply_{R} = yes
			}}{extra_eff}
		}}
		ai_will_do = {{
			base = 10{ai}
		}}
	}}
'''


# region lwowski (stany startowe UKR) dla UKS, gdy SOV go trzyma
LVIV = (91, 89, 1095, 1096)
out.append('''
	CBE_lviv_to_kyiv = {
		icon = generic_civil_support
		cost = 25
		available = {
			country_exists = UKS
			NOT = { has_war_with = UKS }
			91 = { is_owned_and_controlled_by = ROOT }
		}
		complete_effect = {
			custom_effect_tooltip = CBE_lviv_to_kyiv_tt
			hidden_effect = {
				every_owned_state = {
					limit = {
						OR = {
''' + ''.join(f'\t\t\t\t\t\t\tstate = {s}\n' for s in LVIV) + '''						}
						is_fully_controlled_by = ROOT
					}
					add_core_of = UKS
					transfer_state_to = UKS
				}
			}
			custom_effect_tooltip = CBE_lviv_repo_tt
			hidden_effect = {
				set_temp_variable = { cbe_dc = 10 }
				set_temp_variable = { cbe_dd = -10 }
				CBE_repo_apply_UKS = yes
			}
		}
		ai_will_do = {
			base = 50
		}
	}
''')

for R in ('UKS', 'BLS'):
    out.append(f'\n\t# ===== {R} =====\n')
    out.append(act(R, 'push_update', 'generic_political_discourse', 25, 30, 8, 6, '',
                   ai=f'\n\t\t\tmodifier = {{ factor = 3 check_variable = {{ CBE_ctrl_{R} < 60 }} }}\n\t\t\tmodifier = {{ factor = 0.2 check_variable = {{ CBE_dis_{R} > 60 }} }}'))
    out.append(act(R, 'steam_subsidies', 'generic_consumer_goods', 40, 45, 2, -10, 'has_completed_focus = CBE_dependency_resolution',
                   ai=f'\n\t\t\tmodifier = {{ factor = 5 check_variable = {{ CBE_dis_{R} > 40 }} }}\n\t\t\tmodifier = {{ factor = 0.1 check_variable = {{ CBE_dis_{R} < 15 }} }}'))
    out.append(act(R, 'deploy_commissars', 'generic_police_action', 50, 60, 12, 12, 'has_completed_focus = CBE_commissar_sysadmins',
                   extra_avail='\n\t\t\thas_army_experience > 9', extra_eff='\n\t\t\tarmy_experience = -10',
                   ai=f'\n\t\t\tmodifier = {{ factor = 0 check_variable = {{ CBE_dis_{R} > 50 }} }}'))
    out.append(act(R, 'bribe_maintainers', 'generic_fundraising', 30, 30, 5, 2, 'has_completed_focus = CBE_sysadmins_without_borders',
                   ai=f'\n\t\t\tmodifier = {{ factor = 2 check_variable = {{ CBE_ctrl_{R} > 50 }} }}'))
    out.append(act(R, 'joint_exercises', 'generic_army_support', 35, 120, 3, 3, '',
                   extra_avail=f'\n\t\t\tcustom_trigger_tooltip = {{\n\t\t\t\ttooltip = CBE_ctrl_{R}_40_tt\n\t\t\t\tcheck_variable = {{ CBE_ctrl_{R} > 39 }}\n\t\t\t}}',
                   extra_eff=f'\n\t\t\tarmy_experience = 5\n\t\t\t{R} = {{ army_experience = 5 }}'))
    bel = '\n\t\t\tcustom_trigger_tooltip = {\n\t\t\t\ttooltip = CBE_sov_belarus_40_tt\n\t\t\t\tcheck_variable = { global.sov_belarus_influence > 39 }\n\t\t\t}' if R == 'BLS' else ''
    news = {'UKS': 1, 'BLS': 2}[R]
    out.append(f'''
	CBE_sign_tos_{R} = {{
		icon = generic_break_treaty
		cost = 100
		days_re_enable = 180
		available = {{
			has_completed_focus = CBE_terms_of_service
			country_exists = {R}
			{R} = {{ is_subject = no }}
			NOT = {{ has_war_with = {R} }}
			custom_trigger_tooltip = {{
				tooltip = CBE_ctrl_{R}_60_tt
				check_variable = {{ CBE_ctrl_{R} > 59 }}
			}}
			custom_trigger_tooltip = {{
				tooltip = CBE_dis_{R}_40_tt
				check_variable = {{ CBE_dis_{R} < 40 }}
			}}{bel}
		}}
		complete_effect = {{
			set_autonomy = {{
				target = {R}
				autonomy_state = autonomy_puppet
				end_wars = no
				end_civil_wars = no
			}}
			custom_effect_tooltip = CBE_sign_tos_tt
			hidden_effect = {{
				set_temp_variable = {{ cbe_dc = 0 }}
				set_temp_variable = {{ cbe_dd = 15 }}
				CBE_repo_apply_{R} = yes
				news_event = {{ id = CBE_news.{news} hours = 6 }}
			}}
		}}
		ai_will_do = {{
			base = 50
		}}
	}}

	CBE_merge_upstream_{R} = {{
		icon = generic_form_nation
		cost = 150
		fire_only_once = yes
		available = {{
			has_completed_focus = CBE_merge_upstream
			country_exists = {R}
			{R} = {{
				is_subject_of = ROOT
				has_war = no
			}}
			custom_trigger_tooltip = {{
				tooltip = CBE_ctrl_{R}_90_tt
				check_variable = {{ CBE_ctrl_{R} > 89 }}
			}}
			custom_trigger_tooltip = {{
				tooltip = CBE_dis_{R}_25_tt
				check_variable = {{ CBE_dis_{R} < 25 }}
			}}
		}}
		complete_effect = {{
			annex_country = {{
				target = {R}
				transfer_troops = yes
			}}
			hidden_effect = {{
				news_event = {{ id = CBE_news.{news + 2} hours = 6 }}
			}}
		}}
		ai_will_do = {{
			base = 50
		}}
	}}
''')
out.append('}\n')


def esc(n, key, icon, cost, eff, ai='base = 20'):
    return f'''
	CBE_esc_{n}_{key} = {{
		icon = {icon}
		cost = {cost}
		days_re_enable = 30
		available = {{
			has_completed_focus = CBE_galician_problem
			CBE_proxy_war_running = yes
			custom_trigger_tooltip = {{
				tooltip = CBE_esc_level_{n - 1}_tt
				check_variable = {{ CBE_escalation = {n - 1} }}
			}}
		}}
		complete_effect = {{
			set_variable = {{ CBE_escalation = {n} }}
			custom_effect_tooltip = CBE_esc_level_{n}_reached_tt{eff}
		}}
		ai_will_do = {{
			{ai}
		}}
	}}
'''


out.append('\nCBE_ESCALATION_CATEGORY = {\n')
out.append(esc(1, 'thoughts_and_prayers', 'generic_civil_support', 25, '''
			send_equipment = {
				equipment = infantry_equipment
				amount = 1500
				target = UKS
			}'''))
out.append(esc(2, 'technical_advisors', 'generic_army_support', 40, '''
			UKS = {
				add_timed_idea = { idea = CBE_cyber_advisors days = 180 }
				army_experience = 10
			}
			add_named_threat = { threat = 1 name = CBE_threat_advisors }'''))
out.append(esc(3, 'volunteer_sysadmins', 'generic_military', 50, '''
			set_rule = { can_send_volunteers = yes }
			add_ideas = CBE_volunteer_sysadmins
			hidden_effect = { news_event = { id = CBE_news.5 hours = 12 } }''', ai='base = 15'))
out.append(esc(4, 'steam_artillery_lend_lease', 'generic_tank', 50, '''
			send_equipment = {
				equipment = artillery_equipment
				amount = 300
				target = UKS
			}
			send_equipment = {
				equipment = support_equipment
				amount = 200
				target = UKS
			}
			add_named_threat = { threat = 2 name = CBE_threat_lend_lease }''', ai='base = 10'))
out.append('''
	# krok 5 idzie przez event CBE.50 (Entropia się waha)
	CBE_esc_5_special_network_operation = {
		icon = generic_operation
		cost = 100
		days_re_enable = 60
		available = {
			has_completed_focus = CBE_special_network_operation
			CBE_proxy_war_running = yes
			custom_trigger_tooltip = {
				tooltip = CBE_esc_level_4_tt
				check_variable = { CBE_escalation = 4 }
			}
			UKS = { surrender_progress > 0.2 }
			NOT = { has_country_flag = CBE_sno_refused }
		}
		complete_effect = {
			custom_effect_tooltip = CBE_esc_5_tt
			country_event = { id = CBE.50 }
		}
		ai_will_do = {
			base = 10
			modifier = { factor = 3 UKS = { surrender_progress > 0.4 } }
		}
	}

	CBE_esc_deescalate = {
		icon = generic_political_address
		cost = 25
		days_re_enable = 90
		available = {
			has_completed_focus = CBE_galician_problem
			custom_trigger_tooltip = {
				tooltip = CBE_esc_can_deescalate_tt
				check_variable = { CBE_escalation > 0 }
				check_variable = { CBE_escalation < 5 }
			}
		}
		complete_effect = {
			set_variable = { CBE_escalation = 0 }
			custom_effect_tooltip = CBE_esc_level_0_reached_tt
			if = {
				limit = { has_idea = CBE_volunteer_sysadmins }
				remove_ideas = CBE_volunteer_sysadmins
			}
			add_stability = 0.05
			add_political_power = 50
		}
		ai_will_do = {
			base = 1
			modifier = { factor = 20 has_stability < 0.35 }
		}
	}
}

CBE_TRIM_CATEGORY = {

	CBE_trim_krakow_report = {
		icon = generic_intelligence_operation
		cost = 20
		days_re_enable = 90
		available = {
			has_completed_focus = CBE_a_message_from_trim
			country_exists = ONY
		}
		complete_effect = {
			add_intel = {
				target = ONY
				civilian_intel = 3
				army_intel = 2
			}
			add_to_variable = { CBE_trim_reports = 1 }
			hidden_effect = {
				random_list = {
					35 = { country_event = { id = CBE.22 days = 2 } }
					65 = { }
				}
			}
		}
		ai_will_do = {
			base = 5
		}
	}

	CBE_trim_bialystok_report = {
		icon = generic_intelligence_operation
		cost = 25
		days_re_enable = 90
		available = {
			has_completed_focus = CBE_trims_network
			country_exists = ORI
		}
		complete_effect = {
			add_intel = {
				target = ORI
				civilian_intel = 3
				army_intel = 2
			}
			add_to_variable = { CBE_trim_reports = 1 }
			if = {
				limit = {
					country_exists = BLS
					check_variable = { global.ori_belarus_influence > 2 }
				}
				custom_effect_tooltip = CBE_trim_bialystok_belarus_tt
				add_to_variable = { global.sov_belarus_influence = 3 }
				add_to_variable = { global.ori_belarus_influence = -3 }
				CBE_belarus_repair = yes
			}
		}
		ai_will_do = {
			base = 10
		}
	}

	CBE_trim_who_are_you = {
		icon = generic_assassination
		cost = 10
		fire_only_once = yes
		available = {
			has_completed_focus = CBE_a_message_from_trim
			custom_trigger_tooltip = {
				tooltip = CBE_trim_reports_3_tt
				check_variable = { CBE_trim_reports > 2 }
			}
		}
		complete_effect = {
			country_event = { id = CBE.23 }
		}
		ai_will_do = {
			base = 5
		}
	}
}

# dodatek do walki o Białoruś (kategoria z BLR_decisions.txt)
ORI_BELARUS_INFLUENCE_CATEGORY = {

	SOV_telegram_disinformation = {
		icon = generic_speech
		allowed = { tag = SOV }
		visible = {
			tag = SOV
		}
		available = {
			has_completed_focus = CBE_telegram_channels_of_minsk
			custom_trigger_tooltip = {
				tooltip = CBE_telegram_req_tt
				check_variable = { global.ori_belarus_influence > 2 }
				check_variable = { global.bls_belarus_influence > 1 }
			}
		}
		cost = 50
		days_re_enable = 90
		complete_effect = {
			custom_effect_tooltip = SOV_telegram_disinformation_tt
			add_to_variable = { global.sov_belarus_influence = 5 }
			add_to_variable = { global.ori_belarus_influence = -3 }
			add_to_variable = { global.bls_belarus_influence = -2 }
			CBE_belarus_repair = yes
		}
		ai_will_do = {
			base = 30
		}
	}
}
''')

# dyplomacja open source (gałąź od CBE_open_source_diplomacy)
out.append('''
CBE_OSD_CATEGORY = {

	# celowana: sąsiedzi + ORI i ONY
	CBE_osd_install_usb = {
		icon = generic_research
		cost = 25
		days_re_enable = 90
		target_trigger = {
			FROM = {
				OR = {
					is_neighbor_of = ROOT
					tag = ORI
					tag = ONY
				}
				NOT = { tag = ROOT }
			}
		}
		available = {
			has_completed_focus = CBE_open_source_diplomacy
			NOT = { has_war_with = FROM }
		}
		complete_effect = {
			FROM = {
				add_opinion_modifier = { target = ROOT modifier = CBE_installed_linux }
			}
			add_intel = {
				target = FROM
				civilian_intel = 1
			}
			if = {
				limit = {
					FROM = { tag = BLS }
					check_variable = { global.bls_belarus_influence > 2 }
				}
				custom_effect_tooltip = CBE_belarus_plus_3_from_bls_tt
				add_to_variable = { global.sov_belarus_influence = 3 }
				add_to_variable = { global.bls_belarus_influence = -3 }
				CBE_belarus_repair = yes
			}
			if = {
				limit = { FROM = { tag = ORI } }
				ORI = { add_stability = -0.01 }
			}
			if = {
				limit = {
					FROM = { tag = UKS }
					has_completed_focus = CBE_repository_of_republics
				}
				custom_effect_tooltip = CBE_dis_UKS_minus_3_tt
				hidden_effect = {
					set_temp_variable = { cbe_dc = 0 }
					set_temp_variable = { cbe_dd = -3 }
					CBE_repo_apply_UKS = yes
				}
			}
			if = {
				limit = {
					FROM = { tag = BLS }
					has_completed_focus = CBE_repository_of_republics
				}
				custom_effect_tooltip = CBE_dis_BLS_minus_3_tt
				hidden_effect = {
					set_temp_variable = { cbe_dc = 0 }
					set_temp_variable = { cbe_dd = -3 }
					CBE_repo_apply_BLS = yes
				}
			}
		}
		ai_will_do = {
			base = 3
			modifier = { factor = 5 FROM = { tag = BLS } }
		}
	}

	# celowana: zaproszenie do frakcji (event CBE.71 u celu)
	CBE_osd_offer_lts_contract = {
		icon = generic_protection
		cost = 50
		days_re_enable = 180
		target_trigger = {
			FROM = {
				OR = {
					is_neighbor_of = ROOT
					is_subject_of = ROOT
					tag = ONY
				}
				NOT = { tag = ROOT }
				is_major = no
			}
		}
		available = {
			has_completed_focus = CBE_long_term_support_contracts
			is_faction_leader = yes
			FROM = {
				is_in_faction = no
				has_war = no
				OR = {
					is_subject_of = ROOT
					has_opinion = { target = ROOT value > 49 }
				}
			}
		}
		complete_effect = {
			FROM = { country_event = { id = CBE.71 } }
		}
		ai_will_do = {
			base = 10
		}
	}
}
''')

# ===== wsparcie z daleka (notatki z testów 2026-10-16) =====
BALKANS = ('MAC', 'BUL', 'ALB', 'TUK')
ROMANIA = ('TRA', 'ORL', 'CIG')
BALTIC = ('LIT', 'LAT', 'EST')
targets = ' '.join(BALTIC + ('SER',) + BALKANS + ROMANIA)
side_or = ''.join(f'\t\t\t\t\tAND = {{ tag = {t} ROOT = {{ has_country_flag = CBE_balkan_side_{t} }} }}\n' for t in BALKANS) \
    + ''.join(f'\t\t\t\t\tAND = {{ tag = {t} ROOT = {{ has_country_flag = CBE_romania_side_{t} }} }}\n' for t in ROMANIA)
TT = f'''		targets = {{ {targets} }}
		target_trigger = {{
			FROM = {{
				has_war = yes
				NOT = {{ has_war_with = ROOT }}
				OR = {{
					AND = {{
						OR = {{ tag = LIT tag = LAT tag = EST }}
						has_war_with = DEJ
					}}
					tag = SER
{side_or}				}}
			}}
		}}
'''
# AI: Serbia i Bałtyk chętniej, nie dosyłać, gdy odbiorca ma zapas
AI_PREF = '''			modifier = { factor = 3 FROM = { tag = SER } }
			modifier = { factor = 2 FROM = { has_war_with = DEJ } }
'''


def proxy_equip(key, icon, eq, amount, reserve, pp, days, cap):
    return f'''
	CBE_proxy_{key} = {{
		icon = {icon}
		cost = {pp}
		days_re_enable = {days}
{TT}		available = {{
			NOT = {{ has_war_with = FROM }}
			has_equipment = {{ {eq} > {amount + reserve - 1} }}
		}}
		complete_effect = {{
			send_equipment = {{
				equipment = {eq}
				amount = {amount}
				target = FROM
			}}
		}}
		ai_will_do = {{
			base = 5
{AI_PREF}			modifier = {{
				factor = 0
				FROM = {{ has_equipment = {{ {eq} > {cap} }} }}
			}}
		}}
	}}
'''


out.append('\nCBE_PROXY_CATEGORY = {\n')
out.append('''
	# wybór strony w wojnie bałkańskiej (event CBE.80), można zmienić co 180 dni
	CBE_pick_side_balkans = {
		icon = generic_political_discourse
		cost = 10
		days_re_enable = 180
		available = {
			has_global_flag = yugo_breakup_WAR_MOD
			OR = {
''' + ''.join(f'\t\t\t\tAND = {{ country_exists = {t} {t} = {{ has_war = yes }} }}\n' for t in BALKANS) + '''			}
		}
		complete_effect = {
			country_event = { id = CBE.80 }
		}
		ai_will_do = {
			base = 20
		}
	}

	# wybór strony w wojnie rumuńskiej (event CBE.81)
	CBE_pick_side_romania = {
		icon = generic_political_discourse
		cost = 10
		days_re_enable = 180
		available = {
			has_global_flag = rom_breakup_WAR_MOD
			OR = {
''' + ''.join(f'\t\t\t\tAND = {{ country_exists = {t} {t} = {{ has_war = yes }} }}\n' for t in ROMANIA) + '''			}
		}
		complete_effect = {
			country_event = { id = CBE.81 }
		}
		ai_will_do = {
			base = 20
		}
	}
''')
out.append(proxy_equip('rifles', 'generic_military', 'infantry_equipment', 1000, 2000, 15, 30, 1500))
out.append(proxy_equip('artillery', 'generic_tank', 'artillery_equipment', 50, 100, 15, 45, 100))
out.append(proxy_equip('support', 'generic_consumer_goods', 'support_equipment', 100, 200, 10, 45, 150))
out.append(f'''
	CBE_proxy_advisors = {{
		icon = generic_army_support
		cost = 10
		days_re_enable = 60
{TT}		available = {{
			NOT = {{ has_war_with = FROM }}
			has_army_experience > 14
		}}
		complete_effect = {{
			army_experience = -15
			FROM = {{ army_experience = 15 }}
		}}
		ai_will_do = {{
			base = 3
{AI_PREF}			modifier = {{
				factor = 0
				has_army_experience < 50
			}}
		}}
	}}
}}
''')
open(MOD + '/common/decisions/CBE_decisions.txt', 'w', encoding='utf-8', newline='\n').write(''.join(out))
print('ok')
