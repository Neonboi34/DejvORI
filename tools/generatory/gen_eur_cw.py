# Wojna domowa w Aurelistanie (2026-10-20, pomysł autora): udany zamach Królisia (EUR_krolis.5) rozbija Aurelistan.
# Strony: Krolisia (KRS, stan 63), Aurelia (EUR, 86), Śląsk (SIL, 1121 1122 1123 66), Gdańsk (DNZ),
# Pandom (PND, 1117), Nowosolna Milicja (NSM, 68), Dynoxia (DYN, 1120). Każdy z każdym, claimy na wszystko.
# SIL i DNZ wychodzą z Unii, EUR opuszcza frakcję Unii na czas wojny, więc Unia nie bierze udziału.
# Drzewko Królisia (KRS) też tutaj. Lore Pandoma, Nowosolnej i Dynoxii nieznane: teksty neutralne, portrety klasyczne.
# użycie: python -I gen_eur_cw.py "<folder moda>"
import sys, os, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdxgen import *
from PIL import Image, ImageDraw

MOD = sys.argv[1]
M = lambda *p: os.path.join(MOD, *p)
gfx = Gfx(MOD)
loc = Loc()
FO = Focuses(gfx, loc)
EV = Events(gfx, loc)
DE = Decisions(gfx, loc)
ID = Ideas(gfx, loc)
P = NL + NL
HDR = '# wygenerowane przez gen_eur_cw.py (generatory), nie edytuj ręcznie\n'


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


# =====================================================================
# NOWE TAGI
# =====================================================================
# (tag, plik, nazwa, przym., stan, kolor, ideologia partii, podideologia lidera, lider, imię lidera, portret, dywizje, manpower)
NEW = [
    ('KRS', 'Krolisia', 'Krolisia', 'Krolisian', 63, (232, 226, 210), 'fascism', None, 'EUR_krolis', None, None, 16, 400000),  # było 10 / 250000: wojna stawała (autor 2026-10-20)
    ('PND', 'Pandom', 'Pandom', 'Pandomian', 1117, (112, 18, 168), 'neutrality', 'despotism', 'PND_pandom', 'Pandom',
     'gfx/leaders/Europe/portrait_europe_generic_4.dds', 6, 120000),
    ('NSM', 'NowosolnaMilicja', 'Nowosolna Militia', 'Nowosolnan', 68, (34, 92, 44), 'neutrality', 'despotism', 'NSM_commandant',
     'The Nowosolna Commandant', 'gfx/leaders/Europe/portrait_europe_generic_land_19.dds', 6, 120000),
    ('DYN', 'Dynoxia', 'Dynoxia', 'Dynoxian', 1120, (182, 132, 222), 'democratic', 'conservatism', 'DYN_dynoxia', 'Dynoxia',
     'gfx/leaders/Europe/portrait_europe_generic_5.dds', 6, 120000),
]
NEW_TAGS = [n[0] for n in NEW]
FIGHTERS = ['KRS', 'EUR', 'SIL', 'DNZ', 'PND', 'NSM', 'DYN']
PROV = {63: 6309, 1117: 6282, 68: 444, 1120: 3572}
IDEOS = ['democratic', 'communism', 'fascism', 'neutrality']
# Śląsk i Gdańsk też dostają armię na start wojny (autor 2026-10-27): (tag, nazwa, przym., prowincja stolicy, dywizje, manpower)
OLD = [('SIL', 'Silesia', 'Silesian', 11467, 6, 120000), ('DNZ', 'Danzig', 'Danzig', 362, 6, 120000)]


def write_oob(tag, name, adj, prov, divs):
    u = [HDR + f'# {name}: siły na start wojny domowej (load_oob w EUR_cw_start)',
         'division_template = {\n\tname = "' + f'{adj} Militia' + '"\n\tdivision_names_group = GER_Inf_01\n\tregiments = {\n'
         '\t\tinfantry = { x = 0 y = 0 }\n\t\tinfantry = { x = 0 y = 1 }\n\t\tinfantry = { x = 0 y = 2 }\n'
         '\t\tinfantry = { x = 1 y = 0 }\n\t\tinfantry = { x = 1 y = 1 }\n\t\tinfantry = { x = 1 y = 2 }\n\t}\n\tsupport = {\n\t\tartillery = { x = 0 y = 0 }\n\t}\n}',
         'units = {']
    for i in range(divs):
        u.append(f'\tdivision = {{\n\t\tdivision_name = {{\n\t\t\tis_name_ordered = yes\n\t\t\tname_order = {i + 1}\n\t\t}}\n'
                 f'\t\tlocation = {prov}\n\t\tdivision_template = "{adj} Militia"\n\t\tstart_experience_factor = 0.4\n\t}}')
    u.append('}')
    write_script(M('history', 'units', f'{tag}_2026.txt'), '\n'.join(u) + '\n')


for tag, name, adj, prov, divs, mp in OLD:
    write_oob(tag, name, adj, prov, divs)

for tag, fname, name, adj, st, col, party, sub, leader, lname, port, divs, mp in NEW:
    # common/countries
    write_script(M('common', 'countries', fname + '.txt'), HDR +
                 f'graphical_culture = western_european_gfx\ngraphical_culture_2d = western_european_2d\n\ncolor = {{ {col[0]} {col[1]} {col[2]} }}\n')
    # historia
    h = [HDR.replace('#', '#', 1) + f'# {name}: strona wojny domowej w Aurelistanie (wypuszczana w EUR_cw_start)',
         f'capital = {st}', '',
         'set_technology = {\n\tinfantry_weapons = 1\n\tinfantry_weapons1 = 1\n\ttech_recon = 1\n\ttech_support = 1\n\ttech_engineers = 1\n\ttech_trucks = 1\n\tmotorised_infantry = 1\n\tgw_artillery = 1\n\tinterwar_antiair = 1\n}',
         'set_research_slots = 3', 'set_stability = 0.6', 'set_war_support = 0.7', '',
         f'set_politics = {{\n\truling_party = {party}\n\tlast_election = "2020.1.1"\n\telection_frequency = 48\n\telections_allowed = no\n}}',
         'set_popularities = {\n' + ind('\n'.join(f'{i} = {70 if i == party else 10}' for i in IDEOS), 1) + '\n}', '',
         f'recruit_character = {leader}']
    write_script(M('history', 'countries', f'{tag} - {name}.txt'), '\n'.join(h) + '\n')
    write_oob(tag, name, adj, PROV[st], divs)
    loc.add(tag, name)
    loc.add(tag + '_ADJ', adj)
    loc.add(tag + '_DEF', name if tag != 'NSM' else 'the Nowosolna Militia')

