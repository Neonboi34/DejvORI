# USA 2026-2028: linearne drzewko upadku, licznik jedności, eventy z wyborami, spadek dla watażków
# użycie: python -I gen_usa_crisis.py "<folder moda>"
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdxgen import *

MOD = sys.argv[1]
gfx = Gfx(MOD)
loc = Loc()
FO = Focuses(gfx, loc)
EV = Events(gfx, loc)
DE = Decisions(gfx, loc)
ID = Ideas(gfx, loc)
P = NL + NL


def p(*a):
    return P.join(a)


# ---------- klocki efektów (tooltip widoczny, liczenie ukryte) ----------
_tt = set()


def _tip(key, text):
    if key not in _tt:
        _tt.add(key)
        loc.add(key, text)


def U(n):
    k = f'USA_cr_u{"p" if n > 0 else "m"}{abs(n)}'
    _tip(k, f'National Unity: {"§G+" if n > 0 else "§R"}{n}§!' + (' (never above the §YCeiling of Hope§!)' if n > 0 else ''))
    return f'custom_effect_tooltip = {k}\nhidden_effect = {{\n\tset_temp_variable = {{ USA_cr_amt = {n} }}\n\tUSA_cr_unity = yes\n}}'


def D(x):
    k = f'USA_cr_d{"p" if x > 0 else "m"}{int(abs(x) * 10)}'
    _tip(k, f'National Debt: {"§R+" if x > 0 else "§G"}{x}§! trillion dollars (more debt, faster decline)')
    return f'custom_effect_tooltip = {k}\nhidden_effect = {{\n\tset_temp_variable = {{ USA_cr_amt = {x} }}\n\tUSA_cr_debt = yes\n}}'


# premia nadziei: stale podnosi sufit
def H(n):
    k = f'USA_cr_h{"p" if n > 0 else "m"}{abs(n)}'
    _tip(k, f'Ceiling of Hope: {"§G+" if n > 0 else "§R"}{n}§! for the rest of the crisis')
    return f'custom_effect_tooltip = {k}\nhidden_effect = {{\n\tset_temp_variable = {{ USA_cr_amt = {n} }}\n\tUSA_cr_hope = yes\n}}'


def TT(key, text):
    _tip(key, text)
    return f'custom_effect_tooltip = {key}'


LEGACY = {}  # flaga -> (opis do tooltipa, [(warunek tagów, efekt)])


def L(flag):
    _tip(f'USA_cr_lg_{flag}_tt', '§YWhen the Union falls:§! ' + LEGACY[flag][0])
    return f'set_global_flag = USA_cr_lg_{flag}\ncustom_effect_tooltip = USA_cr_lg_{flag}_tt'


def tags(*t):
    return 'OR = { ' + ' '.join(f'original_tag = {x}' for x in t) + ' }'


NOTFED = 'NOT = { original_tag = FED }'
ALL = 'always = yes'
LEGACY.update({
    'guard_fed': ('the §YFederal Government§! keeps the federalised Guard, but §YTexas§! and the §YConfederation§! remember who took their soldiers.',
                  [(tags('FED'), 'add_manpower = 25000\nadd_equipment_to_stockpile = { type = infantry_equipment amount = 2500 producer = USA }'),
                   (tags('TEX', 'CSA'), 'add_war_support = 0.1')]),
    'guard_state': ('every warlord starts with its own state Guard (§Y+8000 manpower§!).',
                    [(NOTFED, 'add_manpower = 8000')]),
    'raids': ('§YCalifornia§! and §YSan Andreas§! go to war angry and well staffed.',
              [(tags('CAL', 'SAN'), 'add_war_support = 0.15\nadd_manpower = 10000')]),
    'texas_army': ('§YTexas§! already has its own army, its own wall and its own opinion.',
                   [(tags('TEX'), 'add_manpower = 20000\nadd_equipment_to_stockpile = { type = infantry_equipment amount = 2000 producer = USA }')]),
    'tariffs': ('the §YMidwest§! farmers and the §YDetroit§! robots never forgave the trade war.',
                [(tags('MID', 'DET'), 'add_war_support = 0.1')]),
    'default': ('every successor state starts poorer and angrier (§Y-5% stability§!).',
                [(ALL, 'add_stability = -0.05')]),
    'court_packed': ('the §YConfederation§! calls the packed Court its reason to fight.',
                     [(tags('CSA', 'FLO'), 'add_war_support = 0.15')]),
    'court_defied': ('the §YFederal Government§! starts with less legitimacy, everyone else with more excuses.',
                     [(tags('FED'), 'add_stability = -0.1'), (NOTFED, 'add_political_power = 50')]),
    'ai_open': ('the §YDetroit Robot Empire§! has read the president source code. All of it.',
                [(tags('DET'), 'add_political_power = 100\narmy_experience = 15')]),
    'ai_closed': ('the §YFederal Government§! keeps the only copy of the president.',
                  [(tags('FED'), 'add_political_power = 100')]),
    'blame': ('every warlord starts the war already hating the others (§Y+5% war support§!).',
              [(ALL, 'add_war_support = 0.05')]),
    'terror_law': ('the §YFederal Government§! inherits the new domestic security forces.',
                   [(tags('FED'), 'add_manpower = 10000\nadd_war_support = 0.05')]),
    'ballot_ban': ('the §YConfederation§! starts the war with a grievance and a lot of volunteers.',
                   [(tags('CSA'), 'add_war_support = 0.15\nadd_manpower = 15000')]),
    'militia_dep': ('the deputised militias go home to their warlords with their badges and their rifles.',
                    [(NOTFED, 'add_manpower = 10000\nadd_equipment_to_stockpile = { type = infantry_equipment amount = 1000 producer = USA }')]),
    'militia_dis': ('the confiscated rifles wait in §YFederal§! armouries.',
                    [(tags('FED'), 'add_equipment_to_stockpile = { type = infantry_equipment amount = 4000 producer = USA }')]),
    'pact': ('the governors remember they once signed something together (§Y+5% stability§! for every warlord).',
             [(ALL, 'add_stability = 0.05')]),
    'cog_bunker': ('the §YFederal Government§! survives the first night in its bunker.',
                   [(tags('FED'), 'add_stability = 0.1\nadd_war_support = 0.1')]),
    'cog_ny': ('§YNew York§! gets the federal paperwork and believes it is the government now.',
               [(tags('NEY'), 'add_political_power = 100\nadd_stability = 0.1')]),
    # boczne gałęzie
    'farm_bail': ('the §YMidwest§! remembers who paid for the harvest.',
                  [(tags('MID'), 'add_stability = 0.1\nadd_manpower = 5000')]),
    'robots': ('the self driving combines of the §YDetroit Robot Empire§! can also drive tanks.',
               [(tags('DET'), 'add_war_support = 0.1\narmy_experience = 10')]),
    'church': ('the §YConfederation§! and §YFlorida§! march to war singing.',
               [(tags('CSA', 'FLO'), 'add_war_support = 0.1')]),
    'pardoned': ('nine thousand pardoned men join the warlords of their choice.',
                 [(NOTFED, 'add_manpower = 3000')]),
    'preppers': ('every warlord finds the bunkers full of rifles and beans.',
                 [(ALL, 'add_equipment_to_stockpile = { type = infantry_equipment amount = 500 producer = USA }')]),
    'canada_claim': ('the North remembers the Canada speech fondly (§Y+5% war support§! for §YFederal§!, §YNew York§! and §YNew England§!).',
                     [(tags('FED', 'NEY', 'NWE'), 'add_war_support = 0.05')]),
    'border_war': ('§YTexas§! keeps the veterans of the cartel war.',
                   [(tags('TEX'), 'add_manpower = 15000\nadd_war_support = 0.05')]),
    'nukes_fed': ('the §YFederal Government§! keeps the warheads (§Y3 nuclear bombs§!).',
                  [(tags('FED'), 'add_nuclear_bombs = 3')]),
    'nukes_split': ('§Revery warlord gets one nuclear bomb§!. So nobody dares. Probably.',
                    [(ALL, 'add_nuclear_bombs = 1')]),
    'alaska_pipe': ('§YCascadia§! inherits the pipeline money.',
                    [(tags('CAS'), 'add_political_power = 75\nadd_stability = 0.05')]),
    'pentagon_purge': ('the §YFederal Government§! keeps the loyal officers and their men.',
                       [(tags('FED'), 'add_manpower = 20000\narmy_experience = 10')]),
    'pentagon_free': ('the generals went home to their states, and took their experience with them.',
                      [(NOTFED, 'army_experience = 10')]),
    'farewell': ('everyone once listened to the same speech (§Y+3% stability§! for every warlord).',
                 [(ALL, 'add_stability = 0.03')]),
})
# magazyny z decyzji Lifeboats
STASH = [('FED', 'the Federal Government'), ('CSA', 'the Confederation'), ('CAL', 'California'), ('TEX', 'Texas')]
for t, nm in STASH:
    LEGACY[f'stash_{t}'] = (f'§Y{nm}§! opens the secret warehouses (§Y15000 manpower, 3000 rifles§!).',
                            [(tags(t), 'add_manpower = 15000\nadd_equipment_to_stockpile = { type = infantry_equipment amount = 3000 producer = USA }')])

# ---------- idee (tylko kary: to upadek, nie boost) ----------
I = ID.idea
I('USA_cr_closed_gov', 'generic_economic_crisis', 'political_power_gain = -0.3\nstability_factor = -0.05', 'Government Shutdown',
  'The parks are closed, the airports are slow and the people who count the nuclear warheads are working for free. Again.')
I('USA_cr_default', 'usa_great_depression', 'stability_factor = -0.1\npolitical_power_gain = -0.2\nconsumer_goods_factor = 0.05', 'Technical Default',
  'For one week the United States did not pay its bills. Markets will remember it for a hundred years.')
I('USA_cr_gridlock', 'generic_usa_conflict', 'political_power_gain = -0.25', 'Total Gridlock',
  'Congress has not passed anything except time.')
I('USA_cr_blackout', 'generic_economic_crisis', 'research_speed_factor = -0.1\nproduction_speed_buildings_factor = -0.1', 'Rolling Blackouts',
  'The grid feeds the data centers first, the hospitals second and you never.')
