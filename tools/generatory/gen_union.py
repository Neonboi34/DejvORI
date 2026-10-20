# Unia Bartka Lina: wspólne drzewko członków, spójność i rozpad, mapa statusu w decyzjach
# użycie: python -I gen_union.py "<folder moda>"
import sys, os, re, glob, csv, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdxgen import *
from PIL import Image, ImageDraw

MOD = sys.argv[1]
gfx = Gfx(MOD)
loc = Loc()
FO = Focuses(gfx, loc)
f = FO.f
EV = Events(gfx, loc)
DE = Decisions(gfx, loc)
ID = Ideas(gfx, loc)

MEMBERS = ['BEL', 'EUR', 'SIL', 'DNZ', 'SLO', 'ENG', 'FRA', 'SPR', 'DEN', 'NOR', 'FIN', 'HOL', 'SWI', 'SWE', 'ITA', 'AUS', 'CZE', 'YUG', 'ROM', 'HUN', 'GRE']
# członkowie ze startu: każdy z Europa_union w historii (nowi trafiają na koniec listy)
HIST = []
for fn in sorted(glob.glob(MOD + '/history/countries/*.txt')):
    if re.search(r'\bEuropa_union\b', re.sub(r'#[^\n]*', '', open(fn, encoding='utf-8-sig', errors='ignore').read())):
        HIST.append(os.path.basename(fn)[:3])
for t in HIST:
    if t not in MEMBERS:
        print('nowy czlonek z historii:', t)
        MEMBERS.append(t)
for t in MEMBERS:
    if t not in HIST:
        print('UWAGA: w MEMBERS, ale bez Europa_union w historii:', t)
IDEOS = ('democratic', 'fascism', 'communism', 'neutrality')
START_STAB = {'BEL': 75, 'EUR': 45, 'SIL': 55, 'DNZ': 55, 'ENG': 50, 'FRA': 55, 'ITA': 50, 'HUN': 40, 'ROM': 50, 'YUG': 40, 'GRE': 50}

# ---------- wspólne drzewko ----------
def cohesion(n):
    return f'custom_effect_tooltip = UNION_cohesion_{"plus" if n > 0 else "minus"}_{abs(n)}_tt\nhidden_effect = {{\n\tadd_to_variable = {{ global.union_cohesion = {n} }}\n\tclamp_variable = {{ var = global.union_cohesion min = 0 max = 100 }}\n}}'


def ustab(n):
    return f'custom_effect_tooltip = UNION_stab_{"plus" if n > 0 else "minus"}_{abs(n)}_tt\nhidden_effect = {{\n\tadd_to_variable = {{ union_stability = {n} }}\n\tclamp_variable = {{ var = union_stability min = 0 max = 100 }}\n}}'


f('UNI_root', 'GFX_focus_generic_the_council_of_europe', 4, 0, cost=3,
  extra='offset = {\n\tx = 26\n\ty = 0\n\ttrigger = { original_tag = EUR }\n}\noffset = {\n\tx = 14\n\ty = 0\n\ttrigger = { original_tag = SIL }\n}',
  reward=cohesion(2) + '\n' + ustab(10) + '\nadd_political_power = 25',
  ai='base = 50', name='A Member of the Union',
  desc='[ROOT.GetNameDefCap] is a proud member of the Union of Bartek Lin, which means flags with yellow stars, very long meetings in Brussels and a growing feeling that the whole thing is held together with duct tape and optimism.')