# postacie (Króliś to EUR_krolis z gen_eur.py)
CH = [HDR + '# przywódcy stron wojny domowej w Aurelistanie; portrety klasyczne z gry, do podmiany', 'characters = {']
for tag, fname, name, adj, st, col, party, sub, leader, lname, port, divs, mp in NEW:
    if not port:
        continue
    CH.append(f'\t{leader} = {{\n\t\tname = {leader}\n\t\tportraits = {{\n\t\t\tcivilian = {{\n\t\t\t\tlarge = "{port}"\n\t\t\t}}\n\t\t}}\n'
              f'\t\tcountry_leader = {{\n\t\t\tideology = {sub}\n\t\t\ttraits = {{ }}\n\t\t\texpire = "2150.1.1"\n\t\t}}\n\t}}')
    loc.add(leader, lname)
CH.append('}')


# flagi (proste wzory, do podmiany przez autora)
def flag(tag, draw):
    im = Image.new('RGBA', (82, 52), (0, 0, 0, 255))
    draw(ImageDraw.Draw(im))
    for sub, size in (('', (82, 52)), ('medium/', (41, 26)), ('small/', (10, 7))):
        x = im.resize(size, Image.LANCZOS)
        for suf in [''] + ['_' + i for i in IDEOS]:
            path = M('gfx', 'flags', f'{sub}{tag}{suf}.tga')
            x.save(path)
            assert open(path, 'rb').read()[17] & 0x20 == 0, 'TGA origin top-left'


def f_krs(d):  # biel królika, pomarańczowa marchewka
    d.rectangle([0, 0, 81, 51], fill=(236, 230, 214))
    d.rectangle([0, 34, 81, 51], fill=(232, 120, 30))
    d.polygon([(30, 10), (52, 10), (41, 30)], fill=(232, 120, 30))
    d.polygon([(36, 4), (41, 11), (46, 4)], fill=(60, 140, 50))


def f_pnd(d):
    d.rectangle([0, 0, 81, 51], fill=(112, 18, 168))
    d.polygon([(0, 51), (0, 40), (70, 0), (81, 0), (81, 11), (11, 51)], fill=(240, 240, 240))


def f_nsm(d):
    d.rectangle([0, 0, 81, 51], fill=(34, 92, 44))
    d.rectangle([0, 20, 81, 31], fill=(20, 20, 20))
    d.rectangle([12, 0, 22, 51], fill=(20, 20, 20))


def f_dyn(d):
    d.rectangle([0, 0, 81, 51], fill=(182, 132, 222))
    d.rectangle([0, 0, 27, 51], fill=(110, 60, 160))
    d.ellipse([46, 14, 70, 38], fill=(245, 245, 245))


for t, fn in (('KRS', f_krs), ('PND', f_pnd), ('NSM', f_nsm), ('DYN', f_dyn)):
    flag(t, fn)

# cosmetic tagi zwycięzców: Gubernia (EUR pod SIL), Republika Portowa (DNZ), Cywilizacja Pyrkonu (PND)
COSM = [('EUR_GUB', 'Eastern Governorate', 'Governorate', 'the Eastern Governorate', (84, 140, 93), 'SIL_UNION_EXIT'),
        ('DNZ_PORT', 'Port Republic', 'Port', 'the Port Republic', (40, 110, 160), None),
        ('PND_PYRKON', 'Pyrkon Civilisation', 'Pyrkonian', 'the Pyrkon Civilisation', (140, 30, 190), 'PND')]
GAME = r'C:/Program Files (x86)/Steam/steamapps/common/Hearts of Iron IV'
for ct, nm, adj, df, col, src in COSM:
    loc.add(ct, nm)
    loc.add(ct + '_ADJ', adj)
    loc.add(ct + '_DEF', df)
    for sub in ('', 'medium/', 'small/'):
        dst = M('gfx', 'flags', f'{sub}{ct}.tga')
        s = M('gfx', 'flags', f'{sub}{src}.tga') if src else f'{GAME}/gfx/flags/{sub}DNZ.tga'
        if not os.path.exists(s):
            s = f'{GAME}/gfx/flags/{sub}DNZ.tga'
        shutil.copy(s, dst)


# wpięcia w pliki wspólne (znaczniki, idempotentnie)
def patch_block(path, begin, end, body, crlf=None):
    raw = open(path, encoding='utf-8', newline='').read()
    c = ('\r\n' in raw) if crlf is None else crlf
    t = raw.replace('\r\n', '\n')
    if begin in t:
        a, b = t.index(begin), t.index(end) + len(end)
        t = t[:a].rstrip('\n') + '\n' + t[b:].lstrip('\n')
    t = t.rstrip('\n') + '\n' + begin + '\n' + body.rstrip('\n') + '\n' + end + '\n'
    if c:
        t = t.replace('\n', '\r\n')
    open(path, 'w', encoding='utf-8', newline='').write(t)


patch_block(M('common', 'country_tags', '00_countries.txt'), '# >>> gen_eur_cw.py: wojna domowa w Aurelistanie', '# <<< gen_eur_cw.py',
            '\n'.join(f'{n[0]} = "countries/{n[1]}.txt"' for n in NEW))
patch_block(M('common', 'countries', 'cosmetic.txt'), '# >>> gen_eur_cw.py: zwycięzcy wojny w Aurelistanie', '# <<< gen_eur_cw.py',
            '\n'.join(f'{ct} = {{\n\tcolor = rgb {{ {c[0]} {c[1]} {c[2]} }}\n\tcolor_ui = rgb {{ {c[0]} {c[1]} {c[2]} }}\n}}' for ct, _, _, _, c, _ in COSM))