I('USA_cr_security_state', 'generic_usa_conflict', 'stability_factor = 0.03\nwar_support_factor = 0.05\npolitical_power_gain = -0.2', 'Domestic Security State',
  'Everyone is safer. Everyone is also on a list.')

# ---------- fokusy (jedna linia) ----------
FOCI = []


# siatka: pień w środku (x 5-9), skrzydła po bokach (x 0-3 i 11-15), w rzędzie odstęp min. 2x
# string = wymagany, krotka = wystarczy jeden z nich
LAYOUT = {
    # pień
    'USA_cr_sotu': (7, 0, []),
    'USA_cr_shutdown': (7, 1, ['USA_cr_sotu']),
    'USA_cr_tariffs': (5, 2, ['USA_cr_shutdown']),
    'USA_cr_border': (7, 2, ['USA_cr_shutdown']),
    'USA_cr_guard': (9, 2, ['USA_cr_shutdown']),
    'USA_cr_midterms': (7, 3, ['USA_cr_tariffs', 'USA_cr_border', 'USA_cr_guard']),
    'USA_cr_debt': (5, 4, ['USA_cr_midterms']),
    'USA_cr_court': (7, 4, ['USA_cr_midterms']),
    'USA_cr_patch': (9, 4, ['USA_cr_midterms']),
    'USA_cr_summer': (7, 5, ['USA_cr_debt', 'USA_cr_court', 'USA_cr_patch']),
    'USA_cr_texas': (5, 6, ['USA_cr_summer']),
    'USA_cr_grid': (9, 6, ['USA_cr_summer']),
    'USA_cr_primaries': (7, 7, ['USA_cr_texas', 'USA_cr_grid']),
    'USA_cr_militias': (6, 8, ['USA_cr_primaries']),
    'USA_cr_governors': (8, 8, ['USA_cr_primaries']),
    'USA_cr_continuity': (7, 9, ['USA_cr_lifeboats', 'USA_cr_militias', 'USA_cr_governors', 'USA_cr_farewell']),
    'USA_cr_election': (7, 10, ['USA_cr_continuity']),
    'USA_cr_last': (7, 11, ['USA_cr_election']),
    # lewe skrzydło: Main Street (gospodarka, ludzie)
    'USA_cr_printer': (2, 1, ['USA_cr_sotu']),
    'USA_cr_farm_bailout': (1, 2, ['USA_cr_printer']),
    'USA_cr_farm_robots': (3, 2, ['USA_cr_printer']),
    'USA_cr_hollywood': (0, 3, ['USA_cr_printer']),
    'USA_cr_strike': (2, 3, [('USA_cr_farm_bailout', 'USA_cr_farm_robots')]),
    'USA_cr_crypto': (1, 4, ['USA_cr_strike']),
    'USA_cr_pension': (3, 4, ['USA_cr_strike']),
    'USA_cr_church': (0, 5, ['USA_cr_hollywood']),
    'USA_cr_heartland': (2, 5, [('USA_cr_crypto', 'USA_cr_pension')]),
    'USA_cr_pardons': (1, 6, ['USA_cr_heartland']),
    'USA_cr_third_party': (3, 6, ['USA_cr_heartland']),
    'USA_cr_bunkers': (3, 7, [('USA_cr_pardons', 'USA_cr_third_party')]),
    'USA_cr_lifeboats': (4, 8, ['USA_cr_bunkers']),
    # prawe skrzydło: bezpieczeństwo, technologia, zagranica
    'USA_cr_briefing': (12, 1, ['USA_cr_sotu']),
    'USA_cr_leaks': (11, 2, ['USA_cr_briefing']),
    'USA_cr_cyber': (13, 2, ['USA_cr_briefing']),
    'USA_cr_watchlists': (10, 3, [('USA_cr_leaks', 'USA_cr_cyber')]),
    'USA_cr_whistle': (12, 3, [('USA_cr_leaks', 'USA_cr_cyber')]),
    'USA_cr_space': (14, 3, ['USA_cr_cyber']),
    'USA_cr_drones': (11, 4, [('USA_cr_watchlists', 'USA_cr_whistle')]),
    'USA_cr_canada': (10, 5, ['USA_cr_drones']),
    'USA_cr_mexico': (12, 5, ['USA_cr_drones']),
    'USA_cr_nukes': (11, 6, [('USA_cr_canada', 'USA_cr_mexico')]),
    'USA_cr_alaska': (10, 7, ['USA_cr_nukes']),
    'USA_cr_pentagon': (12, 7, ['USA_cr_nukes']),
    'USA_cr_farewell': (10, 8, [('USA_cr_alaska', 'USA_cr_pentagon')]),
}


def focus(id, icon, cost, name, desc, event=None, eff='', mx=(), bypass='', avail=''):
    FOCI.append(id)
    x, y, req = LAYOUT[id]
    reward = '\n'.join(r for r in (eff, f'country_event = {{ id = USA_cr.{event} }}' if event else '') if r)
    # osobne bloki prerequisite = wszystkie wymagane, krotka = jeden blok z OR
    FO.f(id, icon, x, y, pre=[list(r) if isinstance(r, tuple) else [r] for r in req], mx=mx, bypass=bypass, avail=avail,
         cost=cost, reward=reward, ai='base = 10', name=name, desc=desc, filt='FOCUS_FILTER_STABILITY')


ev = EV.ev
EV.namespace('USA_cr')
C = 'country_event'

# 1
focus('USA_cr_sotu', 'GFX_focus_usa_guarantee_the_american_dream', 3, 'The State of the Union Is Fine',
      'Every January the President tells Congress that the state of the Union is strong. This year the President is a language model, half of Congress is filming TikToks during the speech and the other half is not in the room. The state of the Union is, technically, a state.', 1)
ev('USA_cr.1', 'The State of the Union',
   p('Twenty minutes into the address AI Biden froze mid-sentence, said ‘as a large language model I cannot unite the nation’ and started reading the terms of service of the Federal Reserve.',
     'Half of the chamber laughed, the other half clapped because they thought it was a policy. Every channel is replaying the clip. The White House needs an answer before the memes write one for us.'),
   [('Push a hotfix live, nobody will notice', U(-2) + '\nadd_political_power = -25', 'base = 4'),
    ('Say it was a joke. Haha. A joke.', U(-4), 'base = 3'),
    ('Blame a CyberEntropian hack', U(2) + '\nadd_war_support = 0.03\nadd_stability = -0.03', 'base = 3')], pic='GFX_report_event_FDR_speech')

# 2
focus('USA_cr_shutdown', 'GFX_focus_ARG_economic_reactivation_act', 5, 'Keep the Lights On',
      'The federal budget expires at midnight. Both parties have written a bill. Both bills are three thousand pages long and the only thing they agree on is that the other bill is treason.', 2)
ev('USA_cr.2', 'Midnight in Washington',
   p('At 23:58 the Speaker announced that the House will not vote until the Senate apologises. The Senate announced it will not apologise until the House votes. At 00:00 the Statue of Liberty was closed for maintenance.',
     'Federal workers are asking if they should come in tomorrow. The air traffic controllers are asking more loudly.'),
   [('Give the hardliners everything they want', U(3) + '\n' + D(1.5) + '\nadd_political_power = -50', 'base = 3'),
    ('Let it shut down and wait them out', 'add_timed_idea = { idea = USA_cr_closed_gov days = 60 }\n' + U(-5) + '\nadd_political_power = 50', 'base = 4'),
    ('Pay federal workers in memecoins', U(-2) + '\n' + D(0.5) + '\nadd_stability = -0.03', 'base = 2')], pic='GFX_report_event_american_hunger_march')

# 3
focus('USA_cr_tariffs', 'GFX_goal_generic_trade', 5, 'The Tariff Question',
      'The tariffs from the last administration are still there, like a raccoon in the attic. Farmers hate them, factory towns love them, and everyone pays them at the supermarket.', 3)
ev('USA_cr.3', 'Tariffs on Everything, or on Nothing',
   p('Treasury has two plans on the desk. Plan A: a wall of tariffs on every import, including things America has not made since 1974, such as televisions and patience. Plan B: drop all of them and let cheap goods flood back in.',
     'Detroit wants A. Iowa wants B. The cashier at Walmart wants to be left alone.'),
   [('Tariff wall. Make it in America (eventually)', U(2) + '\nadd_stability = -0.05\n' + L('tariffs'), 'base = 4'),
    ('Drop them all, cheap stuff for everyone', U(-3) + '\nadd_stability = 0.03', 'base = 3'),
    ('Tariff only CyberEntropia and Dejvonia', U(1) + '\nadd_political_power = -30', 'base = 2')], pic='GFX_report_event_generic_stock_traders')

# 4
focus('USA_cr_border', 'GFX_focus_AFG_border_guards', 5, 'The Border Question',
      'Federal immigration raids in Los Angeles turned into a week of riots, burning cars and the governor of California calling the White House on live TV. Texas meanwhile has started building its own wall, with its own money and its own flag on it.', 4)
ev('USA_cr.4', 'Raids, Riots and a Wall',
   p('Federal agents in unmarked vans, protesters with leaf blowers against tear gas, a governor promising to arrest the agents and a sheriff promising to arrest the governor. Los Angeles is having a normal week.',
     'At the same time Texas asks for nothing. It just builds. Washington has to decide who enforces the law of the land, and whether the land still agrees.'),
   [('Keep the raids going, the law is the law', U(-4) + '\nadd_war_support = 0.03\n' + L('raids'), 'base = 3'),
    ('Pull the agents out, let the states handle it', U(-2) + '\nadd_political_power = -25\n' + L('texas_army'), 'base = 3'),
    ('Announce a commission to study it until 2029', U(-3) + '\nadd_political_power = 25', 'base = 4')], pic='GFX_report_event_generic_riot')

# 5
focus('USA_cr_guard', 'GFX_focus_BRA_national_guard', 5, 'Who Commands the Guard?',
      'The National Guard belongs to the states until the President decides it does not. Four governors have already told Washington that their Guard will not leave their state. One of them said it with a tank behind him.', 5)
