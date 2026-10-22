# Rework ORI (2026-10-20): układ drzewka, ścieżki Komi i Kulkiena, czerwone/pomarańczowe/białe rozbudowane,
# nowe brązowe (front i koalicja), bezdomni dla każdego lidera, ogólne poddrzewko wojskowe (zamiast uni1-3)
# użycie: python -I gen_ori.py "<folder moda>"
# Ręczne fokusy w 05_ORI.txt zostają: skrypt tylko je przesuwa, blokuje dla Ori i komentuje stare gałęzie.
# Nowe fokusy idą między znaczniki >>> gen_ori.py / <<< gen_ori.py (podmieniane przy każdym uruchomieniu).
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdxgen import *

MOD = sys.argv[1]
gfx = Gfx(MOD)
loc = Loc()
FO = Focuses(gfx, loc)
OV = Focuses(gfx, loc)  # bezdomni: wersje Komi i Kulkiena (allow_branch), od 2026-10-22 w strefach Komi i Kulkiena
EV = Events(gfx, loc)
DE = Decisions(gfx, loc)
ID = Ideas(gfx, loc)
P = NL + NL


def p(*a):
    return P.join(a)


_tt = set()


def TT(key, text):
    if key not in _tt:
        _tt.add(key)
        loc.add(key, text)
    return f'custom_effect_tooltip = {key}'


# ---------- klocki efektów ----------
def BL(v):  # BoP w stronę Ori (Choroszcz)
    return f'add_power_balance_value = {{ id = ORI_political_balance value = -{v} tooltip_side = ORI_bop_left_side }}'


def BR(v):  # BoP w stronę Komi (Hajnówka)
    return f'add_power_balance_value = {{ id = ORI_political_balance value = {v} tooltip_side = ORI_bop_right_side }}'


def KB(v):  # BoP Kulkiena: + Duch Podlasia, - opozycja
    if v > 0:
        return f'add_power_balance_value = {{ id = ORI_kul_balance value = {v} tooltip_side = ORI_kul_podlasie_side }}'
    return f'add_power_balance_value = {{ id = ORI_kul_balance value = {v} tooltip_side = ORI_kul_opposition_side }}'


def IF(cond, eff, els=''):
    s = f'if = {{\n\tlimit = {{ {cond} }}\n{ind(eff, 1)}\n}}'
    if els:
        s += f'\nelse = {{\n{ind(els, 1)}\n}}'
    return s


def J(*a):
    return '\n'.join(x for x in a if x)


def build(state, kind, lvl=1, slots=0):
    s = f'{state} = {{\n\tif = {{\n\t\tlimit = {{ is_controlled_by = ROOT }}\n'
    if slots:
        s += f'\t\tadd_extra_state_shared_building_slots = {slots}\n'
    return s + f'\t\tadd_building_construction = {{ type = {kind} level = {lvl} instant_build = yes }}\n\t}}\n}}'


def rail(a, b):
    return f'build_railway = {{ level = 1 build_only_on_allied = yes fallback = yes start_state = {a} target_state = {b} }}'


def mood(n):
    return J(f'add_to_variable = {{ ORI_mood = {n} }}',
             'custom_effect_tooltip = ' + ('ORI_mood_palm_tt' if n > 0 else 'ORI_mood_serious_tt'),
             'ORI_update_mood = yes')


def bel(n):  # wpływy na Białorusi kosztem Mińska (istniejący efekt)
    return J(f'custom_effect_tooltip = ORI_bel_plus_{n}_bls_tt' if n == 5 else TT(f'ORI_bel_plus_{n}_bls_tt', f'Influence in Belarus: §G+{n}§! (taken from Minsk)'),
             f'hidden_effect = {{\n\tset_temp_variable = {{ ori_bi = {n} }}\n\tORI_belarus_take_bls = yes\n}}')


def front_members(eff):
    return f'every_country = {{\n\tlimit = {{ is_in_faction_with = ROOT NOT = {{ tag = ROOT }} }}\n{ind(eff, 1)}\n}}'


ORI_GATE = 'ORI_ori_tree_open = yes'  # było ORI_ori_in_charge: kampania Komi przed wyborami nie robi drzewka Ori
KOMI_GATE = 'ORI_komi_in_charge = yes'
KUL_GATE = 'ORI_kul_in_charge = yes'


def ai(b, war=None):
    s = f'base = {b}'
    if war:
        s += f'\nmodifier = {{ factor = {war} has_war = yes }}'
    return s


# =====================================================================
# 1. CZERWONE: ogólne drzewko w centrum (rozbudowa)
# =====================================================================
FO.f('ORI_red_choroszcz_rally', 'GFX_focus_generic_support_the_left_right', 23, 1, cost=5,
     reward=J('add_political_power = 40', mood(5), BL(0.05)),
     ai=ai(30), name='Rally in Choroszcz',
     desc='Ori speaks under the Choroszcz water tower. The crowd is small but loyal, and two of them are from the hospital across the road. They clap at the right moments anyway.')
FO.f('ORI_red_starobojary_doors', 'GFX_focus_PRC_petition_for_freedom', 23, 2, pre=[['ORI_red_choroszcz_rally']], cost=5,
     reward=J('add_stability = 0.02', BL(0.05)),
     ai=ai(30), name='Door to Door in Starobojary',
     desc='Volunteers knock on every door in Starobojary. Grandmas offer tea, compot and political opinions nobody asked for. Every single one is written down.')
FO.f('ORI_red_serious_debate', 'GFX_focus_generic_improve_the_administration', 23, 3, pre=[['ORI_red_starobojary_doors']], cost=5,
     reward=J('add_war_support = 0.03', mood(-15), BL(0.05)),
     ai=ai(25), name='The Serious Debate',
     desc='Ori prepared 46 slides on defence spending. No memes, no cacti, no Mexico. Political scientists call it the most boring debate in Podlasie history. Voters call it trustworthy.')
FO.f('ORI_red_hajnowka_rally', 'GFX_focus_generic_railroad', 33, 1, cost=5,
     reward=J('add_political_power = 40', build(97, 'infrastructure'), BR(0.05)),
     ai=ai(20), name='Rally in Hajnowka',
     desc='Komi held a rally at the Hajnowka railway station. Nobody came by train because there are no trains, which was exactly her point.')
FO.f('ORI_red_hashtag_front', 'GFX_goal_generic_propaganda', 33, 2, pre=[['ORI_red_hajnowka_rally']], cost=5,
     reward=J('DEJ = { add_war_support = -0.02 }', BR(0.05)),
     ai=ai(20), name='The Hashtag Front',
     desc='#StopDejv trends in Podlasie for six hours. Dejvonian bots answer with a picture of a crown. The bots run on NixOS and crash halfway through.')
FO.f('ORI_red_tram_promise', 'GFX_focus_generic_truck', 33, 3, pre=[['ORI_red_hashtag_front']], cost=5,
     reward=J('add_timed_idea = { idea = ORI_red_tram_promise_idea days = 240 }', BR(0.05)),
     ai=ai(20), name='Promise Free Trams',
     desc='Bialystok has no trams, so free trams cost nothing. Economists are furious that they cannot find the flaw in this logic.')
FO.f('ORI_red_civil_defence', 'GFX_goal_generic_fortify_city', 23, 7, pre=[['ORI_focus_20']], cost=5,
     reward=J(build(97, 'anti_air_building', 2), build(1101, 'anti_air_building', 1), 'add_ideas = ORI_red_civil_defence_idea'),
     ai=ai(60), name='Civil Defence of Bialystok',
     desc='Every block in Bialystok gets a shelter warden. Most of them are pensioners with binoculars, and they were already watching the sky anyway.')
FO.f('ORI_red_pks_requisition', 'GFX_focus_generic_truck', 33, 7, pre=[['ORI_focus_18']], cost=5,
     reward=J('add_equipment_to_stockpile = { type = motorized_equipment amount = 200 producer = ORI }', 'add_ideas = ORI_red_pks'),
     ai=ai(60), name='Requisition the PKS',
     desc='The old PKS buses from the depot on Jurowiecka Street are now military transport. The timetable stays the same: they arrive when they want.')
FO.f('ORI_red_oritopia_stands', 'GFX_focus_generic_national_unity_2' if 'GFX_focus_generic_national_unity_2' in gfx.focus else 'GFX_goal_generic_national_unity', 28, 9,
     pre=[['ORI_focus_25']], cost=10,
     reward=J('add_ideas = ORI_red_stands', 'army_experience = 25', 'add_war_support = 0.05'),
     ai=ai(200), name='Oritopia Stands',
     desc='Choroszcz and Hajnowka still argue about everything, but they agree on one thing: Dejvonia does not pass. Whoever governs, this is the floor that Oritopia stands on.')

# =====================================================================
# 2. POMARAŃCZOWE: Ori (rozbudowa, tylko gdy rządzi Ori)
# =====================================================================
FO.f('ORI_ori_eastern_welfare', 'GFX_focus_generic_social_democracy', 14, 2, pre=[['ORI_focus_1']], avail=ORI_GATE, cost=5,
     reward=J('add_ideas = ORI_ori_welfare_1', BL(0.03)),
     ai=ai(60), name='The Eastern Welfare State',
     desc='Ori wants the East to be the social-democratic success story nobody expected. Step one: a ministry. Step two: a second ministry to check on the first one.')
FO.f('ORI_ori_free_hospital', 'GFX_focus_generic_improve_the_administration_2', 14, 3, pre=[['ORI_ori_eastern_welfare']], avail=ORI_GATE, cost=5,
     reward=J('swap_ideas = { remove_idea = ORI_ori_welfare_1 add_idea = ORI_ori_welfare_2 }', 'add_manpower = 2000', BL(0.03)),
     ai=ai(60), name='The Voivodeship Hospital for All',
     desc='The voivodeship hospital gets new beds, new staff and a new coffee machine. The queue to the coffee machine is now longer than the queue to the doctor.')
FO.f('ORI_ori_medicinal_question', 'GFX_focus_generic_coffee', 14, 4, pre=[['ORI_ori_free_hospital']], avail=ORI_GATE, cost=5,
     reward='country_event = { id = ORI_ori.1 }',
     ai=ai(40), name='The Medicinal Question',
     desc='Every few months the same question comes back to the cabinet: what about the "medicinal" plants from Starobojary? This time Ori wants an answer.')
FO.f('ORI_ori_charter_of_freedoms', 'GFX_focus_ARG_defense_and_democracy', 14, 5, pre=[['ORI_ori_medicinal_question']], avail=ORI_GATE, cost=7,
     reward=J('swap_ideas = { remove_idea = ORI_ori_welfare_2 add_idea = ORI_ori_welfare_3 }', BL(0.05)),
     ai=ai(60), name='Charter of Podlasie Freedoms',
     desc='Free speech, free assembly, free buses (eventually). The charter is signed in Kosciuszko Market Square, and the pen is stolen ten minutes later.')
FO.f('ORI_ori_free_east', 'GFX_goal_generic_major_alliance', 10, 11, pre=[['ORI_focus_51'], ['ORI_ori_charter_of_freedoms']], avail=ORI_GATE, cost=10,
     reward=J('add_ideas = ORI_ori_free_east_idea', 'add_to_variable = { ORI_war_decision_level = 1 }', 'custom_effect_tooltip = ORI_war_level_up_tt',
              TT('ORI_free_east_allies_tt', 'Every member of our faction gets §YThe Free East§!.'),
              'hidden_effect = {\n' + ind(front_members('add_ideas = ORI_ori_free_east_ally'), 1) + '\n}'),
     ai=ai(300), name='The Free East',
     desc='Ori started with a server, a chat and a city of millions. Now she has a state that works, allies that answer and a Front that holds. Whatever Dejvonia sends, the East stays free.')

# =====================================================================
# 3. BIAŁE: prywatna historia Ori (rozbudowa)
# =====================================================================
FO.f('ORI_kamurocho_friends', 'GFX_focus_generic_conspiracy', 1, 7, pre=[['ORI_fl_studio_anthem', 'ORI_krupniki_never_again']], avail=ORI_GATE, cost=4,
     reward=J('add_ideas = ORI_kamurocho_friends_idea', mood(5)),
     ai=ai(15), name='Friends in Kamurocho',
     desc='Ori has played every Yakuza game twice. She now runs the intelligence service like a substory: help an old man find his cat, learn three Dejvonian troop movements.')
FO.f('ORI_dreamcatchers', 'GFX_focus_generic_land_reclamation', 3, 7, pre=[['ORI_krupniki_never_again', 'ORI_whitestock_for_all']], avail=ORI_GATE, cost=4,
     reward=J('add_stability = 0.03', mood(10)),
     ai=ai(15), name='Dreamcatchers Over Bialystok',
     desc='Ori has loved the cultures of the Native nations for years and reads about them more than about Polish politics. The ministry now has a dreamcatcher over every desk. The bad dreams are mostly about Dejv.')
FO.f('ORI_menacing', 'GFX_goal_generic_propaganda', 2, 8, pre=[['ORI_kamurocho_friends'], ['ORI_dreamcatchers']], avail=ORI_GATE, cost=5,
     reward=J('add_ideas = ORI_menacing_idea', mood(15)),
     ai=ai(15), name='Gogogogo',
     desc='At the last Front meeting Ori stood up, struck a pose and said nothing for a full minute. Everyone heard the sound effect. Nobody can explain it. Dejvonian intelligence filed it as a new doctrine.')

# =====================================================================
# 4. BEZDOMNI: wersje Komi i Kulkiena (na miejscu wersji Ori)
# =====================================================================
HL_KOMI = 'has_country_flag = ORI_gov_haj'
HL_KUL = 'has_country_flag = ORI_gov_kul'
OV.f('ORI_hl_komi_root', 'GFX_focus_AST_abolition_of_private_property', 58, 6, allow_branch=HL_KOMI, avail='has_country_flag = ORI_elections_done', cost=3,
     reward='add_political_power = 25\nadd_stability = 0.02',
     ai=ai(60), name='The Homeless: Komi Edition',
     desc='Komi looked at the homeless problem and saw a transport problem. She is not entirely wrong.')
OV.f('ORI_hl_komi_stops', 'GFX_focus_generic_railroad', 57, 7, pre=[['ORI_hl_komi_root']], cost=3,
     reward='add_ideas = ORI_hl_komi_shelters',
     ai=ai(60), name='Heated Tram Stops',
     desc='Every stop on the future tram line gets a heated, roofed shelter. The trams are still in the future. The shelters are already full.')
OV.f('ORI_hl_komi_ticket', 'GFX_focus_generic_truck', 59, 7, pre=[['ORI_hl_komi_root']], cost=3,
     reward='add_manpower = 1500\nadd_political_power = 30',
     ai=ai(60), name='A Monthly Ticket for Everyone',
     desc='Anyone without an address gets a free monthly ticket. Half of them ride to the job centre, the other half ride to the recruitment office, and both offices are on the same bus line.')
OV.f('ORI_hl_komi_night_bus', 'GFX_focus_generic_diverse_army', 58, 8, pre=[['ORI_hl_komi_stops'], ['ORI_hl_komi_ticket']], cost=7,
     reward='add_stability = 0.08\nadd_war_support = 0.05',
     ai=ai(60), name='A Seat on Every Night Bus',
     desc='The N-lines now run all night with heating and a driver who knows everyone by name. Nobody in Bialystok has to sleep outside. Some choose the N12 anyway, for the view.')
OV.f('ORI_hl_kul_root', 'GFX_focus_AST_abolition_of_private_property', 79, 6, allow_branch=HL_KUL, avail='has_country_flag = ORI_elections_done', cost=3,
     reward=J('add_political_power = 25', KB(0.03)),
     ai=ai(60), name='The Homeless of Podlasie',
     desc='Kulkien says that Podlasie takes care of its own. Now he has to prove it, preferably before the opposition streams about it.')
OV.f('ORI_hl_kul_villages', 'GFX_focus_generic_farmland', 78, 7, pre=[['ORI_hl_kul_root']], cost=3,
     reward=J('add_manpower = 2000', 'add_stability = 0.02', KB(0.03)),
     ai=ai(60), name='Empty Villages, Open Doors',
     desc='Podlasie has hundreds of empty wooden houses in villages where the last resident moved to Bialystok in 1998. Now they have residents again, and a goat each.')
OV.f('ORI_hl_kul_kitchens', 'GFX_focus_generic_coffee', 80, 7, pre=[['ORI_hl_kul_root']], cost=3,
     reward=J('add_ideas = ORI_hl_kul_kitchens_idea', KB(0.03)),
     ai=ai(60), name='Home Guard Field Kitchens',
     desc='The Home Guard opens field kitchens in every powiat. The menu is kartacze, babka ziemniaczana and more kartacze.')
OV.f('ORI_hl_kul_nobody', 'GFX_focus_generic_diverse_army', 79, 8, pre=[['ORI_hl_kul_villages'], ['ORI_hl_kul_kitchens']], cost=7,
     reward=J('add_stability = 0.06', 'add_war_support = 0.05', KB(0.05)),
     ai=ai(60), name='Nobody Sleeps Outside in Podlasie',
     desc='The opposition hates to admit it, but it worked. Kulkien posts the statistics every morning, with a flag emoji.')

# =====================================================================
# 5. BRĄZOWE (rework): front i koalicja lewicy, dla Ori i Komi
# =====================================================================
FD_GATE = J('is_faction_leader = yes', 'ORI_not_kul = yes')
FO.f('ORI_fd_manifesto', 'GFX_goal_generic_major_alliance', 4, 13, avail=FD_GATE, cost=5,
     reward=J('ORI_unlock_front_tree = yes',
              IF('country_exists = SUW SUW = { is_in_faction = no }', 'SUW = { country_event = { id = ORI_front.1 days = 1 } }'),
              IF('country_exists = RYP RYP = { is_in_faction = no }', 'RYP = { country_event = { id = ORI_front.1 days = 1 } }'),
              'add_political_power = 50',
              # wpływ na Sejmik (efekt z gen_parties.py)
              'custom_effect_tooltip = ORI_pty_manifesto_tt', 'hidden_effect = { ORI_pty_manifesto = yes }'),
     ai=ai(100), name='The Front Manifesto',
     desc='The Anti-Dejvonian Front gets its founding text. Whoever wrote it, it has footnotes, a cactus doodle and a bus timetable in the appendix. Suwalki and Rypin get a copy.')
FO.f('ORI_fd_razem', 'GFX_focus_generic_support_the_left_right', 1, 14, pre=[['ORI_fd_manifesto']], cost=5,
     reward=J('add_ideas = ORI_fd_razem_idea', 'set_country_flag = ORI_ally_razem'),
     ai=ai(40), name='Razem at the Table',
     desc='Partia Razem joins the governing coalition. They bring cheap flats, a 600-page programme and a very long meeting every Tuesday.')
FO.f('ORI_fd_pps', 'GFX_focus_generic_treaty', 3, 14, pre=[['ORI_fd_manifesto']], cost=5,
     reward=J('add_ideas = ORI_fd_pps_idea', 'set_country_flag = ORI_ally_pps'),
     ai=ai(40), name='The Old Guard of PPS',
     desc='The PPS veterans remember every strike since 1980 and have opinions about all of them. They also know how to run a war ministry.')
FO.f('ORI_fd_palikot', 'GFX_goal_generic_propaganda', 5, 14, pre=[['ORI_fd_manifesto']], cost=5,
     reward=J('add_ideas = ORI_fd_palikot_idea', 'set_country_flag = ORI_ally_palikot', mood(10)),
     ai=ai(30), name="Palikot's Movement Returns",
     desc='Ruch Palikota comes back from the dead with a pig head, a vibrator and a surprisingly coherent plan for "medicinal" agriculture.')
FO.f('ORI_fd_three_arrows', 'GFX_goal_generic_political_pressure', 7, 14, pre=[['ORI_fd_manifesto']], cost=5,
     reward=J('set_country_flag = ORI_ally_three_arrows', 'add_war_support = 0.03',
              IF('country_exists = SUW', 'SUW = {\n\tadd_stability = 0.03\n\tadd_war_support = 0.03\n\tadd_opinion_modifier = { target = ORI modifier = medium_increase }\n}'),
              'if = {\n\tlimit = { ORI_ori_in_charge = yes } # rozmowa Ori z Baku: tylko za Ori\n\tcountry_event = { id = ORI_lore.1 days = 3 }\n}'),
     ai=ai(30), name='The Three Arrows of Suwalki',
     desc='The Three Arrows movement is strongest in Suwalki, where Maksymilian Baku already knows all of its members personally. He calls to ask about Soyuz.')