# =====================================================================
# START WOJNY (scope EUR, z EUR_krolis.5)
# =====================================================================
ID.idea('EUR_cw_chaos', 'generic_disjointed_gov',
        'stability_factor = -0.10\nconscription_factor = 0.05\narmy_org_regain = 0.10\nfortification_damage = -0.5',
        'The Aurelistani Civil War', 'Seven flags, one country, no rules. Every town hall between Szczecin and Wroclaw has a different government, and most of them have a rabbit problem.')
# jak POL_war / BALKAN_war: trudniej skapitulować, AI atakuje (autor 2026-10-20)
ID.idea('EUR_cw_war', 'generic_morale_bonus',
        'surrender_limit = 1\nmax_surrender_limit_offset = 0.15\nai_focus_aggressive_factor = 1.0',  # +100% AI ofensywy (autor), bez offence
        'Last Faction Standing', 'Nobody in this war has a plan B. Every faction will fight to the last town hall, the last bus stop and the last carrot.')
# duchy Aurelii, które przepadają na starcie wojny domowej
EUR_LOST_IDEAS = ['EUR_kr_free_idea', 'EUR_kr_patrols_idea', 'EUR_kr_rabbit_proof_idea', 'POL_cw_volunteers',
                  'UNI_euro_exercise_idea', 'UNI_european_army_pledge', 'UNI_federal_spirit', 'UNI_missions_abroad', 'UNI_plan_b']
ID.idea('KRS_cw_carrot_levy', 'generic_manpower_bonus',
        'conscription_factor = 0.30\nproduction_factory_max_efficiency_factor = 0.15\nindustrial_capacity_factory = 0.15',
        'The Carrot Levy', 'Every warren in the north owes Krolis ten soldiers and a crate of carrots. The soldiers are optional. The carrots are not.',
        allowed='original_tag = KRS')
# Aurelia jest za silna na tę wojnę (autor 2026-10-20)
ID.idea('EUR_cw_overstretched', 'generic_disjointed_gov',
        'army_attack_factor = -0.30\narmy_defence_factor = -0.20\narmy_org_factor = -0.15\nproduction_factory_max_efficiency_factor = -0.15',
        'An Army With Seven Commanders', 'Half of the Aurelistani army went home, a quarter went to Krolis and the rest is waiting for orders from three different ministries. The tanks are still there. The drivers are arguing about who owns them.')
# Plantas żyło z pomocy Aurelistanu (autor 2026-10-20)
ID.idea('PLA_eur_collapse', 'generic_disjointed_gov',
        'army_attack_factor = -0.35\narmy_defence_factor = -0.30\nstability_factor = -0.25\nwar_support_factor = -0.20\nproduction_factory_max_efficiency_factor = -0.30\nconscription_factor = -0.30\nsupply_consumption_factor = 0.25',
        'The Sponsor Is Gone', 'Every rifle, every bag of fertiliser and every tank of Plantas came by train from Aurelistan. The trains have stopped. Aurelistan is busy shooting at itself, and the warehouses of Plantas are full of empty crates with yellow stars on them.',
        allowed='original_tag = PLA')
loc.add('EUR_cw_threat', 'Aurelistani Civil War')
loc.add('EUR_cw_fighter_tt', 'Every faction of the §YAurelistani Civil War§! claims all of Aurelistan. In §Y7 days§! every faction declares war on every other faction.')

eff = ['# scope EUR: start wojny domowej (zamiast EUR_krolis_takeover)', 'EUR_cw_start = {',
       '\tset_global_flag = EUR_civil_war',
       '\tadd_named_threat = { threat = 5 name = EUR_cw_threat } # napięcie światowe +5',
       '\tset_country_flag = EUR_krolis_cw # wpływ Królisia nie rośnie w trakcie wojny',
       '\t# Śląsk i Gdańsk wychodzą z Unii, Aurelistan opuszcza frakcję Unii (Unia nie bierze udziału)',
       '\tif = {\n\t\tlimit = { country_exists = SIL }\n\t\tSIL = { UNION_leave_effect = yes }\n\t}',
       '\tif = {\n\t\tlimit = { country_exists = DNZ }\n\t\tDNZ = { UNION_leave_effect = yes }\n\t}',
       '\tif = {\n\t\tlimit = { is_in_faction = yes NOT = { is_faction_leader = yes } }\n\t\tset_country_flag = EUR_cw_left_union_faction\n\t\tleave_faction = yes\n\t}',
       '\t# podział Aurelistanu',
       '\t63 = { add_core_of = KRS }', '\t1117 = { add_core_of = PND }', '\t68 = { add_core_of = NSM }', '\t1120 = { add_core_of = DYN }',
       '\trelease = KRS', '\trelease = PND', '\trelease = NSM', '\trelease = DYN',
       '\tif = {\n\t\tlimit = { country_exists = SIL }\n\t\tSIL = {\n\t\t\ttransfer_state = 1121\n\t\t\ttransfer_state = 1122\n\t\t\ttransfer_state = 1123\n\t\t\ttransfer_state = 66\n\t\t}\n\t}']
for tag, fname, name, adj, st, col, party, sub, leader, lname, port, divs, mp in NEW:
    eff.append(f'\t{tag} = {{\n\t\tload_oob = "{tag}_2026"\n\t\tadd_manpower = {mp}\n\t}}')
for tag, name, adj, prov, divs, mp in OLD:
    eff.append(f'\tif = {{\n\t\tlimit = {{ country_exists = {tag} }}\n\t\t{tag} = {{\n\t\t\tload_oob = "{tag}_2026"\n\t\t\tadd_manpower = {mp}\n\t\t}}\n\t}}')
eff.append('\t# wszyscy walczą: flaga, idea, claimy na cały Aurelistan')
eff.append('\tevery_country = {\n\t\tlimit = {\n\t\t\tOR = {\n' + '\n'.join(f'\t\t\t\ttag = {t}' for t in FIGHTERS) +
           '\n\t\t\t}\n\t\t}\n\t\tset_country_flag = EUR_cw_fighter\n\t\tadd_ideas = EUR_cw_chaos\n\t\tadd_ideas = EUR_cw_war\n'
           '\t\tevery_state = {\n\t\t\tlimit = {\n\t\t\t\tOR = {\n\t\t\t\t\tis_core_of = EUR\n\t\t\t\t\tis_owned_by = SIL\n\t\t\t\t\tis_owned_by = DNZ\n\t\t\t\t}\n\t\t\t\tNOT = { is_owned_by = PREV }\n\t\t\t}\n\t\t\tadd_claim_by = PREV\n\t\t}\n\t}')