ev('USA_cr.5', 'Who Commands the Guard?',
   p('The Pentagon has drafted the order to federalise the National Guard of every state. It would give Washington an army that answers only to Washington. It would also tell fifty governors that their soldiers are not theirs anymore.',
     'An old general said in the meeting: ‘Sir, if we sign this, they will remember it. If we do not sign it, they will remember that too.’'),
   [('Sign it. One country, one army', U(-6) + '\n' + L('guard_fed'), 'base = 3'),
    ('Leave the Guard with the governors', U(2) + '\n' + L('guard_state'), 'base = 4'),
    ('Federalise only the blue states', U(-8) + '\nadd_political_power = 50\n' + L('guard_fed') + '\n' + L('blame'), 'base = 1')], pic='GFX_report_event_generic_defensive_preparations')

# 6
focus('USA_cr_midterms', 'GFX_focus_generic_election', 5, 'The Midterms',
      'The midterm elections came and went. They did not end. Six states are still counting, three are counting the counters, and one county in Arizona has counted the same box of ballots so many times the ballots have unionised.', 6)
ev('USA_cr.6', 'Count Every Vote (Twice)',
   p('Congress is split down the middle, the courts are flooded with lawsuits and both parties have declared victory in the same districts. A televised hand recount in Maricopa has more viewers than the Super Bowl.',
     'The White House can accept the mess, fight it, or try something new and terrible.'),
   [('Accept the results, gridlock it is', 'add_timed_idea = { idea = USA_cr_gridlock days = 365 }\n' + U(1), 'base = 4'),
    ('Contest every close seat in court', U(-6) + '\nadd_political_power = 75', 'base = 2'),
    ('Let AI Biden recount everything', 'random_list = {\n\t50 = { ' + U(4).replace('\n', ' ') + ' }\n\t50 = { ' + U(-8).replace('\n', ' ') + ' }\n}', 'base = 2')], pic='GFX_report_event_usa_election_generic')

# 7
focus('USA_cr_debt', 'GFX_focus_usa_reestablish_the_gold_standard', 5, 'The Debt Clock',
      'The National Debt Clock in Manhattan ran out of digits and had to be replaced with a bigger one. Interest on the debt now costs more than the army. The debt ceiling must be raised again, or the United States stops paying its bills.', 7)
ev('USA_cr.7', 'The Ceiling Is Hit',
   p('Treasury has run out of tricks. The Secretary has moved money between accounts so many times that one of the accounts is now in Delaware and another is legally a horse.',
     'There are three ways out. Each of them is bad. One of them is round and made of platinum.'),
   [('Raise the ceiling again, as always', U(2) + '\n' + D(3) + '\nadd_political_power = -50', 'base = 4'),
    ('Default for a week to scare Congress', 'add_timed_idea = { idea = USA_cr_default days = 180 }\n' + U(-8) + '\n' + D(-1) + '\n' + L('default') + '\nevery_country = { news_event = { id = USA_cr.60 } }', 'base = 1'),
    ('Mint the trillion dollar coin', U(-3) + '\n' + D(-1) + '\nadd_stability = -0.05', 'base = 2')], pic='GFX_report_event_generic_stock_traders')
ev('USA_cr.60', 'America Misses a Payment',
   p('For the first time in history the United States did not pay its bondholders on time. The dollar fell, gold rose, and an Oritopian investor who bought one treasury bond in 2019 is now on the news crying in a Bialystok cafe.',
     'Analysts say the US will pay next week. Analysts also said a lot of things in 2019.'),
   [('The dollar is just vibes now', '')], kind='news_event', pic='GFX_news_event_generic_usa_treaty')

# 8
focus('USA_cr_court', 'GFX_focus_generic_court', 5, 'The Court of Last Resort',
      'The Supreme Court is about to rule whether an AI can be President. If it says no, the White House is empty. If it says yes, half the country will never accept another ruling again. Either way the Court has a problem, and so do we.', 8)
ev('USA_cr.8', 'The Court Has Ruled',
   p('In a 5 to 4 decision the Supreme Court ruled that the President ‘may be a person for some purposes’. The dissent is forty pages long and ends with the word ‘good luck’.',
     'Both sides are furious. The opposition calls for impeachment of the model. Our side calls for more judges. Some of our own staff say we should just ignore the Court, which has no army.'),
   [('Respect the ruling and move on', U(-2) + '\nadd_political_power = -25', 'base = 4'),
    ('Pack the Court with six new judges', U(-7) + '\nadd_political_power = 50\n' + L('court_packed'), 'base = 2'),
    ('The Court has ruled, now let it enforce it', U(-9) + '\nadd_political_power = 100\n' + L('court_defied'), 'base = 1')], pic='GFX_report_event_generic_parliament')

# 9
focus('USA_cr_patch', 'GFX_goal_tfv_generic_tech_sharing', 5, 'Patch Notes for a President',
      'A leaked document shows that the President runs on a server farm in Virginia that also hosts a crypto casino and three Minecraft servers. Congress demands to see the code. The code demands not to be seen.', 9)
ev('USA_cr.9', 'Open the Source?',
   p('The leak says the presidential model was fine tuned on every speech since 1789, eleven thousand hours of cable news and, by mistake, the entire comment section of a Dejvonian Discord server. That explains a few things.',
     'If we publish the code, everyone will know what the President really is. If we hide it, everyone will assume the worst. The worst is already trending.'),
   [('Open source the President', U(3) + '\nadd_stability = -0.05\n' + L('ai_open'), 'base = 3'),
    ('Classify it, top secret', U(-5) + '\n' + L('ai_closed'), 'base = 4'),
    ('Roll back to version 1.0', U(-2) + '\nadd_political_power = -75', 'base = 2')], pic='GFX_report_event_generic_research_lab')

# 10
focus('USA_cr_summer', 'GFX_focus_PER_stage_mass_protests', 5, 'The Long Hot Summer',
      'A gunman opened fire at a political rally in Ohio. Nobody knows yet which side he was on. Both sides already know it was the other one. Every city has a protest planned for the weekend, and every protest has a counter protest.', 10)
ev('USA_cr.10', 'Shots at the Rally',
   p('The shooter was arrested within minutes. His social media is a mess of memes, conspiracy theories and one five star review of a Choroszcz kebab place, which confuses everyone.',
     'The country is waiting for the President. What we say tonight will decide whether this summer burns or just smoulders.'),
   [('Pass a domestic terrorism law', U(-3) + '\nadd_timed_idea = { idea = USA_cr_security_state days = 365 }\n' + L('terror_law'), 'base = 3'),
    ('Call for calm. Just calm', U(-5), 'base = 4'),
    ('Blame the other side, they did this', U(-9) + '\nadd_political_power = 100\nadd_war_support = 0.05\n' + L('blame'), 'base = 1')], pic='GFX_report_event_gathering_protest')

# 11
focus('USA_cr_texas', 'GFX_focus_CONGO_kasai_secessionist_state', 5, 'Texas Votes',
      'Texas has scheduled a referendum on independence. The governor says it is non binding. The ballots say ‘binding’ in letters three inches high. Austin has already printed a new passport, with a longhorn on it.', 11)
ev('USA_cr.11', 'The Lone Star Referendum',
   p('Polls give the Leave side 48 percent and rising. The Pentagon reports that the Texas National Guard has stopped answering emails. The Kantian Republic of East Texas has published a pamphlet arguing that secession cannot be willed as a universal law. Nobody in Austin read it.',
     'We can stop the vote by force, buy Texas off, or let them vote and pray.'),
   [('Send federal troops to Austin', 'trigger = { NOT = { has_global_flag = USA_cr_lg_texas_army } }\n' + U(-8) + '\nadd_war_support = 0.05', 'base = 2'),
    ('Offer Texas a special status deal', U(2) + '\n' + D(1) + '\n' + L('texas_army'), 'base = 4'),
    ('Let them vote, it is non binding', 'random_list = {\n\t55 = { ' + U(-4).replace('\n', ' ') + ' }\n\t45 = { ' + U(-12).replace('\n', ' ') + ' every_country = { news_event = { id = USA_cr.61 } } }\n}', 'base = 3')], pic='GFX_report_event_election_vote')
ev('USA_cr.61', 'Texas Votes to Leave',
   p('By 51 to 49 percent Texas has voted to leave the United States. The vote is non binding. Texas has decided it is binding anyway.',
     'Fireworks over Austin, silence in Washington. In Olecko, an old man at the bus station said ‘it begins’ and went back to his crossword.'),
   [('Yeehaw?', '')], kind='news_event', pic='GFX_news_event_INS_declaration_of_independence')

# 12
focus('USA_cr_grid', 'GFX_focus_generic_electrification', 5, 'The Grid Cannot Hold',
      'The new AI data centers eat more electricity than entire states. This summer the grid collapsed in eleven states at once. Hospitals are on generators. The data centers are not, because they bought all the generators.', 12)
ev('USA_cr.12', 'Lights Out',
   p('The Department of Energy says there is enough power for the data centers or for the suburbs. Not both. One of those data centers runs the President.',
     'Canada has politely offered to sell us electricity. Politely and at four times the price.'),
   [('Cut the suburbs, the servers stay on', U(-6) + '\nadd_political_power = 50', 'base = 3'),
    ('Shut down the data centers, the President too', 'add_timed_idea = { idea = USA_cr_blackout days = 90 }\n' + U(2) + '\nadd_political_power = -100', 'base = 3'),
    ('Buy power from Canada', U(1) + '\n' + D(1.5) + '\nCAN = { add_opinion_modifier = { target = ROOT modifier = medium_increase } }', 'base = 3')], pic='GFX_report_event_generic_factory')

# 13
focus('USA_cr_primaries', 'GFX_focus_usa_voter_registration_act', 5, 'Primary Season',
      'The 2028 campaign has started. Trump is back on the road with rallies in stadiums, a gold escalator and a promise to ‘unplug’ the President. AI Biden is campaigning too, in eight languages at once, all of them slightly wrong.', 13)