FO.f('ORI_fd_letter_krotoszyn', 'GFX_focus_generic_treaty', 2, 15, pre=[['ORI_fd_razem', 'ORI_fd_pps']], cost=5,
     reward=J('add_to_variable = { ORI_war_decision_level = 1 }', 'custom_effect_tooltip = ORI_war_level_up_tt',
              IF('country_exists = EUR', 'EUR = { add_opinion_modifier = { target = ORI modifier = medium_increase } }\nadd_opinion_modifier = { target = EUR modifier = medium_increase }')),
     ai=ai(30), name='A Letter to Krotoszyn',
     desc='A formal letter goes to Krotoszyn, the capital of Aurelistan. The reply comes in four EU languages and a form to fill in. Attachment 3B says yes.')
FO.f('ORI_fd_slop_question', 'GFX_focus_generic_diplomatic_treaty', 6, 15, pre=[['ORI_fd_palikot', 'ORI_fd_three_arrows']], cost=5,
     # Komi zaprasza PKP zamiast WSC (także w trakcie wojny domowej)
     reward=IF('ORI_komi_in_charge = yes',
               IF('country_exists = PKP PKP = { is_in_faction = no } NOT = { has_war_with = PKP }',
                  'PKP = { country_event = { id = ORI_front.1 days = 1 } }', 'add_political_power = 50'),
               IF('country_exists = WSC WSC = { is_in_faction = no has_war = no } NOT = { has_war_with = WSC }',
                  'WSC = { country_event = { id = ORI_front.1 days = 1 } }', 'add_political_power = 50')),
     ai=ai(30), name='The Slop Question',
     desc='Should the Front invite the slop people? Half the chat says no, the other half already sent the invitation. If Komi is in charge, the slop people can walk: her only invitation goes to the PKP Militia, because at least they have a timetable.')
FO.f('ORI_fd_oritopka', 'GFX_goal_generic_improve_relations', 4, 16, pre=[['ORI_fd_letter_krotoszyn', 'ORI_fd_slop_question']], cost=5,
     reward=J('add_stability = 0.03', 'add_political_power = 50',
              front_members('add_opinion_modifier = { target = ROOT modifier = medium_increase }\nadd_stability = 0.02')),
     ai=ai(30), name='Pin It in Oritopka',
     desc='The coalition deal gets pinned in Chat Oritopka, between a cat picture and a 3 AM voice message from Maksymilian. It is now legally binding.')
FO.f('ORI_fd_war_council', 'GFX_goal_generic_position_armies', 4, 17, pre=[['ORI_fd_oritopka']], cost=7,
     reward=J('add_to_variable = { ORI_war_decision_level = 1 }', 'custom_effect_tooltip = ORI_war_level_up_tt', 'army_experience = 20',
              front_members('army_experience = 15')),
     ai=ai(40), name='The Front War Council',
     desc='The Front meets in person for once, in a rented room above a kebab place in Bialystok. The maps are printed in A3. Astra brought her own, better maps.')

# =====================================================================
# 6. OGÓLNE WOJSKO (zamiast testowego ORI_focus_uni1-3)
# =====================================================================
FO.f('ORI_mil_army_reform', 'GFX_focus_chi_army_reform', 36, 11, cost=5, filt='FOCUS_FILTER_ARMY_XP',
     reward='army_experience = 50\nadd_war_support = 0.02',
     ai=ai(80), name='Army Reform',
     desc='The Oritopian army is a collection of volunteers, hunters, two retired officers and one guy with a drone. Time to make it an army.')
FO.f('ORI_mil_biebrza', 'GFX_goal_generic_defence', 34, 12, pre=[['ORI_mil_army_reform']], cost=5, filt='FOCUS_FILTER_ARMY_XP',
     reward='add_ideas = ORI_mil_biebrza_idea',
     ai=ai(60), name='Biebrza Marsh Warfare',
     desc='The Biebrza marshes swallowed armies before. Our soldiers learn where to step. Dejvonian soldiers will learn where not to.')
FO.f('ORI_mil_artillery', 'GFX_goal_generic_army_artillery', 36, 12, pre=[['ORI_mil_army_reform']], cost=5, filt='FOCUS_FILTER_RESEARCH',
     reward=J('add_tech_bonus = { name = ORI_mil_artillery_bonus bonus = 0.5 uses = 2 category = artillery }',
              'add_equipment_to_stockpile = { type = artillery_equipment amount = 60 producer = ORI }'),
     ai=ai(60), name='Artillery Drills',
     desc='Gunners practise on the old range near Zednia. The cows in the next field no longer react.')
FO.f('ORI_mil_puszcza_rangers', 'GFX_focus_generic_forest_brothers', 38, 12, pre=[['ORI_mil_army_reform']], cost=5, filt='FOCUS_FILTER_ARMY_XP',
     reward='add_ideas = ORI_mil_puszcza_rangers_idea',
     ai=ai(50), name='Rangers of the Puszcza',
     desc='The Knyszyn Forest and the Bialowieza Forest are ours. Rangers learn to move through them like bison, only quieter.')
FO.f('ORI_mil_bus_logistics', 'GFX_goal_generic_army_motorized', 35, 13, pre=[['ORI_mil_biebrza', 'ORI_mil_artillery']], cost=5, filt='FOCUS_FILTER_ARMY_XP',
     reward=J('add_equipment_to_stockpile = { type = motorized_equipment amount = 150 producer = ORI }',
              'add_equipment_to_stockpile = { type = support_equipment amount = 200 producer = ORI }'),
     ai=ai(50), name='Every Bus a Supply Truck',
     desc='City buses carry ammunition during the day and pensioners at night. Sometimes both at once.')
FO.f('ORI_mil_territorials', 'GFX_focus_AUS_properly_trained_militias', 37, 13, pre=[['ORI_mil_artillery', 'ORI_mil_puszcza_rangers']], cost=5, filt='FOCUS_FILTER_MANPOWER',
     reward='add_ideas = ORI_mil_territorials_idea',
     ai=ai(50), name='Territorial Defence of Podlasie',
     desc='Weekend soldiers from every gmina. Accountants, farmers, a DJ from Choroszcz. They train on Saturdays and complain on Sundays.')
FO.f('ORI_mil_unity_drills', 'GFX_focus_PER_communist_afghanistan_intervention', 36, 14, pre=[['ORI_mil_bus_logistics'], ['ORI_mil_territorials']], cost=7, filt='FOCUS_FILTER_ARMY_XP',
     reward=J('army_experience = 50', 'add_tech_bonus = { name = ORI_mil_unity bonus = 1 uses = 1 category = land_doctrine }'),
     ai=ai(60), name='Unity Drills',
     desc='Choroszcz battalions and Hajnowka battalions train together for the first time. After two weeks they still argue about politics, but now they do it in formation.')

# =====================================================================
# 7. KOMI (ścieżka alternatywna): kolej, Białoruś, Twitter, Węgry, Night City
# =====================================================================
FO.f('ORI_komi_cabinet', 'GFX_focus_generic_support_the_left_right', 45, 1, avail=KOMI_GATE, cost=3,
     reward=J('add_political_power = 50', 'add_stability = 0.03', TT('ORI_komi_cabinet_tt', 'Unlocks §YKomi\'s Timetable§! decisions as the tree goes on.')),
     ai=ai(100), name="Komi's Cabinet",
     desc='The first cabinet meeting of Komi\'s government was held on a night bus, line N4, between the depot and Bacieczki. Minutes were posted as a thread.')
# kolej
FO.f('ORI_haj_tram_line_one', 'GFX_focus_generic_railroad', 39, 2, pre=[['ORI_komi_cabinet']], cost=5, filt='FOCUS_FILTER_INDUSTRY', name=None,
     reward=J('add_stability = 0.03', build(97, 'infrastructure'), build(1101, 'infrastructure')),
     ai=ai(50))
FO.f('ORI_haj_night_buses', 'GFX_focus_generic_truck', 37, 3, pre=[['ORI_haj_tram_line_one']], cost=5, filt='FOCUS_FILTER_STABILITY', name=None,
     reward='add_ideas = ORI_haj_monthly_ticket', ai=ai(50))
FO.f('ORI_komi_pkp_ours', 'GFX_focus_IRQ_found_the_iraqi_state_railways', 41, 3, pre=[['ORI_haj_tram_line_one']], cost=5, filt='FOCUS_FILTER_INDUSTRY',
     reward=J('set_country_flag = ORI_komi_timetable_open', TT('ORI_komi_lines_tt', 'Unlocks decisions to open new railway lines out of §YBialystok§!.'),
              rail(97, 1101)),
     ai=ai(50), name='PKP Is Ours Now',
     desc='The Bialystok railway directorate is nationalised, renamed and repainted. Komi chose the colour herself. It is the colour of a tram that does not exist yet.')
FO.f('ORI_komi_armoured_tram', 'GFX_focus_generic_railway_gun', 37, 4, pre=[['ORI_haj_night_buses']], cost=7, filt='FOCUS_FILTER_RESEARCH',
     reward=J('set_technology = { railway_gun = 1 }', 'add_equipment_to_stockpile = { type = railway_gun_equipment amount = 2 producer = ORI }'),
     ai=ai(30), name='The Armoured Tram',
     desc='If we cannot have trams, we can at least have armoured trains with very large guns. Komi signed the order with a heart emoji.')
FO.f('ORI_komi_rail_baltica', 'GFX_focus_NOR_build_the_northern_rail', 41, 4, pre=[['ORI_komi_pkp_ours']], cost=5, filt='FOCUS_FILTER_INDUSTRY',
     reward=J(rail(97, 1090), IF('country_exists = SUW', 'SUW = { add_opinion_modifier = { target = ORI modifier = small_increase } }')),
     ai=ai(30), name='Rail Baltica via Suwalki',
     desc='Rail Baltica was supposed to go to Lithuania. Komi redrew the map so it stops in Suwalki first. Maksymilian has four projects for the station already.')
FO.f('ORI_komi_timetable_state', 'GFX_focus_SOV_south_manchuria_railway', 39, 5, pre=[['ORI_komi_armoured_tram'], ['ORI_komi_rail_baltica']], cost=7, filt='FOCUS_FILTER_INDUSTRY',
     reward='add_ideas = ORI_komi_timetable_state_idea',
     ai=ai(50), name='A Timetable State',
     desc='Oritopia is now governed by the timetable. Ministers arrive on time because the train does. The army arrives on time because the train does. Dejvonia arrives late, by car.')
# Białoruś, Białowieża, Soyuz
FO.f('ORI_komi_soyuz', 'GFX_goal_generic_national_unity', 45, 2, pre=[['ORI_komi_cabinet']], cost=5,
     reward=J('country_event = { id = ORI_komi.1 }', 'add_ideas = ORI_komi_soyuz_idea'),
     ai=ai(60), name='Soyuz the Dinosaur',
     desc='Soyuz, the plush dinosaur that crossed Poland with Maksymilian, now lives with Komi. He sits in the cabinet room. He has more political experience than half the cabinet.')
FO.f('ORI_komi_soyuz_summit', 'GFX_goal_generic_major_alliance', 43, 3, pre=[['ORI_komi_soyuz']], cost=5,
     reward=J('ORI_create_front = yes', 'ORI_unlock_front_tree = yes',
              TT('ORI_front_invite_by_decision_tt', 'Suwalki and Rypin can be invited with the §YAnti-Dejvonian Front§! decisions.')),
     ai=ai(80), name='The Soyuz Summit',
     desc='Suwalki, Rypin and Oritopia meet in Hajnowka. The summit is chaired by Soyuz, who stays neutral, mostly because he is a plush dinosaur. The Front is born again, with Komi at the head.')
FO.f('ORI_komi_bialo_wieza', 'GFX_focus_generic_forest_brothers', 47, 3, pre=[['ORI_komi_soyuz']], cost=5,
     reward=J(IF('country_exists = BLS', bel(5), 'add_political_power = 50'), 'add_stability = 0.02'),
     ai=ai(50), name='Bialo-Wieza',
     desc='The White Tower of the old forest. In Hajnowka they say the Bialowieza Forest belongs to nobody and to everyone on both sides of the border. Komi says it belongs on a postcard sent to Minsk.')
FO.f('ORI_komi_soyuz_tour', 'GFX_goal_generic_improve_relations', 43, 4, pre=[['ORI_komi_soyuz_summit']], cost=5,
     reward='country_event = { id = ORI_komi.2 }',
     ai=ai(40), name='Soyuz Goes on Tour',
     desc='Soyuz goes back on the road: Suwalki, Rypin, back to Hajnowka, all by regional train. Every station posts a selfie with him.')
FO.f('ORI_komi_bison_diplomacy', 'GFX_goal_generic_positive_trade_relations', 47, 4, pre=[['ORI_komi_bialo_wieza']], cost=5,
     reward=J(IF('country_exists = BLS', bel(5) + '\nBLS = { add_opinion_modifier = { target = ORI modifier = medium_increase } }', 'add_political_power = 50')),
     ai=ai(40), name='Bison Diplomacy',
     desc='Oritopia gifts Minsk a statue of a zubr. Minsk gifts Oritopia a statue of a zubr. Both statues are the same size. The diplomats call it a perfect balance.')
FO.f('ORI_haj_minsk_express', 'GFX_focus_generic_improve_roads', 49, 5, pre=[['ORI_komi_bison_diplomacy']], cost=5, name=None,
     avail='country_exists = BLS',
     reward=J('custom_effect_tooltip = ORI_bel_plus_5_bls_tt', 'hidden_effect = {\n\tset_temp_variable = { ori_bi = 5 }\n\tORI_belarus_take_bls = yes\n}',
              'BLS = { add_opinion_modifier = { target = ORI modifier = medium_increase } }'),
     ai=ai(50))
FO.f('ORI_komi_hajnowka_heritage', 'GFX_goal_generic_scientific_exchange', 45, 5, pre=[['ORI_komi_soyuz_tour', 'ORI_komi_bison_diplomacy']], cost=5, filt='FOCUS_FILTER_RESEARCH',
     reward=J('add_tech_bonus = { name = ORI_komi_heritage bonus = 0.5 uses = 2 category = electronics }', 'add_stability = 0.02'),
     ai=ai(40), name='Hajnowka Remembers',
     desc='Hajnowka gets a festival, a renovated cinema and fibre internet for the server room that a certain Fox runs from his flat. The town has always looked east. Now it also looks online.')
FO.f('ORI_komi_bridge_to_minsk', 'GFX_focus_generic_treaty', 45, 6, pre=[['ORI_komi_hajnowka_heritage']], cost=7,
     reward=J(IF('country_exists = BLS', bel(10), 'add_political_power = 100'), 'add_war_support = 0.03'),
     ai=ai(50), name='The Bridge to Minsk',
     desc='A permanent Oritopian mission opens in Minsk, two doors down from the CyberEntropian one. The two embassies share a wall and a very tense wifi network.')
# Twitter, Węgry, Night City
FO.f('ORI_haj_governance_by_tweet', 'GFX_goal_generic_propaganda', 51, 2, pre=[['ORI_komi_cabinet']], cost=5, name=None,
     reward='add_ideas = ORI_haj_tweet_governance', ai=ai(50))
FO.f('ORI_komi_ratio_dejv', 'GFX_focus_generic_fascist_propaganda', 49, 3, pre=[['ORI_haj_governance_by_tweet']], cost=5,
     reward='country_event = { id = ORI_komi.3 days = 2 }',
     ai=ai(50), name='Ratio Dejvonia',
     desc='KomiBleh posts a thread about the Dejvonian army: 31 tweets, 4 charts, one bus emoji at the end. The Royal Dejvonian account replies. It is a mistake.')
FO.f('ORI_komi_szia', 'GFX_focus_generic_befriend_hungary', 53, 3, pre=[['ORI_haj_governance_by_tweet']], cost=5,
     reward='country_event = { id = ORI_komi.4 }',
     ai=ai(40), name='Szia, Budapest!',
     desc='Komi loves Hungary: the language nobody understands, the trams everybody understands. Oritopia sends a delegation to Budapest. Komi learned two words for it.')
FO.f('ORI_komi_viral_threads', 'GFX_focus_JAP_propaganda', 49, 4, pre=[['ORI_komi_ratio_dejv']], cost=5,
     reward=TT('ORI_komi_threads_tt', 'Unlocks the decision §YPost a Thread§!: it can go viral, or it can get ratioed.'),
     ai=ai(40), name='The Viral Thread Doctrine',
     desc='The Ministry of Information is now one account and one woman with a lot of opinions. Every thread is a gamble. Komi is a gambler.')
FO.f('ORI_komi_hungarian_stock', 'GFX_focus_HUN_expand_the_diosgyor_machinery_factory', 53, 4, pre=[['ORI_komi_szia']], cost=5, filt='FOCUS_FILTER_INDUSTRY',
     reward=J('add_equipment_to_stockpile = { type = train_equipment amount = 15 producer = ORI }', rail(97, 1100),
              IF('country_exists = HUN', 'HUN = { add_opinion_modifier = { target = ORI modifier = medium_increase } }')),
     ai=ai(40), name='Hungarian Rolling Stock',
     desc='Budapest sells us old Ganz trains at a friendship price. They are older than Komi, they smell of goulash and they run perfectly.')
FO.f('ORI_komi_night_city', 'GFX_focus_ARG_rapid_urbanization', 51, 5, pre=[['ORI_komi_viral_threads', 'ORI_komi_hungarian_stock']], cost=7, filt='FOCUS_FILTER_INDUSTRY',
     reward=J('set_country_flag = ORI_night_city_open', TT('ORI_night_city_tt', 'Unlocks the §YNeon District§! decisions: three phases of turning §YBialystok§! into Night City.'),
              '97 = {\n\tif = {\n\t\tlimit = { is_controlled_by = ROOT }\n\t\tadd_extra_state_shared_building_slots = 2\n\t}\n}'),
     ai=ai(40), name='Bialystok 2077',
     desc='Komi has a vision: neon over Lipowa Street, trams on every corner, rain that looks cool instead of just wet. Bialystok will become Night City. The city council asks what that costs. Komi posts a gif.')
FO.f('ORI_komi_wake_up_samurai', 'GFX_focus_ARG_develop_the_electricity_sector', 51, 6, pre=[['ORI_komi_night_city']], cost=7, filt='FOCUS_FILTER_RESEARCH',
     avail='custom_trigger_tooltip = {\n\ttooltip = ORI_night_city_done_tt\n\thas_country_flag = ORI_night_city_done\n}',
     reward=J('add_ideas = ORI_komi_night_city_idea', 'add_research_slot = 1', 'country_event = { id = ORI_komi.6 days = 7 }'),
     ai=ai(60), name='Wake Up, Samurai',
     desc='We have a city to burn. Well, to light up. The last neon sign over the Branicki Palace is switched on and the whole of Podlasie can see it from space, or at least from Choroszcz.')
FO.f('ORI_komi_doctrine', 'GFX_goal_generic_national_unity', 45, 8, pre=[['ORI_komi_bridge_to_minsk'], ['ORI_komi_timetable_state', 'ORI_komi_wake_up_samurai']], cost=10,
     reward=J('add_ideas = ORI_komi_doctrine_idea', 'add_to_variable = { ORI_war_decision_level = 1 }', 'custom_effect_tooltip = ORI_war_level_up_tt'),
     ai=ai(300), name='The Komi Doctrine',
     desc='Trains, threads and a dinosaur. Political scientists laughed at the Komi Doctrine for a year. Then the trains started arriving on time and they stopped laughing.')