eff.append('\tcustom_effect_tooltip = EUR_cw_fighter_tt')
eff.append('\tadd_ideas = EUR_cw_overstretched')
# Aurelia traci pozytywne duchy na czas wojny (autor 2026-10-20); Europa_union zostaje, bo to znacznik członkostwa w Unii
eff.append('\t# pozytywne duchy przepadają (Europa_union zostaje: znacznik członkostwa w Unii)')
for _i in EUR_LOST_IDEAS:
    eff.append(f'\tif = {{ limit = {{ has_idea = {_i} }} remove_ideas = {_i} }}')
# Króliś potrzebuje sprzętu i ludzi, inaczej wojna staje (autor 2026-10-20)
eff.append('\tKRS = {\n\t\tadd_equipment_to_stockpile = { type = infantry_equipment amount = 6000 producer = KRS }\n'
           '\t\tadd_equipment_to_stockpile = { type = support_equipment amount = 600 producer = KRS }\n'
           '\t\tadd_equipment_to_stockpile = { type = artillery_equipment amount = 800 producer = KRS }\n'
           '\t\tadd_equipment_to_stockpile = { type = motorized_equipment amount = 300 producer = KRS }\n'
           '\t\tadd_timed_idea = { idea = KRS_cw_carrot_levy days = 365 }\n\t}')
eff.append('\tif = {\n\t\tlimit = { country_exists = PLA }\n\t\tPLA = { country_event = { id = EUR_cw.4 days = 2 } }\n\t}')
eff.append('\t# wojny dopiero po tygodniu, jak w innych wojnach domowych moda')
eff.append('\tcountry_event = { id = EUR_cw.3 days = 7 }')
eff.append('\tevery_country = { news_event = { id = EUR_cw.1 hours = 6 } }')
eff.append('}')
eff.append('')
eff.append('# scope EUR (EUR_cw.3): każdy z każdym')
eff.append('EUR_cw_declare = {')
eff.append('\tset_global_flag = EUR_cw_shooting')
for i, a in enumerate(FIGHTERS):
    for b in FIGHTERS[i + 1:]:
        eff.append(f'\tif = {{\n\t\tlimit = {{ country_exists = {a} country_exists = {b} NOT = {{ {a} = {{ has_war_with = {b} }} }} }}\n'
                   f'\t\t{a} = {{ declare_war_on = {{ target = {b} type = annex_everything }} }}\n\t}}')
eff.append('}')

# zwycięstwa
eff += ['', '# scope zwycięzca: koniec wojny domowej', 'EUR_cw_victory = {',
        '\tset_global_flag = EUR_cw_over', '\tclr_global_flag = EUR_civil_war', '\tset_country_flag = EUR_cw_winner',
        '\tremove_ideas = EUR_cw_chaos',
        '\tremove_ideas = EUR_cw_war',
        '\tif = {\n\t\tlimit = { country_exists = EUR }\n\t\tEUR = {\n\t\t\tremove_ideas = EUR_cw_overstretched\n\t\t\tremove_ideas = EUR_cw_war\n\t\t}\n\t}',
        '\tif = {\n\t\tlimit = { tag = KRS }\n\t\tevery_country = { news_event = { id = EUR_cw.10 hours = 6 } }\n\t}',
        # Aurelia wraca na swoją ścieżkę, Króliś znika na dobre
        '\telse_if = {\n\t\tlimit = { tag = EUR }\n'
        '\t\tset_country_flag = EUR_krolis_gone\n\t\tclr_country_flag = EUR_krolis_cw\n\t\tset_variable = { EUR_krolis = 0 }\n'
        '\t\tif = {\n\t\t\tlimit = { has_country_flag = EUR_cw_left_union_faction country_exists = BEL has_idea = Europa_union BEL = { is_faction_leader = yes } }\n'
        '\t\t\tBEL = { add_to_faction = EUR }\n\t\t}\n'
        '\t\tevery_country = { news_event = { id = EUR_cw.11 hours = 6 } }\n\t}',
        # Śląsk: Łużyce (1120) zostają, reszta Aurelistanu jako Gubernia Wschodnia
        '\telse_if = {\n\t\tlimit = { tag = SIL }\n'
        '\t\tif = {\n\t\t\tlimit = { NOT = { country_exists = EUR } }\n\t\t\trelease_puppet = EUR\n\t\t}\n'
        '\t\tevery_state = {\n\t\t\tlimit = { is_owned_by = EUR is_core_of = SIL }\n\t\t\tSIL = { transfer_state = PREV }\n\t\t}\n'
        '\t\tif = {\n\t\t\tlimit = { NOT = { owns_state = 1120 } }\n\t\t\ttransfer_state = 1120\n\t\t}\n'
        '\t\tif = {\n\t\t\tlimit = { country_exists = EUR }\n\t\t\tEUR = {\n\t\t\t\tset_cosmetic_tag = EUR_GUB\n\t\t\t\tset_country_flag = EUR_krolis_gone\n\t\t\t\tremove_ideas = EUR_cw_chaos\n\t\t\t}\n\t\t}\n'
        '\t\tset_country_flag = EUR_cw_union_choice\n'
        '\t\tevery_country = { news_event = { id = EUR_cw.12 hours = 6 } }\n\t}',
        '\telse_if = {\n\t\tlimit = { tag = DNZ }\n\t\tset_cosmetic_tag = DNZ_PORT\n\t\tset_country_flag = EUR_cw_union_choice\n'
        '\t\tevery_country = { news_event = { id = EUR_cw.13 hours = 6 } }\n\t}',
        '\telse_if = {\n\t\tlimit = { tag = PND }\n\t\tset_cosmetic_tag = PND_PYRKON\n\t\tif = {\n\t\t\tlimit = { NOT = { owns_state = 63 } }\n\t\t\ttransfer_state = 63\n\t\t}\n'
        '\t\tevery_country = { news_event = { id = EUR_cw.14 hours = 6 } }\n\t}',
        '\telse_if = {\n\t\tlimit = { tag = NSM }\n\t\tevery_country = { news_event = { id = EUR_cw.15 hours = 6 } }\n\t}',
        '\telse_if = {\n\t\tlimit = { tag = DYN }\n\t\tset_country_flag = EUR_cw_austria_choice\n'
        '\t\tevery_country = { news_event = { id = EUR_cw.16 hours = 6 } }\n\t}',
        '}']