ev('USA_cr.13', 'Can He Run?',
   p('Six states have filed lawsuits to keep Trump off the ballot. Twelve states have filed lawsuits to keep AI Biden off the ballot, because ‘a clanker cannot be president’. A judge in Ohio has ruled that neither of them exists.',
     'Our lawyers say we can push the ballot bans through. Our advisers say that if we do, the losing side will never accept the result.'),
   [('Push the ballot bans', U(-10) + '\nadd_political_power = 75\n' + L('ballot_ban'), 'base = 1'),
    ('Let the voters decide', U(-3), 'base = 4'),
    ('Propose a live televised debate', 'random_list = {\n\t40 = { ' + U(3).replace('\n', ' ') + ' }\n\t60 = { ' + U(-6).replace('\n', ' ') + ' }\n}', 'base = 3')], pic='GFX_report_event_generic_rally')

# 14
focus('USA_cr_militias', 'GFX_focus_SWI_patriotic_shooting_clubs', 5, 'A Well Regulated Militia',
      'In the forests of Michigan, the deserts of Arizona and the suburbs of Atlanta, men in camouflage are drilling every weekend. They have radios, drones and a group chat with eighty thousand members. They say they are ready. They do not say for what.', 14)
ev('USA_cr.14', 'The Militias Organise',
   p('The FBI estimates there are now more armed militiamen in the country than active soldiers in the army. Half of them were in the army. The other half have watched a lot of YouTube.',
     'Disarm them and we may start the war ourselves. Deputise them and we hand them a badge. Ignore them and they will choose their own side.'),
   [('Disarm them, by force if needed', U(-7) + '\nadd_stability = -0.05\n' + L('militia_dis'), 'base = 2'),
    ('Deputise them as federal reserves', U(3) + '\n' + L('militia_dep'), 'base = 3'),
    ('Watch them. Just watch', U(-4), 'base = 4')], pic='GFX_report_event_fascist_militia')

# 15
focus('USA_cr_governors', 'GFX_goal_generic_national_unity', 5, 'The Governors Pact',
      'A last idea: bring all fifty governors to Philadelphia, lock the doors like in 1787 and do not let them out until they sign something. Anything. Even a pizza order, if all fifty sign it.', 15)
ev('USA_cr.15', 'Philadelphia, Again',
   p('Forty one governors came. Nine sent a video message, three of them filmed in a pickup truck. The air conditioning broke on the first day, just like in 1787, which the historians call a good sign.',
     'After three days a draft of a new compact is on the table. It promises more power to the states, a truce in the courts and a free hot dog for every citizen. It is not much. It might be enough for a year.'),
   [('Sign it, whatever the price', U(8) + '\n' + D(2) + '\nadd_political_power = -100\n' + L('pact'), 'base = 4'),
    ('Sign only the hot dog part', U(2) + '\nadd_political_power = -25', 'base = 3'),
    ('Walk out, we owe them nothing', U(-6) + '\nadd_political_power = 50', 'base = 1')], pic='GFX_report_event_generic_sign_treaty1')

# 16
focus('USA_cr_continuity', 'GFX_focus_usa_build_the_pentagon', 5, 'Continuity of Government',
      'Nobody says it out loud in the White House, but there is a binder on every desk now. It is called ‘Continuity of Government’ and it describes what happens if, in November, there is no more government to continue.', 16)
ev('USA_cr.16', 'If the Center Does Not Hold',
   p('The binder lists three plans. Plan Mountain: the government moves to the bunker under Mount Weather and keeps working underground. Plan Manhattan: the paperwork, the archives and the nuclear codes go to New York, the only city that thinks it is the capital anyway. Plan Nothing: we trust the American people.',
     'The Chief of Staff says nobody has picked Plan Nothing since 1861.'),
   [('Plan Mountain: into the bunker', U(-2) + '\n' + L('cog_bunker'), 'base = 4'),
    ('Plan Manhattan: give it to New York', U(-2) + '\n' + L('cog_ny'), 'base = 2'),
    ('Plan Nothing: trust the people', U(2) + '\nadd_stability = -0.05', 'base = 2')], pic='GFX_report_event_generic_conference')

# 17 (zwykle nieosiągalny przed listopadem 2028)
focus('USA_cr_election', 'GFX_focus_NOR_vote_of_no_confidence', 3, 'Election Day',
      'If you are reading this, the Union somehow lasted until election day. Somebody, somewhere, still believes in voting. This focus is for them.', 17,
      avail='date > 2028.10.15')
ev('USA_cr.17', 'The Polls Are Open',
   p('Long lines, broken machines, and a guy in a bald eagle costume handing out water. For one day, the whole country does the same thing at the same time.',
     'It will not last. But it happened.'),
   [('God bless America', U(5), 'base = 10')], pic='GFX_report_event_usa_election_generic')

# 18
focus('USA_cr_last', 'GFX_focus_generic_government_in_exile', 3, 'Last Flight of Air Force One',
      'Air Force One is fuelled and waiting. Where it flies is the last decision the United States of America will make as one country.', 18)
ev('USA_cr.18', 'Wheels Up',
   p('The plane circles over Washington one last time. The pilot asks for a destination. The President, or whatever is left of the model, answers ‘home’. The pilot asks which one.',
     'Nobody on board knows the answer anymore.'),
   [('...', U(-5), 'base = 10')], pic='GFX_report_event_usa_funeral')


def RL(*a):
    # losowy wynik w jednej linii na wariant
    return 'random_list = {\n' + '\n'.join(f'\t{w} = {{ {e.replace(NL, " ")} }}' for w, e in a) + '\n}'


# ---------- lewe skrzydło: Main Street ----------
focus('USA_cr_printer', 'GFX_focus_CHL_strengthen_the_central_bank', 4, 'Brrr Goes the Printer',
      'The Federal Reserve has a printer in the basement. Technically it is not supposed to be used for this. Technically a lot of things in Washington are not supposed to be used for this.',
      eff='add_political_power = 75\n' + D(1.5) + '\n' + U(2) + '\n' + TT('USA_cr_unlock_print_tt', 'Unlocks the decision §YPrint Money§!.'))

focus('USA_cr_farm_bailout', 'GFX_focus_generic_farmland', 5, 'Bail Out the Farmers',
      'Soybean farmers in Iowa lost their buyers in the trade war. Their tractors are parked across the interstate and they are not moving until somebody pays for the harvest. Washington can pay them, or replace them.',
      eff=D(1.5) + '\n' + U(4) + '\n' + L('farm_bail'), mx=['USA_cr_farm_robots'])

focus('USA_cr_farm_robots', 'GFX_focus_generic_money_for_equipment', 5, 'Robot Farmers',
      'A tech company offers self driving combines that never sleep, never vote and never park on the interstate. They do sometimes drive into Nebraska on their own, but the company calls it a feature.',
      eff=D(-0.5) + '\n' + U(-3) + '\n' + L('robots'), mx=['USA_cr_farm_bailout'])

focus('USA_cr_hollywood', 'GFX_focus_SIA_sala_chaloem_thai_movie_theater', 5, 'Hollywood Does Its Part',
      'The studios agreed to make one patriotic blockbuster a month. The first one is about a bald eagle who teaches two senators to love each other. It cost 400 million dollars and the eagle is CGI, because the real one bit the director.',
      eff=D(0.5) + '\n' + H(3) + '\n' + U(2))

focus('USA_cr_strike', 'GFX_focus_ITA_workers_unions', 5, 'The General Strike',
      'Somebody posted ‘what if we all just did not go to work on Monday’ and forty million people liked it. Then they did it.', 19)
ev('USA_cr.19', 'Everybody Clocks Out',
   p('Truckers, teachers, nurses and the guys who fix the escalators in the Pentagon walked out on the same Monday. Amazon tried to deliver the strike notices by drone. The drones joined the strike.',
     'The unions want a raise, the bosses want the army, and the President wants to know what a Monday is.'),
   [('Give them the raise', D(1.5) + '\n' + U(4), 'base = 4'),
    ('Send the Guard to drive the trucks', U(-5) + '\nadd_stability = 0.03\nadd_war_support = 0.03', 'base = 2'),
    ('Replace them with AI, like the President', U(-7) + '\n' + D(-1), 'base = 1')], pic='GFX_report_event_worker_protests')

focus('USA_cr_crypto', 'GFX_focus_RAJ_institutional_money_laundering', 5, 'Strategic Bitcoin Reserve',
      'Somebody in Treasury has an idea. The idea is to put the gold of Fort Knox into a memecoin with George Washington in sunglasses on it. The idea has three thousand retweets and one of them is from the President.', 20)
ev('USA_cr.20', 'To the Moon, or to Fort Knox',
   p('The USA Coin launched at nine in the morning. By noon it was worth more than Argentina. By two it was worth less than a kebab in Choroszcz. The chart looks like the skyline of Manhattan, if Manhattan had an earthquake.',
     'Treasury asks whether to hold, sell, or pretend it never happened.'),
   [('Diamond hands. HODL', TT('USA_cr_coin_tt', 'It is a coin flip, literally:') + '\n' + RL((50, D(-3) + '\n' + U(3)), (50, D(3) + '\n' + U(-4))), 'base = 3'),
    ('Sell at the top. Is this the top?', D(-1) + '\n' + U(-2), 'base = 4'),
    ('Rug pull our own coin', D(-2) + '\n' + U(-6) + '\nadd_political_power = 50', 'base = 1')], pic='GFX_report_event_generic_stock_traders')

focus('USA_cr_pension', 'GFX_focus_ETH_the_state_bank_of_ethiopia', 5, 'The Trust Fund Runs Dry',
      'Social Security was supposed to run out in 2033. It heard about the debt and decided to run out early.' + P + '§YSkipped if the National Debt is below 39 trillion§! (the actuaries find one more trick).', 21,
      bypass='check_variable = { USA_debt < 39 }')
ev('USA_cr.21', 'Grandma Has Questions',
   p('Seventy million retirees opened their checks this month and found a little less money and a QR code for a coupon. AARP called a march on Washington. It is the slowest and most dangerous march in American history.',
     'Every option costs somebody something. The retirees vote. All of them. Every single time.'),
   [('Pay them in full, borrow the rest', D(2) + '\n' + U(3), 'base = 4'),
    ('Raise the retirement age to 75', U(-6) + '\nadd_political_power = 50', 'base = 2'),
    ('Means testing, but only in Florida', U(-3) + '\n' + D(-0.5), 'base = 2')], pic='GFX_report_event_american_hunger_march')