# --- Komi: mini drzewko wsparcia PKP w polskiej wojnie domowej (2026-10-20, autor); kolumny x 55-57 ---
PKP_WAR = 'country_exists = PKP\nPKP = { POL_cw_fighting = yes }'
FO.f('ORI_komi_pkp_brothers', 'GFX_focus_CHL_connect_the_northern_railways', 56, 2, pre=[['ORI_komi_cabinet']], cost=3,
     avail=PKP_WAR,
     reward=J('add_political_power = 25', 'PKP = { add_opinion_modifier = { target = ORI modifier = large_increase } add_political_power = 50 }',
              IF('NOT = { has_idea = POL_cw_volunteers }', 'add_ideas = POL_cw_volunteers')),
     ai=ai(80), name='Brothers of the Rails',
     desc='The PKP Militia holds the stations, the depots and the timetables of half of Poland. Komi sends them a message: "same train, different platform". The militia replies with a photo of a locomotive and a heart.')
FO.f('ORI_komi_pkp_rolling_stock', 'GFX_focus_generic_railroad', 55, 3, pre=[['ORI_komi_pkp_brothers']], cost=5, filt='FOCUS_FILTER_INDUSTRY',
     avail=PKP_WAR,
     reward=J('PKP = {\n\tadd_equipment_to_stockpile = { type = infantry_equipment amount = 1500 producer = ORI }\n\tadd_equipment_to_stockpile = { type = support_equipment amount = 300 producer = ORI }\n\tadd_equipment_to_stockpile = { type = train_equipment amount = 10 producer = ORI }\n}'),
     ai=ai(60), name='Rolling Stock for the Militia',
     desc='Ten trains leave Bialystok at night, full of rifles and radios. Officially they carry potatoes. The potatoes have serial numbers.')
FO.f('ORI_komi_pkp_conductors', 'GFX_focus_generic_truck', 57, 3, pre=[['ORI_komi_pkp_brothers']], cost=5, filt='FOCUS_FILTER_ARMY_XP',
     avail=PKP_WAR,
     reward=J('PKP = {\n\tadd_manpower = 25000\n\tarmy_experience = 25\n}', 'add_war_support = 0.03'),
     ai=ai(60), name='Conductors Volunteer',
     desc='Bus drivers, tram drivers and ticket inspectors from Podlasie sign up to help the militia. They know every route in Poland. They also check everyone\'s ticket, including the enemy\'s.')
FO.f('ORI_komi_pkp_timetable_war', 'GFX_focus_SOV_south_manchuria_railway', 55, 4, pre=[['ORI_komi_pkp_rolling_stock']], cost=5,
     avail=PKP_WAR,
     reward='PKP = { add_ideas = ORI_komi_pkp_advisors }',
     ai=ai(60), name='Timetable Warfare',
     desc='Komi\'s railway planners write the war plan of the PKP Militia as a timetable. Every attack has a departure time, every retreat has a delay announcement. It works disturbingly well.')
FO.f('ORI_komi_pkp_armoured_trains', 'GFX_focus_generic_railway_gun', 57, 4, pre=[['ORI_komi_pkp_conductors']], cost=7, filt='FOCUS_FILTER_RESEARCH',
     avail=PKP_WAR,
     reward=J('PKP = {\n\tset_technology = { railway_gun = 1 }\n\tadd_equipment_to_stockpile = { type = railway_gun_equipment amount = 2 producer = ORI }\n\tadd_equipment_to_stockpile = { type = artillery_equipment amount = 150 producer = ORI }\n}'),
     ai=ai(50), name='Armoured Trains for Poland',
     desc='The armoured tram was a joke. The armoured trains are not. Two of them roll west with Oritopian crews and PKP flags. Komi signs the order with two heart emojis this time.')
FO.f('ORI_komi_pkp_iron_brotherhood', 'GFX_goal_generic_major_alliance', 56, 5, pre=[['ORI_komi_pkp_timetable_war'], ['ORI_komi_pkp_armoured_trains']], cost=7,
     reward=J('add_ideas = ORI_komi_iron_brotherhood', IF('country_exists = PKP', 'PKP = {\n\tadd_stability = 0.10\n\tadd_war_support = 0.10\n\tadd_opinion_modifier = { target = ORI modifier = large_increase }\n}'),
              TT('ORI_komi_pkp_final_tt', 'If the §YPKP Militia§! wins the war, it can be invited to the Front.')),
     ai=ai(60), name='The Iron Brotherhood',
     desc='Bialystok and the PKP Militia sign a treaty on a dining car table: free passage, shared timetables and one common enemy, whoever is late. Komi calls it the most important document since the first monthly ticket.')
ID.idea('ORI_komi_pkp_advisors', 'MAN_south_manchuria_railway_company',
        'supply_consumption_factor = -0.15\narmy_speed_factor = 0.10\nland_reinforce_rate = 0.03\narmy_org_regain = 0.10',
        'Komigrad Timetable Advisors', 'Every attack has a departure time. Every retreat has a delay announcement.')
ID.idea('ORI_komi_iron_brotherhood', 'ARG_invest_in_railways',
        'production_speed_infrastructure_factor = 0.25\nproduction_speed_rail_way_factor = 0.50\nstability_factor = 0.05',
        'The Iron Brotherhood', 'Signed on a dining car table. Same train, different platform.')

# --- MEGA BUFF dla Komi i Kulkiena (autor): duch rządu dodawany w ORI_apply_gov_identity ---
ID.idea('ORI_komi_mega_mandate', 'generic_train_tracks',
        'stability_factor = 0.15\npolitical_power_gain = 0.75\nindustrial_capacity_factory = 0.15\nindustrial_capacity_dockyard = 0.10\nproduction_speed_buildings_factor = 0.20\n'
        'research_speed_factor = 0.10\narmy_speed_factor = 0.10\nsupply_consumption_factor = -0.15\nconscription_factor = 0.10\narmy_org_factor = 0.10',
        'The Komi Express', 'The government runs like a train: fast, loud, on time and impossible to stop once it leaves the station. Podlasie has never been this efficient, and it is slightly scared of it.',
        allowed='original_tag = ORI')
ID.idea('ORI_kul_mega_will', 'generic_fascism_drift_2',
        'stability_factor = 0.10\nwar_support_factor = 0.20\npolitical_power_gain = 0.50\narmy_defence_factor = 0.20\narmy_core_defence_factor = 0.25\narmy_attack_factor = 0.10\n'
        'conscription_factor = 0.25\nmax_dig_in_factor = 0.30\nindustrial_capacity_factory = 0.10\nproduction_speed_bunker_factor = 0.30',
        'Podlasie Unbreakable', 'Kulkien does not negotiate, does not retreat and does not drink coffee from foreign thermoses. Every village between Hajnowka and Kolno is a fortress, and every fortress has a flag.',
        allowed='original_tag = ORI')

# =====================================================================
# 8. KULKIEN (ścieżka najtrudniejsza): nacjonalizm podlaski, ukryta do jego pojawienia się
# =====================================================================
KUL_SHOW = 'has_country_flag = ORI_kul_revealed'
FO.f('ORI_kul_hour', 'GFX_focus_generic_national_unity' if 'GFX_focus_generic_national_unity' in gfx.focus else 'GFX_goal_generic_national_unity', 72, 1,
     avail=KUL_GATE, cost=3,  # było allow_branch=KUL_SHOW: drzewko ukryte do pojawienia się Kulkiena
     reward=J('add_political_power = 50', KB(0.05)),
     ai=ai(100), name="Kulkien's Hour",
     desc='Nobody won the election, so Kulkien did. He walked into the Podlasie Voivodeship Office with a flag, a thermos and a plan. Everyone else brought complaints.')
# władza
FO.f('ORI_kul_caretaker', 'GFX_focus_generic_military_dictatorship', 67, 2, pre=[['ORI_kul_hour']], cost=5,
     reward=J('add_political_power = 75', KB(0.05)),
     ai=ai(50), name='The Caretaker Who Stayed',
     desc='Kulkien was supposed to keep the lights on until the repeat vote. He kept the lights on, changed the locks and put a Podlasie flag on the door. The repeat vote is "being scheduled".')
FO.f('ORI_kul_choroszcz_tea', 'GFX_goal_generic_improve_relations', 65, 3, pre=[['ORI_kul_caretaker']], mx=['ORI_kul_mute_chat'], cost=5,
     reward=J('add_power_balance_modifier = { id = ORI_kul_balance modifier = ORI_kul_opposition_divided }', 'add_stability = 0.03', KB(0.05)),
     ai=ai(50), name='Tea with the Choroszcz Camp',
     desc='Kulkien invites the Choroszcz camp for tea. Some of them come. Now the opposition has two group chats, and they are not talking to each other.')
FO.f('ORI_kul_mute_chat', 'GFX_focus_generic_conspiracy', 69, 3, pre=[['ORI_kul_caretaker']], mx=['ORI_kul_choroszcz_tea'], cost=5,
     reward=J(KB(0.15), 'add_stability = -0.05',
              IF('country_exists = SUW', 'SUW = { add_opinion_modifier = { target = ORI modifier = medium_decrease } }'),
              IF('country_exists = RYP', 'RYP = { add_opinion_modifier = { target = ORI modifier = medium_decrease } }')),
     ai=ai(30), name='Mute the Group Chat',
     desc='Chat Oritopka is declared "a foreign influence operation". It still exists, but every message now waits three days for approval. Astra left it twice in one afternoon.')
FO.f('ORI_kul_unity_government', 'GFX_focus_HUN_government_of_national_unity', 67, 4, pre=[['ORI_kul_choroszcz_tea', 'ORI_kul_mute_chat']], cost=7,
     reward=J('remove_power_balance_modifier = { id = ORI_kul_balance modifier = ORI_kul_opposition_plots }',
              'add_power_balance_modifier = { id = ORI_kul_balance modifier = ORI_kul_opposition_weakened }',
              'swap_ideas = { remove_idea = ORI_kul_caretaker_regime add_idea = ORI_kul_unity_regime }', KB(0.05)),
     ai=ai(60), name='Podlasie Unity Government',
     desc='Kulkien forms a government of "all of Podlasie": nationalists, two independents and a man who was only there to fix the printer. The opposition plots slower now.')
FO.f('ORI_kul_kartacze', 'GFX_focus_generic_farmland', 67, 5, pre=[['ORI_kul_unity_government']], cost=5,
     reward=J('add_stability = 0.03', KB(0.05), TT('ORI_kul_kartacze_tt', 'Unlocks the decision §YKartacze Festival§!.')),
     ai=ai(50), name='Kartacze for Everyone',
     desc='Every citizen of Podlasie is entitled to two kartacze and a portion of babka ziemniaczana per week. The opposition calls it bribery. The opposition also had seconds.')
# nacjonalizm podlaski
FO.f('ORI_kul_flag', 'GFX_focus_generic_blue_flags', 72, 2, pre=[['ORI_kul_hour']], cost=5,
     reward=J('add_ideas = ORI_kul_identity_1', KB(0.05)),
     ai=ai(60), name='A Podlasie Flag on Every Bus Stop',
     desc='The Podlaskie flag goes up on every bus stop, school and kebab place in the region. There are more flags than buses now. Komi has noticed.')
FO.f('ORI_kul_swoi', 'GFX_focus_DEN_national_unity', 71, 3, pre=[['ORI_kul_flag']], cost=5,
     reward=J('add_stability = 0.04', KB(0.05)),
     ai=ai(40), name='We Are Swoi',
     desc='"Swoi" means one of us. In Podlasie it means the people who speak "po prostu", who are neither quite Polish nor quite Belarusian and are sick of being asked. Kulkien says they are simply Podlasians.')
FO.f('ORI_kul_zubr', 'GFX_goal_generic_national_unity', 73, 3, pre=[['ORI_kul_flag']], cost=5,
     reward=J('add_war_support = 0.05', 'army_experience = 10', KB(0.03)),
     ai=ai(40), name='The Zubr Is Our Eagle',
     desc='Poland has the eagle. Podlasie has the zubr: a thousand kilograms of grumpy, protected and unstoppable. The new army patch looks like it is about to charge you.')
FO.f('ORI_kul_kruszyniany', 'GFX_focus_GRE_an_orthodox_state', 71, 4, pre=[['ORI_kul_swoi']], cost=5,
     reward=J('add_stability = 0.03', 'add_manpower = 1500', KB(0.03)),
     ai=ai(40), name='Mosques, Cerkwie and Churches',
     desc='Podlasie has Tatar mosques in Kruszyniany and Bohoniki, Orthodox cerkwie everywhere and Catholic churches in between. Kulkien\'s Podlasie is all of them. The priests, the batiushki and the imams agree, mostly about the weather.')
FO.f('ORI_kul_dialect', 'GFX_focus_CHI_revise_the_national_curriculum', 73, 4, pre=[['ORI_kul_zubr']], cost=5,
     reward=J('add_political_power = 50', KB(0.05)),
     ai=ai(40), name='Speak Podlasian, Not Warsawish',
     desc='Schools get a new subject: speaking like your grandma. "Chadziaj", "trzeba", "a co?" and the famous Podlasie drawl are now official. Warsaw TV presenters need subtitles.')
FO.f('ORI_kul_greater_podlasie', 'GFX_focus_HUN_proclaim_greater_hungary', 72, 5, pre=[['ORI_kul_kruszyniany'], ['ORI_kul_dialect']], cost=7,
     reward=J('add_state_claim = 1090', 'add_state_claim = 1088', 'add_state_claim = 1089', 'add_state_claim = 1100',
              'swap_ideas = { remove_idea = ORI_kul_identity_1 add_idea = ORI_kul_identity_2 }',
              IF('country_exists = SUW', 'SUW = { country_event = { id = ORI_kul.7 days = 2 } }'), KB(0.05)),
     ai=ai(40), name='Greater Podlasie',
     desc='Suwalki is in the Podlaskie Voivodeship. So are Hajnowka, Sokolka and half the forest. Kulkien takes out an old administrative map and draws a very thick line around all of it.')
# wojsko
FO.f('ORI_kul_home_guard', 'GFX_focus_SWI_continuous_support_active_militias', 77, 2, pre=[['ORI_kul_hour']], cost=5, filt='FOCUS_FILTER_MANPOWER',
     reward=J('if = {\n\tlimit = { NOT = { has_template = "Straz Podlasia" } }\n\tdivision_template = {\n\t\tname = "Straz Podlasia"\n\t\tdivision_names_group = GER_Inf_01\n\t\tregiments = {\n\t\t\tinfantry = { x = 0 y = 0 }\n\t\t\tinfantry = { x = 0 y = 1 }\n\t\t\tinfantry = { x = 0 y = 2 }\n\t\t\tinfantry = { x = 1 y = 0 }\n\t\t\tinfantry = { x = 1 y = 1 }\n\t\t\tinfantry = { x = 1 y = 2 }\n\t\t}\n\t\tsupport = {\n\t\t\tengineer = { x = 0 y = 0 }\n\t\t}\n\t}\n}',
              'capital_scope = {\n\tcreate_unit = {\n\t\tdivision = "name = \\"Straz Podlasia\\" division_template = \\"Straz Podlasia\\" start_experience_factor = 0.1 start_equipment_factor = 1.0" owner = ROOT count = 4\n\t}\n}',
              KB(0.03)),
     ai=ai(60), name='Podlasie Home Guard',
     desc='The Straz Podlasia is formed: four divisions of volunteers in hunting jackets. Their oath is to Podlasie, their rifles are from the 90s and their thermoses are from grandma.')
FO.f('ORI_kul_forest_brothers', 'GFX_focus_generic_forest_brothers', 75, 3, pre=[['ORI_kul_home_guard']], cost=5, filt='FOCUS_FILTER_ARMY_XP',
     reward='add_ideas = ORI_kul_forest_brothers_idea',
     ai=ai(50), name='Brothers of the Puszcza',
     desc='If Dejvonia comes, Podlasie goes into the forest. The Puszcza has hidden partisans before, and it does not ask for papers.')
FO.f('ORI_kul_fortress', 'GFX_focus_CZE_flag_and_fortification', 79, 3, pre=[['ORI_kul_home_guard']], cost=5,
     reward=J('97 = {\n\tif = {\n\t\tlimit = { is_controlled_by = ROOT }\n\t\tadd_building_construction = { type = bunker level = 2 province = { id = 11301 } instant_build = yes }\n\t}\n}',
              '1101 = {\n\tif = {\n\t\tlimit = { is_controlled_by = ROOT }\n\t\tadd_building_construction = { type = bunker level = 2 province = { id = 11329 id = 11274 id = 13715 } instant_build = yes }\n\t}\n}',
              'add_war_support = 0.03'),
     ai=ai(50), name='Fortress Podlasie',
     desc='Concrete, not wood. Kulkien made a point of that in the press release, and everyone in Dejvonia knew exactly who he meant.')
FO.f('ORI_kul_alone', 'GFX_focus_LAT_threat_on_our_border', 77, 4, pre=[['ORI_kul_forest_brothers'], ['ORI_kul_fortress']], mx=['ORI_kul_league'], cost=7,
     reward=J('add_ideas = ORI_kul_alone_idea', KB(0.05)),
     ai=ai(80), name='Alone Against Dejvonia',
     desc='No Front, no Suwalki, no Rypin. Podlasie stands alone, which Kulkien insists is how Podlasie likes it. Dejvonian generals are suddenly very interested in the map.')
FO.f('ORI_kul_league', 'GFX_goal_generic_major_alliance', 81, 4, pre=[['ORI_kul_fortress']], mx=['ORI_kul_alone'], cost=7,
     reward=J('ORI_create_front = yes', 'ORI_unlock_front_tree = yes', TT('ORI_kul_league_no_suw_tt', '§YSuwalki§! and §YRypin§! will not join a League led by Kulkien.'), KB(0.03)),  # było: zaproszenia SUW/RYP (autor: Kulkien bez nich)
     ai=ai(40), name='The Podlasie League',
     desc='Kulkien does not want a Front, he wants a League: Podlasie at the centre and the neighbours around it, preferably a little smaller. The founding charter fits on one page. Half of it is about kartacze.')
# finał
FO.f('ORI_kul_assembly', 'GFX_focus_generic_the_council_of_europe' if 'GFX_focus_generic_the_council_of_europe' in gfx.focus else 'GFX_goal_generic_major_alliance', 72, 6,
     pre=[['ORI_kul_greater_podlasie'], ['ORI_kul_kartacze'], ['ORI_kul_alone', 'ORI_kul_league']], cost=10,
     reward=J('swap_ideas = { remove_idea = ORI_kul_identity_2 add_idea = ORI_kul_identity_3 }', KB(0.1)),
     ai=ai(100), name='The Podlasie Assembly',
     desc='Delegates from every gmina meet in Bialystok: farmers, Tatars, Orthodox choirs, a beekeeper and the man who fixed the printer. They have to decide what Kulkien\'s Podlasie is for.')
FO.f('ORI_kul_give_it_back', 'GFX_focus_generic_support_the_left_right', 70, 8, pre=[['ORI_kul_assembly']], mx=['ORI_kul_forever'], cost=5,
     reward=J(TT('ORI_kul_give_back_tt', '§YKulkien§! steps down and calls new elections. The §YPodlasie identity§! stays.'), 'country_event = { id = ORI_kul.30 }'),
     ai=ai(10) + '\nmodifier = { factor = 0 DV_ai_ori_kul = yes }\nmodifier = { factor = 10 DV_ai_ori_no_kul = yes }', name='Give It Back',
     desc='Kulkien built what he wanted: a Podlasie that knows who it is. Now he can do the one thing nobody expected and call an election.')
FO.f('ORI_kul_forever', 'GFX_focus_ARG_argentine_nationalism', 74, 8, pre=[['ORI_kul_assembly']], mx=['ORI_kul_give_it_back'], cost=5,
     reward=J(TT('ORI_kul_forever_tt', 'The opposition stops mattering. Oritopia becomes the §YFree State of Podlasie§!.'), 'country_event = { id = ORI_kul.31 }'),
     ai=ai(10) + '\nmodifier = { factor = 10 DV_ai_ori_kul = yes }\nmodifier = { factor = 0 DV_ai_ori_no_kul = yes }', name='Podlasie Forever',
     desc='Elections are a Warsaw invention anyway. Kulkien declares the Free State of Podlasie. The zubr on the flag looks very satisfied.')