write_script(M('common', 'scripted_effects', 'EUR_cw_effects.txt'), HDR + '\n'.join(eff) + '\n')

# kapitulacja: zwycięzca anektuje (stany zajęte przez innych idą do okupanta), potem sprawdzenie zwycięstwa
ONA = HDR + '''on_actions = {
	# ROOT = kapitulujący, FROM = zwycięzca
	on_capitulation_immediate = {
		effect = {
			if = {
				limit = {
					has_global_flag = EUR_civil_war
					has_country_flag = EUR_cw_fighter
					FROM = { has_country_flag = EUR_cw_fighter }
				}
				every_owned_state = {
					limit = {
						CONTROLLER = {
							NOT = { tag = ROOT }
							NOT = { tag = FROM }
							has_war_with = ROOT
							has_country_flag = EUR_cw_fighter
						}
					}
					CONTROLLER = { transfer_state = PREV }
				}
				FROM = {
					annex_country = {
						target = ROOT
						transfer_troops = no
					}
				}
				every_country = {
					limit = {
						has_country_flag = EUR_cw_fighter
						NOT = { tag = ROOT }
					}
					country_event = { id = EUR_cw.2 days = 1 }
				}
			}
		}
	}
	# zapas: ktoś spoza wojny mógł zjeść jedną ze stron
	on_monthly = {
		effect = {
			if = {
				limit = {
					has_global_flag = EUR_civil_war
					has_country_flag = EUR_cw_fighter
				}
				country_event = { id = EUR_cw.2 }
			}
		}
	}
}
'''
write_script(M('common', 'on_actions', 'EUR_cw_on_actions.txt'), ONA)

# =====================================================================
# EVENTY
# =====================================================================
EV.namespace('EUR_cw')
EV.ev('EUR_cw.1', 'Aurelistan Explodes',
      p('The Carrot Coup did not end with a new government. It ended with seven. Krolis holds the north from Torun, Aurelia holds Poznan and Krotoszyn, Silesia and Gdansk have walked out of the Union and want everything, Pandom rules Szczecin, a militia from Nowosolna took Wartheland and Dynoxia declared itself in Lusatia.',
        'Every faction has claimed every inch of Aurelistan. For now everyone is only digging trenches and painting new flags, but the shooting starts in a week. Brussels has asked everyone to calm down. Nobody is listening, and the walls in every town say the same two words: THIX THEVEN.'),
      [('seven flags, zero brain cells', 'trigger = { NOT = { has_country_flag = EUR_cw_fighter } }'),
       ('Then we take it all.', 'trigger = { has_country_flag = EUR_cw_fighter }')],
      kind='news_event', pic='GFX_news_event_spr_spanish_civil_war3')
EV.ev('EUR_cw.2', hidden=True,
      immediate='if = {\n\tlimit = {\n\t\thas_global_flag = EUR_civil_war\n\t\thas_country_flag = EUR_cw_fighter\n\t\tNOT = {\n\t\t\tany_other_country = { has_country_flag = EUR_cw_fighter }\n\t\t}\n\t}\n\tEUR_cw_victory = yes\n}')
EV.ev('EUR_cw.3', hidden=True, immediate='EUR_cw_declare = yes')
EV.ev('EUR_cw.4', 'The Trains From Aurelistan Have Stopped',
      p('For two years every rifle, every crate of fertiliser and every spare tank part of Plantas came by train from Poznan. This morning the train did not come. Aurelistan has exploded into seven pieces, and none of them remember who we are.',
        'Our quartermasters opened the last warehouse. It is full of empty crates with yellow stars on them, and one very confused rabbit.'),
      [('we are so cooked', 'add_timed_idea = { idea = PLA_eur_collapse days = 365 }', 'base = 100')],
      pic='GFX_report_event_generic_factory' if 'GFX_report_event_generic_factory' in gfx.event else 'GFX_report_event_generic_rally')