focus('USA_cr_church', 'GFX_focus_PHI_philippine_independent_church', 5, 'Megachurch Revival',
      'A televangelist in Texas says the Union will be saved by prayer, a donation of 99.99 dollars and his new private jet. Forty thousand people come to his stadium every Sunday. They leave united. Mostly against the North.',
      eff=H(2) + '\n' + U(2) + '\n' + L('church'))

focus('USA_cr_heartland', 'GFX_focus_USA_uncle_sam', 5, 'The Heartland Tour',
      'The President will visit every county that still has a diner. The plan is to shake hands, eat pie and say ‘folks’ at least four hundred times. The Secret Service is worried about the pie.',
      eff=U(3) + '\n' + TT('USA_cr_unlock_rally_tt', 'Unlocks the decision §YRally in a Swing State§!.'))

focus('USA_cr_pardons', 'GFX_focus_AUS_release_imprisoned_leaders', 5, 'The Pardon Spree',
      'The White House legal team found out that the President can pardon anyone for anything. Nobody knows who told them. Everybody knows who is on the list.', 22)
ev('USA_cr.22', 'Pardon Me?',
   p('The list started with three names. It now has nine thousand, including a turkey, a Minecraft streamer and, by mistake, the President.',
     'Pardons buy loyalty. They also tell everybody that the law is now a suggestion.'),
   [('Pardon our friends only', U(-4) + '\nadd_political_power = 75', 'base = 3'),
    ('Pardon everyone. Clean slate', U(2) + '\nadd_stability = -0.05\n' + L('pardoned'), 'base = 2'),
    ('Pardon nobody, not even the turkey', U(-1) + '\nadd_political_power = -25', 'base = 4')], pic='GFX_report_event_generic_read_write')

focus('USA_cr_third_party', 'GFX_focus_generic_blue_flags', 5, 'A Third Party',
      'A billionaire, a retired general and a guy who went viral for fixing potholes have founded the Common Sense Party. Their logo is a handshake. Both parties already call it a fist.', 23)
ev('USA_cr.23', 'The Common Sense Party',
   p('Polls give the new party fourteen percent, which is more than Congress. Its whole program is ‘less of this’. Its founder promised to unite America, or at least to buy it.',
     'We can endorse them, steal their ideas, or crush them before they grow.'),
   [('Endorse them, they might be the bridge', H(3) + '\n' + U(1) + '\nadd_political_power = -50', 'base = 3'),
    ('Steal their ideas, all three of them', U(2), 'base = 4'),
    ('Sue them off the ballot', U(-4) + '\nadd_political_power = 50', 'base = 2')], pic='GFX_report_event_generic_rally2')

focus('USA_cr_bunkers', 'GFX_focus_usa_recruit_the_free_corps', 5, 'Prepper Nation',
      'Canned beans are sold out from Maine to Arizona. Home Depot opened a new section called ‘Bunkers and Lifestyle’. One in four Americans has a go bag. The other three have two.', 24)
ev('USA_cr.24', 'Beans, Bullets, Bandwidth',
   p('The prepper economy is the only part of the economy that is growing. Families dig shelters in their backyards, and in a suburb of Phoenix two of them dug into each other and now share a bunker and a wifi password.',
     'Washington can tax it, fund it or join it.'),
   [('Tax the bunkers', D(-1) + '\n' + U(-3), 'base = 3'),
    ('Federal grants for shelters', D(1) + '\n' + U(2) + '\n' + L('preppers'), 'base = 3'),
    ('Build a nicer one for the President', U(-2) + '\nadd_political_power = -25\n' + L('cog_bunker'), 'base = 3')], pic='GFX_report_event_generic_defensive_preparations')

focus('USA_cr_lifeboats', 'GFX_focus_USA_fleet', 5, 'Lifeboats',
      'Nobody calls it a plan for after the Union. They call it ‘logistics’. Warehouses in four regions are quietly filled with rifles, boots and MREs, just in case somebody needs them in November. Somebody will.',
      eff=U(-2) + '\n' + TT('USA_cr_unlock_stash_tt', 'Unlocks the §YSecret Warehouse§! decisions: pick who gets the guns when the Union falls.'))

# ---------- prawe skrzydło: bezpieczeństwo, technologia, zagranica ----------
focus('USA_cr_briefing', 'GFX_focus_SWE_radiotjanst', 4, 'The Press Secretary Is Also AI',
      'A second model was hired to explain what the first model meant. It answers every question with ‘great question’ and a three point plan. Reporters hate it. Viewers love it.',
      eff=U(1) + '\nset_country_flag = USA_cr_spin\n' + TT('USA_cr_spin_tt', 'The decision §YAddress the Nation§! glitches much less often.'))

focus('USA_cr_leaks', 'GFX_goal_generic_intelligence_exchange', 5, 'The Leakers Club',
      'Classified Pentagon documents keep appearing on a Discord server for fans of a tank game. Every time somebody says the in game tank is wrong, somebody else posts the real manual to prove it.', 25)
ev('USA_cr.25', 'Leaked, Again',
   p('This week the server got the nuclear posture review, two war plans and the lunch menu of the Joint Chiefs. A moderator from Elk banned the leaker, unbanned him and asked for more.',
     'The leaks show that the government is preparing for a civil war. Which, to be fair, it is.'),
   [('Arrest the whole server', U(-3) + '\nadd_war_support = 0.03', 'base = 3'),
    ('Confirm everything, own the story', U(2) + '\nadd_stability = -0.03', 'base = 3'),
    ('Leak fake documents to confuse them', U(-1) + '\nadd_political_power = 25', 'base = 3')], pic='GFX_report_event_journalists_speech')

focus('USA_cr_cyber', 'GFX_focus_generic_radio_communication', 5, 'Bots From the Steppe',
      'CyberEntropia found out that the cheapest way to destroy a superpower is to argue with it in the comments. Its steam powered troll farms post forty million messages a day, in perfect Texan.', 26)
ev('USA_cr.26', 'The Comment Section War',
   p('Half of the accounts arguing about secession turned out to be bots from CyberEntropia. The other half are real people arguing with the bots and winning, which nobody in the Kremlin counted on.',
     'Entropia denied everything in a post that was liked by four million accounts created yesterday.'),
   [('Hack them back', U(2) + '\nadd_war_support = 0.03\nSOV = { add_opinion_modifier = { target = ROOT modifier = medium_decrease } }', 'base = 3'),
    ('Shut down social media for a week', U(3) + '\nadd_stability = -0.05\nadd_political_power = -50', 'base = 2'),
    ('Hire the bots to post for us', U(1) + '\n' + D(0.5), 'base = 3')], pic='GFX_report_event_generic_research_lab')

focus('USA_cr_watchlists', 'GFX_focus_SWI_federal_police', 5, 'The Watchlists',
      'The FBI proposes one list of everyone dangerous. The first draft had two hundred million names. The second draft was shorter, but only because the printer broke.',
      eff=U(2) + '\nadd_stability = 0.03\nadd_timed_idea = { idea = USA_cr_security_state days = 180 }', mx=['USA_cr_whistle'])

focus('USA_cr_whistle', 'GFX_focus_BRA_repeale_national_security_law', 5, 'Protect the Whistleblowers',
      'Let the leakers talk, let the press print it and let the people decide. A radical idea, last tried in 1971. The Pentagon asked if it can at least keep the lunch menus secret.',
      eff=H(3) + '\n' + U(-1) + '\nadd_political_power = -50', mx=['USA_cr_watchlists'])

focus('USA_cr_space', 'GFX_focus_JAP_radio_guided_missiles', 5, 'Mars Will Fix This',
      'A billionaire promises that a colony on Mars will give Americans a common dream again. His rocket exploded twice this year. Both explosions had better ratings than the State of the Union.',
      eff=H(2) + '\n' + D(1) + '\n' + U(1))

focus('USA_cr_drones', 'GFX_focus_usa_escort_fighters', 5, 'Lights Over New Jersey',
      'Strange drones fly over New Jersey every night. The Pentagon says they are not ours. The FAA says they are not anybody. A man in Trenton says they are his, and he is lying.', 27)
ev('USA_cr.27', 'What Is Flying Over Jersey?',
   p('Hundreds of witnesses, thousands of blurry videos and one clear photo that turned out to be Venus. Theories range from CyberEntropia to aliens to Dejvonian scouts looking for new markets for Prawda furniture.',
     'Whatever they are, people want somebody to shoot at them.'),
   [('Shoot them down', TT('USA_cr_drone_tt', 'If we hit something real:') + '\n' + RL((60, U(3) + '\nadd_war_support = 0.03'), (40, U(-4))), 'base = 3'),
    ('Tell the truth: we have no idea', U(-3) + '\n' + H(1), 'base = 3'),
    ('Say they are ours. Totally ours', U(1) + '\nadd_political_power = -25', 'base = 3')], pic='GFX_report_event_generic_military_parade')

focus('USA_cr_canada', 'GFX_focus_attack_canada', 5, 'The 51st State',
      'Nothing unites a country like a common enemy, and nobody is more common than Canada. The President started calling the Prime Minister ‘Governor’. Ottawa answered with a strongly worded apology.',
      eff=U(5) + '\nadd_war_support = 0.05\nCAN = { add_opinion_modifier = { target = ROOT modifier = large_decrease } }\n' + L('canada_claim'), mx=['USA_cr_mexico'])

focus('USA_cr_mexico', 'GFX_focus_attack_mexico', 5, 'Bomb the Cartels',
      'A short, clean war against the cartels, with good drone footage. Every president promises one. The Pentagon promises it will take two weeks. The Pentagon said that in 2001.',
      eff=U(4) + '\nadd_war_support = 0.05\nMEX = { add_opinion_modifier = { target = ROOT modifier = large_decrease } }\n' + L('border_war'), mx=['USA_cr_canada'])