# =====================================================================
# 9. BROKEN BUDGET dla Komi i Kulkiena (autor 2026-10-22): Ori naprawia go armią (ORI_focus_2-4),
#    Komi koleją (linie z decyzji, ORI_komi_lines), Kulkien rozbudową armii
#    wspólny efekt ORI_budget_upgrade nie cofa budżetu naprawionego przez poprzedni rząd
# =====================================================================
BUD_IDEAS = ((1, ('ORI_ori1', 'ORI_ori2', 'ORI_ori3')), (2, ('ORI_komi_budget_1', 'ORI_komi_budget_2', 'ORI_komi_budget_3')),
             (3, ('ORI_kul_budget_1', 'ORI_kul_budget_2', 'ORI_kul_budget_3')))
BUDGET_EFF = """
# Broken Budget: krok naprawy (wspólny dla Ori, Komi i Kulkiena)
# wejście: ori_bud_target (1-3), ori_bud_flavor (1 Ori, 2 Komi, 3 Kulkien)
ORI_budget_upgrade = {
	set_temp_variable = { ori_bud_tier = 3 }
	if = {
		limit = { has_idea = ORI_ori12 }
		set_temp_variable = { ori_bud_tier = 0 }
	}
	else_if = {
		limit = { OR = { has_idea = ORI_ori1 has_idea = ORI_komi_budget_1 has_idea = ORI_kul_budget_1 } }
		set_temp_variable = { ori_bud_tier = 1 }
	}
	else_if = {
		limit = { OR = { has_idea = ORI_ori2 has_idea = ORI_komi_budget_2 has_idea = ORI_kul_budget_2 } }
		set_temp_variable = { ori_bud_tier = 2 }
	}
	if = {
		limit = { check_variable = { ori_bud_tier < ori_bud_target } }
		remove_ideas = ORI_ori12
		remove_ideas = ORI_ori1
		remove_ideas = ORI_ori2
		remove_ideas = ORI_komi_budget_1
		remove_ideas = ORI_komi_budget_2
		remove_ideas = ORI_kul_budget_1
		remove_ideas = ORI_kul_budget_2
""" + ''.join(f"""		if = {{
			limit = {{ check_variable = {{ ori_bud_flavor = {fl} }} check_variable = {{ ori_bud_target = {n} }} }}
			add_ideas = {ids[n - 1]}
		}}
""" for fl, ids in BUD_IDEAS for n in (1, 2, 3)) + """	}
	else = {
		add_political_power = 50
	}
}
"""


def budget(n, flavor, idea):
    return J(TT('ORI_budget_step_tt', 'The state budget climbs one step out of the red. If an earlier government already fixed it further, we get §G+50§! political power instead.'),
             f'show_ideas_tooltip = {idea}',
             f'hidden_effect = {{\n\tset_temp_variable = {{ ori_bud_target = {n} }}\n\tset_temp_variable = {{ ori_bud_flavor = {flavor} }}\n\tORI_budget_upgrade = yes\n}}')


def lines_req(n):
    loc.add(f'ORI_komi_lines_{n}_tt', f'At least §Y{n}§! railway line{"s" if n > 1 else ""} opened from §YBialystok§! (Komi\'s Timetable decisions)')
    return f'custom_trigger_tooltip = {{\n\ttooltip = ORI_komi_lines_{n}_tt\n\tcheck_variable = {{ ORI_komi_lines > {n - 1} }}\n}}'


# --- Komi: kolej ---
FO.f('ORI_komi_budget_tickets', 'GFX_focus_ETH_boarding_the_train', 60, 2, pre=[['ORI_komi_cabinet']], cost=5, filt='FOCUS_FILTER_INDUSTRY',
     avail=J(KOMI_GATE, lines_req(1)), reward=budget(1, 2, 'ORI_komi_budget_1'),
     ai=ai(500), name='The Treasury Buys a Monthly Ticket',
     desc='The ministry of finance found the budget in a drawer, under the receipts. Komi has a plan: every new line pays for the next one, and every minister commutes by train, so the ministry car can be sold. The ministers have been informed. Some of them cried.')
FO.f('ORI_komi_budget_freight', 'GFX_focus_BRA_pro_business_taxes', 60, 3, pre=[['ORI_komi_budget_tickets']], cost=7, filt='FOCUS_FILTER_INDUSTRY',
     avail=J(KOMI_GATE, lines_req(2)), reward=budget(2, 2, 'ORI_komi_budget_2'),
     ai=ai(500), name='Freight Pays the Bills',
     desc='Pickles to Lomza, timber from Hajnowka, a suspicious amount of Krupnik to Suwalki. Every wagon pays a fee, and the fee goes straight to the treasury instead of somebody\'s cousin. Accounting calls it a revolution. Komi calls it a timetable.')
FO.f('ORI_komi_budget_on_time', 'GFX_focus_AST_new_south_wales_government_railways', 60, 4, pre=[['ORI_komi_budget_freight']], cost=7, filt='FOCUS_FILTER_INDUSTRY',
     avail=J(KOMI_GATE, lines_req(3)), reward=budget(3, 2, 'ORI_komi_budget_3'),
     ai=ai(500), name='A Budget That Runs on Time',
     desc='For the first time since anyone remembers, the Oritopian budget arrived on time, on the right platform and with all its wagons. Komi framed the spreadsheet and hung it in the ticket hall in Hajnowka, next to the plush dinosaur.')

# --- Kulkien: armia ---
FO.f('ORI_kul_budget_barracks', 'GFX_focus_AST_permanent_military_forces', 84, 2, pre=[['ORI_kul_hour']], cost=5, filt='FOCUS_FILTER_MANPOWER',
     avail=J(KUL_GATE, 'has_army_size = { size > 10 }'), reward=J(budget(1, 3, 'ORI_kul_budget_1'), KB(0.02)),
     ai=ai(500), name='Barracks Before Bakeries',
     desc='Kulkien looked at the budget for about four seconds and then closed it. Podlasie does not need accountants, it needs regiments, and regiments need boots, and boots need factories. Somewhere in this chain, he says, the money will appear on its own.')
FO.f('ORI_kul_budget_bonds', 'GFX_focus_FIN_increase_military_budget', 84, 3, pre=[['ORI_kul_budget_barracks']], cost=7, filt='FOCUS_FILTER_MANPOWER',
     avail=J(KUL_GATE, 'has_army_size = { size > 16 }'), reward=J(budget(2, 3, 'ORI_kul_budget_2'), KB(0.02)),
     ai=ai(500), name='Podlasie War Bonds',
     desc='Every grandmother in Sokolka now owns a piece of the Podlasie army. The bonds have a zubr on them and pay interest "after the victory". Nobody asked which victory. Sales are excellent.')
FO.f('ORI_kul_budget_garrison', 'GFX_focus_AST_australian_military_forces', 84, 4, pre=[['ORI_kul_budget_bonds']], cost=7, filt='FOCUS_FILTER_MANPOWER',
     avail=J(KUL_GATE, 'has_army_size = { size > 22 }'), reward=J(budget(3, 3, 'ORI_kul_budget_3'), KB(0.03)),
     ai=ai(500), name='The Garrison Economy',
     desc='The army builds the roads, the army bakes the bread, the army runs the dairy in Grajewo. The budget is suddenly in the black and nobody can explain why, least of all the ministry of finance, which is now also run by a colonel.')

ID.idea('ORI_komi_budget_1', 'generic_train_tracks', 'political_power_gain = -0.3\nconsumer_goods_factor = 0.35\nproduction_speed_rail_way_factor = 0.10', 'Budget on a Monthly Ticket',
        'Still broken, but at least it knows which train it is on.', allowed='original_tag = ORI')
ID.idea('ORI_komi_budget_2', 'ARG_invest_in_railways', 'political_power_gain = -0.15\nconsumer_goods_factor = 0.20\nstability_factor = 0.05\nproduction_speed_rail_way_factor = 0.15\nproduction_speed_infrastructure_factor = 0.10',
        'Freight Pays the Bills', 'Every wagon pays its fee. Most of them, anyway.', allowed='original_tag = ORI')
ID.idea('ORI_komi_budget_3', 'generic_railroads', 'political_power_gain = 0.05\nstability_factor = 0.08\nproduction_speed_rail_way_factor = 0.25\nproduction_speed_infrastructure_factor = 0.15\nsupply_consumption_factor = -0.05\nindustrial_capacity_factory = 0.05',
        'A Budget That Runs on Time', 'In the black, on schedule, platform two.', allowed='original_tag = ORI')
ID.idea('ORI_kul_budget_1', 'citizen_militia_1', 'political_power_gain = -0.3\nconsumer_goods_factor = 0.35\narmy_attack_against_major_factor = 0.05\nconscription_factor = 0.03', 'Barracks Before Bakeries',
        'The bread is late. The boots are not.', allowed='original_tag = ORI')
ID.idea('ORI_kul_budget_2', 'citizen_militia_2', 'political_power_gain = -0.15\nconsumer_goods_factor = 0.20\nwar_support_factor = 0.05\narmy_org_factor = 0.03\narmy_attack_against_major_factor = 0.10',
        'Podlasie War Bonds', 'Interest payable after the victory.', allowed='original_tag = ORI')
ID.idea('ORI_kul_budget_3', 'generic_fortify_the_borders', 'political_power_gain = 0.05\nconscription_factor = 0.08\nwar_support_factor = 0.08\narmy_morale_factor = 0.10\narmy_core_defence_factor = 0.10\narmy_attack_against_major_factor = 0.15',
        'The Garrison Economy', 'The colonel in the ministry of finance balanced the books with a bayonet.', allowed='original_tag = ORI')

# --- ulepszenie fokusów Komi i Kulkiena (autor 2026-10-20): dodatkowe nagrody ---
KOMI_KUL_EXTRA = {'ORI_komi_cabinet': 'add_political_power = 100\nadd_stability = 0.05', 'ORI_haj_tram_line_one': '97 = {\n\tif = {\n\t\tlimit = { is_controlled_by = ROOT }\n\t\tadd_extra_state_shared_building_slots = 1\n\t\tadd_building_construction = { type = industrial_complex level = 1 instant_build = yes }\n\t}\n}', 'ORI_komi_pkp_ours': '1101 = {\n\tif = {\n\t\tlimit = { is_controlled_by = ROOT }\n\t\tadd_extra_state_shared_building_slots = 1\n\t\tadd_building_construction = { type = industrial_complex level = 1 instant_build = yes }\n\t}\n}', 'ORI_komi_armoured_tram': 'add_equipment_to_stockpile = { type = railway_gun_equipment amount = 2 producer = ORI }\narmy_experience = 15', 'ORI_komi_rail_baltica': '97 = {\n\tif = {\n\t\tlimit = { is_controlled_by = ROOT }\n\t\tadd_extra_state_shared_building_slots = 1\n\t\tadd_building_construction = { type = industrial_complex level = 1 instant_build = yes }\n\t}\n}', 'ORI_komi_timetable_state': '97 = {\n\tif = {\n\t\tlimit = { is_controlled_by = ROOT }\n\t\tadd_extra_state_shared_building_slots = 2\n\t\tadd_building_construction = { type = industrial_complex level = 2 instant_build = yes }\n\t}\n}', 'ORI_komi_soyuz_summit': 'add_political_power = 75', 'ORI_komi_bridge_to_minsk': 'add_stability = 0.05', 'ORI_komi_hungarian_stock': 'capital_scope = {\n\tadd_extra_state_shared_building_slots = 1\n\tadd_building_construction = { type = arms_factory level = 1 instant_build = yes }\n}', 'ORI_komi_night_city': 'add_tech_bonus = { name = ORI_komi_night_city bonus = 1 uses = 2 category = industry }', 'ORI_komi_wake_up_samurai': 'add_tech_bonus = { name = ORI_komi_wake_up_samurai bonus = 1 uses = 2 category = electronics }', 'ORI_komi_doctrine': 'capital_scope = {\n\tadd_extra_state_shared_building_slots = 3\n\tadd_building_construction = { type = arms_factory level = 3 instant_build = yes }\n}\narmy_experience = 50\nadd_political_power = 150', 'ORI_kul_caretaker': 'add_stability = 0.05', 'ORI_kul_unity_government': 'add_political_power = 100', 'ORI_kul_kartacze': 'add_stability = 0.05\nadd_manpower = 15000', 'ORI_kul_flag': 'add_political_power = 50', 'ORI_kul_zubr': 'army_experience = 25', 'ORI_kul_kruszyniany': 'add_manpower = 20000', 'ORI_kul_dialect': 'add_tech_bonus = { name = ORI_kul_dialect bonus = 1 uses = 1 category = land_doctrine }', 'ORI_kul_greater_podlasie': 'add_war_support = 0.05\narmy_experience = 25', 'ORI_kul_home_guard': 'army_experience = 15', 'ORI_kul_forest_brothers': 'capital_scope = {\n\tcreate_unit = {\n\t\tdivision = "name = \\"Straz Podlasia\\" division_template = \\"Straz Podlasia\\" start_experience_factor = 0.3 start_equipment_factor = 1.0" owner = ROOT count = 2\n\t}\n}', 'ORI_kul_fortress': '97 = {\n\tif = {\n\t\tlimit = { is_controlled_by = ROOT }\n\t\tadd_building_construction = { type = anti_air_building level = 2 instant_build = yes }\n\t}\n}', 'ORI_kul_alone': 'capital_scope = {\n\tadd_extra_state_shared_building_slots = 2\n\tadd_building_construction = { type = arms_factory level = 2 instant_build = yes }\n}\narmy_experience = 50', 'ORI_kul_league': 'add_political_power = 100', 'ORI_kul_assembly': '97 = {\n\tif = {\n\t\tlimit = { is_controlled_by = ROOT }\n\t\tadd_extra_state_shared_building_slots = 2\n\t\tadd_building_construction = { type = industrial_complex level = 2 instant_build = yes }\n\t}\n}\nadd_stability = 0.05'}
for d in FO.F:
    if d['id'] in KOMI_KUL_EXTRA:
        d['reward'] = J(d['reward'] or 'add_political_power = 25', KOMI_KUL_EXTRA[d['id']])
assert all(any(d['id'] == k for d in FO.F) for k in KOMI_KUL_EXTRA), 'brak fokusu z KOMI_KUL_EXTRA'

# =====================================================================
# 10. RÓŻOWE (autor 2026-10-22): kampania kandydata, który jeszcze nie rządzi
#     Komi z pierwszego eventu nie robi już drzewka Ori (ORI_ori_tree_open), Kulkien ma swoje okno po remisie
#     ostatni fokus gałęzi daje nagrodę, gdy kandydat przejmie władzę (ORI_apply_gov_identity)
# =====================================================================
PC_ORI = 'ORI_pc_ori_open = yes'
PC_KOMI = 'ORI_pc_komi_open = yes'
PC_KUL = 'ORI_pc_kul_open = yes'
KUL_AI = 'base = 5\nmodifier = { factor = 20 has_country_flag = DV_ori_elect_TIE }'


def momentum(n=1):
    return J(f'add_to_variable = {{ ORI_kul_momentum = {n} }}', 'custom_effect_tooltip = ORI_kul_momentum_up_tt')


# --- Ori: kampania Choroszczy ---
FO.f('ORI_pc_ori_root', 'GFX_focus_generic_support_the_left_right', 39, 11, avail=PC_ORI, cost=3,
     reward=J('add_political_power = 25', BL(0.05)),
     ai=ai(40), name='Ori for Bialystok',
     desc='The campaign office is Ori\'s living room, the campaign manager is a cat and the slogan was chosen by a poll in Chat Oritopka. It won by four votes over "please just vote".')
FO.f('ORI_pc_ori_cactus', 'GFX_goal_generic_propaganda', 38, 12, pre=[['ORI_pc_ori_root']], avail=PC_ORI, cost=3,
     reward=J(BL(0.05), mood(5)),
     ai=ai(40), name='A Cactus on Every Poster',
     desc='Every poster has a small cactus in the corner. Nobody in the campaign can explain why. Turnout among people who own a cactus goes up by eleven percent.')
FO.f('ORI_pc_ori_fox', 'GFX_focus_generic_conspiracy', 40, 12, pre=[['ORI_pc_ori_root']], avail=PC_ORI, cost=3,
     reward=J(BL(0.05), 'add_political_power = 25'),
     ai=ai(40), name='Fox Runs the Campaign Server',
     desc='Fox volunteers to host the campaign site. It never goes down. It also never tells anyone where it is hosted, and the invoice says "favour, see chat".')
FO.f('ORI_pc_ori_town_hall', 'GFX_focus_generic_improve_the_administration', 39, 13, pre=[['ORI_pc_ori_cactus', 'ORI_pc_ori_fox']], avail=PC_ORI, cost=4,
     reward=J(BL(0.08), 'add_stability = 0.02'),
     ai=ai(40), name='Town Hall in Choroszcz',
     desc='Ori answers questions for three hours. One man asks about trams. She says "next question" and gets a standing ovation from Choroszcz, which has never had trams and does not want any.')
FO.f('ORI_pc_ori_programme', 'GFX_focus_ARG_defense_and_democracy', 39, 14, pre=[['ORI_pc_ori_town_hall']], avail=PC_ORI, cost=5,
     reward=J(BL(0.08), 'set_country_flag = ORI_pc_ori_ready',
              TT('ORI_pc_ori_ready_tt', 'If §YOri§! wins the election, her government starts with §G+100§! political power and §YThe Oritopia Programme§! for 180 days.')),
     ai=ai(40), name='The Oritopia Programme',
     desc='Forty pages, no memes, one cactus. The programme is printed, stapled and handed out at every bus stop in Bialystok. Most of it ends up in recycling, which the programme also covers.')

# --- Komi: kampania Hajnówki ---
FO.f('ORI_pc_komi_root', 'GFX_focus_generic_railroad', 45, 11, avail=PC_KOMI, cost=3,
     reward=J('add_political_power = 25', BR(0.05)),
     ai=ai(60), name='Komi for Bialystok',
     desc='Komi launches her campaign at the Hajnowka station, on the platform where no train has stopped since 2008. The press asks where the train is. "Exactly," says Komi.')
FO.f('ORI_pc_komi_night_bus', 'GFX_focus_generic_truck', 44, 12, pre=[['ORI_pc_komi_root']], avail=PC_KOMI, cost=3,
     reward=J(BR(0.05), 'add_stability = 0.01'),
     ai=ai(60), name='The N4 Campaign Tour',
     desc='The campaign rents a night bus and rides line N4 for a week. Every stop is a rally. Most of the voters are asleep, but the ones who are awake are very, very committed.')
FO.f('ORI_pc_komi_thread', 'GFX_focus_JAP_propaganda', 46, 12, pre=[['ORI_pc_komi_root']], avail=PC_KOMI, cost=3,
     reward=J(TT('ORI_pc_komi_thread_tt', 'The thread can go viral (§Gbig shift towards Komi§!), do fine, or get ratioed (§Rsmall shift towards Ori§!).'),
              'hidden_effect = {\n\trandom_list = {\n\t\t50 = { ' + BR(0.10) + ' }\n\t\t30 = { ' + BR(0.05) + ' }\n\t\t20 = { ' + BL(0.03) + ' }\n\t}\n}'),
     ai=ai(60), name='The Campaign Thread',
     desc='KomiBleh posts the campaign programme as a thread: 48 tweets, a map of tram lines that do not exist and a photo of a bus at sunset. Nobody knows yet whether it will land.')
FO.f('ORI_pc_komi_tram_map', 'GFX_focus_generic_improve_roads', 44, 13, pre=[['ORI_pc_komi_night_bus']], avail=PC_KOMI, cost=4,
     reward=J(BR(0.08), 'add_tech_bonus = { name = ORI_pc_komi_tram_map bonus = 0.5 uses = 1 category = construction_tech }'),
     ai=ai(60), name='The Tram Map',
     desc='The campaign prints a map of the future Bialystok tram network. It has nine lines and one of them goes to Hajnowka. Engineers call it a fantasy. Voters put it on their fridges.')
FO.f('ORI_pc_komi_soyuz', 'GFX_goal_generic_improve_relations', 46, 13, pre=[['ORI_pc_komi_thread']], avail=PC_KOMI, cost=4,
     reward=J(BR(0.05), IF('country_exists = SUW', 'SUW = { add_opinion_modifier = { target = ORI modifier = small_increase } }')),
     ai=ai(60), name='Soyuz Endorses Komi',
     desc='Maksymilian films Soyuz the plush dinosaur sitting next to a Komi poster. Soyuz does not say anything, because he is a plush dinosaur, but the message is clear and the video has 80 thousand views.')