WIN = [
    ('EUR_cw.10', 'KRS', 'Thix Theven, Forever',
     p('The last town hall in Aurelistan has surrendered. Krolis rules everything from Szczecin to Klodzko, and his first decree was printed on every lettuce leaf in the country: THIX THEVEN.',
       'Nobody knows what it means. Everybody knows it is the law now. The rabbit was seen on the balcony of the Krotoszyn chancellery, eating the national budget.'),
     'it was never just a rabbit', 'THIX THEVEN.'),
    ('EUR_cw.11', 'EUR', 'Aurelia Stands',
     p('The civil war is over and Aurelia won it. The flags of six other governments are folded and stored in a ministry basement, next to a very large confiscated carrot.',
       'Krolis vanished during the final battle. Some say he dug a burrow all the way to Germany. Some say he is still here. The walls have been painted over. The paint is already peeling.'),
     'democracy, but tired', 'Aurelistan stands. Again.'),
    ('EUR_cw.12', 'SIL', 'The Eastern Governorate',
     p('Silesia won the Aurelistani Civil War. Wroclaw keeps Lusatia and everything that was ever Silesian, and the rest of Aurelistan becomes the Eastern Governorate: a puppet administration run from Katowice by people who say "we" and mean only Silesia.',
       'The Union is asking whether Silesia is coming back. Silesia says it is thinking about it. Over a beer. A very long beer.'),
     'silesia wins, as foretold', 'Glück auf.'),
    ('EUR_cw.13', 'DNZ', 'The Port Republic',
     p('Gdansk won. The smallest member of the war, with two states and a harbour, now owns everything between the Baltic and the Sudetes. The new state is called the Port Republic, and its constitution is mostly about tariffs.',
       'Brussels has sent an invitation to come back to the Union. The Port Republic has not opened it yet. It is still counting the ships.'),
     'the harbour wins', 'Every ship pays.'),
    ('EUR_cw.14', 'PND', 'The Pyrkon Civilisation',
     p('Pandom won the Aurelistani Civil War, and the country has been renamed the Pyrkon Civilisation. The new capital looks a lot like a convention centre, the army wears costumes on weekends and the ministry of culture is a cosplay contest.',
       'Analysts call it the strangest victory of the decade. Pandom calls it "the biggest con ever". Nobody is sure which meaning was intended.'),
     'this is a convention now', 'Welcome to Pyrkon. Forever.'),
    ('EUR_cw.15', 'NSM', 'Nowosolna Takes It All',
     p('Nobody had heard of Nowosolna before the war. It is a small place near Lodz with a church, a bus stop and, apparently, a militia that can beat six armies in a row.',
       'The Nowosolna Militia now rules all of Aurelistan. The commandant gave a speech from the bus stop. It was short. The bus was late.'),
     'from a bus stop to a country', 'Nowosolna rules.'),
    ('EUR_cw.16', 'DYN', 'Dynoxia Wins',
     p('Dynoxia, born in Lusatia a few months ago, now rules all of Aurelistan. The new government is small, polite and very interested in Austria for reasons nobody in the cabinet wants to explain.',
       'Vienna has sent flowers. Aurelistan has never been sent flowers before.'),
     'vienna sends flowers', 'Dynoxia stands.'),
]
for eid, tag, title, desc, o1, o2 in WIN:
    EV.ev(eid, title, desc, [(o1, f'trigger = {{ NOT = {{ tag = {tag} }} }}'), (o2, f'trigger = {{ tag = {tag} }}')],
          kind='news_event', pic='GFX_news_event_spr_spanish_civil_war3' if tag != 'KRS' else 'GFX_news_event_gathering_protest')

# =====================================================================
# DECYZJE PO WOJNIE
# =====================================================================
DE.cat('EUR_cw_after', 'After the Civil War',
       'The war in Aurelistan is over, and the winner has to decide what kind of country it wants to be.',
       'icon = GFX_decision_category_generic_foreign_policy\nallowed = { OR = { original_tag = SIL original_tag = DNZ original_tag = DYN } }\n'
       'visible = { OR = { has_country_flag = EUR_cw_union_choice has_country_flag = EUR_cw_austria_choice } }')
VIS_U = 'visible = { has_country_flag = EUR_cw_union_choice }'
DE.d('EUR_cw_after', 'EUR_cw_stay_independent', 'Stay Independent',
     J('allowed = { OR = { original_tag = SIL original_tag = DNZ } }', VIS_U, 'cost = 25', 'fire_only_once = yes',
       'complete_effect = {\n\tclr_country_flag = EUR_cw_union_choice\n\tadd_stability = 0.10\n\tadd_political_power = 75\n}',
       'ai_will_do = {\n\tbase = 50\n\tmodifier = { factor = 2 DV_ai_union_collapse = yes }\n}'),
     desc='We fought the war alone. We can run the country alone. Brussels can send a postcard.', icon='GFX_decision_generic_break_treaty')
DE.d('EUR_cw_after', 'EUR_cw_return_union', 'Return to the Union',
     J('allowed = { OR = { original_tag = SIL original_tag = DNZ } }', VIS_U,
       'available = {\n\tcountry_exists = BEL\n\tNOT = { has_global_flag = UNION_collapsed }\n\tBEL = { is_faction_leader = yes }\n}',
       'cost = 50', 'fire_only_once = yes',
       'complete_effect = {\n\tclr_country_flag = EUR_cw_union_choice\n\tclr_country_flag = UNION_left\n\tadd_ideas = Europa_union\n'
       '\tif = {\n\t\tlimit = { original_tag = SIL }\n\t\tdrop_cosmetic_tag = yes\n\t}\n\tBEL = { add_to_faction = ROOT }\n'
       '\tadd_to_variable = { global.union_cohesion = 5 }\n\tclamp_variable = { var = global.union_cohesion min = 0 max = 100 }\n}',
       'ai_will_do = {\n\tbase = 50\n\tmodifier = { factor = 3 DV_ai_union_federal = yes }\n\tmodifier = { factor = 0 DV_ai_union_collapse = yes }\n}'),
     desc='Bartek Lin has been calling every day since the war ended. He promises funds, roads and a seat at the table. He does not mention the rabbit.',
     icon='GFX_decision_generic_fundraising')
DE.d('EUR_cw_after', 'EUR_cw_join_austria', 'Join Austria',
     J('allowed = { original_tag = DYN }', 'visible = { has_country_flag = EUR_cw_austria_choice }',
       'available = {\n\tcountry_exists = AUS\n\thas_war = no\n\tAUS = { has_war = no }\n}', 'cost = 50', 'fire_only_once = yes',
       'complete_effect = {\n\tclr_country_flag = EUR_cw_austria_choice\n\t' + TT('EUR_cw_austria_tt', '§YDynoxia§! and all its lands become part of §YAustria§!.') +
       '\n\tif = {\n\t\tlimit = { is_ai = no }\n\t\tAUS = { change_tag_from = ROOT }\n\t}\n\tAUS = { annex_country = { target = ROOT transfer_troops = yes } }\n}',
       'ai_will_do = {\n\tbase = 30\n}'),
     desc='Vienna has sent flowers again, then a draft treaty, then a very polite lawyer. Dynoxia could be the northern province of something much older and much bigger.',
     icon='GFX_decision_generic_form_nation')
DE.d('EUR_cw_after', 'EUR_cw_dyn_alone', 'Dynoxia Stays Dynoxia',
     J('allowed = { original_tag = DYN }', 'visible = { has_country_flag = EUR_cw_austria_choice }', 'cost = 25', 'fire_only_once = yes',
       'complete_effect = {\n\tclr_country_flag = EUR_cw_austria_choice\n\tadd_stability = 0.10\n}', 'ai_will_do = {\n\tbase = 70\n}'),
     desc='We thank Vienna for the flowers. We keep the flowers. We keep the country too.', icon='GFX_decision_generic_break_treaty')