for d in [
    ('UNI_liaison', 'GFX_focus_generic_diplomatic_treaty', -2, 1, [['UNI_root']], (), cohesion(2) + '\n' + ustab(5) + '\nadd_political_power = 40', 'Brussels Liaison Office', 'A new office in Brussels with three diplomats, one coffee machine and a direct line to Bartek Lin. The line is always busy.'),
    ('UNI_eurobonds', 'GFX_focus_generic_stockpile_currency', 0, 1, [['UNI_root']], (), 'add_offsite_building = { type = industrial_complex level = 1 }\n' + cohesion(1), 'Eurobonds', 'Everyone borrows together, everyone pays back together. In theory. In practice the north pays and the south explains.'),
    ('UNI_defence', 'GFX_focus_generic_combined_arms', 2, 1, [['UNI_root']], (), 'army_experience = 15\nadd_tech_bonus = { name = UNI_defence bonus = 0.5 uses = 1 category = infantry_weapons }', 'Joint Defence Initiative', 'Twenty armies, twenty rifles, twenty kinds of ammunition. The first joint exercise ended when nobody could agree which language to shout orders in.'),
    ('UNI_open_borders', 'GFX_focus_generic_democratic_europe', -3, 2, [['UNI_liaison']], ('UNI_close_borders',), cohesion(4) + '\nadd_stability = -0.03', 'Keep the Borders Open', 'Schengen survives another crisis. Trucks, tourists and refugees cross freely, and the nationalists scream about it on every channel.'),
    ('UNI_close_borders', 'GFX_goal_fortify_the_westwall', -1, 2, [['UNI_liaison']], ('UNI_open_borders',), cohesion(-5) + '\nadd_stability = 0.05', 'Close the Borders', 'Border posts are back, with fresh paint and very bored guards. The people feel safer. Brussels feels betrayed.'),
    ('UNI_trust_bartek', 'GFX_focus_generic_conference', 1, 2, [['UNI_eurobonds', 'UNI_defence']], ('UNI_sovereignty',), cohesion(5) + '\nset_country_flag = UNION_federalist', 'Trust Bartek Lin', 'Bartek Lin is trying to keep the peace while the world burns and his own Union cracks. [ROOT.GetLeader] decides to stand by him, publicly and loudly.'),
    ('UNI_sovereignty', 'GFX_focus_generic_crush_capitalism', 3, 2, [['UNI_eurobonds', 'UNI_defence']], ('UNI_trust_bartek',), cohesion(-5) + '\nset_country_flag = UNION_sovereigntist\nadd_war_support = 0.05', 'National Sovereignty First', 'The Union is fine, as long as it does not tell us what to do. Which it does. Constantly. [ROOT.GetLeader] has started to ask why we are here at all.'),
    ('UNI_federalists', 'GFX_focus_BEL_the_european_crusade', 0, 3, [['UNI_trust_bartek']], (), ustab(15) + '\n' + cohesion(3), 'The Federalist Movement', 'Young people with blue flags march through the capital demanding a European army, a European budget and a European football team that finally wins something.'),
    ('UNI_missions', 'GFX_focus_ETH_peacekeeping_forces', 2, 3, [['UNI_trust_bartek', 'UNI_sovereignty']], (), 'set_rule = { can_send_volunteers = yes }\nadd_ideas = UNI_missions_abroad', 'Missions Abroad', 'The Union fights for democracy far away from home, mostly because it is easier than fighting for it at home.'),
    ('UNI_exit_drafts', 'GFX_focus_generic_conspiracy', 4, 3, [['UNI_sovereignty']], (), 'set_country_flag = UNION_exit_drafted\n' + ustab(-15), 'Exit Referendum Drafts', 'Somewhere in a government drawer lies a draft of a referendum question. Nobody admits to writing it. Everybody has read it.'),
    ('UNI_army_pledge', 'GFX_focus_generic_army_doctrines_2', 1, 4, [['UNI_federalists'], ['UNI_missions']], (), cohesion(5) + '\narmy_experience = 25\nadd_ideas = UNI_european_army_pledge', 'The European Army Pledge', 'We pledge our divisions to a common European army, which does not exist yet. Bartek Lin came to the signing ceremony in his purple jacket, which is how everyone knows he is very happy.'),
    ('UNI_own_way', 'GFX_focus_generic_self_management', 4, 4, [['UNI_exit_drafts']], (), 'add_political_power = 100\nadd_stability = 0.05\n' + cohesion(-3), 'Our Own Way', 'Whatever happens to the Union, [ROOT.GetNameDef] will survive it. Plans for the day after Brussels are ready.'),
]:
    fid, icon, x, y, pre, mx, rew, nm, ds = d
    exit_side = fid in ('UNI_sovereignty', 'UNI_exit_drafts', 'UNI_own_way', 'UNI_close_borders')
    a = 'base = 20' if not exit_side else 'base = 8'
    # reguła gry AI Unii (gen_ai_rules.py): rozpad albo federalizacja
    if exit_side:
        a += '\nmodifier = { factor = 10 DV_ai_union_collapse = yes }\nmodifier = { factor = 0 DV_ai_union_federal = yes }'
    elif fid in ('UNI_trust_bartek', 'UNI_federalists', 'UNI_army_pledge', 'UNI_open_borders'):
        a += '\nmodifier = { factor = 0 DV_ai_union_collapse = yes }\nmodifier = { factor = 5 DV_ai_union_federal = yes }'
    f(fid, icon, x, y, pre=pre, mx=list(mx), rel='UNI_root', reward=rew, cost=5, ai=a, name=nm, desc=ds)

ID.idea('UNI_missions_abroad', 'generic_volunteer_expedition_bonus', 'send_volunteer_size = 2\nexperience_gain_army_factor = 0.05', 'Missions Abroad', 'Fighting for democracy, preferably far away.')
ID.idea('UNI_european_army_pledge', 'generic_army_war_college', 'army_org_factor = 0.05\nconscription_factor = 0.05', 'European Army Pledge', 'Our divisions belong to a European army that does not exist yet.')

# ---------- rozbudowa drzewka (2026-10-20): wspólna sieć, Eurowizja, ćwiczenia, federacja albo plan B ----------
COL, FED = 'DV_ai_union_collapse = yes', 'DV_ai_union_federal = yes'
AI_FED = 'base = 20\nmodifier = { factor = 0 ' + COL + ' }\nmodifier = { factor = 5 ' + FED + ' }'
AI_EXIT = 'base = 8\nmodifier = { factor = 10 ' + COL + ' }\nmodifier = { factor = 0 ' + FED + ' }'
for d in [
    ('UNI_common_grid', 'GFX_focus_generic_industrial_experts', -2, 5, [['UNI_army_pledge', 'UNI_open_borders']], (), AI_FED,
     'add_offsite_building = { type = industrial_complex level = 1 }\n' + cohesion(3), 'The Common Energy Grid',
     'Every member plugs into one European grid. When the wind stops in the north, the sun shines in the south. When both stop, everyone blames Brussels.'),
    ('UNI_eurovision', 'GFX_goal_generic_propaganda', 0, 5, [['UNI_army_pledge']], (), AI_FED,
     'add_stability = 0.03\n' + cohesion(2), 'Eurovision Diplomacy',
     'The Union decides that the Eurovision Song Contest is now an official diplomatic event. [ROOT.GetNameDefCap] sends a song about unity. It finishes fourteenth, which the government calls a strategic success.'),
    ('UNI_euro_exercise', 'GFX_focus_generic_military_mission', 2, 5, [['UNI_missions']], (), 'base = 20',
     'army_experience = 20\nadd_ideas = UNI_euro_exercise_idea', 'Operation Common Ground',
     'The biggest joint exercise in the history of the Union. Twenty armies, one map, and a very long argument about whose turn it is to cook.'),
    ('UNI_own_currency', 'GFX_goal_generic_trade', 4, 5, [['UNI_own_way']], (), AI_EXIT,
     'add_political_power = 75\nadd_stability = 0.03\n' + cohesion(-4), 'Print Our Own Money Again',
     'The old national banknotes come out of the vault. They smell of dust and nostalgia. The central bank promises they will be worth something, eventually.'),
    ('UNI_brussels_bunker', 'GFX_goal_fortify_the_westwall', -1, 6, [['UNI_common_grid'], ['UNI_eurovision']], (), AI_FED,
     cohesion(5) + '\n' + ustab(10), 'The Brussels Bunker',
     'Bartek Lin opens a new bunker under Brussels, "in case the Union needs a safe place to keep meeting". It has a conference room, a coffee machine and enough supplies for a very long summit.'),
    ('UNI_border_referendum', 'GFX_focus_generic_self_management', 4, 6, [['UNI_own_currency']], (), AI_EXIT,
     'add_war_support = 0.05\n' + ustab(-20), 'The Border Referendum',
     'Should the borders be ours again? The question is on every ballot and every talk show. The answer is not legally binding, which nobody believes.'),
    ('UNI_federation_draft', 'GFX_goal_generic_major_alliance', 0, 7, [['UNI_brussels_bunker'], ['UNI_euro_exercise']], ('UNI_last_one_out',), AI_FED,
     cohesion(10) + '\n' + ustab(15) + '\nadd_ideas = UNI_federal_spirit', 'The Federation Draft',
     '[ROOT.GetLeader] signs the draft of a European Federation. It is three hundred pages long, translated into twenty languages and contradicts itself in eleven of them. It is the most beautiful thing Bartek Lin has ever seen.'),
    ('UNI_last_one_out', 'GFX_focus_generic_coffee', 4, 7, [['UNI_border_referendum']], ('UNI_federation_draft',), AI_EXIT,
     'set_country_flag = UNION_exit_drafted\nadd_ideas = UNI_plan_b\n' + ustab(-30), 'Last One Out Turns Off the Lights',
     'Plan B is ready: new embassies, new trade deals, a new flag in a drawer. Whatever happens to the Union, [ROOT.GetNameDef] will not be the one left in the room when the lights go out.'),
]:
    fid, icon, x, y, pre, mx, a, rew, nm, ds = d
    f(fid, icon, x, y, pre=pre, mx=list(mx), rel='UNI_root', reward=rew, cost=5, ai=a, name=nm, desc=ds)