FO.f('ORI_pc_komi_shadow', 'GFX_focus_SOV_south_manchuria_railway', 45, 14, pre=[['ORI_pc_komi_tram_map'], ['ORI_pc_komi_soyuz']], avail=PC_KOMI, cost=5,
     reward=J(BR(0.08), 'set_country_flag = ORI_pc_komi_ready',
              TT('ORI_pc_komi_ready_tt', 'If §YKomi§! wins the election, her cabinet starts with §G+100§! political power and §YThe Shadow Timetable§! for 180 days.')),
     ai=ai(60), name='The Shadow Timetable',
     desc='Komi already has a cabinet. It meets every Thursday on the last bus to Bacieczki and it has a plan for the first hundred days. The plan is accurate to the minute, which is more than the actual buses can say.')

# --- Kulkien: okno po remisie (ORI_kul_window, ok. 100 dni) ---
FO.f('ORI_pc_kul_stream', 'GFX_focus_generic_conspiracy', 51, 11, avail=PC_KUL, cost=2,
     reward=momentum(),
     ai=KUL_AI, name='Watch the Stream',
     desc='Kulkien streams every evening from a room with a Podlasie flag and a thermos. The chat is full of zubr emojis. Somebody in the ministry has started watching too, from a work computer.')
FO.f('ORI_pc_kul_band', 'GFX_focus_generic_blue_flags', 50, 12, pre=[['ORI_pc_kul_stream']], avail=PC_KUL, cost=2,
     reward=J(momentum(), 'add_stability = -0.02'),
     ai=KUL_AI, name='The Brass Band from Sokolka',
     desc='The Podlasie movement marches with a brass band from Sokolka. The band knows four songs, but it plays them with total conviction, and by the third lap of the Market Square people are singing along.')
FO.f('ORI_pc_kul_letters', 'GFX_focus_generic_treaty', 52, 12, pre=[['ORI_pc_kul_stream']], avail=PC_KUL, cost=2,
     reward=J(momentum(), 'add_political_power = -25'),
     ai=KUL_AI, name='Letters to the Ministry',
     desc='Every gmina council in Podlasie sends the ministry the same letter, word for word, asking for "a caretaker who is neither Choroszcz nor Hajnowka". The ministry pretends not to notice that they all have the same typo.')
FO.f('ORI_pc_kul_keys', 'GFX_focus_generic_military_dictatorship', 51, 13, pre=[['ORI_pc_kul_band'], ['ORI_pc_kul_letters']], avail=PC_KUL, cost=3,
     reward=J(momentum(), 'set_country_flag = ORI_pc_kul_ready',
              TT('ORI_pc_kul_ready_tt', 'If §YKulkien§! takes power, he starts with §G+100§! political power and §YKeys on the Table§! for 180 days.')),
     ai=KUL_AI, name='Keys on the Table',
     desc='Kulkien\'s people already know where every key in the Voivodeship Office is, including the one for the printer room. Nobody gave them a tour.')

# biurokracja Komi z ORI_bop.1.b: to samo co ORI_ori20 (Oritopian Bureaucracy), bez ochotników (te daje ORI_focus_6)
ID.idea('ORI_komi20', 'EST_exploit_the_banks', 'political_power_gain = 0.15\nindustrial_capacity_factory = 0.1\nproduction_factory_efficiency_gain_factor = 0.05',
        'Komigradian Bureaucracy', 'Stamps, forms and a timetable. Every form has a departure time, and the queue moves exactly when the clerk says it will.',
        allowed='original_tag = ORI')
# Kulkien przejmuje władzę: to samo co ORI_ori20, plus mały dryf do bez powiązań
ID.idea('ORI_kul20', 'EST_exploit_the_banks', 'political_power_gain = 0.15\nindustrial_capacity_factory = 0.1\nproduction_factory_efficiency_gain_factor = 0.05\nneutrality_drift = 0.02',
        'Podlasian Nationalism', 'The same stamps and the same forms, but now every form has a zubr in the corner and a box for "Podlasian" under nationality. Nobody remembers voting for the box.',
        allowed='original_tag = ORI')
ID.idea('ORI_pc_ori_programme_idea', 'FIN_socialist_welfare', 'stability_factor = 0.05\npolitical_power_gain = 0.15',
        'The Oritopia Programme', 'Forty pages, no memes, one cactus.', allowed='original_tag = ORI')
ID.idea('ORI_pc_komi_shadow_idea', 'generic_train_tracks', 'political_power_gain = 0.20\nproduction_speed_infrastructure_factor = 0.10',
        'The Shadow Timetable', 'The first hundred days, accurate to the minute.', allowed='original_tag = ORI')
ID.idea('ORI_pc_kul_keys_idea', 'citizen_militia_1', 'political_power_gain = 0.15\nwar_support_factor = 0.05',
        'Keys on the Table', 'Including the one for the printer room.', allowed='original_tag = ORI')

# =====================================================================
# IDEE
# =====================================================================
I = ID.idea
I('ORI_red_tram_promise_idea', 'generic_train_tracks', 'production_speed_infrastructure_factor = 0.10\nstability_factor = 0.02', 'Free Trams (Promised)', 'Every candidate now promises trams. Concrete gets poured faster, just in case one of them wins.')
I('ORI_red_civil_defence_idea', 'generic_fortify_the_borders', 'army_core_defence_factor = 0.05\nwar_support_factor = 0.03', 'Civil Defence', 'Shelter wardens with binoculars on every block.')
I('ORI_red_pks', 'generic_motorized_equipment_manufacturer_1', 'supply_consumption_factor = -0.05\narmy_speed_factor = 0.03', 'Requisitioned PKS', 'Buses that arrive when they want, but they do arrive.')
I('ORI_red_stands', 'generic_supply_lines', 'industrial_capacity_factory = 0.05\nproduction_factory_max_efficiency_factor = 0.05\nstability_factor = 0.05\nwar_support_factor = 0.05', 'Oritopia Stands', 'Choroszcz and Hajnowka agree on exactly one thing.')
I('ORI_ori_welfare_1', 'FIN_socialist_welfare', 'stability_factor = 0.04\nconsumer_goods_factor = 0.02', 'The Eastern Welfare State', 'Two ministries, one of them checking the other.')
I('ORI_ori_welfare_2', 'FIN_socialist_welfare', 'stability_factor = 0.06\nconsumer_goods_factor = 0.02\nrecruitable_population_factor = 0.03', 'The Eastern Welfare State', 'Now with a hospital and a very popular coffee machine.')
I('ORI_ori_welfare_3', 'ARG_social_welfare_fund_ns', 'stability_factor = 0.08\nwar_support_factor = 0.05\nconsumer_goods_factor = 0.02\nrecruitable_population_factor = 0.05\ndrift_defence_factor = 0.20', 'Charter of Podlasie Freedoms', 'Free speech, free assembly, free buses (eventually).')
I('ORI_ori_free_east_idea', 'FRA_national_resistance_council', 'war_support_factor = 0.10\narmy_core_defence_factor = 0.10\nstability_factor = 0.05', 'The Free East', 'Whatever Dejvonia sends, the East stays free.')
I('ORI_ori_free_east_ally', 'FRA_national_resistance_council', 'war_support_factor = 0.05\nstability_factor = 0.05', 'The Free East', 'Oritopia holds the line, and so do we.')
I('ORI_ori_medicinal', 'LIT_invested_in_farms', 'stability_factor = 0.03\nresearch_speed_factor = 0.02\nconsumer_goods_factor = -0.02', 'Medicinal Starobojary', 'For medical purposes. Strictly. Mostly.')
I('ORI_kamurocho_friends_idea', 'generic_spy_intel', 'intel_network_gain_factor = 0.15\narmy_attack_factor = 0.02', 'Friends in Kamurocho', 'A substory for every enemy division.')
I('ORI_menacing_idea', 'generic_research_bonus', 'war_support_factor = 0.05\narmy_org_factor = 0.03', 'Menacing', 'Nobody can explain the sound effect.')
I('ORI_hl_komi_shelters', 'generic_train_tracks', 'stability_factor = 0.03\nconsumer_goods_factor = 0.01', 'Heated Tram Stops', 'The trams are in the future. The shelters are full now.')
I('ORI_hl_kul_kitchens_idea', 'citizen_militia_1', 'stability_factor = 0.03\nrecruitable_population_factor = 0.02', 'Home Guard Field Kitchens', 'Kartacze, babka and more kartacze.')
I('ORI_fd_razem_idea', 'FIN_social_democratic_womens_union', 'stability_factor = 0.05\npolitical_power_factor = 0.05\nconsumer_goods_factor = 0.01', 'Coalition: Razem', 'Cheap flats and a very long meeting every Tuesday.')
I('ORI_fd_pps_idea', 'ARG_state_unions', 'war_support_factor = 0.05\ntraining_time_army_factor = -0.05', 'Coalition: PPS', 'They remember every strike since 1980.')
I('ORI_fd_palikot_idea', 'POL_sanation_left_opposition_1', 'stability_factor = 0.03\nresearch_speed_factor = 0.02\npolitical_power_factor = -0.03', 'Coalition: Palikot', 'A pig head and a plan for "medicinal" agriculture.')
I('ORI_mil_biebrza_idea', 'generic_fortify_the_borders', 'dig_in_speed_factor = 0.25\nmax_dig_in = 2\narmy_defence_factor = 0.05', 'Biebrza Marsh Warfare', 'Ours know where to step.')
I('ORI_mil_puszcza_rangers_idea', 'BALTIC_forest_brothers', 'special_forces_cap = 0.02\narmy_attack_factor = 0.03', 'Rangers of the Puszcza', 'Like bison, only quieter.')
I('ORI_mil_territorials_idea', 'citizen_militia_2', 'recruitable_population_factor = 0.05\ntraining_time_army_factor = -0.10', 'Territorial Defence of Podlasie', 'They train on Saturdays and complain on Sundays.')
I('ORI_komi_soyuz_idea', 'generic_research_bonus', 'stability_factor = 0.06\nwar_support_factor = 0.05\npolitical_power_factor = 0.05', 'Soyuz Watches Over Us', 'He has seen more of Poland than most politicians.')
I('ORI_komi_timetable_state_idea', 'SOV_soviet_railways', 'production_speed_rail_way_factor = 0.50\nproduction_speed_infrastructure_factor = 0.30\nsupply_consumption_factor = -0.15\narmy_speed_factor = 0.10\nindustrial_capacity_factory = 0.05', 'A Timetable State', 'The army arrives on time because the train does.')
I('ORI_komi_night_city_idea', 'PRC_publicity_department_of_central_committee', 'research_speed_factor = 0.10\nstability_factor = 0.05\nconsumer_goods_factor = -0.05\nindustrial_capacity_factory = 0.05', 'Night City Bialystok', 'Neon over Lipowa Street. The rain finally looks cool.')
I('ORI_komi_doctrine_idea', 'generic_railroads', 'production_speed_infrastructure_factor = 0.25\nstability_factor = 0.10\nwar_support_factor = 0.10\npolitical_power_factor = 0.20\nindustrial_capacity_factory = 0.10\narmy_org_factor = 0.05', 'The Komi Doctrine', 'Trains, threads and a dinosaur.')
I('ORI_komi_viral', 'generic_radio_concern', 'war_support_factor = 0.08\npolitical_power_factor = 0.10', 'Gone Viral', 'Three million views and one bus emoji.')
I('ORI_komi_ratioed', 'ARG_anti_american_propaganda', 'political_power_factor = -0.05', 'Ratioed', 'The quote tweets are not kind.')
I('ORI_kul_caretaker_regime', 'POL_sanation_right_opposition_1', 'stability_factor = -0.05\nwar_support_factor = 0.10', 'The Caretaker Regime', 'Nobody voted for this, which is exactly the problem.')
I('ORI_kul_unity_regime', 'POL_sanation_right_opposition_2', 'stability_factor = 0.03\nwar_support_factor = 0.10\npolitical_power_factor = 0.10', 'Podlasie Unity Government', 'Nationalists, two independents and the printer guy.')
I('ORI_kul_identity_1', 'ARG_growing_nationalism_modifier', 'war_support_factor = 0.06\nstability_factor = 0.05', 'Podlasie Identity', 'A flag on every bus stop.')
I('ORI_kul_identity_2', 'ARG_growing_nationalism_modifier', 'war_support_factor = 0.10\nstability_factor = 0.08\nrecruitable_population_factor = 0.05', 'Greater Podlasie', 'A very thick line on an old map.')
I('ORI_kul_identity_3', 'ARG_argentine_nationalism', 'war_support_factor = 0.15\nstability_factor = 0.10\nrecruitable_population_factor = 0.08\narmy_core_defence_factor = 0.10\narmy_defence_factor = 0.05', 'The Podlasie Nation', 'Swoi, all of them.')
I('ORI_kul_forest_brothers_idea', 'BALTIC_forest_brothers', 'army_defence_factor = 0.10\nspecial_forces_cap = 0.05\nattrition = -0.10', 'Brothers of the Puszcza', 'The forest does not ask for papers.')
I('ORI_kul_alone_idea', 'generic_fortify_the_borders', 'war_support_factor = 0.15\narmy_core_defence_factor = 0.20\nrecruitable_population_factor = 0.08\narmy_attack_factor = 0.05', 'Alone Against Dejvonia', 'Podlasie likes it this way. Allegedly.')
I('ORI_kul_forever_idea', 'ARG_argentine_nationalism', 'stability_factor = 0.15\npolitical_power_factor = 0.20\nwar_support_factor = 0.10', 'Podlasie Forever', 'Elections were a Warsaw invention anyway.')

I('ORI_bel_corridor', 'generic_foreign_capital', 'consumer_goods_factor = -0.02\nproduction_speed_buildings_factor = 0.05\nproduction_factory_efficiency_gain_factor = 0.03', 'The Bialowieza Corridor',
  'Trucks of pickles go east, trucks of tractors go west, and the customs officers on both sides have very good sandwiches.')

# =====================================================================
# EVENTY
# =====================================================================
for n in ('ORI_kul', 'ORI_komi', 'ORI_ori', 'ORI_blp'):
    EV.namespace(n)

# --- aneksja Zachodniej Białorusi: panika w Mińsku i w CyberEntropii (ORI_blr_annex_panic) ---
EV.ev('ORI_blp.1', 'Panic in the East',
      p('Oritopia has swallowed Western Belarus in one afternoon, and Minsk saw it on the evening news. In the cafes on Independence Avenue people are suddenly asking which city is next. The answer everyone fears has six letters.',
        'The government calls an emergency session. Oritopian NGOs find their office doors locked and their wifi passwords changed.'),
      [("Minsk is not for sale", J(TT('ORI_blp_bls_gain_tt', 'Oritopian influence in Belarus falls. §YMinsk§! and §YCyberEntropia§! gain influence.'), 'add_stability = 0.02', 'add_war_support = 0.03'), 'base = 100')],
      pic='GFX_report_event_journalists_speech')
EV.ev('ORI_blp.2', 'Bialystok Moves East',
      p('Our analysts report that Oritopia has annexed Western Belarus. The entire Steam Ministry agrees that this is unacceptable, and the internet department has already prepared four hundred memes about it.',
        'In Minsk the mood is turning. People who laughed at our boilers last week are suddenly asking about our boilers.'),
      [("good. let them be afraid", J('custom_effect_tooltip = ORI_blp_bls_gain_tt', 'add_political_power = 25'), 'base = 100')],
      pic='GFX_report_event_generic_rally')

# --- Ori ---
EV.ev('ORI_ori.1', 'The Medicinal Question',
      p('The question has come back again. In the greenhouses of Starobojary grow tomatoes, cacti, peppers for Ori\'s salsa and a few plants that the ministry describes only as "medicinal". The opposition wants a decision. The voters want a decision. The plants do not care.',
        'Ori has read every study. She has a spreadsheet. She also has a very particular look on her face.'),
      [("legalise it. for medicine. obviously", J('add_ideas = ORI_ori_medicinal', mood(15)), 'base = 60'),
       ("not now, we have a war to prepare", J('add_political_power = 75', mood(-15)), 'base = 40')],
      pic='GFX_report_event_generic_parliament')

# --- Kulkien: dojście do władzy (po remisie) ---
EV.ev('ORI_kul.1', 'A Third Voice in Bialystok',
      p('Nobody won the election. Choroszcz and Hajnowka are both claiming moral victory and Ori is acting prime minister of a country with no majority. Into this silence walks a man called Kulkien.',
        'He does not care about Choroszcz or Hajnowka. He cares about Podlasie: its flag, its speech, its forests and its people, who are tired of being somebody\'s borderland. His streams from the Podlasie movement got more viewers last night than both campaigns together.',
        'Some people in the ministry are already asking whether he could "help out" until the repeat vote.'),
      [("let him talk", J('add_to_variable = { ORI_kul_momentum = 1 }', TT('ORI_kul_momentum_up_tt', '§YKulkien\'s momentum§! grows.')), 'base = 10\nmodifier = { factor = 20 has_country_flag = DV_ori_elect_TIE }'),
       ("who?", 'add_political_power = 10', 'base = 90\nmodifier = { factor = 0 has_country_flag = DV_ori_elect_TIE }')],
      immediate=J('set_country_flag = ORI_kul_revealed', 'set_country_flag = ORI_kul_window', 'mark_focus_tree_layout_dirty = yes',
                  'country_event = { id = ORI_kul.2 days = 45 }', 'country_event = { id = ORI_kul.3 days = 100 }'),
      pic='GFX_report_event_journalists_speech')
EV.ev('ORI_kul.2', 'Podlasie Marches',
      p('Thousands march through Kosciuszko Market Square with Podlaskie flags, zubr banners and a brass band from Sokolka. Kulkien speaks from the steps of the town hall. He talks about empty villages, closed railway stations and Warsaw people who think Podlasie ends at the Narew.',
        'There is no violence. There is a lot of kartacze. The police commander asks the ministry what to do.'),
      [("send tea, not police", J('add_to_variable = { ORI_kul_momentum = 1 }', 'custom_effect_tooltip = ORI_kul_momentum_up_tt', 'add_stability = -0.02'), 'base = 20\nmodifier = { factor = 20 has_country_flag = DV_ori_elect_TIE }'),
       ("clear the square", J('add_to_variable = { ORI_kul_momentum = -1 }', TT('ORI_kul_momentum_down_tt', '§YKulkien\'s momentum§! falls.'), 'add_stability = -0.03', 'add_war_support = 0.02'), 'base = 80\nmodifier = { factor = 0 has_country_flag = DV_ori_elect_TIE }')],
      pic='GFX_report_event_generic_rally2')
EV.ev('ORI_kul.3', 'The Caretaker Crisis',
      p('The repeat vote is in two weeks and the government can barely sign a budget. Kulkien sends the ministry a short letter: Podlasie needs a caretaker who is neither Choroszcz nor Hajnowka, and he is available.',
        'If he has enough support, the keys to the Voivodeship Office are one signature away. Ori and Komi would both hate it. That is, in a way, his whole point.'),
      [("hand him the keys", J('trigger = { check_variable = { ORI_kul_momentum > 1 } }', 'custom_effect_tooltip = ORI_kul_take_power_tt', 'ORI_kul_take_power = yes'), 'base = 0\nmodifier = { add = 100 has_country_flag = DV_ori_elect_TIE }'),
       ("we hold the repeat vote, as planned", J('clr_country_flag = ORI_kul_window', 'add_stability = 0.02'), 'base = 100\nmodifier = { factor = 0 has_country_flag = DV_ori_elect_TIE }')],
      immediate='clr_country_flag = ORI_kul_window',
      pic='GFX_report_event_generic_parliament')
EV.ev('ORI_kul.4', 'Kulkien Takes Bialystok',
      p('Oritopia has a new leader, and he was not on the ballot. After an election that nobody won, the caretaker post went to Kulkien, leader of the Podlasie movement. He has suspended the repeat vote "until things calm down".',
        'In Choroszcz they are furious. In Hajnowka they are furious. For the first time in years, Choroszcz and Hajnowka are furious about the same thing. In Dejvonia, King Dejv reportedly asked "who the fuck is Kulkien" and then ordered new maps.'),
      [("Podlasie is awake", '')], kind='news_event', pic='GFX_news_event_dv_ori_elections_6')