# =====================================================================
# DRZEWKO KRÓLISI (KRS)
# =====================================================================
WAR = 'has_global_flag = EUR_civil_war'
WON = 'has_country_flag = EUR_cw_winner'
FO.f('KRS_thix_theven', 'GFX_goal_support_fascism', 6, 0, cost=3,
     reward=J('add_political_power = 100', 'add_war_support = 0.10'),
     ai='base = 100', name='THIX THEVEN',
     desc='The two words are now the anthem, the motto, the oath and the password to the government Wi-Fi. Nobody still knows what they mean. Everybody shouts them anyway.')
FO.f('KRS_burrow_infantry', 'GFX_goal_generic_allies_build_infantry', 2, 1, pre=[['KRS_thix_theven']], cost=5, filt='FOCUS_FILTER_ARMY_XP',
     reward=J('army_experience = 15', 'KRS_capital_spawn = yes'),
     ai='base = 50', name='Burrow Infantry',
     desc='The burrows under Torun become barracks. The soldiers come out at dawn, fight until noon and disappear underground before anyone can count them.')
FO.f('KRS_lettuce_requisition', 'GFX_focus_generic_manpower', 6, 1, pre=[['KRS_thix_theven']], cost=5,
     reward=J('add_manpower = 40000', 'add_stability = -0.03'),
     ai='base = 40', name='Lettuce Requisition',
     desc='Every farm in the north delivers one tenth of its lettuce and one tenth of its sons. The lettuce goes to the chancellery. The sons go to the front.')
FO.f('KRS_carrot_logistics', 'GFX_focus_generic_modernize_agriculture_2', 10, 1, pre=[['KRS_thix_theven']], cost=5, filt='FOCUS_FILTER_INDUSTRY',
     reward=J('add_ideas = KRS_carrot_logistics_idea'),
     ai='base = 40', name='Carrot Logistics',
     desc='Supply lines run on carrots: the trucks carry them, the horses eat them and the soldiers get one with every ration. Morale has never been higher, eyesight neither.')
FO.f('KRS_ears_everywhere', 'GFX_goal_generic_intelligence_exchange', 0, 2, pre=[['KRS_burrow_infantry']], cost=5,
     reward=J('add_ideas = KRS_ears_idea'),
     ai='base = 30', name='Ears Everywhere',
     desc='Every ministry of every enemy faction has at least one official with small rabbit ears under the hat. They hear everything. They report everything. They eat the office plants.')
FO.f('KRS_storm_the_chancellery', 'GFX_focus_generic_army_attack', 4, 2, pre=[['KRS_burrow_infantry'], ['KRS_lettuce_requisition']], cost=7, filt='FOCUS_FILTER_ARMY_XP',
     avail=WAR, reward=J('add_timed_idea = { idea = KRS_carrot_charge days = 180 }', 'army_experience = 10'),
     ai='base = 60', name='Storm the Chancellery Again',
     desc='The first coup took the chancellery for one afternoon. The second one is supposed to take it for good. The battering ram is a bigger carrot.')
FO.f('KRS_hutch_factories', 'GFX_goal_generic_construct_civ_factory', 8, 2, pre=[['KRS_lettuce_requisition'], ['KRS_carrot_logistics']], cost=7, filt='FOCUS_FILTER_INDUSTRY',
     reward=J('random_owned_controlled_state = {\n\tlimit = { free_building_slots = { building = arms_factory size > 1 include_locked = yes } }\n\tadd_extra_state_shared_building_slots = 2\n\tadd_building_construction = { type = arms_factory level = 2 instant_build = yes }\n}'),
     ai='base = 40', name='Hutch Factories',
     desc='Every factory is rebuilt in the shape of a hutch: low, warm and full of straw. Productivity is up, fire safety is down.')
FO.f('KRS_falcon_defence', 'GFX_goal_generic_air_doctrine', 12, 2, pre=[['KRS_carrot_logistics']], cost=5, filt='FOCUS_FILTER_RESEARCH',
     reward=J('add_tech_bonus = { name = KRS_falcon_defence bonus = 1 uses = 1 category = air_equipment }', 'air_experience = 15'),
     ai='base = 20', name='Never Again the Falcons',
     desc='Aurelia once hired falcons. Krolis remembers. The new air force has one mission, and it is written above every hangar: no bird flies over the burrows.')
FO.f('KRS_the_warren_state', 'GFX_goal_generic_national_unity', 6, 3, pre=[['KRS_storm_the_chancellery'], ['KRS_hutch_factories']], cost=10,
     avail=WON, reward=J('remove_ideas = EUR_kr_regime', 'add_ideas = KRS_warren_state_idea', 'add_stability = 0.10'),
     ai='base = 100', name='The Warren State',
     desc='The war is won. The country is now one giant warren: many tunnels, one entrance, one rabbit. The constitution fits on a lettuce leaf. It says THIX THEVEN twice.')
FO.f('KRS_breed_like_rabbits', 'GFX_focus_generic_workers_and_farmers_rise', 2, 4, pre=[['KRS_the_warren_state']], cost=7,
     reward=J('add_ideas = KRS_breeding_programme'),
     ai='base = 50', name='Breed Like Rabbits',
     desc='A national programme for larger families. The posters are very cute. The birth rate triples. The Ministry of Health asks to stop printing the posters.')
FO.f('KRS_ministry_of_carrots', 'GFX_goal_generic_production', 6, 4, pre=[['KRS_the_warren_state']], cost=7, filt='FOCUS_FILTER_INDUSTRY',
     reward=J('add_ideas = KRS_ministry_of_carrots_idea', 'random_owned_controlled_state = {\n\tlimit = { free_building_slots = { building = industrial_complex size > 1 include_locked = yes } }\n\tadd_extra_state_shared_building_slots = 2\n\tadd_building_construction = { type = industrial_complex level = 2 instant_build = yes }\n}'),
     ai='base = 50', name='The Ministry of Carrots',
     desc='The Ministry of Finance, the Ministry of Agriculture and the Ministry of Economy are merged into one. It only accepts carrots. The economy is surprisingly stable.')