ID.idea('UNI_euro_exercise_idea', 'generic_army_war_college', 'army_org_factor = 0.03\nexperience_gain_army_factor = 0.05', 'Operation Common Ground', 'Twenty armies, one map, one very long argument about lunch.')
ID.idea('UNI_federal_spirit', 'generic_morale_bonus' if 'GFX_idea_generic_morale_bonus' in gfx.idea else 'generic_army_war_college', 'stability_factor = 0.05\npolitical_power_factor = 0.05\nproduction_speed_buildings_factor = 0.05', 'The Federal Spirit', 'Three hundred pages, twenty languages, one dream.')
ID.idea('UNI_plan_b', 'generic_fortify_the_borders' if 'GFX_idea_generic_fortify_the_borders' in gfx.idea else 'generic_army_war_college', 'war_support_factor = 0.05\nstability_factor = 0.03', 'Plan B', 'A new flag in a drawer, just in case.')

# ---------- decyzje ----------
DE.cat('UNION_category', 'The Union of Bartek Lin', 'Union cohesion: [?global.union_cohesion|0]/100. Our standing in the Union: [?union_stability|0]/100.' + NL + 'Bartek Lin tries to keep the peace, but internal instability and the crisis in the world are slowly tearing the alliance apart.',
       'icon = GFX_decision_category_generic_political_actions\nscripted_gui = union_map_gui\nvisible_when_empty = yes\nvisible = { has_idea = Europa_union }')
DE.d('UNION_category', 'UNION_support', 'Support the Union', f'''visible = {{ NOT = {{ original_tag = BEL }} }}
cost = 30
days_re_enable = 60
complete_effect = {{
	{cohesion(4).replace(chr(10), chr(10) + chr(9))}
	custom_effect_tooltip = UNION_help_random_tt
	hidden_effect = {{
		random_other_country = {{
			limit = {{ has_idea = Europa_union }}
			add_to_variable = {{ union_stability = 10 }}
			clamp_variable = {{ var = union_stability min = 0 max = 100 }}
		}}
	}}
	set_country_flag = {{ flag = UNION_supporter days = 180 }}
}}
ai_will_do = {{
	base = 5
	modifier = {{ factor = 0 has_country_flag = UNION_sovereigntist }}
	modifier = {{ factor = 0 DV_ai_union_collapse = yes }}
	modifier = {{ factor = 3 DV_ai_union_federal = yes }}
}}''', desc='Send money, diplomats and speeches to wherever the Union is cracking.', icon='GFX_decision_generic_political_discourse')
DE.d('UNION_category', 'UNION_sabotage', 'Sabotage the Union', f'''visible = {{ NOT = {{ original_tag = BEL }} }}
cost = 30
days_re_enable = 60
complete_effect = {{
	{cohesion(-6).replace(chr(10), chr(10) + chr(9))}
	custom_effect_tooltip = UNION_hurt_random_tt
	hidden_effect = {{
		random_other_country = {{
			limit = {{ has_idea = Europa_union }}
			add_to_variable = {{ union_stability = -15 }}
			clamp_variable = {{ var = union_stability min = 0 max = 100 }}
		}}
	}}
	add_political_power = 50
	set_country_flag = {{ flag = UNION_saboteur days = 180 }}
}}
ai_will_do = {{
	base = 0
	modifier = {{ add = 4 has_country_flag = UNION_sovereigntist }}
	modifier = {{ add = 6 DV_ai_union_collapse = yes }}
	modifier = {{ factor = 0 DV_ai_union_federal = yes }}
}}''', desc='Leak documents, veto budgets and quietly fund the loudest eurosceptics in a neighbouring country.', icon='GFX_decision_generic_wreckers' if 'GFX_decision_generic_wreckers' in gfx.decision else 'GFX_decision_generic_political_discourse')
DE.d('UNION_category', 'UNION_leave', 'Leave the Union', '''visible = {
	NOT = { original_tag = BEL }
	has_country_flag = UNION_exit_drafted
}
available = {
	custom_trigger_tooltip = {
		tooltip = UNION_tt_low_cohesion
		check_variable = { global.union_cohesion < 40 }
	}
	# bez wyjścia w trakcie wojny (ROM i YUG wychodziły w wojnie domowej), może się kiedyś przydać do mechanik
	has_war = no
}
cost = 100
fire_only_once = yes
complete_effect = {
	country_event = { id = union.2 }
}
ai_will_do = {
	base = 10
	modifier = { factor = 5 DV_ai_union_collapse = yes }
	modifier = { factor = 0 DV_ai_union_federal = yes }
}''', desc='When the Union is weak enough, the referendum from the drawer can finally see daylight.', icon='GFX_decision_generic_independence')
DE.d('UNION_category', 'UNION_summit', 'Emergency Summit in Brussels', f'''visible = {{ original_tag = BEL }}
cost = 60
days_re_enable = 90
complete_effect = {{
	{cohesion(8).replace(chr(10), chr(10) + chr(9))}
}}
ai_will_do = {{
	base = 10
	modifier = {{ factor = 3 check_variable = {{ global.union_cohesion < 50 }} }}
}}''', desc='Bartek Lin calls everyone to Brussels for another all-night summit. Nobody sleeps, everyone signs something.', icon='GFX_decision_generic_political_address' if 'GFX_decision_generic_political_address' in gfx.decision else 'GFX_decision_generic_political_discourse')
for m in MEMBERS:
    if m == 'BEL':
        continue
    DE.d('UNION_category', f'UNION_fund_{m}', f'Stabilisation Fund: [{m}.GetName]', f'''highlight_states = {{
	highlight_states_trigger = {{ is_owned_by = {m} }}
}}
visible = {{
	original_tag = BEL
	country_exists = {m}
	{m} = {{
		has_idea = Europa_union
		check_variable = {{ union_stability < 50 }}
	}}
}}
cost = 40
days_re_enable = 120
complete_effect = {{
	custom_effect_tooltip = UNION_fund_tt
	{m} = {{
		add_to_variable = {{ union_stability = 20 }}
		clamp_variable = {{ var = union_stability min = 0 max = 100 }}
		add_stability = 0.03
	}}
}}
ai_will_do = {{ base = 8 }}''', icon='GFX_decision_generic_fundraising' if 'GFX_decision_generic_fundraising' in gfx.decision else 'GFX_decision_generic_political_discourse')