EV.ev('ORI_kul.5', 'What About the Front?',
      p('Kulkien inherited the Anti-Dejvonian Front, with Suwalki, Rypin and a group chat full of people who do not like him. Maksymilian has already sent four messages. Astra left the chat and came back.',
        'The Podlasie movement never trusted the Front. Suwalki, they say, belongs to Podlasie anyway.'),
      [("Podlasie walks alone", J(IF('is_faction_leader = yes', 'dismantle_faction = yes', 'leave_faction = yes'), KB(0.15)), 'base = 60'),
       ("keep them. for now", J(KB(-0.1), IF('country_exists = SUW', 'SUW = { add_opinion_modifier = { target = ORI modifier = small_decrease } }')), 'base = 40')],
      trigger='is_in_faction = yes', pic='GFX_report_event_gre_cabinet_meeting')
EV.ev('ORI_kul.6', 'The Opposition Group Chat',
      p('For the first time in Oritopian history, Ori and Komi are in the same group chat. It is called "Kulkien Out" and it has 340 members, including Fox, who joined both sides\' chats years ago and never left either.',
        'They disagree about everything except him. That is enough. Every day they push a little harder.'),
      [("let them plot", 'add_political_power = 25', 'base = 50'),
       ("ban the group chat", J(KB(0.05), 'add_stability = -0.03'), 'base = 50')],
      pic='GFX_report_event_gathering_protest')
EV.ev('ORI_kul.7', 'Kulkien Wants Suwalki',
      p('Kulkien has published a map of "Greater Podlasie". Suwalki is on it, drawn with a very thick line. According to the map, we have always been Podlasie and should be grateful.',
        'Maksymilian Baku read the announcement during a call about three other projects. He laughed for a while, then he called a guy he knows in Bialystok, then another guy.'),
      [("lol no", 'add_war_support = 0.05\nadd_opinion_modifier = { target = ORI modifier = large_decrease }', 'base = 80'),
       ("Maksymilian knows a guy in his cabinet", 'add_political_power = 50\nadd_stability = 0.02', 'base = 20')],
      pic='GFX_report_event_journalists_speech')
EV.ev('ORI_kul.20', 'Back to the Polls',
      p('It finally happened. The opposition chat called a protest, and this time everyone came: Choroszcz, Hajnowka, the trams people, the Razem people, Fox with a speaker. Kosciuszko Market Square was full until morning.',
        'Kulkien looked at the square from the office window for a long time. Then he signed the decree calling new elections and went home. The Podlasie flags stay on the bus stops. Nobody has the heart to take them down.'),
      [("Oritopia votes again", J(TT('ORI_kul_fall_tt', '§YKulkien§! leaves power. A new election campaign starts.'), 'ORI_kul_leave_power = yes'), 'base = 100')],
      pic='GFX_report_event_generic_riot')
EV.ev('ORI_kul.21', 'The Ground Shifts',
      p('The opposition is winning the streets. Every evening the "Kulkien Out" chat organises another protest, and every evening there are more people. Ministers have started asking about their pensions.',
        'If this continues, Kulkien will not survive the year.'),
      [("o kurwa", 'add_political_power = 25', 'base = 100')],
      pic='GFX_report_event_gathering_protest')
EV.ev('ORI_kul.30', 'Kulkien Gives It Back',
      p('Nobody believed it until the decree was published. Kulkien, caretaker, nationalist and the most hated man in two group chats, has called free elections and will not run.',
        'He leaves behind a Podlasie that knows its own name. Ori and Komi will fight about Choroszcz and Hajnowka again, but now they will do it under a Podlasie flag.'),
      [("respect, man", J('add_stability = 0.10', 'ORI_kul_leave_power = yes'), 'base = 100')],
      pic='GFX_report_event_generic_parliament')
EV.ev('ORI_kul.31', 'The Free State of Podlasie',
      p('The Podlasie Assembly has voted, unanimously, minus everybody who was not invited. Oritopia is now the Free State of Podlasie, with Kulkien as its leader for "as long as Podlasie needs him".',
        'The opposition chat still exists. It has 2000 members now and nobody in the government reads it anymore.'),
      [("Podlasie forever", J('remove_all_power_balance_modifiers = { id = ORI_kul_balance }', 'add_ideas = ORI_kul_forever_idea',
                              'set_cosmetic_tag = ORI_KUL_FREE', KB(0.3)), 'base = 100')],
      pic='GFX_report_event_generic_military_parade')

# --- Komi ---
EV.ev('ORI_komi.1', 'Soyuz Takes Office',
      p('Soyuz the plush dinosaur has a chair in the cabinet room, a name tag and his own Twitter account, which already has more followers than the Ministry of Defence.',
        'Maksymilian sent a voice message from Suwalki. It is four minutes long and mostly about how proud he is. Ori reacted with one cactus emoji, which according to experts means she is a little jealous.'),
      [("Soyuz is in good hands", 'add_stability = 0.02', 'base = 60'),
       ("give Soyuz a ministry", 'add_political_power = 40\nadd_war_support = 0.02', 'base = 40')],
      pic='GFX_report_event_generic_dancing' if 'GFX_report_event_generic_dancing' in gfx.event else 'GFX_report_event_generic_rally')
EV.ev('ORI_komi.2', 'Soyuz on Tour',
      p('Soyuz made it to Suwalki by regional train, where Maksymilian gave him a tour of all his current projects. It took two days. In Rypin, Astra showed him her maps and then left the photo session, came back an hour later and finished it like nothing happened.',
        'Both cities posted the photos. Both cities are a little friendlier to Oritopia now. Not as friendly as they were under Ori, but friendly.'),
      [("he is a good boy",
        J(IF('country_exists = SUW', 'SUW = {\n\tadd_political_power = 25\n\tadd_opinion_modifier = { target = ORI modifier = small_increase }\n}'),
          IF('country_exists = RYP', 'RYP = {\n\tadd_political_power = 25\n\tadd_opinion_modifier = { target = ORI modifier = small_increase }\n}'),
          'add_stability = 0.02'), 'base = 100')],
      pic='GFX_report_event_generic_train')
EV.ev('ORI_komi.3', 'Dejv Reads the Thread',
      p('The thread about the Dejvonian army reached Dejvonia in about an hour. It reached King Dejv in about an hour and a half, when someone from the Legio Devonica showed it to him on his phone.',
        'Witnesses say the King read all 31 tweets in silence, scrolled back up to the chart about wooden bunkers, put the phone down and said: "o japierdole". The quote tweets are now the top trend in Podlasie.'),
      [("ratio + L + no trams", J('add_war_support = 0.03', 'DEJ = { add_war_support = -0.05 }'), 'base = 100')],
      pic='GFX_report_event_journalists_speech')
EV.ev('ORI_komi.4', 'Szia!',
      p('The Oritopian delegation arrived in Budapest by train, of course. Komi said "szia" and "koszonom" to everyone, including a statue. The Hungarians were charmed. Then she spent three hours on tram line 2 along the Danube and had to be collected by the embassy.',
        'Budapest is interested in a closer friendship with the small country that likes its trams so much.'),
      [("Magyarorszag, I love you", J(IF('country_exists = HUN', 'HUN = { add_opinion_modifier = { target = ORI modifier = large_increase } }\nadd_opinion_modifier = { target = HUN modifier = large_increase }'), 'add_stability = 0.03'), 'base = 60'),
       ("learn Hungarian (impossible)", 'add_political_power = 75', 'base = 40')],
      pic='GFX_report_event_hungary_parliament')
EV.ev('ORI_komi.6', 'A Letter from CyberEntropia',
      p('CyberEntropia has sent a formal cease and desist letter. According to the steam-powered lawyers of Entropia, "cyberpunk aesthetic in Eastern Europe" is their intellectual property, and the neon over Lipowa Street is a violation.',
        'Komi answered with a picture of a tram covered in neon and the word "skill issue". The letter is now framed in the Ministry of Information.'),
      [("skill issue", 'add_war_support = 0.03\nadd_political_power = 25', 'base = 100')],
      pic='GFX_report_event_journalists_speech')
EV.ev('ORI_komi.10', 'The Thread Went Viral',
      p('Komi\'s latest thread hit three million views overnight. People in Lisbon are discussing Bialystok tram policy. A Japanese account translated it. Even the Aurelistan foreign ministry liked it, by accident, from the official account.'),
      [("we are so back", J('add_timed_idea = { idea = ORI_komi_viral days = 60 }', 'add_political_power = 30'), 'base = 100')],
      pic='GFX_report_event_generic_rally')
EV.ev('ORI_komi.11', 'Ratioed',
      p('The thread did not land. The quote tweets are brutal, a Dejvonian meme account made a song out of it, and someone found a 2019 tweet of Komi\'s about buses in Warsaw that she would rather everyone forgot.'),
      [("its joever", 'add_timed_idea = { idea = ORI_komi_ratioed days = 30 }', 'base = 100')],
      pic='GFX_report_event_journalists_speech')
EV.ev('ORI_komi.12', 'Mid Engagement',
      p('The thread got 4000 likes, 300 replies and a long debate about whether the bus emoji was the right bus. Nothing changed. That is Twitter.'),
      [("ok", 'add_political_power = 15', 'base = 100')],
      pic='GFX_report_event_journalists_speech')

# =====================================================================
# DECYZJE
# =====================================================================
DE.cat('ORI_komi_timetable', "Komi's Timetable",
       'Rail lines, threads and neon. Komi governs Oritopia the way she rides the night bus: all the way to the last stop.',
       'icon = GFX_decision_category_generic_industry\nallowed = { original_tag = ORI }\nvisible = { has_country_flag = ORI_gov_haj }')
DE.cat('ORI_kul_cat', 'The Podlasie Question',
       'Kulkien holds power, but the opposition chat never sleeps. Keep the §YPodlasie Spirit§! stronger than the §YOpposition§!, or go back to the polls.',
       'icon = GFX_decision_category_power_struggle\nallowed = { original_tag = ORI }\nvisible = { has_country_flag = ORI_gov_kul }')


def line(id, name, target, desc):
    DE.d('ORI_komi_timetable', id, name,
         J('allowed = { original_tag = ORI }',
           'visible = { has_country_flag = ORI_komi_timetable_open }',
           f'available = {{\n\t97 = {{ is_controlled_by = ROOT }}\n\t{target} = {{ is_controlled_by_ROOT_or_ally = yes }}\n}}',
           'cost = 40', 'fire_only_once = yes',
           'complete_effect = {\n' + ind(J(rail(97, target), build(target, 'infrastructure'), 'add_to_variable = { ORI_komi_lines = 1 }',
                                         'add_stability = 0.01'), 1) + '\n}',
           'ai_will_do = { base = 20 }'),
         desc=desc, icon='GFX_decision_generic_construction')


line('ORI_komi_line_lomza', 'Open the Line: Bialystok - Lomza', 1101, 'The old line through Choroszcz gets new tracks and a train every hour. Every hour!')
line('ORI_komi_line_hajnowka', 'Open the Line: Bialystok - Hajnowka', 1088, 'Komi\'s home line. The first train is decorated with flowers and one plush dinosaur.')
line('ORI_komi_line_sokolka', 'Open the Line: Bialystok - Sokolka', 1100, 'Toward the border, toward Grodno, toward the future.')
line('ORI_komi_line_suwalki', 'Open the Line: Bialystok - Suwalki', 1090, 'Maksymilian promised to meet the first train personally. He met it with four project proposals.')
line('ORI_komi_line_minsk', 'Open the Line: Bialystok - Minsk', 206, 'The big one. A direct train to Minsk, if Minsk lets it in.')

DE.d('ORI_komi_timetable', 'ORI_komi_post_thread', 'Post a Thread',
     J('allowed = { original_tag = ORI }', 'visible = { has_completed_focus = ORI_komi_viral_threads }',
       'cost = 15', 'days_re_enable = 30',
       'complete_effect = {\n' + ind(J(TT('ORI_komi_thread_roll_tt', 'The thread can §Ggo viral§!, get §Ymid engagement§! or get §Rratioed§!.'),
                                     'hidden_effect = {\n\trandom_list = {\n\t\t45 = { country_event = { id = ORI_komi.10 days = 1 } }\n\t\t30 = { country_event = { id = ORI_komi.12 days = 1 } }\n\t\t25 = { country_event = { id = ORI_komi.11 days = 1 } }\n\t}\n}'), 1) + '\n}',
       'ai_will_do = { base = 10 }'),
     desc='31 tweets, 4 charts, one bus emoji. What could go wrong?', icon='GFX_decision_generic_political_discourse')

NEON = [('ORI_komi_neon_1', 'Neon District: Phase I', 75, 'Lipowa Street gets neon signs, heated tram stops and a lot of purple.',
         J(build(97, 'industrial_complex', 1, 1), 'set_country_flag = ORI_neon_1')),
        ('ORI_komi_neon_2', 'Neon District: Phase II', 100, 'Data centres in old factories, holographic bus timetables and a vending machine that sells kartacze.',
         J(build(97, 'infrastructure', 1), '97 = {\n\tif = {\n\t\tlimit = { is_controlled_by = ROOT }\n\t\tadd_extra_state_shared_building_slots = 1\n\t\tadd_building_construction = { type = radar_station level = 1 instant_build = yes }\n\t}\n}',
           'set_country_flag = ORI_neon_2')),
        ('ORI_komi_neon_3', 'Neon District: Phase III', 125, 'The Branicki Palace gets a neon crown. Komi calls it "respecting the heritage".',
         J('97 = {\n\tif = {\n\t\tlimit = { is_controlled_by = ROOT }\n\t\tset_state_category = megalopolis\n\t}\n}', 'set_country_flag = ORI_night_city_done'))]
prev = None
for i, (id, name, cost, desc, eff) in enumerate(NEON):
    av = '97 = { is_controlled_by = ROOT }' + (f'\nhas_country_flag = ORI_neon_{i}' if i else '')
    DE.d('ORI_komi_timetable', id, name,
         J('allowed = { original_tag = ORI }', 'visible = { has_country_flag = ORI_night_city_open' + (f' has_country_flag = ORI_neon_{i}' if i else '') + ' }',
           'available = {\n' + ind(av, 1) + '\n}', f'cost = {cost}', 'fire_only_once = yes', 'days_remove = 60',
           'remove_effect = {\n' + ind(eff, 1) + '\n}', 'ai_will_do = { base = 20 }'),
         desc=desc, icon='GFX_decision_generic_industry')

KUL_D = [('ORI_kul_rally', 'Rally in Kosciuszko Square', 40, 45, KB(0.05), '', 'Flags, a brass band from Sokolka and a speech about empty villages.'),
         ('ORI_kul_buy_admin', 'Buy Off an Opposition Admin', 60, 90, J(KB(0.08), 'add_stability = -0.01'), '', 'Every group chat has an admin. Every admin has a price. Usually it is a better phone.'),
         ('ORI_kul_kartacze_fest', 'Kartacze Festival', 30, 60, J(KB(0.03), 'add_stability = 0.02'), 'has_completed_focus = ORI_kul_kartacze', 'Free kartacze in every gmina. Even the opposition comes. Especially the opposition.'),
         ('ORI_kul_cut_stream', 'Cut an Opposition Stream', 25, 60, J(KB(0.06), 'add_stability = -0.03'), '', 'The stream "goes down for maintenance" during the most important part. The chat notices.')]
for id, name, cost, cd, eff, vis, desc in KUL_D:
    DE.d('ORI_kul_cat', id, name,
         J('allowed = { original_tag = ORI }', 'visible = { has_country_flag = ORI_gov_kul' + (f' {vis}' if vis else '') + ' }',
           f'cost = {cost}', f'days_re_enable = {cd}', 'complete_effect = {\n' + ind(eff, 1) + '\n}', 'ai_will_do = { base = 20 }'),
         desc=desc, icon='GFX_decision_generic_political_rally' if 'GFX_decision_generic_political_rally' in gfx.decision else 'GFX_decision_generic_political_discourse')

# --- Komi: Białoruś i południowe Podlasie ---
SOUTH = [1088, 1093, 1094, 1092]
DE.d('ORI_komi_timetable', 'ORI_komi_south_podlasie', 'Southern Podlasie on the Timetable',
     J('allowed = { original_tag = ORI }', 'visible = { country_exists = BLR }',
       'available = {\n\tcountry_exists = BLR\n\tcustom_trigger_tooltip = {\n\t\ttooltip = bls_iflu_ORI_SOJ_25\n\t\tcheck_variable = { global.ori_belarus_influence > 24 }\n\t}\n}',
       'cost = 50', 'fire_only_once = yes',
       'complete_effect = {\n' + ind(J(*[f'add_state_claim = {s}' for s in SOUTH], 'set_country_flag = ORI_komi_south_claimed', bel(5),
                                       'BLR = { add_opinion_modifier = { target = ORI modifier = small_decrease } }'), 1) + '\n}',
       'ai_will_do = { base = 100 }'),
     desc='Hajnowka, Siedlce, Konstantynow and Brzesc all have stations. None of them have a train to Bialystok. Komi has drawn the lines anyway.', icon='GFX_decision_generic_construction')
DE.d('ORI_komi_timetable', 'ORI_komi_hajnowka_home', 'Hajnowka Comes Home',
     J('allowed = { original_tag = ORI }', 'visible = { has_country_flag = ORI_komi_south_claimed country_exists = BLR }',
       'available = {\n\tcountry_exists = BLR\n\tNOT = { has_war_with = BLR }\n\tcustom_trigger_tooltip = {\n\t\ttooltip = ORI_komi_inf_35_tt\n\t\tcheck_variable = { global.ori_belarus_influence > 34 }\n\t}\n}',
       'cost = 75', 'fire_only_once = yes',
       'complete_effect = {\n' + ind(J(*[IF(f'{s} = {{ is_owned_by = BLR }}', f'transfer_state = {s}\nadd_state_core = {s}') for s in SOUTH],
                                       'BLR = { add_opinion_modifier = { target = ORI modifier = large_decrease } }', 'add_stability = 0.05'), 1) + '\n}',
       'ai_will_do = { base = 200 }'),
     desc='The referendum question was printed on a train ticket: do you want a direct line to Bialystok? Southern Podlasie said yes. Komi cried a little on the platform.', icon='GFX_decision_generic_construction')
loc.add('ORI_komi_inf_35_tt', 'Oritopian influence in Belarus is at least §Y35%§!')

# --- Kulkien: Białoruś jest wrogiem, CyberEntropia może być kolegą ---
DE.d('ORI_kul_cat', 'ORI_kul_not_belarus', 'Podlasie Is Not Belarus',
     J('allowed = { original_tag = ORI }', 'visible = { has_country_flag = ORI_gov_kul country_exists = BLS }',
       'available = { country_exists = BLS }', 'cost = 30', 'days_re_enable = 120',
       'complete_effect = {\n' + ind(J(KB(0.05), TT('ORI_kul_bls_to_sov_tt', '§YMinsk§! loses §R5%§! influence in Belarus to §YCyberEntropia§!.'),
                                       'hidden_effect = {\n\tset_temp_variable = { ori_bx = 5 }\n\tORI_bel_shift_bls_to_sov = yes\n}',
                                       'BLS = {\n\tadd_opinion_modifier = { target = ORI modifier = medium_decrease }\n\tadd_stability = -0.02\n\tif = { limit = { has_idea = ORI_bel_corridor } remove_ideas = ORI_bel_corridor }\n}',
                                       IF('country_exists = BLR', 'BLR = { if = { limit = { has_idea = ORI_bel_corridor } remove_ideas = ORI_bel_corridor } }')), 1) + '\n}',
       'ai_will_do = { base = 30 }'),
     desc='Kulkien goes on the radio to explain, slowly and several times, that people in Podlasie are not Belarusians, not Poles and definitely not anyone in Minsk. Minsk was listening.', icon='GFX_decision_generic_political_discourse')