FO.f('KRS_thix_theven_doctrine', 'GFX_goal_generic_army_doctrines', 10, 4, pre=[['KRS_the_warren_state'], ['KRS_falcon_defence']], cost=7, filt='FOCUS_FILTER_ARMY_XP',
     reward=J('add_ideas = KRS_thix_doctrine_idea', 'army_experience = 25'),
     ai='base = 50', name='The Thix Theven Doctrine',
     desc='Strike fast, strike twice, dig in before the enemy wakes up. The field manual has two chapters. They are called THIX and THEVEN.')
FO.f('KRS_look_east', 'GFX_goal_generic_demand_territory', 4, 5, pre=[['KRS_breed_like_rabbits'], ['KRS_ministry_of_carrots']], cost=7,
     reward=J('87 = { add_claim_by = ROOT }', '1116 = { add_claim_by = ROOT }', '10 = { add_claim_by = ROOT }',
              TT('KRS_look_east_tt', 'Krolis remembers that the fields of Lodz, Kutno and Warsaw are very green this time of year.')),
     ai='base = 30', name='The Gardens of the East',
     desc='Looking at the map, Krolis noticed that Poland is mostly fields. Fields mean lettuce. Lettuce means claims. Nobody in Warsaw has noticed yet.')
FO.f('KRS_the_final_burrow', 'GFX_goal_support_fascism', 8, 5, pre=[['KRS_ministry_of_carrots'], ['KRS_thix_theven_doctrine']], cost=10,
     reward=J('add_ideas = KRS_final_burrow_idea', 'add_political_power = 150'),
     ai='base = 50', name='The Final Burrow',
     desc='Under Krotoszyn the engineers dig the deepest burrow in Europe: bunkers, archives, a carrot reserve for a hundred years and a throne room exactly the size of one rabbit.')
FO.check(strict=True)
KTREE = HDR + '''focus_tree = {
	id = KRS_focus_tree
	country = {
		factor = 0
		modifier = {
			add = 30
			original_tag = KRS
		}
	}
	default = no
	continuous_focus_position = { x = 50 y = 800 }

''' + FO.text() + '\n}\n'

# KRS_capital_spawn: 2 dywizje w stolicy
eff2 = HDR + '''# scope KRS: dwie dywizje Burrow Infantry w stolicy (fokus KRS_burrow_infantry)
KRS_capital_spawn = {
	division_template = {
		name = "Burrow Infantry"
		regiments = {
			infantry = { x = 0 y = 0 }
			infantry = { x = 0 y = 1 }
			infantry = { x = 0 y = 2 }
			infantry = { x = 1 y = 0 }
			infantry = { x = 1 y = 1 }
			infantry = { x = 1 y = 2 }
			infantry = { x = 2 y = 0 }
		}
		support = {
			artillery = { x = 0 y = 0 }
			engineer = { x = 0 y = 1 }
		}
	}
	capital_scope = {
		create_unit = {
			division = "name = \\"Burrow Guard I\\" division_template = \\"Burrow Infantry\\" start_experience_factor = 0.6"
			owner = ROOT
		}
		create_unit = {
			division = "name = \\"Burrow Guard II\\" division_template = \\"Burrow Infantry\\" start_experience_factor = 0.6"
			owner = ROOT
		}
	}
}
'''
ID.idea('KRS_carrot_logistics_idea', 'generic_supply_lines', 'supply_consumption_factor = -0.10\nattrition = -0.10', 'Carrot Logistics',
        'One carrot per ration. Nobody gets lost at night.')
ID.idea('KRS_ears_idea', 'generic_intel_bonus', 'enemy_operative_detection_chance_factor = 0.25\nintel_network_gain_factor = 0.25\nforeign_subversive_activites = -0.25', 'Ears Everywhere',
        'Small ears under every hat. They hear everything.')
ID.idea('KRS_carrot_charge', 'generic_morale_bonus', 'army_attack_factor = 0.15\nbreakthrough_factor = 0.10', 'The Carrot Charge',
        'A bigger carrot, a bigger charge.')
ID.idea('KRS_warren_state_idea', 'generic_pp_unity_bonus', 'stability_factor = 0.10\npolitical_power_factor = 0.15\nwar_support_factor = 0.05', 'The Warren State',
        'Many tunnels, one entrance, one rabbit.')
ID.idea('KRS_breeding_programme', 'generic_manpower_bonus', 'conscription_factor = 0.15\nmonthly_population = 0.25', 'Breed Like Rabbits',
        'The posters are very cute. Please stop printing the posters.')
ID.idea('KRS_ministry_of_carrots_idea', 'generic_production_bonus', 'production_speed_buildings_factor = 0.10\nconsumer_goods_factor = -0.05', 'The Ministry of Carrots',
        'The only ministry that accepts payment in vegetables.')
ID.idea('KRS_thix_doctrine_idea', 'generic_morale_bonus', 'army_org_factor = 0.10\narmy_defence_factor = 0.10\ndig_in_speed_factor = 0.25', 'The Thix Theven Doctrine',
        'Chapter one: THIX. Chapter two: THEVEN.')
ID.idea('KRS_final_burrow_idea', 'generic_fascism_drift_2', 'stability_factor = 0.10\nwar_support_factor = 0.10\nmax_dig_in_factor = 0.25', 'The Final Burrow',
        'A throne room exactly the size of one rabbit.')

# =====================================================================
# ZAPIS
# =====================================================================
write_script(M('common', 'characters', 'EUR_cw.txt'), '\n'.join(CH) + '\n')
write_script(M('common', 'national_focus', 'KRS_krolisia.txt'), KTREE)
write_script(M('common', 'scripted_effects', 'KRS_effects.txt'), eff2)
write_script(M('common', 'ideas', 'EUR_cw.txt'), ID.text(HDR))
write_script(M('events', 'EUR_cw_events.txt'), EV.text(HDR))
write_script(M('common', 'decisions', 'EUR_cw_decisions.txt'), DE.text(HDR))
write_script(M('common', 'decisions', 'categories', 'EUR_cw_categories.txt'), DE.cats_text(HDR))
loc.write(M('localisation', 'english', 'EUR_cw_l_english.yml'))
print('tagi', len(NEW), '| fokusy KRS', len(FO.F), '| eventy', len(EV.E))