# ---------- debug (gracz BHU, jak reszta debugów w zz_debug_categories.txt) ----------
DE.cat('UNION_debug_category', 'Debug: Union of Bartek Lin', 'Test decisions for the Union. Cohesion: [?global.union_cohesion|0]/100. Focus tree check writes to game.log.',
       'icon = GFX_decision_category_generic_political_actions\nallowed = { tag = BHU }\nvisible = { is_ai = no }')
DE.d('UNION_debug_category', 'UNION_debug_random_leave', 'Debug: Random Member Leaves', '''available = { any_country = { has_idea = Europa_union NOT = { original_tag = BEL } } }
complete_effect = {
	random_country = {
		limit = { has_idea = Europa_union NOT = { original_tag = BEL } }
		country_event = { id = union.2 }
	}
}
ai_will_do = { base = 0 }''', icon='GFX_decision_generic_independence')
DE.d('UNION_debug_category', 'UNION_debug_cohesion_down', 'Debug: Union Cohesion -25', '''complete_effect = {
	add_to_variable = { global.union_cohesion = -25 }
	clamp_variable = { var = global.union_cohesion min = 0 max = 100 }
}
ai_will_do = { base = 0 }''')
DE.d('UNION_debug_category', 'UNION_debug_collapse', 'Debug: Collapse the Union Now', '''available = {
	country_exists = BEL
	NOT = { has_global_flag = UNION_collapsed }
}
complete_effect = {
	set_variable = { global.union_cohesion = 0 }
	BEL = { UNION_monthly_tick = yes }
}
ai_will_do = { base = 0 }''', icon='GFX_decision_generic_independence')
DE.d('UNION_debug_category', 'UNION_debug_check_trees', 'Debug: Check Union Focus Trees', '''complete_effect = {
	every_country = {
		limit = { OR = { has_idea = Europa_union has_country_flag = UNION_left } }
		if = {
			limit = { has_focus_tree = generic_focus }
			log = "UNION DEBUG BLAD: [This.GetTag] ma generic_focus zamiast drzewka Unii"
		}
		else_if = {
			limit = { has_focus_tree = union_member_tree }
			log = "UNION DEBUG ok: [This.GetTag] union_member_tree"
		}
		else = {
			log = "UNION DEBUG ok: [This.GetTag] wlasne drzewko"
		}
	}
}
ai_will_do = { base = 0 }''')
for m in MEMBERS:
    if m == 'BEL':
        continue
    DE.d('UNION_debug_category', f'UNION_debug_leave_{m}', f'Debug: [{m}.GetName] Leaves', f'''highlight_states = {{
	highlight_states_trigger = {{ is_owned_by = {m} }}
}}
visible = {{
	country_exists = {m}
	{m} = {{ has_idea = Europa_union }}
}}
complete_effect = {{
	{m} = {{ country_event = {{ id = union.2 }} }}
}}
ai_will_do = {{ base = 0 }}''', icon='GFX_decision_generic_independence')

# ---------- eventy ----------
EV.namespace('union')
EV.ev('union.1', 'The Union Is Cracking', 'The cohesion of the Union of Bartek Lin has fallen to dangerous levels. Summits end without agreement, members veto each other for fun and the word exit is spoken out loud in several capitals. Bartek Lin gives a speech about unity, something about stars that never fall alone. Half of the audience is on their phones, the other half is still trying to translate it.', [('Uh oh', '')], kind='news_event', pic='GFX_news_event_dv_union_1')
EV.ev('union.2', '[ROOT.GetNameDefCap] Leaves the Union', '[ROOT.GetNameDefCap] has had enough. The yellow stars come down from public buildings, the ambassador in Brussels packs his coffee machine, and the government declares a new era of independence. Bartek Lin reportedly said "it is not that serious" and went digging in the basement of the Berlaymont.', [('Goodbye, Brussels', 'UNION_leave_effect = yes\nUNION_announce_exit = yes')], pic='GFX_report_event_generic_sign_treaty1',
      trigger='has_idea = Europa_union\nhas_war = no')  # bez wyjścia w trakcie wojny