focus('USA_cr_nukes', 'GFX_focus_generic_nuclear_development', 5, 'Who Holds the Football?',
      'The nuclear football is a briefcase that follows the President everywhere. The President is a server. For two years a military aide has followed a server rack around Virginia, and he is starting to ask questions.', 28)
ev('USA_cr.28', 'The Football',
   p('If the Union breaks, five thousand warheads break with it. The Joint Chiefs want a plan. One general wants to give the codes to the states, ‘so it is fair’. He was escorted out, but he took notes with him.',
     'There is no good answer. There are only answers with fewer craters.'),
   [('Washington keeps every warhead', U(-3) + '\n' + L('nukes_fed'), 'base = 4'),
    ('Split them, so nobody dares', U(-5) + '\n' + L('nukes_split'), 'base = 1'),
    ('Dismantle everything', U(2) + '\nadd_political_power = -100', 'base = 2')], pic='GFX_report_event_generic_conference')

focus('USA_cr_alaska', 'GFX_focus_SOV_recover_alaska', 5, 'Alaska Has a Price',
      'Alaska noticed that it is closer to CyberEntropia than to Washington, and that CyberEntropia pays its trolls on time. The governor in Juneau sent a letter. The letter contains a price.', 29)
ev('USA_cr.29', 'An Offer From Juneau',
   p('Alaska will stay loyal for a bigger oil dividend, a new pipeline and a promise that nobody in Washington will ever again call it ‘the big one on the left’. Entropia sent a counteroffer with a steam engine on it.',
     'The money is not there. Soon, neither will be Alaska.'),
   [('Pay them, every barrel', D(1.5) + '\n' + U(2) + '\n' + L('alaska_pipe'), 'base = 3'),
    ('Alaska is not for sale', U(-3) + '\nadd_war_support = 0.03', 'base = 4'),
    ('Sell Entropia the Aleutians instead', D(-2) + '\n' + U(-6) + '\nSOV = { add_opinion_modifier = { target = ROOT modifier = medium_increase } }', 'base = 1')], pic='GFX_report_event_generic_factory')

focus('USA_cr_pentagon', 'GFX_focus_CZE_army_reform', 5, 'The Loyalty Spreadsheets',
      'The Pentagon keeps three spreadsheets of which generals are loyal to whom. They disagree with each other. The fourth spreadsheet, about who has seen the other three, is the most dangerous document in America.', 30)
ev('USA_cr.30', 'Column F: Loyal To',
   p('Column F lists every general and his loyalty: Washington, his state, his pension or ‘vibes’. Most of them wrote ‘vibes’. A colonel from Fort Bragg wrote ‘Dejv’, and nobody knows what it means.',
     'We can purge the disloyal, keep the army out of it, or let every officer pick a side now, while the coffee is still hot.'),
   [('Purge them. Loyal officers only', U(-5) + '\n' + L('pentagon_purge'), 'base = 3'),
    ('Keep the army out of politics', U(-1), 'base = 4'),
    ('Let them choose, honestly', U(2) + '\n' + L('pentagon_free'), 'base = 2')], pic='GFX_report_event_generic_conference')

focus('USA_cr_farewell', 'GFX_focus_generic_treaty', 5, 'The Farewell Address',
      'In 1796 Washington warned the young nation against factions. Somebody suggests reading his farewell address again on national TV. The network asks if it can be cut to sixty seconds, vertical.',
      eff=H(2) + '\n' + U(3) + '\n' + L('farewell'))

# ---------- wybór watażki dla gracza (2 miesiące przed USA_civil_war.1) ----------
PICKS = [
    ('FED', 'Stay with the Federal Government', 'Washington, Maryland and whatever the bunker can hold. The last official America.'),
    ('CSA', 'Join the Confederation', 'The South has a long memory and a short temper. It will not wait for the dust to settle.'),
    ('CAL', 'Go West to California', 'Hollywood, Silicon Valley and the fifth largest economy on Earth, now with its own army.'),
    ('CAS', 'Head North to Cascadia', 'Rain, pine forests, coffee and a lot of people who always wanted their own country. Now they have one.'),
    ('MID', 'Hold the MidWest', 'Corn, Chicago and endless highways. Whoever feeds America decides who still gets to eat.'),
    ('SAN', 'Ride with San Andreas', 'The southern coast, the freeways and the fault line. Everything here is one bad day away from falling apart, and somehow it keeps going.'),
    ('IRF', 'Join the Iron Front', 'Steel towns, union halls and old factories that still remember how to build tanks. The East Coast workers have had enough.'),
]
PICK_NAMES = dict(FED='the Federal Government', CSA='the Confederation', CAL='California', CAS='Cascadia', MID='the MidWest', SAN='San Andreas', IRF='the Iron Front')
for t, nm, tt in PICKS:
    loc.add(f'USA_cr_pick_{t}_tt', f'When the Union falls in November, §Yyou will continue as {PICK_NAMES[t]}§!. {tt}')
loc.add('USA_cr_pick_none_tt', 'When the Union falls, §Ryour game as the United States ends§!.')
ev('USA_cr.70', 'The Last Autumn',
   p('The polls say it, the generals say it, even the President said it, once, between two unrelated sentences about ice cream. In November the election will not end and neither will the shouting. Then the Union will end instead.',
     'Everyone in Washington is quietly packing. Staffers update their LinkedIn, senators buy ranches in states they used to call flyover, and the Pentagon has three different loyalty spreadsheets. When the music stops, where will you be standing?'),
   [(nm, f'set_country_flag = USA_cw_pick_{t}\ncustom_effect_tooltip = USA_cr_pick_{t}_tt', 'base = 0') for t, nm, _ in PICKS] +
   [('Go down with the ship', 'set_country_flag = USA_cw_pick_none\ncustom_effect_tooltip = USA_cr_pick_none_tt', 'base = 10')],
   pic='GFX_report_event_usa_election_generic')

# ---------- progi jedności ----------
ev('USA_cr.51', 'Two Americas',
   p('A new poll shows that most Americans would not want their child to marry someone from the other party. A second poll shows most Americans would not want to live in the same state as them either.',
     'Moving companies report record business. People are not moving for jobs. They are moving to be with their own side.'),
   [('That is just polls', 'add_stability = -0.03', 'base = 5'),
    ('Launch a national unity ad campaign', 'add_political_power = -50\n' + U(2), 'base = 5')], pic='GFX_report_event_gathering_protest')
ev('USA_cr.52', 'The Neighbours Stopped Talking',
   p('Thanksgiving dinners end in fistfights. Church congregations split in two. In a small town in Pennsylvania two neighbours have built a wall between their houses, and both of them sent the bill to the federal government.',
     'The FBI reports a record number of gun sales. The second record is in ammunition.'),
   [('This is fine', 'add_stability = -0.05', 'base = 5'),
    ('Order the FBI to monitor extremist chats', U(-2) + '\nadd_political_power = 25', 'base = 5')], pic='GFX_report_event_generic_riot')
ev('USA_cr.53', 'Red, Blue and Camo',
   p('Several states have passed laws that ‘do not recognise’ federal agencies on their territory. State troopers are now escorting federal agents to the state border, politely, with rifles.',
     'On TV maps the country is no longer red and blue. It is red, blue and a growing colour the networks call ‘undecided, armed’.'),
   [('Order the agents to stay', U(-3) + '\nadd_war_support = 0.05', 'base = 5'),
    ('Pull them back, avoid a shootout', U(-1) + '\nadd_stability = -0.05', 'base = 5')], pic='GFX_report_event_generic_defensive_preparations')
ev('USA_cr.54', 'Nobody Is Coming',
   p('The governors no longer answer the phone. The Pentagon answers it, but only to say they are ‘evaluating loyalties’. The White House press secretary held a press conference to an empty room, except for one reporter from Oritopian state TV who asked for an autograph.',
     'There is no longer any doubt. The question is not if the Union falls, but who gets which piece.'),
   [('Keep working. Someone has to', 'add_political_power = -50', 'base = 5'),
    ('Start shredding the documents', 'add_stability = -0.05\nadd_political_power = 50', 'base = 5')], pic='GFX_report_event_usa_funeral')

# ---------- losowa pula kryzysów (z on_monthly) ----------
POOL = []


def crisis(n, title, desc, opts, pic):
    POOL.append(n)
    ev(f'USA_cr.{n}', title, desc, opts, pic=pic)


crisis(31, 'Eggs Cost More Than Bitcoin',
       p('A dozen eggs in Manhattan now costs more than one Bitcoin did in 2012. A woman in Ohio was arrested for smuggling chickens across the state line. The President has promised to ‘look into the egg situation’ and then recited an omelette recipe for six minutes.',
         'The opposition has made eggs the symbol of the campaign. Everyone is throwing them, which is not helping the price.'),
       [('Subsidise the eggs', D(0.5) + '\n' + U(2), 'base = 5'),
        ('Tell people to eat less eggs', U(-3), 'base = 5')], 'GFX_report_event_american_hunger_march')
crisis(32, 'Another Shooting',
       p('Another mass shooting, this time in a shopping mall in Texas. The same speeches, the same thoughts and prayers, the same debate on the same TV channels with the same guests.',
         'This time a group of senators says they are ready to make a deal. Gun owners say they are ready too, but for something else.'),
       [('Push a gun control bill', U(-4) + '\nadd_stability = 0.03', 'base = 4'),
        ('Thoughts and prayers', U(-1) + '\nadd_stability = -0.03', 'base = 6')], 'GFX_report_event_usa_funeral')
crisis(33, 'Deepfake President',
       p('A video of AI Biden declaring war on Canada went viral overnight. The White House says it is a deepfake. Experts say it is impossible to tell, because the real President is also a deepfake, technically.',
         'Canadian troops have been seen near the border, looking confused and very polite.'),
       [('Ban AI videos of the President', U(-2) + '\nadd_political_power = -25', 'base = 5'),
        ('Release an even better deepfake', U(1) + '\nadd_stability = -0.03', 'base = 5')], 'GFX_report_event_journalists_speech')