DE.d('ORI_kul_cat', 'ORI_kul_cbe_deal', 'A Thermos for CyberEntropia',
     J('allowed = { original_tag = ORI }', 'visible = { has_country_flag = ORI_gov_kul country_exists = SOV }',
       'available = {\n\tcountry_exists = SOV\n\tNOT = { has_war_with = SOV }\n\tBLS_struggle_open = yes\n}',
       'cost = 50', 'fire_only_once = yes',
       'complete_effect = {\n' + ind(J(TT('ORI_kul_ori_to_sov_tt', 'Our influence in Belarus (up to §R10%§!) goes to §YCyberEntropia§!.'),
                                       'hidden_effect = {\n\tset_temp_variable = { ori_bx = 10 }\n\tORI_bel_shift_ori_to_sov = yes\n}',
                                       'add_political_power = 100',
                                       'SOV = { add_opinion_modifier = { target = ORI modifier = large_increase } }',
                                       'add_opinion_modifier = { target = SOV modifier = medium_increase }',
                                       IF('country_exists = SUW', 'SUW = { add_opinion_modifier = { target = ORI modifier = medium_decrease } }')), 1) + '\n}',
       'ai_will_do = { base = 40 }'),
     desc='Kulkien meets a CyberEntropian envoy at the border and gives him a thermos of tea and a map of Belarus with a lot of crossed out names. The envoy gives him a USB stick. Nobody dares to plug it in.', icon='GFX_decision_generic_political_discourse')
DE.d('ORI_kul_cat', 'ORI_kul_march_east', 'March on Minsk',
     J('allowed = { original_tag = ORI }', 'visible = { has_country_flag = ORI_gov_kul country_exists = BLS }',
       'available = {\n\tcountry_exists = BLS\n\tBLS = { is_subject = no }\n\tNOT = { has_war_with = BLS }\n\tNOT = { has_war_with = DEJ }\n\thas_completed_focus = ORI_kul_greater_podlasie\n}',
       'cost = 50', 'fire_only_once = yes',
       'complete_effect = {\n' + ind(J('declare_war_on = { target = BLS type = annex_everything }', 'add_war_support = 0.05', KB(0.05)), 1) + '\n}',
       'ai_will_do = {\n\tbase = 3\n\tmodifier = { factor = 10 country_exists = SOV SOV = { has_war_with = BLS } }\n\tmodifier = { factor = 4 BLS = { surrender_progress > 0.2 } }\n}'),
     desc='The Straz Podlasia has hunting jackets, thermoses and a very thick line on a map. Kulkien says Podlasie is only taking back what was always swoi. Nobody in Minsk was asked.',
     icon='GFX_decision_generic_military' if 'GFX_decision_generic_military' in gfx.decision else 'GFX_decision_generic_political_discourse')
# Kulkien bierze Zachodnią Białoruś (BLR) szybko: autor chce aneksji najpóźniej w maju 2027
ID.idea('ORI_kul_swoi_offensive', 'generic_morale_bonus', '',
        'Swoi Offensive', 'Every soldier of the Straz Podlasia knows the road to Hajnowka, because his aunt lives there. The army of Western Belarus has to read the map.',
        extra='targeted_modifier = {\n\ttag = BLR\n\tattack_bonus_against = 0.30\n\tdefense_bonus_against = 0.15\n}')
DE.d('ORI_kul_cat', 'ORI_kul_take_swoi', 'Bring the Swoi Home',
     J('allowed = { original_tag = ORI }', 'visible = { has_country_flag = ORI_gov_kul country_exists = BLR }',
       'available = {\n\tcountry_exists = BLR\n\tBLR = { is_subject = no }\n\tNOT = { has_war_with = BLR }\n\thas_completed_focus = ORI_kul_flag\n}',
       'cost = 25', 'fire_only_once = yes',
       'complete_effect = {\n' + ind(J('declare_war_on = { target = BLR type = annex_everything }',
                                       'add_timed_idea = { idea = ORI_kul_swoi_offensive days = 365 }',
                                       'add_war_support = 0.05', KB(0.05)), 1) + '\n}',
       'ai_will_do = {\n\tbase = 20\n\tmodifier = { factor = 5 date > 2026.9.1 }\n\tmodifier = { factor = 5 date > 2026.12.1 }\n\tmodifier = { factor = 0 has_war_with = SOV }\n}'),
     desc='Hajnowka, Sokolka and the villages along the Narew are full of people who say "po prostu". Kulkien says they were always swoi, and that Western Belarus only borrowed them. The loan is over.',
     icon='GFX_decision_generic_military')
DE.d('ORI_kul_cat', 'ORI_kul_swoi_annex', 'Podlasie Is Whole Again',
     J('allowed = { original_tag = ORI }', 'visible = { has_country_flag = ORI_gov_kul has_war_with = BLR }',
       'available = {\n\thas_war_with = BLR\n\tBLR = { surrender_progress > 0.4 }\n}',
       'cost = 10', 'fire_only_once = yes',
       'complete_effect = {\n' + ind(J('BLR = {\n\tevery_owned_state = {\n\t\tadd_core_of = ORI\n\t}\n}',
                                       'annex_country = { target = BLR transfer_troops = no }',
                                       'add_stability = 0.05', KB(0.05)), 1) + '\n}',
       'ai_will_do = { base = 1000 }'),
     desc='The government of Western Belarus has run out of towns to run to. Kulkien signs the annexation in a bar in Hajnowka, on a napkin, with a pen borrowed from the waitress.',
     icon='GFX_decision_generic_military')
loc.add('ORI_bel_corridor_tt', '§YMinsk§! and §YWestern Belarus§! also get §YThe Bialowieza Corridor§!.')
loc.add('ORI_blr_annex_cooldown_tt', 'No annexation in §YBelarus§! in the last §Y180 days§!')
loc.add('ORI_blr_annex_cooldown_set_tt', 'Annexing §YBelarus§! is blocked for §Y180 days§!, and the panic in the East costs us influence there.')

# okno Kulkiena po remisie (istniejąca kategoria wyborów ORI_bop, bez nowej definicji kategorii)
DE.cats['ORI_bop'] = ('', [])
DE.order.append('ORI_bop')
DE.d('ORI_bop', 'ORI_kul_meet_secret', 'Meet Kulkien in Secret',
     J('allowed = { original_tag = ORI }', 'visible = { has_country_flag = ORI_kul_window }', 'cost = 25', 'days_re_enable = 30',
       'complete_effect = {\n\tadd_to_variable = { ORI_kul_momentum = 1 }\n\tcustom_effect_tooltip = ORI_kul_momentum_up_tt\n}', 'ai_will_do = { base = 0 }'),
     desc='A back room in a bar near the bus station. Kulkien brought his own thermos.')
DE.d('ORI_bop', 'ORI_kul_denounce', 'Denounce the Podlasie Movement',
     J('allowed = { original_tag = ORI }', 'visible = { has_country_flag = ORI_kul_window }', 'cost = 25', 'fire_only_once = yes',
       'complete_effect = {\n\tadd_to_variable = { ORI_kul_momentum = -1 }\n\tcustom_effect_tooltip = ORI_kul_momentum_down_tt\n\tadd_stability = -0.02\n}', 'ai_will_do = { base = 5 }'),
     desc='Both Ori and Komi sign the statement. It is the first thing they have signed together in years.')

# =====================================================================
# LOC: różne
# =====================================================================
for k, v in [
    ('ORI_ori_in_charge_tt', '§YOri§! leads the government'),
    ('ORI_ori_tree_open_tt', '§YOri§! leads the government (not while we campaign for §YKomi§! before she is elected)'),
    ('ORI_pc_ori_open_tt', 'We campaign for §YOri§! and she has not won an election yet'),
    ('ORI_pc_komi_open_tt', 'We campaign for §YKomi§! and she does not lead the government yet'),
    ('ORI_pc_kul_open_tt', '§YKulkien§! is reaching for power after the tied election'),
    ('ORI_komi_in_charge_tt', '§YKomi§! leads the government'),
    ('ORI_kul_in_charge_tt', '§YKulkien§! leads the government'),
    ('ORI_not_kul_tt', '§YKulkien§! does not lead the government'),
    ('ORI_pink_unlocked_tt', 'Completed §YUntouchable§!, §YThe Komi Doctrine§!, §YAlone Against Dejvonia§! or §YThe Podlasie League§!, or we are at war with §YDejvonia§!'),
    ('ORI_night_city_done_tt', 'All three phases of the §YNeon District§! are finished'),
    ('ORI_kul_take_power_tt', '§YKulkien§! takes power as caretaker. Elections are suspended, the §YBialystok Struggle§! is replaced by §YThe Podlasie Question§!, and the opposition starts plotting.'),
    ('ORI_kul_momentum_needed_tt', '§YKulkien\'s momentum§! is at least 2'),
    ('ORI_KUL', 'Podlasie'), ('ORI_KUL_DEF', 'Podlasie'), ('ORI_KUL_ADJ', 'Podlasian'),
    ('ORI_KUL_FREE', 'Free State of Podlasie'), ('ORI_KUL_FREE_DEF', 'the Free State of Podlasie'), ('ORI_KUL_FREE_ADJ', 'Podlasian'),
    ('ORI_KOMI', 'Komigrad'), ('ORI_KOMI_DEF', 'Komigrad'), ('ORI_KOMI_ADJ', 'Komigradian'),
    ('ORI_faction_komi', 'Podlasie Railway Workers Federation'), ('ORI_faction_kul', 'Podlasie League'),
    ('ORI_kul_balance', 'The Podlasie Question'),
    ('ORI_kul_opposition_side', 'The Opposition'),
    ('ORI_kul_podlasie_side', 'Podlasie Spirit'),
    ('ORI_kul_centre', 'Uneasy Calm'),
    ('ORI_kul_opp_lean', 'Protests Every Evening'),
    ('ORI_kul_opp_full', 'Kulkien Out!'),
    ('ORI_kul_pod_lean', 'Podlasie Rising'),
    ('ORI_kul_pod_full', 'Podlasie Awake'),
    ('ORI_kul_opposition_plots', 'Opposition Plots'),
    ('ORI_kul_opposition_divided', 'Opposition Divided'),
    ('ORI_kul_opposition_weakened', 'Opposition Weakened'),
    ('ORI_kulkien', 'Kulkien'),
    ('podlasie_firebrand', 'Podlasie Firebrand'),
    ('caretaker_for_life', 'Caretaker for Life'),
    ('ORI_mil_artillery_bonus', 'Artillery Drills'), ('ORI_mil_unity', 'Unity Drills'), ('ORI_komi_heritage', 'Hajnowka Remembers'),
]:
    loc.add(k, v)

# =====================================================================
# ZAPIS: generowane pliki
# =====================================================================
HDR = '# wygenerowane przez gen_ori.py (generatory), nie edytuj ręcznie\n'
write_script(f'{MOD}/common/ideas/ORI_paths.txt', ID.text(HDR))
write_script(f'{MOD}/events/ORI_paths_events.txt', EV.text(HDR))
write_script(f'{MOD}/common/decisions/ORI_paths_decisions.txt', DE.text(HDR))
DE.order.remove('ORI_bop')
write_script(f'{MOD}/common/decisions/categories/ORI_paths_categories.txt', DE.cats_text(HDR))
DE.order.append('ORI_bop')
loc.write(f'{MOD}/localisation/english/ORI_paths_l_english.yml')

# =====================================================================
# TRIGGERY, EFEKTY, ON_ACTIONS, BOP KULKIENA, MODYFIKATORY
# =====================================================================
TRIG = HDR + """# kto rządzi Oritopią (flagi z ORI_apply_election_result / ORI_kul_take_power)
ORI_ori_in_charge = {
	custom_trigger_tooltip = {
		tooltip = ORI_ori_in_charge_tt
		NOT = { has_country_flag = ORI_gov_haj }
		NOT = { has_country_flag = ORI_gov_kul }
	}
}
ORI_komi_in_charge = {
	custom_trigger_tooltip = {
		tooltip = ORI_komi_in_charge_tt
		has_country_flag = ORI_gov_haj
	}
}
ORI_kul_in_charge = {
	custom_trigger_tooltip = {
		tooltip = ORI_kul_in_charge_tt
		has_country_flag = ORI_gov_kul
	}
}
ORI_not_kul = {
	custom_trigger_tooltip = {
		tooltip = ORI_not_kul_tt
		NOT = { has_country_flag = ORI_gov_kul }
	}
}
# drzewko Ori (zielone): rządzi Ori, ale nie przed pierwszymi wyborami, gdy gracz prowadzi kampanię Komi
ORI_ori_tree_open = {
	custom_trigger_tooltip = {
		tooltip = ORI_ori_tree_open_tt
		NOT = { has_country_flag = ORI_gov_haj }
		NOT = { has_country_flag = ORI_gov_kul }
		NOT = {
			has_country_flag = choosed_haj
			NOT = { has_country_flag = ORI_gov_ori }
		}
	}
}
# różowe drzewko kampanii: kandydat wybrany, ale jeszcze nie rządzi (pierwsza kampania albo kampania w trakcie)
ORI_pc_ori_open = {
	custom_trigger_tooltip = {
		tooltip = ORI_pc_ori_open_tt
		has_country_flag = choosed_ori
		NOT = { has_country_flag = ORI_gov_ori }
		NOT = { has_country_flag = ORI_gov_kul }
		OR = {
			has_country_flag = ORI_campaign_active
			NOT = { has_country_flag = ORI_elections_done }
		}
	}
}
ORI_pc_komi_open = {
	custom_trigger_tooltip = {
		tooltip = ORI_pc_komi_open_tt
		has_country_flag = choosed_haj
		NOT = { has_country_flag = ORI_gov_haj }
		NOT = { has_country_flag = ORI_gov_kul }
		OR = {
			has_country_flag = ORI_campaign_active
			NOT = { has_country_flag = ORI_elections_done }
		}
	}
}
ORI_pc_kul_open = {
	custom_trigger_tooltip = {
		tooltip = ORI_pc_kul_open_tt
		has_country_flag = ORI_kul_window
		NOT = { has_country_flag = ORI_gov_kul }
	}
}
# czerwone drzewko (wojna z DEJ, dawniej różowe): po finale ścieżki dowolnego lidera albo w wojnie
ORI_pink_unlocked = {
	custom_trigger_tooltip = {
		tooltip = ORI_pink_unlocked_tt
		OR = {
			has_completed_focus = ORI_focus_51
			has_completed_focus = ORI_komi_doctrine
			has_completed_focus = ORI_kul_alone
			has_completed_focus = ORI_kul_league
			has_war_with = DEJ
		}
	}
}
"""
EFF = HDR + """# Kulkien przejmuje władzę (ORI_kul.3)
ORI_kul_take_power = {
	clr_country_flag = ORI_kul_window
	clr_country_flag = ORI_gov_ori
	clr_country_flag = ORI_gov_haj
	clr_country_flag = ORI_campaign_active
	set_country_flag = ORI_gov_kul
	set_country_flag = ORI_elections_suspended
	remove_ideas = ORI_strong_mandate
	remove_ideas = ORI_razor_thin_mandate
	remove_ideas = ORI_disputed_result
	set_politics = { ruling_party = neutrality elections_allowed = no }
	add_popularity = { ideology = neutrality popularity = 0.2 }
	if = {
		limit = { NOT = { has_country_flag = ORI_kul_recruited } }
		set_country_flag = ORI_kul_recruited
		recruit_character = ORI_kulkien
	}
	promote_character = ORI_kulkien
	# zamiast Białostockiej walki: Duch Podlasia kontra opozycja
	remove_power_balance = { id = ORI_political_balance }
	set_power_balance = {
		id = ORI_kul_balance
		left_side = ORI_kul_opposition_side
		right_side = ORI_kul_podlasie_side
		set_value = -0.2
	}
	add_power_balance_modifier = { id = ORI_kul_balance modifier = ORI_kul_opposition_plots }
	add_ideas = ORI_kul_caretaker_regime
	# biurokracja Ori albo Komi zamienia się na Podlasian Nationalism (autor 2026-10-22)
	if = {
		limit = { OR = { has_idea = ORI_ori20 has_idea = ORI_komi20 } }
		remove_ideas = ORI_ori20
		remove_ideas = ORI_komi20
		add_ideas = ORI_kul20
	}
	mark_focus_tree_layout_dirty = yes
	# neutralność w polskiej wojnie domowej (POL_civil_war_effects.txt)
	ORI_pol_cw_realign = yes
	ORI_apply_gov_identity = yes
	# Kulkien nie broni Suwałk ani Rypina (autor 2026-10-20)
	# i nie trzyma ich we frakcji
	if = {
		limit = { country_exists = SUW SUW = { is_in_faction_with = ORI } }
		SUW = { leave_faction = yes }
	}
	if = {
		limit = { country_exists = RYP RYP = { is_in_faction_with = ORI } }
		RYP = { leave_faction = yes }
	}
	if = {
		limit = { country_exists = SUW has_guaranteed = SUW }
		diplomatic_relation = { country = SUW relation = guarantee active = no }
	}
	if = {
		limit = { country_exists = RYP has_guaranteed = RYP }
		diplomatic_relation = { country = RYP relation = guarantee active = no }
	}
	every_country = { news_event = { id = ORI_kul.4 hours = 12 } }
	country_event = { id = ORI_kul.5 days = 3 }
	country_event = { id = ORI_kul.6 days = 20 }
}

# Kulkien odchodzi (obalony w ORI_kul.20 albo sam oddaje władzę w ORI_kul.30), Ori p.o. do wyborów
ORI_kul_leave_power = {
	clr_country_flag = ORI_gov_kul
	set_country_flag = ORI_gov_ori
	set_country_flag = ORI_kul_fallen
	clr_country_flag = ORI_elections_suspended
	remove_ideas = ORI_kul_caretaker_regime
	remove_ideas = ORI_kul_unity_regime
	# po Kulkienie wraca Oritopian Bureaucracy
	if = {
		limit = { has_idea = ORI_kul20 }
		swap_ideas = { remove_idea = ORI_kul20 add_idea = ORI_ori20 }
	}
	remove_all_power_balance_modifiers = { id = ORI_kul_balance }
	remove_power_balance = { id = ORI_kul_balance }
	set_power_balance = {
		id = ORI_political_balance
		left_side = ORI_bop_left_side
		right_side = ORI_bop_right_side
		set_value = 0
	}
	set_politics = { ruling_party = democratic elections_allowed = yes }
	promote_character = ORI_orizianka
	drop_cosmetic_tag = yes
	mark_focus_tree_layout_dirty = yes
	ORI_pol_cw_realign = yes
	ORI_apply_gov_identity = yes
	country_event = { id = ORI_campaign.1 days = 14 }
}

# nazwa, kolor i nazwa frakcji zależnie od rządu (wołane przy każdej zmianie rządu)
# start kraju (dawniej w ORI_focus_1): Komi z ORI_bop.1 nie robi fokusu Oritopia (autor 2026-10-22)
# idee startowe osobno: ORI_ori20 w ORI_focus_1, ORI_komi20 w ORI_bop.1.b
ORI_country_start = {
	if = {
		limit = { NOT = { has_country_flag = ORI_country_started } }
		set_country_flag = ORI_country_started
		set_variable = { ORI_war_decision_level = 0 }
		set_variable = { ORI_progress = 0 }
		set_variable = { ORI_production_bonus = 0 }
	}
}

ORI_apply_gov_identity = {
	# Ori przejmuje władzę po kampanii Komi: fokus Oritopia otwiera jej drzewko
	if = {
		limit = { has_country_flag = ORI_gov_ori NOT = { has_completed_focus = ORI_focus_1 } }
		complete_national_focus = ORI_focus_1
	}
	# różowe drzewko kampanii: nagroda, gdy kandydat przejmuje władzę
	if = {
		limit = { has_country_flag = ORI_pc_ori_ready has_country_flag = ORI_gov_ori }
		clr_country_flag = ORI_pc_ori_ready
		add_political_power = 100
		add_timed_idea = { idea = ORI_pc_ori_programme_idea days = 180 }
	}
	if = {
		limit = { has_country_flag = ORI_pc_komi_ready has_country_flag = ORI_gov_haj }
		clr_country_flag = ORI_pc_komi_ready
		add_political_power = 100
		add_timed_idea = { idea = ORI_pc_komi_shadow_idea days = 180 }
	}
	if = {
		limit = { has_country_flag = ORI_pc_kul_ready has_country_flag = ORI_gov_kul }
		clr_country_flag = ORI_pc_kul_ready
		add_political_power = 100
		add_timed_idea = { idea = ORI_pc_kul_keys_idea days = 180 }
	}
	# MEGA BUFF: duch rządu Komi albo Kulkiena (zdejmowany przy zmianie władzy)
	if = { limit = { has_idea = ORI_komi_mega_mandate NOT = { has_country_flag = ORI_gov_haj } } remove_ideas = ORI_komi_mega_mandate }
	if = { limit = { has_idea = ORI_kul_mega_will NOT = { has_country_flag = ORI_gov_kul } } remove_ideas = ORI_kul_mega_will }
	if = { limit = { has_country_flag = ORI_gov_haj NOT = { has_idea = ORI_komi_mega_mandate } } add_ideas = ORI_komi_mega_mandate }
	if = { limit = { has_country_flag = ORI_gov_kul NOT = { has_idea = ORI_kul_mega_will } } add_ideas = ORI_kul_mega_will }
	if = {
		limit = { has_country_flag = ORI_gov_kul }
		if = {
			limit = { has_idea = ORI_kul_forever_idea }
			set_cosmetic_tag = ORI_KUL_FREE
		}
		else = {
			set_cosmetic_tag = ORI_KUL
		}
		if = {
			limit = { is_faction_leader = yes }
			set_faction_name = ORI_faction_kul
		}
	}
	else_if = {
		limit = { has_country_flag = ORI_gov_haj }
		set_cosmetic_tag = ORI_KOMI
		if = {
			limit = { is_faction_leader = yes }
			set_faction_name = ORI_faction_komi
		}
	}
	else = {
		drop_cosmetic_tag = yes
		if = {
			limit = { is_faction_leader = yes }
			set_faction_name = Anti_Dejvonia_front
		}
	}
}

# frakcję tworzą tylko fokusy (ORI_focus_soj, ORI_komi_soyuz_summit, ORI_kul_league), nazwa zależy od rządu
ORI_create_front = {
	if = {
		limit = { is_in_faction = no }
		if = {
			limit = { has_country_flag = ORI_gov_kul }
			create_faction = ORI_faction_kul
		}
		else_if = {
			limit = { has_country_flag = ORI_gov_haj }
			create_faction = ORI_faction_komi
		}
		else = {
			create_faction = Anti_Dejvonia_front
		}
	}
}

# Białoruś: przesunięcie wpływów (temp ori_bx = ile, z jednej strony do drugiej, nie więcej, niż strona ma)
ORI_bel_shift_bls_to_sov = {
	clamp_temp_variable = { var = ori_bx min = 0 max = global.bls_belarus_influence }
	subtract_from_variable = { global.bls_belarus_influence = ori_bx }
	add_to_variable = { global.sov_belarus_influence = ori_bx }
	BLS_repair_belarus_influence = yes
}
ORI_bel_shift_ori_to_sov = {
	clamp_temp_variable = { var = ori_bx min = 0 max = global.ori_belarus_influence }
	subtract_from_variable = { global.ori_belarus_influence = ori_bx }
	add_to_variable = { global.sov_belarus_influence = ori_bx }
	BLS_repair_belarus_influence = yes
}

# aneksja Zachodniej Białorusi (ORI_belarus.1): panika na wschodzie, ORI traci wpływy na rzecz Mińska i CyberEntropii
ORI_blr_annex_panic = {
	set_country_flag = { flag = ORI_blr_annex_cooldown days = 180 value = 1 }
	custom_effect_tooltip = ORI_blr_annex_cooldown_set_tt
	hidden_effect = {
		set_temp_variable = { ori_bx = 10 }
		clamp_temp_variable = { var = ori_bx min = 0 max = global.ori_belarus_influence }
		subtract_from_variable = { global.ori_belarus_influence = ori_bx }
		divide_temp_variable = { ori_bx = 2 }
		add_to_variable = { global.bls_belarus_influence = ori_bx }
		add_to_variable = { global.sov_belarus_influence = ori_bx }
		BLS_repair_belarus_influence = yes
		if = {
			limit = { country_exists = BLS }
			BLS = { country_event = { id = ORI_blp.1 days = 2 } }
		}
		if = {
			limit = { country_exists = SOV }
			SOV = { country_event = { id = ORI_blp.2 days = 2 } }
		}
	}
}
"""
ONA = HDR + """on_actions = {
	# Kulkien: opozycja wygrywa ulicę -> ostrzeżenie, potem powrót do wyborów
	on_monthly_ORI = {
		effect = {
			if = {
				limit = {
					has_country_flag = ORI_gov_kul
					has_power_balance = { id = ORI_kul_balance }
				}
				if = {
					limit = { power_balance_value = { id = ORI_kul_balance value < -0.9 } }
					country_event = ORI_kul.20
				}
				else_if = {
					limit = {
						power_balance_value = { id = ORI_kul_balance value < -0.6 }
						NOT = { has_country_flag = ORI_kul_warned }
					}
					set_country_flag = { flag = ORI_kul_warned days = 365 value = 1 }
					country_event = ORI_kul.21
				}
			}
		}
	}
}
"""
BOP = HDR + """# Kulkien: lewo = opozycja (Ori i Komi razem), prawo = Duch Podlasia
# aktywne tylko za rządów Kulkiena (ORI_kul_take_power), opozycja stale ciągnie w lewo
ORI_kul_balance = {
	initial_value = 0
	left_side = ORI_kul_opposition_side
	right_side = ORI_kul_podlasie_side
	decision_category = ORI_kul_cat

	range = {
		id = ORI_kul_centre
		min = -0.2
		max = 0.2
		modifier = {
			political_power_factor = -0.05
		}
	}
	side = {
		id = ORI_kul_opposition_side
		icon = GFX_PRC_bop_left_side
		range = {
			id = ORI_kul_opp_lean
			min = -0.6
			max = -0.2
			modifier = {
				stability_factor = -0.10
				political_power_factor = -0.10
			}
		}
		range = {
			id = ORI_kul_opp_full
			min = -1
			max = -0.6
			modifier = {
				stability_factor = -0.20
				political_power_factor = -0.20
				war_support_factor = -0.10
			}
		}
	}
	side = {
		id = ORI_kul_podlasie_side
		icon = GFX_PRC_bop_right_side
		range = {
			id = ORI_kul_pod_lean
			min = 0.2
			max = 0.6
			modifier = {
				stability_factor = 0.10
				war_support_factor = 0.05
			}
		}
		range = {
			id = ORI_kul_pod_full
			min = 0.6
			max = 1
			modifier = {
				stability_factor = 0.15
				war_support_factor = 0.10
				recruitable_population_factor = 0.05
			}
		}
	}
}
"""
MODS = HDR + """# dryf BoP Kulkiena (add_power_balance_modifier)
ORI_kul_opposition_plots = {
	power_balance_daily = -0.0015
}
ORI_kul_opposition_divided = {
	power_balance_daily = 0.0006
}
ORI_kul_opposition_weakened = {
	power_balance_daily = -0.0006
}
"""
for rel, txt in [('common/scripted_triggers/ORI_paths_triggers.txt', TRIG), ('common/scripted_effects/ORI_paths_effects.txt', EFF + BUDGET_EFF),
                 ('common/on_actions/ORI_paths_on_actions.txt', ONA), ('common/bop/ORI_kul.txt', BOP),
                 ('common/modifiers/ORI_paths_modifiers.txt', MODS)]:
    os.makedirs(os.path.dirname(f'{MOD}/{rel}'), exist_ok=True)
    write_script(f'{MOD}/{rel}', txt)