EV.ev('union.3', 'The Union Collapses', 'It is over. The Union of Bartek Lin, an alliance of twenty states that was supposed to last forever, has fallen apart. Every member goes its own way. Somewhere in Brussels, the lights of the summit room go out for the last time.', [('The end of an era', '')], kind='news_event', pic='GFX_news_event_dv_union_3')
# ogłoszenie dla reszty świata, FROM = kto wyszedł
EV.ev('union.4', '[From.GetNameDefCap] Leaves the Union', 'Breaking news from Brussels: [From.GetNameDefCap] has officially left the Union of Bartek Lin. The yellow stars are gone, the old national colours are back on every map in Europe and the leaving ceremony took eleven minutes, which makes it the shortest meeting in the history of the Union. Bartek Lin told journalists that a comet does not ask the sky where to fall, then cancelled all his appointments for the week and went mining with Essu.', [('Another one bites the dust', ''), ('Joever for Brussels', '')], kind='news_event', pic='GFX_news_event_dv_union_1')

# ---------- kolory po wyjściu: cosmetic tag z kolorem z vanilli ----------
def vanilla_color(tag):
    # najpierw colors.txt z gry, potem plik kraju z gry
    t = open(GAME + '/common/countries/colors.txt', encoding='utf-8', errors='ignore').read()
    m = re.search(r'^' + tag + r'\s*=\s*\{(.*?)^\}', t, re.M | re.S)
    if m:
        c = re.search(r'\bcolor\s*=\s*(rgb\s*\{[^}]*\})', m.group(1))
        u = re.search(r'\bcolor_ui\s*=\s*(rgb\s*\{[^}]*\})', m.group(1))
        if c:
            return c.group(1), (u or c).group(1)
    for fn in glob.glob(GAME + '/common/country_tags/*.txt'):
        m = re.search(r'^' + tag + r'\s*=\s*"([^"]+)"', open(fn, encoding='utf-8', errors='ignore').read(), re.M)
        if m and os.path.exists(GAME + '/common/' + m.group(1)):
            c = re.search(r'^color\s*=\s*(rgb\s*\{[^}]*\})', open(GAME + '/common/' + m.group(1), encoding='utf-8', errors='ignore').read(), re.M)
            if c:
                return c.group(1), c.group(1)
    return None


# nazwy kraju: mod nadpisuje grę
NAME_RE = re.compile(r'^\s*([A-Z][A-Z0-9]{2}(?:_(?:' + '|'.join(IDEOS) + r'))?(?:_DEF|_ADJ)?):\d*\s*"(.*)"\s*$')
names = {}
for d in (GAME + '/localisation/english', MOD + '/localisation/english'):
    for fn in glob.glob(d + '/**/*.yml', recursive=True):
        if fn.replace('\\', '/').endswith('UNION_l_english.yml'):
            continue
        for line in open(fn, encoding='utf-8-sig', errors='ignore'):
            m = NAME_RE.match(line)
            if m and m.group(1)[:3] in MEMBERS:
                names[m.group(1)] = m.group(2)
EXIT = {}
cosm = ['# UNION GEN START: kolory z vanilli po wyjściu z Unii (gen_union.py)']
for tag in MEMBERS:
    if tag == 'BEL':
        continue
    vc = vanilla_color(tag)
    if not vc:
        print('brak koloru z vanilli, zostaje kolor Unii:', tag)
        continue
    ct = f'{tag}_UNION_EXIT'
    EXIT[tag] = ct
    cosm.append(f'{ct} = {{\n\tcolor = {vc[0]}\n\tcolor_ui = {vc[1]}\n}}')
    for k, v in names.items():
        if k[:3] == tag:
            loc.add(ct + k[3:], v)
    if tag not in names:
        print('UWAGA: brak nazwy kraju w loc:', tag)
    # flagi: kopia obecnych flag kraju pod nazwą cosmetic tagu
    for sub in ('', '/medium', '/small'):
        os.makedirs(MOD + '/gfx/flags' + sub, exist_ok=True)
        for suf in ('',) + tuple('_' + i for i in IDEOS):
            for src in (MOD + f'/gfx/flags{sub}/{tag}{suf}.tga', GAME + f'/gfx/flags{sub}/{tag}{suf}.tga'):
                if os.path.exists(src):
                    shutil.copyfile(src, MOD + f'/gfx/flags{sub}/{ct}{suf}.tga')
                    break
cosm.append('# UNION GEN END')
cpath = MOD + '/common/countries/cosmetic.txt'
ctext = open(cpath, encoding='utf-8').read()
ctext = re.sub(r'\n*# UNION GEN START.*?# UNION GEN END\n?', '\n', ctext, flags=re.S).rstrip('\n') + '\n\n' + '\n\n'.join(cosm) + '\n'
exit_eff = '\n'.join(f'\t{"if" if i == 0 else "else_if"} = {{ limit = {{ original_tag = {t} }} set_cosmetic_tag = {c} }}' for i, (t, c) in enumerate(EXIT.items()))