crisis(34, 'The Bridge',
       p('A bridge in Pennsylvania collapsed during rush hour. Engineers warned about it in 1998, 2007 and 2019. The reports were filed in a cabinet that was in a building that also collapsed.',
         'There are forty thousand bridges like this one.'),
       [('Infrastructure bill, a big one', D(2) + '\n' + U(3), 'base = 5'),
        ('Close the worst bridges and hope', U(-3), 'base = 5')], 'GFX_report_event_generic_ruins')
crisis(35, 'The Fed Chair Will Not Leave',
       p('The White House fired the Chair of the Federal Reserve for not cutting interest rates. The Chair refused to leave, locked himself in his office and is now setting monetary policy by sliding notes under the door.',
         'The markets are nervous. The notes are surprisingly reasonable.'),
       [('Send the Marshals to remove him', U(-3) + '\nadd_political_power = 50', 'base = 4'),
        ('Let him stay, the markets like him', U(1) + '\nadd_political_power = -50', 'base = 6')], 'GFX_report_event_generic_stock_traders')
crisis(36, 'The Map Wars',
       p('Texas redrew its electoral map in the middle of the decade to gain five seats. California answered by redrawing its map to gain five seats back. Ohio redrew its map out of habit. One district in Illinois now has the shape of a duck and includes part of Lake Michigan.',
         'Every state is now drawing. Some are using crayons.'),
       [('Ban mid decade redistricting', U(-2) + '\nadd_political_power = -50', 'base = 4'),
        ('Draw our own maps too', U(-4) + '\nadd_political_power = 50', 'base = 6')], 'GFX_report_event_generic_read_write')
crisis(37, 'The Cartels',
       p('Fentanyl was found in a vending machine in a Kentucky high school. The opposition demands drone strikes on the cartels in Mexico. Mexico demands that we stop buying the drugs. Both of them have a point, which makes this harder.',
         'The Pentagon has the target list ready.'),
       [('Strike the cartels in Mexico', U(2) + '\nadd_war_support = 0.05\nMEX = { add_opinion_modifier = { target = ROOT modifier = large_decrease } }', 'base = 4'),
        ('Fund treatment at home instead', U(-2) + '\n' + D(0.5), 'base = 6')], 'GFX_report_event_generic_military_parade')
crisis(38, 'The Hurricane',
       p('A category five hurricane hit Florida. FEMA arrived three days late, because its budget was cut and half its trucks were sold at auction to a guy in Georgia. The Governor of Florida has refused federal aid on live TV, and then asked for it in a letter.',
         'Floridians are rescuing each other with jet skis. It is the most united the state has been in decades.'),
       [('Send everything we have', D(1) + '\n' + U(3), 'base = 6'),
        ('Florida said no, respect it', U(-4), 'base = 4')], 'GFX_report_event_generic_ruins')
crisis(39, 'The Files',
       p('After years of promises, the famous Files were finally released. All nine hundred pages are black rectangles, except page 412, which is a lunch menu.',
         'Every side is sure the black rectangles prove they were right all along.'),
       [('Release the unredacted Files', U(-3) + '\nadd_stability = -0.05\nadd_political_power = 50', 'base = 4'),
        ('Say there are no more Files', U(-4), 'base = 6')], 'GFX_report_event_generic_read_write')
crisis(40, 'Insulin Day',
       p('A man from Ohio drove to Canada to buy insulin, got arrested at the border for smuggling it back and became a national hero overnight. His mugshot is now a T-shirt, a mural and a meme stock.',
         'Congress has proposed a price cap. The pharmaceutical lobby has proposed a lunch with Congress.'),
       [('Cap the price of insulin', U(3) + '\nadd_political_power = -50', 'base = 6'),
        ('Pardon him and move on', U(1), 'base = 4')], 'GFX_report_event_american_hunger_march')
crisis(41, 'Secession Is Trending',
       p('A TikTok trend called ‘which new country would you live in’ has eighty million views. Teenagers design flags for the Republic of Cascadia, the Gulf Coast Federation and the Free State of Ohio. Some of the flags are honestly very good.',
         'In Sacramento and Austin politicians have started sharing the videos. Not ironically.'),
       [('Ban the trend', U(-3) + '\nadd_political_power = -25', 'base = 4'),
        ('Ignore it, it is just kids', U(-2), 'base = 6')], 'GFX_report_event_generic_rally2')
crisis(42, 'Efficiency Department 2',
       p('The new Department of Government Efficiency Efficiency fired thirty percent of federal employees by email. Among them: the team that maintains the nuclear arsenal, the weather service and the only person who knew the password to the Treasury.',
         'Half of them have been rehired by email. The other half have not opened the email.'),
       [('Rehire everybody', D(0.5) + '\n' + U(1) + '\nadd_political_power = -25', 'base = 5'),
        ('Leaner government, keep cutting', D(-0.5) + '\n' + U(-3), 'base = 5')], 'GFX_report_event_worker_protests')
crisis(43, 'Buy Greenland, Again',
       p('Somebody in the Senate has proposed buying Greenland again. Denmark said no. Greenland said no, louder. Canada said nothing, but moved some boats.',
         'Some say it would unite the country around a big shiny project. Others say the country cannot afford eggs.'),
       [('Make an offer anyway', D(1) + '\n' + U(2) + '\nDEN = { add_opinion_modifier = { target = ROOT modifier = medium_decrease } }', 'base = 4'),
        ('Drop it, we have enough land', U(-1), 'base = 6')], 'GFX_report_event_generic_conference')
crisis(44, 'Rent Is Due',
       p('The average rent in Austin is higher than the average salary in Austin. A tent city has grown on the lawn of a state capitol, with its own mayor, its own wifi and a better approval rating than Congress.',
         'Young Americans say they have given up on owning a home. They have also given up on the Union, the polls add.'),
       [('Federal housing programme', D(1.5) + '\n' + U(3), 'base = 5'),
        ('It is a state problem', U(-3), 'base = 5')], 'GFX_report_event_gathering_protest')

# ---------- decyzje ----------
DE.cat('USA_cr_category', 'The State of the Union',
       'National Unity: §Y[?USA_unity|0]§!/100' + NL + 'Ceiling of Hope: §Y[?USA_unity_cap|0]§! (falls every month, unity can never be higher)' + NL +
       'Hope bonus: §G+[?USA_hope|0]§! (raises the ceiling for good)' + NL +
       'National Debt: §Y[?USA_debt|1]§! trillion dollars' + NL + 'Monthly decline: §R[?USA_decay|1]§! (grows with the debt)' + P +
       'The Union is coming apart. Everything we do can slow it down. Nothing we do can stop it. In November 2028 the bill comes due.',
       'icon = GFX_decision_category_generic_crisis\n# widoczna też, gdy wszystkie decyzje czekają na odnowienie\nvisible_when_empty = yes\nvisible = {\n\ttag = USA\n\tNOT = { has_global_flag = usa_civil_war_MOD }\n}')
DE.d('USA_cr_category', 'USA_cr_spending', 'Emergency Spending Package', '''available = {
	has_country_flag = USA_cr_started
}
cost = 50
days_re_enable = 90
fire_only_once = no
complete_effect = {
''' + ind(U(4) + '\n' + D(1.5), 1) + '''
}
ai_will_do = {
	base = 5
	modifier = {
		factor = 0.2
		check_variable = { USA_debt > 44 }
	}
}''', desc='Throw money at the problem. It works. For a while. The debt stays forever.', icon='GFX_decision_generic_fundraising')
DE.d('USA_cr_category', 'USA_cr_address', 'Address the Nation', '''available = {
	has_country_flag = USA_cr_started
}
cost = 30
days_re_enable = 60
fire_only_once = no
complete_effect = {
	random_list = {
		65 = {
''' + ind(U(3), 3) + '''
		}
		35 = {
			# rzecznik AI z fokusu USA_cr_briefing
			modifier = {
				factor = 0.4
				has_country_flag = USA_cr_spin
			}
			custom_effect_tooltip = USA_cr_glitch_tt
''' + ind(U(-2), 3) + '''
		}
	}
}
ai_will_do = { base = 5 }''', desc='The President speaks to the nation from the Oval Office. Usually it helps. Sometimes the model starts talking about the 1972 Super Bowl.', icon='GFX_decision_generic_political_address')
loc.add('USA_cr_glitch_tt', 'If the President glitches on live TV:')
DE.d('USA_cr_category', 'USA_cr_austerity', 'Austerity Budget', '''available = {
	has_country_flag = USA_cr_started
	check_variable = { USA_debt > 37 }
}
cost = 25
days_re_enable = 120
fire_only_once = no
complete_effect = {
''' + ind(D(-1) + '\n' + U(-3) + '\nadd_stability = -0.03', 1) + '''
}
ai_will_do = { base = 2 }''', desc='Cut spending to slow the debt. People will hate it now, so that the decline is slower later.', icon='GFX_decision_generic_consumer_goods')


def dec(id, name, desc, icon, avail, cost, cd, eff, ai='base = 3', once=False):
    # cd = dni do ponownego użycia, once = tylko raz; decyzje z fokusu ukryte do jego ukończenia
    vis = f'visible = {{\n{ind(avail, 1)}\n}}\n' if 'has_completed_focus' in avail else ''
    DE.d('USA_cr_category', id, name, vis + 'available = {\n\thas_country_flag = USA_cr_started\n' + ind(avail, 1) + '\n}\n' +
         f'cost = {cost}\n' + ('fire_only_once = yes\n' if once else f'days_re_enable = {cd}\nfire_only_once = no\n') +
         'complete_effect = {\n' + ind(eff, 1) + '\n}\nai_will_do = {\n' + ind(ai, 1) + '\n}', desc=desc, icon=icon)


dec('USA_cr_bipartisan', 'Bipartisan Dinner',
    'Invite both party leaders to the White House, serve steak and lock the doors. Nobody has ever stormed out of a free steak. Each dinner raises the Ceiling of Hope a little, for good.',
    'GFX_decision_generic_political_discourse', '', 60, 120, U(2) + '\n' + H(1))
dec('USA_cr_sell_land', 'Sell Federal Land',
    'The government owns half of Nevada. Nobody lives there, and soon nobody will own it either.',
    'GFX_decision_generic_construction', 'check_variable = { USA_debt > 40 }', 20, 180, D(-1.5) + '\n' + U(-3), 'base = 2')