# =====================================================================
# 05_ORI.txt: przesunięcia, blokady, komentowanie starych gałęzi, wstawka
# =====================================================================
# strefy (autor 2026-10-22, przerobka ori focus tree.png): zielone Ori x 0-20, ogólne x 23-33 (góra), fioletowe Komi x 37-60, białe Kulkien x 65-84,
# żółte (y 13-17) Sejmik (gen_parties.py) i radykałowie, różowe (y 11-14) kampania, czerwone (y 12-17) front, ADF, wojsko, wojna z DEJ
SHIFT = {'ORI_fd_': (65, -1), 'ORI_mil_': (41, 1)}  # ORI_red_ wróciło na górę (autor 2026-10-22)
for d in FO.F:
    for pre, (dx, dy) in SHIFT.items():
        if d['id'].startswith(pre):
            d['x'] += dx
            d['y'] += dy
MOVES = {
    # pomarańczowe (Ori) x -3
    'ORI_focus_1': (9, 1), 'ORI_focus_2': (8, 2), 'ORI_focus_3': (8, 3), 'ORI_focus_4': (8, 4), 'ORI_focus_soj': (8, 5),
    'ORI_focus_26': (10, 2), 'ORI_focus_27': (10, 3), 'ORI_focus_28': (10, 4), 'ORI_focus_29': (10, 6),
    'ORI_focus_30': (12, 3), 'ORI_focus_31': (12, 4), 'ORI_focus_32': (12, 5),
    'ORI_focus_44': (9, 7), 'ORI_focus_45': (11, 7), 'ORI_focus_46': (10, 8), 'ORI_focus_47': (12, 8),
    'ORI_focus_48': (9, 9), 'ORI_focus_49': (8, 8), 'ORI_focus_50': (11, 9), 'ORI_focus_51': (10, 10),
    # białe (prywatna historia Ori) x +1
    'ORI_server_room_focus': (2, 1), 'ORI_babcia_protocols_focus': (1, 2), 'ORI_starobojary_gardens': (3, 2),
    'ORI_wild_card_doctrine': (0, 3), 'ORI_taco_diplomacy': (2, 3), 'ORI_herbal_question': (4, 3),
    'ORI_stand_proud': (1, 4), 'ORI_backup_the_backups': (3, 4), 'ORI_fox_the_admin': (1, 5), 'ORI_whiteslop_server': (3, 5),
    'ORI_fl_studio_anthem': (0, 6), 'ORI_krupniki_never_again': (2, 6), 'ORI_whitestock_for_all': (4, 6),
    # fioletowe (sklep) i niebieskie (bezdomni) x -2
    'ORI_focus_33': (18, 5), 'ORI_focus_34': (17, 6), 'ORI_focus_35': (19, 6), 'ORI_focus_36': (20, 7), 'ORI_focus_37': (16, 7),
    'ORI_focus_38': (18, 7), 'ORI_focus_39': (18, 8),
    'ORI_focus_40': (18, 1), 'ORI_focus_41': (17, 2), 'ORI_focus_42': (18, 3), 'ORI_focus_43': (19, 2),
    # wojna z DEJ: czerwona strefa obok wojska (2026-10-22, było x 24-30, y 11-14)
    'ORI_focus_52': (83, 12), 'ORI_focus_53': (87, 12), 'ORI_focus_54': (88, 13), 'ORI_focus_55': (86, 13), 'ORI_focus_56': (82, 13),
    'ORI_focus_57': (84, 13), 'ORI_focus_58': (85, 14),
    'ORI_counter_operation_lipowa': (83, 15), 'ORI_counter_every_bus': (85, 15), 'ORI_counter_road_to_olecko': (87, 15),
    # radykalna ścieżka po przegranych wyborach: żółta strefa (było y 11-13)
    'ORI_rad_we_count_again': (18, 13), 'ORI_rad_admin_override': (17, 14), 'ORI_rad_grand_coalition': (19, 14), 'ORI_rad_restore_elections': (17, 15),
    # ogólne drzewko (dawne czerwone): na górze między Ori i Komi (autor 2026-10-22, przez chwilę było w żółtej strefie)
    'ORI_focus_8': (25, 1), 'ORI_focus_7': (27, 1), 'ORI_focus_6': (29, 1), 'ORI_focus_5': (31, 1),
    'ORI_focus_11': (26, 2), 'ORI_focus_10': (28, 2), 'ORI_focus_9': (30, 2),
    'ORI_focus_15': (25, 3), 'ORI_focus_14': (27, 3), 'ORI_focus_13': (29, 3), 'ORI_focus_12': (31, 3),
    'ORI_focus_16': (28, 4), 'ORI_focus_17': (28, 5), 'ORI_focus_20': (26, 6), 'ORI_focus_19': (28, 6), 'ORI_focus_18': (30, 6),
    'ORI_focus_21': (25, 7), 'ORI_focus_22': (27, 7), 'ORI_focus_23': (29, 7), 'ORI_focus_24': (31, 7), 'ORI_focus_25': (28, 8),
}
# tylko dla Ori: pomarańczowe, białe, fioletowe
ORI_ONLY = [k for k in MOVES if k.startswith('ORI_focus_') and k not in ('ORI_focus_1',) and
            int(re.sub(r'\D', '', k) or 0) in (2, 3, 4, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 44, 45, 46, 47, 48, 49, 50, 51)]
ORI_ONLY += ['ORI_focus_soj', 'ORI_server_room_focus', 'ORI_babcia_protocols_focus', 'ORI_starobojary_gardens', 'ORI_wild_card_doctrine',
             'ORI_taco_diplomacy', 'ORI_herbal_question', 'ORI_stand_proud', 'ORI_backup_the_backups', 'ORI_fox_the_admin',
             'ORI_whiteslop_server', 'ORI_fl_studio_anthem', 'ORI_krupniki_never_again', 'ORI_whitestock_for_all']
COMMENT = {
    'stare brązowe drzewko frontu, zastąpione przez ORI_fd_* (gen_ori.py, 2026-10-20)':
        ['ORI_front_manifesto', 'ORI_call_maksymilian', 'ORI_text_astra_twice', 'ORI_letter_to_aurelistan', 'ORI_slop_question',
         'ORI_front_war_council', 'ORI_oritopka_chat', 'ORI_razem_together', 'ORI_three_arrows', 'ORI_pps_old_guard', 'ORI_palikot_movement'],
    'testowe drzewko uni, zastąpione przez ogólne ORI_mil_* (gen_ori.py, 2026-10-20)': ['ORI_focus_uni1', 'ORI_focus_uni2', 'ORI_focus_uni3'],
    'fokusy Komi przeniesione do drzewka Komi w gen_ori.py (te same id, 2026-10-20)':
        ['ORI_haj_tram_line_one', 'ORI_haj_night_buses', 'ORI_haj_governance_by_tweet', 'ORI_haj_minsk_express'],
}

path = f'{MOD}/common/national_focus/05_ORI.txt'
raw = open(path, encoding='utf-8', newline='').read()
crlf = '\r\n' in raw
t = raw.replace('\r\n', '\n')


def blocks(t):
    out = {}
    for m in re.finditer(r'\n\tfocus = \{', t):
        s = m.start() + 1
        d, j = 0, m.end() - 1
        while True:
            c = t[j]
            if c == '{':
                d += 1
            elif c == '}':
                d -= 1
                if d == 0:
                    break
            j += 1
        b = t[s:j + 1]
        fid = re.search(r'\n\t\tid = (\w+)', b).group(1)
        out[fid] = (s, j + 1)
    return out


def edit(t, fid, fn):
    s, e = blocks(t)[fid]
    return t[:s] + fn(t[s:e]) + t[e:]


for fid, (x, y) in MOVES.items():
    def mv(b, x=x, y=y):
        b = re.sub(r'\n\t\tx = -?\d+', f'\n\t\tx = {x}', b, count=1)
        return re.sub(r'\n\t\ty = -?\d+', f'\n\t\ty = {y}', b, count=1)
    t = edit(t, fid, mv)

for fid in ORI_ONLY:
    def gate(b):
        # 2026-10-22: ORI_ori_tree_open (kampania Komi przed wyborami nie robi drzewka Ori)
        b = b.replace('ORI_ori_in_charge = yes # tylko Ori (rework 2026-10-20)', 'ORI_ori_tree_open = yes # tylko Ori (rework 2026-10-20)')
        b = b.replace('ORI_ori_in_charge = yes } # tylko Ori (rework 2026-10-20)', 'ORI_ori_tree_open = yes } # tylko Ori (rework 2026-10-20)')
        if 'ORI_ori_tree_open' in b or 'ORI_ori_in_charge' in b:
            return b
        if '\n\t\tavailable = {' in b:
            return b.replace('\n\t\tavailable = {', '\n\t\tavailable = {\n\t\t\tORI_ori_tree_open = yes # tylko Ori (rework 2026-10-20)', 1)
        return re.sub(r'(\n\t\tcost = [^\n]*)', r'\1\n\t\tavailable = { ORI_ori_tree_open = yes } # tylko Ori (rework 2026-10-20)', b, count=1)
    t = edit(t, fid, gate)

# bezdomni Ori: widoczni, gdy nie rządzi Komi ani Kulkien
t = edit(t, 'ORI_focus_40', lambda b: b if 'allow_branch' in b else
         b.replace('\n\t\tavailable = {', '\n\t\tallow_branch = { ORI_ori_in_charge = yes } # wersja Ori, Komi i Kulkien mają swoje (gen_ori.py)\n\t\tavailable = {', 1))
# czerwone: każdy może robić obie strony, kosztem jest BoP
for fid in ('ORI_focus_6', 'ORI_focus_7'):
    t = edit(t, fid, lambda b: re.sub(r'\n\t\tavailable = \{\s*has_country_flag = (choosed_\w+)\s*\}',
                                      r'\n\t\t#available = { has_country_flag = \1 } # wyłączone: czerwone drzewko jest dla każdego, płaci się przesunięciem BoP', b))
# różowe: dla każdego lidera
for fid in ('ORI_focus_52', 'ORI_focus_53'):
    t = edit(t, fid, lambda b: b.replace('has_completed_focus = ORI_focus_51\n',
                                         'ORI_pink_unlocked = yes # było has_completed_focus = ORI_focus_51 (tylko Ori)\n', 1))

for note, ids in COMMENT.items():
    for fid in ids:
        bl = blocks(t)
        if fid not in bl:
            continue
        s, e = bl[fid]
        com = '\n'.join('#' + l for l in t[s:e].split('\n'))
        t = t[:s] + f'\t# wyłączone: {note}\n' + com + t[e:]

BEGIN, END = '\t# >>> gen_ori.py (nie edytuj ręcznie)\n', '\t# <<< gen_ori.py\n'
gen = BEGIN + '\n' + FO.text() + '\n\n\t# bezdomni: wersje Komi i Kulkiena w tym samym miejscu co wersja Ori\n' + OV.text() + '\n' + END
if BEGIN in t:
    a = t.index(BEGIN)
    b = t.index(END) + len(END)
    t = t[:a] + gen + t[b:]
else:
    k = t.rstrip().rfind('}')
    t = t[:k] + gen + t[k:]

# kontrola układu: wszystkie ręczne i generowane fokusy razem
pos = {}
for fid, (s, e) in blocks(t).items():
    b = t[s:e]
    if 'relative_position_id' in b:
        continue
    x = int(re.search(r'\n\t\tx = (-?\d+)', b).group(1))
    y = int(re.search(r'\n\t\ty = (-?\d+)', b).group(1))
    pos.setdefault((x, y), []).append(fid)
ovl = {d['id'] for d in OV.F}
for k, v in sorted(pos.items(), key=lambda kv: (kv[0][1], kv[0][0])):
    rest = [i for i in v if i not in ovl]
    if len(rest) > 1:
        print('KOLIZJA', k, v)
rows = {}
for (x, y), v in pos.items():
    rows.setdefault(y, []).append((x, v[0]))
for y, r in rows.items():
    r.sort()
    for (x1, a), (x2, b) in zip(r, r[1:]):
        if 0 < x2 - x1 < 2:
            print('UWAGA za blisko:', a, b, 'y =', y)
allids = set(blocks(t)) | {'ADF_charter'}
for d in FO.F + OV.F:
    for g in d['pre']:
        for q in g:
            assert q in allids, ('brak prereq', d['id'], q)

if crlf:
    t = t.replace('\n', '\r\n')
open(path, 'w', encoding='utf-8', newline='').write(t)
print('fokusy gen:', len(FO.F) + len(OV.F), 'idee:', len(ID.I), 'eventy:', len(EV.E), 'loc:', len(loc.rows))