# ---------- skrypty ----------
init ='\n'.join(f'\t\t\t{m} = {{ set_variable = {{ union_stability = {START_STAB.get(m, 60)} }} }}' for m in MEMBERS)
onact = f'''# Unia Bartka Lina (gen_union.py): start zmiennych i comiesięczny rozpad
on_actions = {{
	on_startup = {{
		effect = {{
			set_variable = {{ global.union_cohesion = 70 }}
{init}
			# zapas: członek, któremu gra dała generic_focus, dostaje drzewko Unii
			every_country = {{
				limit = {{
					has_idea = Europa_union
					has_focus_tree = generic_focus
				}}
				load_focus_tree = union_member_tree
			}}
		}}
	}}
	on_monthly_BEL = {{
		effect = {{
			UNION_monthly_tick = yes
		}}
	}}
}}
'''
effects = '''# Unia Bartka Lina (gen_union.py)
UNION_monthly_tick = {
	set_variable = { global.union_drift = -0.5 }
	every_country = {
		limit = { has_idea = Europa_union }
		random_list = {
			40 = { add_to_variable = { union_stability = -1 } }
			40 = { add_to_variable = { union_stability = -2 } }
			20 = { add_to_variable = { union_stability = 1 } }
		}
		if = { limit = { has_war = yes } add_to_variable = { union_stability = -3 } }
		if = { limit = { has_country_flag = UNION_supporter } add_to_variable = { union_stability = 1 } }
		if = { limit = { has_country_flag = UNION_sovereigntist } add_to_variable = { union_stability = -1 } }
		if = { limit = { has_stability < 0.4 } add_to_variable = { union_stability = -1 } }
		# reguła gry AI Unii (gen_ai_rules.py), tylko członkowie AI
		if = { limit = { is_ai = yes DV_ai_union_collapse = yes } add_to_variable = { union_stability = -2 } }
		if = { limit = { is_ai = yes DV_ai_union_federal = yes } add_to_variable = { union_stability = 3 } }
		clamp_variable = { var = union_stability min = 0 max = 100 }
		if = {
			limit = { check_variable = { union_stability < 40 } }
			add_to_variable = { global.union_drift = -0.15 }
		}
		if = {
			limit = {
				check_variable = { union_stability < 1 }
				NOT = { original_tag = BEL }
				has_war = no # bez wyjścia w trakcie wojny, czeka na pokój
			}
			country_event = { id = union.2 days = 3 }
		}
	}
	# kryzys na świecie
	if = { limit = { threat > 0.5 } add_to_variable = { global.union_drift = -0.5 } }
	# reguła gry AI Unii (gen_ai_rules.py)
	if = { limit = { DV_ai_union_collapse = yes } add_to_variable = { global.union_drift = -1 } }
	if = { limit = { DV_ai_union_federal = yes } add_to_variable = { global.union_drift = 1.5 } }
	add_to_variable = { global.union_cohesion = global.union_drift }
	clamp_variable = { var = global.union_cohesion min = 0 max = 100 }
	if = {
		limit = {
			check_variable = { global.union_cohesion < 30 }
			NOT = { has_global_flag = UNION_crisis_announced }
		}
		set_global_flag = UNION_crisis_announced
		every_country = { news_event = { id = union.1 days = 1 } }
	}
	if = {
		limit = {
			check_variable = { global.union_cohesion < 1 }
			NOT = { has_global_flag = UNION_collapsed }
		}
		set_global_flag = UNION_collapsed
		every_country = {
			limit = {
				has_idea = Europa_union
				NOT = { original_tag = BEL }
			}
			UNION_leave_effect = yes
		}
		every_country = { news_event = { id = union.3 days = 1 } }
	}
}

# członek wychodzi z Unii (scope członka)
UNION_leave_effect = {
	if = { limit = { has_idea = Europa_union } remove_ideas = Europa_union }
	if = {
		limit = { is_subject_of = BEL }
		BEL = { end_puppet = PREV }
	}
	if = {
		limit = {
			is_in_faction_with = BEL
			NOT = { is_faction_leader = yes }
		}
		leave_faction = yes
	}
	# kolor z vanilli zamiast koloru Unii
''' + exit_eff + '''
	set_country_flag = UNION_left
	add_to_variable = { global.union_cohesion = -5 }
	clamp_variable = { var = global.union_cohesion min = 0 max = 100 }
}

# news o wyjściu dla reszty świata (scope i ROOT = kto wychodzi)
UNION_announce_exit = {
	every_other_country = { news_event = { id = union.4 days = 1 } }
}
'''
trig = '# Unia (gen_union.py)\nis_union_member = {\n\thas_idea = Europa_union\n}\n'

# ---------- GUI: mapa ----------
prov_owner = {}
cap = {}
for fn in glob.glob(MOD + '/history/countries/*.txt'):
    tag = os.path.basename(fn)[:3]
    if tag in MEMBERS:
        m = re.search(r'^\s*capital\s*=\s*(\d+)', open(fn, encoding='utf-8-sig', errors='ignore').read(), re.M)
        if m:
            cap[tag] = int(m.group(1))
state_prov = {}
for d in (GAME + '/history/states', MOD + '/history/states'):
    for fn in glob.glob(d + '/*.txt'):
        t = open(fn, encoding='utf-8', errors='ignore').read()
        sm = re.search(r'\bid\s*=\s*(\d+)', t)
        pm = re.search(r'provinces\s*=\s*\{([^}]*)\}', t)
        om = re.search(r'owner\s*=\s*(\w+)', t)
        if sm and pm and om:
            sid = int(sm.group(1))
            ps = [int(x) for x in re.sub(r'#[^\n]*', '', pm.group(1)).split() if x.isdigit()]
            state_prov[sid] = (ps, om.group(1))
for sid, (ps, own) in state_prov.items():
    for p in ps:
        prov_owner[p] = (own, sid)
color_id = {}
kind = {}
for row in csv.reader(open(MOD + '/map/definition.csv', encoding='utf-8', errors='ignore'), delimiter=';'):
    if len(row) < 5 or not row[0].isdigit():
        continue
    pid = int(row[0])
    color_id[(int(row[1]), int(row[2]), int(row[3]))] = pid
    kind[pid] = row[4]
im = Image.open(MOD + '/map/provinces.bmp').convert('RGB')
W, H = im.size
# Europa: okno dobrane do stolic członków
pts = []
cap_xy = {}
px = im.load()
member_states = {sid for sid, (ps, own) in state_prov.items() if own in MEMBERS}
mprov = set()
for sid in member_states:
    mprov.update(state_prov[sid][0])
# centroidy prowincji stolic: zbieramy piksele próbkując co 2 px
want = {}
for tag, sid in cap.items():
    if sid in state_prov:
        for p in state_prov[sid][0]:
            want[p] = tag