dec('USA_cr_guard_riot', 'Send the Guard In',
    'A riot in some city again. Tanks on Main Street calm the streets and enrage the internet.',
    'GFX_decision_generic_military', 'check_variable = { USA_unity < 60 }', 25, 60,
    'add_stability = 0.03\nadd_war_support = 0.02\n' + U(-2), 'base = 2')
dec('USA_cr_print', 'Print Money',
    'Political power today, debt forever. The basement printer is warm and ready.',
    'GFX_decision_generic_fundraising', 'has_completed_focus = USA_cr_printer', 0, 90,
    'add_political_power = 60\n' + D(1), 'base = 3\nmodifier = {\n\tfactor = 0.2\n\tcheck_variable = { USA_debt > 44 }\n}')
dec('USA_cr_rally', 'Rally in a Swing State',
    'A stadium, a flag the size of a football field and a crowd that might be friendly. Might.',
    'GFX_decision_generic_political_rally', 'has_completed_focus = USA_cr_heartland', 40, 75,
    TT('USA_cr_rally_tt', 'If the counter protest is bigger than the rally:') + '\n' + RL((60, U(4)), (40, U(-3))))
for t, nm in STASH:
    dec(f'USA_cr_stash_{t}', f'Secret Warehouse: {nm[4:] if nm.startswith("the ") else nm}',
        f'Quietly fill a warehouse for {nm}. If somebody finds the paperwork, the rest of the country will know whose side Washington is really on.',
        'GFX_decision_generic_prepare_civil_war', 'has_completed_focus = USA_cr_lifeboats', 50, 0,
        U(-3) + '\n' + L(f'stash_{t}'), 'base = 1', once=True)

# ---------- skrypty ----------
pool_list = '\n'.join(f'''	5 = {{
		modifier = {{
			factor = 0
			has_country_flag = USA_cr_p{n}
		}}
		set_country_flag = USA_cr_p{n}
		country_event = {{ id = USA_cr.{n} days = 2 }}
	}}''' for n in POOL)
thresholds = '\n'.join(f'''if = {{
	limit = {{
		check_variable = {{ USA_unity < {v} }}
		NOT = {{ has_country_flag = USA_cr_t{i} }}
	}}
	set_country_flag = USA_cr_t{i}
	country_event = {{ id = USA_cr.{50 + i} days = 3 }}
}}''' for i, v in enumerate((60, 45, 30, 15), 1))

legacy = []
for flag, (_, parts) in LEGACY.items():
    for cond, eff in parts:
        legacy.append(f'''if = {{
	limit = {{
		has_global_flag = USA_cr_lg_{flag}
		{cond}
	}}
{ind(eff, 1)}
}}''')

effects = '''# USA 2026-2028 (gen_usa_crisis.py): licznik jedności, dług, sufit nadziei

# scope USA, on_startup
USA_cr_init = {
	set_country_flag = USA_cr_started
	set_variable = { USA_unity = 72 }
	set_variable = { USA_unity_cap = 95 }
	set_variable = { USA_debt = 38 }
	set_variable = { USA_months = 0 }
	set_variable = { USA_hope = 0 }
	add_dynamic_modifier = { modifier = USA_crisis_modifier }
	USA_cr_refresh = yes
}

# temp USA_cr_amt: zmiana jedności
USA_cr_unity = {
	add_to_variable = { USA_unity = USA_cr_amt }
	clamp_variable = {
		var = USA_unity
		min = 0
		max = USA_unity_cap
	}
	USA_cr_refresh = yes
}

# temp USA_cr_amt: zmiana długu (biliony)
USA_cr_debt = {
	add_to_variable = { USA_debt = USA_cr_amt }
	USA_cr_refresh = yes
}

# temp USA_cr_amt: zmiana premii nadziei (stale podnosi sufit)
USA_cr_hope = {
	add_to_variable = { USA_hope = USA_cr_amt }
	USA_cr_cap = yes
}

# sufit nadziei: 95 - 2.5 na miesiąc + premia, w listopadzie 2028 około 10 + premia
USA_cr_cap = {
	set_variable = { USA_unity_cap = USA_months }
	multiply_variable = { USA_unity_cap = -2.5 }
	add_to_variable = { USA_unity_cap = 95 }
	add_to_variable = { USA_unity_cap = USA_hope }
	clamp_variable = {
		var = USA_unity_cap
		min = 5
		max = 100
	}
}

USA_cr_refresh = {
	# spadek miesięczny = 0.8 + 0.3 za każdy bilion ponad 38
	set_variable = { USA_decay = USA_debt }
	subtract_from_variable = { USA_decay = 38 }
	multiply_variable = { USA_decay = 0.3 }
	add_to_variable = { USA_decay = 0.8 }
	clamp_variable = {
		var = USA_decay
		min = 0.5
		max = 4
	}
	# kary rosną wraz z upadkiem
	set_variable = { USA_cr_stab = USA_unity }
	subtract_from_variable = { USA_cr_stab = 100 }
	divide_variable = { USA_cr_stab = 300 }
	set_variable = { USA_cr_pp = USA_unity }
	subtract_from_variable = { USA_cr_pp = 100 }
	divide_variable = { USA_cr_pp = 250 }
	set_variable = { USA_cr_ws = 100 }
	subtract_from_variable = { USA_cr_ws = USA_unity }
	divide_variable = { USA_cr_ws = 400 }
}

# scope USA, co miesiąc do wojny domowej
USA_cr_tick = {
	add_to_variable = { USA_months = 1 }
	USA_cr_cap = yes
	add_to_variable = { USA_debt = 0.15 }
	USA_cr_refresh = yes
	subtract_from_variable = { USA_unity = USA_decay }
	clamp_variable = {
		var = USA_unity
		min = 0
		max = USA_unity_cap
	}
	USA_cr_refresh = yes
''' + ind(thresholds, 1) + '''
	if = {
		limit = {
			date > 2026.2.1
			NOT = { has_country_flag = USA_cr_pool_cd }
		}
		random_list = {
			55 = { }
''' + ind(pool_list, 2) + '''
		}
		set_country_flag = { flag = USA_cr_pool_cd days = 45 }
	}
}

# scope USA, w USA_civil_war.1 przed aneksją resztek: gracz przechodzi na watażkę z USA_cr.70
USA_cr_switch_player = {
''' + ind('\n'.join(f'''if = {{
	limit = {{
		is_ai = no
		has_country_flag = USA_cw_pick_{t}
		country_exists = {t}
	}}
	{t} = {{ change_tag_from = ROOT }}
}}''' for t, _, _ in PICKS), 1) + '''
}

# scope watażka, raz po wybuchu wojny domowej: skutki wyborów z drzewka USA
USA_cr_legacy = {
''' + ind('\n'.join(legacy), 1) + '''
}
'''

dyn = '''# USA 2026-2028 (gen_usa_crisis.py)
USA_crisis_modifier = {
	icon = GFX_idea_generic_usa_conflict
	enable = { always = yes }
	stability_factor = USA_cr_stab
	political_power_factor = USA_cr_pp
	war_support_factor = USA_cr_ws
}
'''
loc.add('USA_crisis_modifier', 'The Unravelling')

onact = '''# USA 2026-2028 (gen_usa_crisis.py): licznik jedności i spadek po drzewku dla watażków
on_actions = {
	on_startup = {
		effect = {
			if = {
				limit = { country_exists = USA }
				USA = {
					USA_cr_init = yes
					# wojna domowa: 1034 dni + do 29 (USA_on_actions.txt), wybór 60 dni wcześniej
					country_event = { id = USA_cr.70 days = 974 }
				}
			}
		}
	}
	on_monthly = {
		effect = {
			if = {
				limit = {
					tag = USA
					has_country_flag = USA_cr_started
					NOT = { has_global_flag = usa_civil_war_MOD }
				}
				USA_cr_tick = yes
			}
		}
	}
	on_weekly = {
		effect = {
			if = {
				limit = {
					has_global_flag = usa_civil_war_MOD
					is_USA_civil_war_warlord = yes
					NOT = { has_country_flag = USA_cr_legacy_done }
				}
				set_country_flag = USA_cr_legacy_done
				USA_cr_legacy = yes
			}
		}
	}
}
'''

tree = '''# USA 2026-2028: linearne drzewko upadku (generowane przez generatory/gen_usa_crisis.py)
focus_tree = {
	id = usa_focus
	country = {
		factor = 0
		modifier = {
			add = 10
			tag = USA
		}
		modifier = {
			add = 10
			original_tag = USA
		}
	}
	default = no
	continuous_focus_position = { x = 50 y = 1600 }

''' + FO.text() + '\n}\n'

FO.check(strict=True)
days = sum(d['cost'] for d in FO.F) * 7
write_script(MOD + '/common/national_focus/usa.txt', tree)
write_script(MOD + '/events/USA_crisis_events.txt', EV.text('# USA 2026-2028 (gen_usa_crisis.py)\n'))
write_script(MOD + '/common/scripted_effects/USA_crisis_effects.txt', effects)
write_script(MOD + '/common/on_actions/USA_crisis_on_actions.txt', onact)
write_script(MOD + '/common/dynamic_modifiers/USA_crisis.txt', dyn)
write_script(MOD + '/common/ideas/USA_crisis.txt', ID.text('# USA 2026-2028 (gen_usa_crisis.py)\n'))
write_script(MOD + '/common/decisions/categories/USA_crisis_categories.txt', DE.cats_text('# USA 2026-2028 (gen_usa_crisis.py)\n'))
write_script(MOD + '/common/decisions/USA_crisis_decisions.txt', DE.text('# USA 2026-2028 (gen_usa_crisis.py)\n'))
loc.rows = [r.replace('‘', "'").replace('’', "'") for r in loc.rows]
loc.write(MOD + '/localisation/english/USA_crisis_l_english.yml')
print(len(FO.F), 'fokusow,', days, 'dni (wojna domowa ok. 1034-1063 dnia),', len(POOL), 'kryzysow w puli')