acc = {}
small = im.resize((W // 2, H // 2), Image.NEAREST)
sp = small.load()
for y in range(H // 2):
    for x in range(W // 2):
        pid = color_id.get(sp[x, y])
        if pid in want:
            a = acc.setdefault(want[pid], [0, 0, 0])
            a[0] += x * 2
            a[1] += y * 2
            a[2] += 1
for tag, (sx, sy, n) in acc.items():
    cap_xy[tag] = (sx / n, sy / n)
xs = [v[0] for v in cap_xy.values()]
ys = [v[1] for v in cap_xy.values()]
x0, x1 = min(xs) - 120, max(xs) + 120
y0, y1 = min(ys) - 100, max(ys) + 100
OUTW = 480
scale = OUTW / (x1 - x0)
OUTH = int((y1 - y0) * scale)
crop = im.crop((int(x0), int(y0), int(x1), int(y1))).resize((OUTW, OUTH), Image.NEAREST)
cp = crop.load()
out = Image.new('RGBA', (OUTW, OUTH))
op = out.load()
for y in range(OUTH):
    for x in range(OUTW):
        pid = color_id.get(cp[x, y])
        k = kind.get(pid, 'sea')
        if k != 'land':
            op[x, y] = (22, 34, 52, 255)
            continue
        own = prov_owner.get(pid, ('?', 0))[0]
        if own == 'BEL':
            op[x, y] = (58, 92, 170, 255)
        elif own in MEMBERS:
            op[x, y] = (96, 128, 196, 255)
        else:
            op[x, y] = (88, 88, 82, 255)
# granice między państwami
out2 = out.copy()
o2 = out2.load()
for y in range(1, OUTH - 1):
    for x in range(1, OUTW - 1):
        a = cp[x, y]
        if a != cp[x + 1, y] or a != cp[x, y + 1]:
            pa = prov_owner.get(color_id.get(a), ('?',))[0]
            pb = prov_owner.get(color_id.get(cp[x + 1, y]), ('?',))[0]
            pc = prov_owner.get(color_id.get(cp[x, y + 1]), ('?',))[0]
            if (pa != pb or pa != pc) and op[x, y][0] != 22:
                o2[x, y] = (30, 30, 40, 255)
os.makedirs(MOD + '/gfx/interface/union', exist_ok=True)
out2.save(MOD + '/gfx/interface/union/union_map.tga')
MARK = {'green': (60, 200, 90), 'yellow': (240, 200, 40), 'red': (220, 50, 40), 'gray': (120, 120, 120)}
for k, c in MARK.items():
    mk = Image.new('RGBA', (14, 14), (0, 0, 0, 0))
    dr = ImageDraw.Draw(mk)
    dr.ellipse([0, 0, 13, 13], fill=(10, 10, 10, 255))
    dr.ellipse([2, 2, 11, 11], fill=c + (255,))
    mk.save(MOD + f'/gfx/interface/union/union_marker_{k}.tga')

gfxfile = 'spriteTypes = {\n\tspriteType = {\n\t\tname = "GFX_union_map"\n\t\ttexturefile = "gfx/interface/union/union_map.tga"\n\t}\n' + ''.join(
    f'\tspriteType = {{\n\t\tname = "GFX_union_marker_{k}"\n\t\ttexturefile = "gfx/interface/union/union_marker_{k}.tga"\n\t}}\n' for k in MARK) + '}\n'
MAPY = 50
gui = [f'''# GUI Unii Bartka Lina (gen_union.py): mapa statusu członków
guiTypes = {{
	containerWindowType = {{
		name = "union_map_gui"
		size = {{ width = 500 height = {OUTH + MAPY + 40} }}
		orientation = upper_left

		instantTextBoxType = {{
			name = "union_title"
			position = {{ x = 10 y = 4 }}
			font = "hoi_18b"
			borderSize = {{ x = 0 y = 0 }}
			text = "UNION_GUI_TITLE"
			maxWidth = 480
			maxHeight = 22
			format = center
			alwaystransparent = yes
		}}
		instantTextBoxType = {{
			name = "union_cohesion"
			position = {{ x = 10 y = 26 }}
			font = "hoi_16mbs"
			borderSize = {{ x = 0 y = 0 }}
			text = "UNION_GUI_COHESION"
			maxWidth = 480
			maxHeight = 20
			format = center
			alwaystransparent = yes
		}}
		iconType = {{
			name = "union_map"
			spriteType = "GFX_union_map"
			position = {{ x = 10 y = {MAPY} }}
			alwaystransparent = yes
		}}''']
props = []
sloc = ['# Unia (gen_union.py): kolor kropki członka na mapie']
for tag in MEMBERS:
    if tag not in cap_xy:
        continue
    mx = int((cap_xy[tag][0] - x0) * scale) + 10 - 7
    my = int((cap_xy[tag][1] - y0) * scale) + MAPY - 7
    gui.append(f'''		buttonType = {{
			name = "union_m_{tag}"
			spriteType = "GFX_union_marker_green"
			position = {{ x = {mx} y = {my} }}
			pdx_tooltip = "UNION_TT_{tag}"
		}}''')
    props.append(f'\t\t\tunion_m_{tag} = {{\n\t\t\t\timage = "[UNION_MARKER_{tag}]"\n\t\t\t}}')
    sloc.append(f'''defined_text = {{
	name = UNION_MARKER_{tag}
	text = {{
		trigger = {{
			OR = {{
				NOT = {{ country_exists = {tag} }}
				{tag} = {{ NOT = {{ has_idea = Europa_union }} }}
			}}
		}}
		localization_key = UNION_MARKER_GRAY
	}}
	text = {{
		trigger = {{ {tag} = {{ has_war = yes }} }}
		localization_key = UNION_MARKER_RED
	}}
	text = {{
		trigger = {{ check_variable = {{ {tag}.union_stability < 50 }} }}
		localization_key = UNION_MARKER_YELLOW
	}}
	text = {{
		localization_key = UNION_MARKER_GREEN
	}}
}}''')
    loc.add(f'UNION_TT_{tag}', f'[{tag}.GetFlag] §Y[{tag}.GetName]§!' + NL + f'Standing in the Union: [?{tag}.union_stability|0]/100' + NL + '§GGreen§!: stable, §YYellow§!: unstable, §RRed§!: at war, grey: left the Union')
gui.append(f'''		instantTextBoxType = {{
			name = "union_legend"
			position = {{ x = 10 y = {OUTH + MAPY + 6} }}
			font = "hoi_16mbs"
			borderSize = {{ x = 0 y = 0 }}
			text = "UNION_GUI_LEGEND"
			maxWidth = 480
			maxHeight = 30
			format = center
			alwaystransparent = yes
		}}
	}}
}}
''')
sgui = 'scripted_gui = {\n\t# okno w kategorii decyzji UNION_category\n\tunion_map_gui = {\n\t\tcontext_type = decision_category\n\t\twindow_name = "union_map_gui"\n\t\tvisible = { always = yes }\n\t\tproperties = {\n' + '\n'.join(props) + '\n\t\t}\n\t}\n}\n'
for k in MARK:
    loc.add(f'UNION_MARKER_{k.upper()}', f'GFX_union_marker_{k}')
loc.add('UNION_GUI_TITLE', 'The Union of Bartek Lin')
loc.add('UNION_GUI_COHESION', 'Union cohesion: §Y[?global.union_cohesion|0]§!/100')
loc.add('UNION_GUI_LEGEND', '§GStable§!   §YUnstable§!   §RAt war§!   Left the Union. Hover over a member for details.')
for n in (1, 2, 3, 4, 5, 6, 8, 10):
    loc.add(f'UNION_cohesion_plus_{n}_tt', f'Union cohesion: §G+{n}§!')
    loc.add(f'UNION_cohesion_minus_{n}_tt', f'Union cohesion: §R-{n}§!')
for n in (5, 10, 15, 20, 30):
    loc.add(f'UNION_stab_plus_{n}_tt', f'Our standing in the Union: §G+{n}§!')
    loc.add(f'UNION_stab_minus_{n}_tt', f'Our standing in the Union: §R-{n}§!')
loc.add('UNION_help_random_tt', 'A random member of the Union gains §G+10§! standing.')
loc.add('UNION_hurt_random_tt', 'A random member of the Union loses §R15§! standing.')
loc.add('UNION_fund_tt', 'The member gains §G+20§! standing in the Union and §G+3%§! stability.')
loc.add('UNION_tt_low_cohesion', 'Union cohesion is below §Y40§!')

FO.check()
shared = '# Unia: wspólne drzewko członków (generowane przez generatory/gen_union.py)\n' + FO.text().replace('\tfocus = {', 'shared_focus = {').replace('\n\t', '\n') + '\n'
# kto ma własne drzewko z UNI_root, a kto potrzebuje drzewka członków
own_tree = set()
for fn in glob.glob(MOD + '/common/national_focus/*.txt'):
    if os.path.basename(fn).startswith('UNI_'):
        continue
    t = open(fn, encoding='utf-8-sig', errors='ignore').read()
    for m in re.finditer(r'focus_tree\s*=\s*\{', t):
        cb = re.search(r'country\s*=\s*\{(.*?)\n\s*\}\s*\n', t[m.end():m.end() + 1500], re.S)
        tags = set(re.findall(r'original_tag\s*=\s*([A-Z0-9]{3})\b', cb.group(1))) if cb else set()
        for tg in tags & set(MEMBERS):
            if 'shared_focus = UNI_root' in t:
                own_tree.add(tg)
            else:
                print('UWAGA: czlonek ma wlasne drzewko bez UNI_root:', tg, os.path.basename(fn))
need_tree = [t for t in MEMBERS if t not in own_tree]
print('wlasne drzewko:', sorted(own_tree), '| drzewko czlonkow:', need_tree)
member_tree = '''# Unia: drzewko członków bez własnego drzewka (gen_union.py)
# lista tagów z historii, bo has_idea przy wyborze drzewka nie jest pewne
focus_tree = {
	id = union_member_tree
	country = {
		factor = 0
		modifier = {
			add = 5
			OR = {
				has_idea = Europa_union
''' + ''.join(f'\t\t\t\toriginal_tag = {t}\n' for t in need_tree) + '''			}
		}
	}
	default = no
	shared_focus = UNI_root
	continuous_focus_position = { x = 50 y = 1800 }
}
'''
write_script(MOD + '/common/national_focus/UNI_shared.txt', shared)
write_script(MOD + '/common/national_focus/UNI_member_tree.txt', member_tree)
write_script(MOD + '/common/ideas/UNI.txt', ID.text('# Unia (gen_union.py)\n'))
write_script(MOD + '/common/decisions/categories/UNION_categories.txt', DE.cats_text('# Unia (gen_union.py)\n'))
write_script(MOD + '/common/decisions/UNION_decisions.txt', DE.text('# Unia Bartka Lina (generowane przez generatory/gen_union.py)\n'))
write_script(MOD + '/events/UNION_events.txt', EV.text('# Unia (gen_union.py)\n'))
write_script(MOD + '/common/on_actions/UNION_on_actions.txt', onact)
write_script(MOD + '/common/scripted_effects/UNION_effects.txt', effects)
write_script(MOD + '/common/scripted_triggers/UNION_triggers.txt', trig)
write_script(MOD + '/common/scripted_guis/union_map_gui.txt', sgui)
write_script(MOD + '/common/scripted_localisation/UNION_scripted_loc.txt', '\n'.join(sloc) + '\n')
write_script(MOD + '/interface/union_gui.gui', '\n'.join(gui))
write_script(MOD + '/interface/union_gui.gfx', gfxfile)
write_script(cpath, ctext)
loc.write(MOD + '/localisation/english/UNION_l_english.yml')
print('mapa', OUTW, 'x', OUTH, 'stolice', len(cap_xy), 'z', len(MEMBERS))
