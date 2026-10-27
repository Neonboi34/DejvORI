# DEJ remake (2026-10-17): nowe poddrzewka Dejvonii, eventy, decyzje, idee, postacie, przegrana z NSP
# użycie: python -I gen_dej.py "<folder moda>"
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portrety import klasyczny  # klasyczne portrety z gry, nie portrety naukowcow
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdxgen import *

MOD = sys.argv[1]
gfx = Gfx(MOD)
loc = Loc()
FO = Focuses(gfx, loc)
f = FO.f
EV = Events(gfx, loc)
DE = Decisions(gfx, loc)
ID = Ideas(gfx, loc)

WON = 'has_country_flag = DEJ_won_dejvonian_war'
WON_OR_LOST = 'OR = {\n\thas_country_flag = DEJ_won_dejvonian_war\n\thas_country_flag = DEJ_lost_nsp_war\n}'


def tidea(i, days):
    return f'add_timed_idea = {{ idea = {i} days = {days} }}'


def civ(n, b='industrial_complex'):
    return f'''every_owned_state = {{
	limit = {{
		is_core_of = ROOT
		is_fully_controlled_by = ROOT
		free_building_slots = {{
			building = {b}
			size > 0
			include_locked = yes
		}}
	}}
	random_select_amount = {n}
	add_extra_state_shared_building_slots = 1
	add_building_construction = {{
		type = {b}
		level = 1
		instant_build = yes
	}}
}}'''


def tech(name, bonus, uses, *cats):
    return f'add_tech_bonus = {{\n\tname = {name}\n\tbonus = {bonus}\n\tuses = {uses}\n' + ''.join(f'\tcategory = {c}\n' for c in cats) + '}'


def divs(n, name='Dejvo', tmpl='Dejvoniec', state=1083):
    return f'''{state} = {{
	if = {{
		limit = {{ is_controlled_by = ROOT }}
		create_unit = {{
			division = "name = \\"{name}\\" division_template = \\"{tmpl}\\" start_experience_factor = 0.5 start_equipment_factor = 1.0"
			owner = ROOT
			count = {n}
		}}
	}}
}}'''


def war_on(*tags):
    out = []
    for t in tags:
        out.append(f'''if = {{
	limit = {{
		country_exists = {t}
		NOT = {{ has_war_with = {t} }}
	}}
	declare_war_on = {{
		target = {t}
		type = annex_everything
	}}
}}''')
    return '\n'.join(out)


def prawda(n):
    return f'custom_effect_tooltip = DEJ_prawda_{"plus" if n > 0 else "minus"}_{abs(n)}_tt\nhidden_effect = {{\n\tset_temp_variable = {{ dej_pi_add = {n} }}\n\tDEJ_prawda_influence_add = yes\n}}'


def unlock(flag, tt):
    return f'set_country_flag = {flag}\ncustom_effect_tooltip = {tt}'

# ======================================================================
# ŻÓŁTE: wojna z NSP (x 0-13, y 0-7). Stare fokusy 28-33 przesunięte niżej w POS.
# ======================================================================
f('DEJ_nsp_dako', 'GFX_focus_generic_forest_brothers', 3, 1, pre=[['DEJ_focus_28']], cost=2,
  reward=tidea('DEJ_r_dako_nose', 180) + '\nif = {\n\tlimit = { country_exists = NSP }\n\tadd_intel = {\n\t\ttarget = NSP\n\t\tarmy_intel = 15\n\t}\n}',
  ai='base = 30', name='Dako Sniffs the Frontline',
  desc='Dako, loyal skinwalker of the Dejvonian court, was released into the Warmian forests with one order: find the enemy. He found three NSP outposts, one abandoned kebab stand and a squirrel he has been at war with ever since. Two out of three is a good result for military intelligence.')
f('DEJ_nsp_intel', 'GFX_goal_generic_intelligence_exchange', 9, 1, pre=[['DEJ_focus_28']], cost=2,
  reward='if = {\n\tlimit = { country_exists = NSP }\n\tadd_intel = {\n\t\ttarget = NSP\n\t\tcivilian_intel = 20\n\t\tarmy_intel = 10\n\t}\n}\nadd_political_power = 25',
  ai='base = 25', name='Who the Hell Is Elgorolgo?',
  desc='Intelligence reports describe the leader of NSP as a man, a myth, a crackhead, and in one case a very tall pigeon. Our agents spent a week in Konigsberg asking around. The good news: we now know where he lives. The bad news: so does everyone, it is a castle called The Crackhouse.')
f('DEJ_nsp_rats', 'GFX_focus_AST_rats_tobruk', 3, 2, pre=[['DEJ_nsp_dako']], cost=3,
  reward='if = {\n\tlimit = { country_exists = NSP }\n\tNSP = { ' + tidea('NSP_r_rats_in_supply', 150) + ' }\n}',
  ai='base = 30', name='Obsraniec and Burger: Tunnel Rats',
  desc='Two rats from the private collection of King Dejv, Obsraniec and Burger, were parachuted behind enemy lines with a backpack of tiny explosives. They ate the explosives. Then they ate the NSP supply depot in Tylza. Command counts it as a successful special operation.')
f('DEJ_nsp_letter', 'GFX_focus_generic_diplomatic_treaty', 9, 2, pre=[['DEJ_nsp_intel']], cost=3,
  reward='if = {\n\tlimit = { country_exists = NSE }\n\tNSE = {\n\t\t' + tidea('NSE_r_doubts', 150) + '\n\t\tcountry_event = { id = DEJ_nsp.5 days = 2 }\n\t}\n}',
  ai='base = 25', name='A Letter to the Warmian Forest',
  desc='Dejv personally wrote a letter to the forest lords of NSE. It contains a heartfelt plea for peace, six gifs of a dancing cat and a postscript asking if anyone wants to play chess. Nobody in the forest knows how to answer it, which is exactly the kind of confusion we need.')
f('DEJ_nsp_szczypiorek', 'GFX_focus_generic_army_attack', 3, 3, pre=[['DEJ_nsp_rats']], cost=3,
  reward=divs(2, 'Szczypiorek Division') + '\narmy_experience = 15',
  ai='base = 40', name='The Szczypiorek Division',
  desc='Calling someone a szczypiorek is the worst insult in Dejvonia. So the army formed a division of men who have been called that the most. They are angry, they are green, and they will not stop until every single NSP soldier apologises.')
f('DEJ_nsp_bribe', 'GFX_focus_generic_money_for_equipment', 9, 3, pre=[['DEJ_nsp_letter']], cost=3,
  reward='add_political_power = -40\nif = {\n\tlimit = { country_exists = NSE }\n\tNSE = {\n\t\tadd_stability = -0.15\n\t\tadd_manpower = -15000\n\t}\n}',
  ai='base = 20', name='Bribe the Warmian Generals',
  desc='Every general has a price. The generals of NSE apparently have two: a bag of zloty and a promise that Dejv will never again send them a voice message longer than eleven minutes. We paid both. Some of their divisions went home to think about life.')
STRAT = ['DEJ_nsp_blitz', 'DEJ_nsp_gambit', 'DEJ_nsp_sus']
f('DEJ_nsp_blitz', 'GFX_focus_generic_combined_arms', 4, 4, pre=[['DEJ_focus_32']], mx=['DEJ_nsp_gambit', 'DEJ_nsp_sus'], cost=2,
  reward=tidea('DEJ_r_blitz', 180),
  ai='base = 60', name='Hood Irony Blitzkrieg',
  desc='The doctrine is simple: attack so fast and so ironically that the enemy cannot tell if it is a real offensive or a bit. By the time NSP figures out we are serious, we are already in their kitchen. Phonk is mandatory in every tank.')
f('DEJ_nsp_gambit', 'GFX_focus_generic_army_doctrines_2', 6, 4, pre=[['DEJ_focus_32']], mx=['DEJ_nsp_blitz', 'DEJ_nsp_sus'], cost=2,
  reward=tidea('DEJ_r_gambit', 180),
  ai='base = 40', name='The Magnus Gambit',
  desc='King Dejv sees the front as a chessboard. He sacrifices a pawn in Tylza, a bishop in Ilawa and, accidentally, his own lunch. The generals do not understand the plan. Neither does NSP. Neither, honestly, does Dejv, but he plays with total confidence.')
f('DEJ_nsp_sus', 'GFX_focus_generic_conspiracy', 8, 4, pre=[['DEJ_focus_32']], mx=['DEJ_nsp_blitz', 'DEJ_nsp_gambit'], cost=2,
  reward='if = {\n\tlimit = { country_exists = NSP }\n\tNSP = {\n\t\tadd_stability = -0.15\n\t\t' + tidea('NSP_r_paranoia', 180) + '\n\t}\n}\ncountry_event = { id = DEJ_nsp.2 days = 1 }',
  ai='base = 40', name='Emergency Meeting!',
  desc='We have spread a rumour in Konigsberg that there is an impostor in the NSP high command. Officers now spend their days voting each other out of the castle. Dejv is furious that the operation is named after Among Us, but he has to admit it works.')
f('DEJ_nsp_phonk', 'GFX_focus_generic_radio_communication', 4, 5, pre=[['DEJ_nsp_blitz']], cost=3,
  reward=tidea('DEJ_r_phonk', 120) + '\nadd_war_support = 0.05\narmy_experience = 20',
  ai='base = 50', name='Phonk Offensive',
  desc='Loudspeakers on every truck, bass boosted to the point of structural damage. NSP soldiers report hearing the drift phonk from four kilometres away and an unexplained urge to drive sideways. Our boys report nothing, because they can no longer hear anything.')
f('DEJ_nsp_zugzwang', 'GFX_focus_generic_defensive_reorganization', 6, 5, pre=[['DEJ_nsp_gambit']], cost=3,
  reward='if = {\n\tlimit = { country_exists = NSP }\n\tNSP = { ' + tidea('NSP_r_zugzwang', 150) + ' }\n}\nadd_command_power = 30',
  ai='base = 50', name='Zugzwang on the Pregola',
  desc='Every move NSP can make now makes their position worse. They can attack and lose men, defend and lose ground, or do nothing and lose patience. Elgorolgo chose a fourth option, which was to flip the board. He was told that is not how chess works.')
f('DEJ_nsp_voteout', 'GFX_focus_generic_vote', 8, 5, pre=[['DEJ_nsp_sus']], cost=3,
  reward='if = {\n\tlimit = { country_exists = NSP }\n\tNSP = {\n\t\tadd_political_power = -100\n\t\tadd_stability = -0.1\n\t}\n}\nadd_political_power = 50',
  ai='base = 50', name='Vote Elgorolgo Out',
  desc='The NSP council held an emergency vote. Elgorolgo was ejected. He came back through the vent twenty minutes later and nobody had the courage to mention it. Morale in the castle has never been lower.')
f('DEJ_nsp_siege', 'GFX_focus_POL_the_castle', 6, 6, pre=[['DEJ_nsp_phonk', 'DEJ_nsp_zugzwang', 'DEJ_nsp_voteout']], cost=3,
  avail='has_war_with = NSP', bypass='NOT = { country_exists = NSP }',
  reward=tidea('DEJ_r_siege', 90) + '\nadd_command_power = 25',
  ai='base = 80', name='Siege of the Crackhouse',
  desc='The final target is the castle of Konigsberg, known locally as The Crackhouse. Its walls are thick, its garrison is high, and its basement has not been cleaned since 2019. Legio Devonica brings ladders, artillery and a lot of hand sanitiser.')
f('DEJ_nsp_spaghetti', 'GFX_focus_generic_supply_line', 10, 4, pre=[['DEJ_nsp_bribe']], cost=3,
  reward=tidea('DEJ_r_spaghetti_logistics', 180),
  ai='base = 30', name='Spaghetti Logistics',
  desc='The supply network of Dejvonia was drawn by Dejv on a napkin in a pizzeria. Every line crosses every other line at least twice. Experts call it chaos. Our quartermasters call it al dente. Somehow the ammunition arrives, usually with parmesan.')
f('DEJ_nsp_napoli', 'GFX_focus_ITA_italian_irredentism', 10, 5, pre=[['DEJ_nsp_spaghetti']], cost=3,
  reward='army_experience = 30\nadd_war_support = 0.05\nadd_political_power = 30',
  ai='base = 30', name='Napoli Blood Remembers',
  desc='King Dejv was born in Naples and has lived his whole life in Olecko, which makes him the only Neapolitan who knows how to survive a Masurian winter. Before battle he reminds his troops that their king carries the fire of Vesuvius. Half of them think it is a pizza oven metaphor. It is.')

# ======================================================================
# RÓŻOWE: kryzys podczas wojny domowej w USA (x 0-5, y 8-15)
# ======================================================================
f('DEJ_crisis_insta', 'GFX_focus_generic_phone', 5, 10, pre=[['DEJ_focus_crisis1']], cost=2,
  reward='custom_effect_tooltip = DEJ_crisis_insta_tt\nhidden_effect = {\n\trandom_list = {\n\t\t50 = { DEJ_crash_advance = yes country_event = { id = DEJ_crisis2.2 days = 1 } }\n\t\t50 = { add_political_power = -60 add_stability = -0.03 country_event = { id = DEJ_crisis2.3 days = 1 } }\n\t}\n}',
  ai='base = 300', name='Instagram Says I Know the System',
  desc='King Dejv has watched forty reels about the economy and now believes he knows the system. He has a plan to fix the crisis with a single post, a trending sound and a link in bio. Nobody in the ministry can tell if this is genius or the end of Dejvonia.')
f('DEJ_crisis_mafia', 'GFX_focus_RAJ_institutional_money_laundering', 5, 11, pre=[['DEJ_crisis_insta']], cost=2,
  reward='DEJ_crash_advance = yes\nadd_stability = -0.05\nset_country_flag = DEJ_spaghetti_mafia_debt',
  ai='base = 300', name='Spaghetti Mafia Bailout',
  desc='Dejv is a proud member of the Spaghetti Mafia, whatever that means. In times of crisis the family helps its own. The money arrived in a pizza box, the interest rate is a secret, and a man named Uncle Gennaro now sits in every meeting of the treasury.')
f('DEJ_crisis_wood', 'GFX_focus_INS_import_lumber', 1, 13, pre=[['DEJ_focus_crisis6']], cost=4,
  reward=civ(2) + '\nadd_political_power = 30',
  ai='base = 50', name='Wood Futures',
  desc='The dollar is dead, but wood is forever. Dejv, a true expert in timber, has declared Masurian pine the new reserve currency of Eastern Europe. Banks laughed. Then the Americans ran out of furniture, and suddenly nobody laughs at Olecko.')
f('DEJ_crisis_hats', 'GFX_focus_generic_stockpile_currency', 3, 13, pre=[['DEJ_focus_crisis6']], cost=2,
  reward='country_event = { id = DEJ_crisis2.1 days = 1 }',
  ai='base = 40', name='Refund the Among Us Hats',
  desc='In the deepest moment of the crisis the treasury found an old receipt: King Dejv once paid real money for hats in Among Us and could never wear them because he told the game he was thirteen. A formal refund request has been sent. The state needs every zloty.')
f('DEJ_crisis_exchange', 'GFX_focus_RAJ_issue_bonds_on_the_stock_market', 2, 14, pre=[['DEJ_crisis_wood'], ['DEJ_crisis_hats']], cost=5,
  reward='add_ideas = DEJ_r_stock_exchange',
  ai='base = 50', name='The Olecko Stock Exchange',
  desc='The first stock exchange of Dejvonia opens in a former shoe shop on Plac Wolnosci. Traded commodities include pine, rats, among us hats and shares of Prawda. The opening bell is Dejv shouting LETS GO. The index has already crashed twice and recovered three times.')

# ======================================================================
# CZERWONE: Uniwersum Dejva (x 6-13, y 8-14), postacie z characters/DEJ_universe.txt
# ======================================================================
def recruit(c, tt=None):
    return f'recruit_character = {c}'

f('DEJ_verse_root', 'GFX_focus_GER_fund_the_film_department', 10, 8, cost=3, avail=WON_OR_LOST,
  reward='add_political_power = 50\nadd_stability = 0.02',
  ai='base = 30', name='The Dejvonian Cinematic Universe',
  desc='Every great empire needs a pantheon. Rome had gods, Britain had knights, Dejvonia has Soldier from TF2, a nerd emoji, Neco Arc and a dog in a hat. Phase One of the Dejvonian Cinematic Universe begins today. Post-credit scenes are mandatory.')
f('DEJ_verse_baku', 'GFX_focus_generic_education', 8, 9, pre=[['DEJ_verse_root']], cost=3,
  reward=recruit('DEJ_maksymilian_baku'),
  ai='base = 40', name='The Walking Wikipedia',
  desc='Maksymilian Baku is the right hand of the king, his best friend and, as Dejv likes to say, a walking wikipedia. Politics, history, computers, the exact year of the Battle of Grunwald: Baku knows it. He now has an office in the castle, next to the server Dejv keeps infecting.')
f('DEJ_verse_soldier', 'GFX_focus_generic_soldier_salute', 10, 9, pre=[['DEJ_verse_root']], cost=3,
  reward=recruit('DEJ_soldier_tf2') + '\narmy_experience = 20',
  ai='base = 40', name='Listen Up, Maggots!',
  desc='A man in a helmet that covers his eyes arrived in Olecko with a rocket launcher and no passport. He claims to have fought in every war, including some that did not happen. He rocket-jumped onto the castle roof during the job interview. He got the job.')
f('DEJ_verse_crewmate', 'GFX_focus_generic_turning_a_blind_eye', 12, 9, pre=[['DEJ_verse_root']], cost=3,
  reward=recruit('DEJ_crewmate') + '\ncountry_event = { id = DEJ_verse.2 days = 3 }',
  ai='base = 30', name='There Is an Impostor Among Us',
  desc='A small red crewmate has been seen around the ministries. He does tasks. Sometimes he does not do tasks and just stands near the electrical room. Dejv hates everything about him, which is exactly why the court decided he must become head of internal security.')
f('DEJ_verse_parsec', 'GFX_focus_generic_phone', 8, 10, pre=[['DEJ_verse_baku']], cost=2,
  reward=unlock('DEJ_parsec_unlocked', 'DEJ_unlock_parsec_tt'),
  ai='base = 30', name='Parsec Remote Session',
  desc='The royal computer has downloaded a brazillion viruses, three fake Minecraft launchers and a cursor that moves on its own. There is only one man who can save it. Baku opens Parsec, takes control and quietly fixes the kingdom from his own desk. This will happen again. Many times.')
f('DEJ_verse_magnus', 'GFX_focus_generic_advanced_military_studies', 10, 10, pre=[['DEJ_verse_soldier']], cost=3,
  reward=recruit('DEJ_magnus_carlsen'),
  ai='base = 40', name='Magnus Carlsen Plays a Simul',
  desc='The world champion of chess was invited to Olecko to play a simultaneous exhibition against the whole general staff. He won all forty games in nineteen minutes. Dejv offered him a job on the spot, mostly so he would stop winning.')
f('DEJ_verse_neco', 'GFX_focus_generic_befriend_usa', 12, 10, pre=[['DEJ_verse_crewmate']], cost=3,
  reward=recruit('DEJ_neco_arc'),
  ai='base = 25', name='Burunyuu Diplomacy',
  desc='Foreign ambassadors are now greeted by Neco Arc, the new head of protocol. She says burunyuu, steals a pen and runs away. Negotiations have become incredibly short and surprisingly successful, because nobody wants to stay in the room for long.')
f('DEJ_verse_nerd', 'GFX_goal_generic_scientific_exchange', 7, 11, pre=[['DEJ_verse_baku']], cost=3,
  reward=recruit('DEJ_nerd_emoji'),
  ai='base = 30', name='Erm, Actually',
  desc='The nerd emoji has joined the Academy of Olecko. He raises one finger, says erm, actually, and corrects every scientist in the building. Productivity fell for a week. Then it rose by a lot, because nobody wanted to be corrected again.')
f('DEJ_verse_thinker', 'GFX_focus_generic_self_management', 9, 11, pre=[['DEJ_verse_baku', 'DEJ_verse_soldier']], cost=3,
  reward=recruit('DEJ_the_thinker'),
  ai='base = 25', name='The Thinker of Olecko',
  desc='A bronze statue sitting with his chin on his hand was installed in front of the town hall. A week later he moved. A month later he was appointed minister. He has not said a single word yet, but every policy he thinks about turns out fine.')
f('DEJ_verse_pato', 'GFX_focus_generic_public_meetings', 11, 11, pre=[['DEJ_verse_soldier', 'DEJ_verse_crewmate']], cost=3,
  reward=recruit('DEJ_pato_coach'),
  ai='base = 30', name='Pato Coach Pep Talk',
  desc='An old Polish streamer, Pato Coach, has been hired to motivate the nation. Every evening he goes live on state television and yells at the citizens until they feel better about themselves. Viewership is enormous. Complaints are also enormous.')
f('DEJ_verse_niko', 'GFX_focus_generic_electrification', 13, 11, pre=[['DEJ_verse_neco']], cost=3,
  reward=recruit('DEJ_niko'),
  ai='base = 25', name='Niko Carries the Sun',
  desc='A small child with cat eyes walked into Olecko carrying a glowing lightbulb. The night got shorter. The harvests got better. Nobody dares to ask where Niko came from, they just make sure there are always pancakes ready.')
f('DEJ_verse_herobrine', 'GFX_focus_generic_conspiracy', 8, 12, pre=[['DEJ_verse_nerd', 'DEJ_verse_thinker']], cost=3,
  reward='country_event = { id = DEJ_verse.1 days = 1 }',
  ai='base = 20', name='Herobrine Spotted?',
  desc='A soldier on night watch near Gizycko reported a figure with white eyes standing in the fog, building a perfect two by two tunnel. Officially, Herobrine was removed from the game. Unofficially, the army would like to meet him.')
f('DEJ_verse_dog', 'GFX_goal_generic_wolf_pack', 10, 12, pre=[['DEJ_verse_thinker', 'DEJ_verse_pato']], cost=3,
  reward='add_ideas = DEJ_r_dog_hat',
  ai='base = 30', name='Dog in a Hat Battalion',
  desc='The legendary Dog in a Hat now leads his own battalion, with Dako as his second in command. Nobody has explained the chain of command to the dogs. They seem to understand it better than most of our officers.')
f('DEJ_verse_juniorky', 'GFX_focus_JAP_fund_propaganda_films', 12, 12, pre=[['DEJ_verse_pato', 'DEJ_verse_niko']], cost=3,
  reward=recruit('DEJ_juniorky'),
  ai='base = 25', name='Juniorky Collab',
  desc='The famous Polish YouTuber Juniorky agreed to record a collab with the Dejvonian government. The video is titled I SPENT 24 HOURS IN DEJVONIA (GONE WRONG). It has eight million views and a recruitment link in the description.')
f('DEJ_verse_nikodem', 'GFX_focus_generic_conference', 7, 13, pre=[['DEJ_verse_herobrine']], cost=3,
  reward=recruit('DEJ_nikodem_ozzy'),
  ai='base = 20', name='Nikodem Fanta Ozzy Baby',
  desc='Nobody fully understands who Nikodem Fanta Ozzy Baby is, what he does or how his name works. He arrived with a crate of orange soda and a business plan. The treasury approved it immediately, mostly out of respect for the name.')
f('DEJ_verse_evil', 'GFX_focus_generic_conspiracy', 10, 13, pre=[['DEJ_verse_herobrine', 'DEJ_verse_dog']], cost=3,
  reward='country_event = { id = DEJ_evil.1 days = 1 }',
  ai='base = 30', name='The Red Eye in Paint',
  desc='A photo of King Dejv has been found with one eye badly painted red in MS Paint. Some say it is a joke. Many believe it is Evil Dejv, the devil incarnate, who has come to destroy Dejvonia from within. The hunt begins.')
f('DEJ_verse_biden', 'GFX_focus_generic_befriend_usa', 13, 13, pre=[['DEJ_verse_juniorky']], cost=3,
  reward=recruit('DEJ_joe_biden') + '\ncountry_event = { id = DEJ_verse.3 days = 1 }',
  ai='base = 20', name='Ambassador Joe',
  desc='Joe Biden, the real one or possibly the AI one, nobody is sure anymore, wandered into the Olecko embassy looking for ice cream. He was offered a diplomatic post. He accepted, then forgot, then accepted again.')
f('DEJ_verse_avengers', 'GFX_focus_generic_the_council_of_europe', 10, 14, pre=[['DEJ_verse_evil'], ['DEJ_verse_nikodem', 'DEJ_verse_biden']], cost=5,
  reward='add_ideas = DEJ_r_assembled',
  ai='base = 30', name='Avengers: Dejvgame',
  desc='Soldier, Baku, Magnus Carlsen, Neco Arc, the Thinker and a dog in a hat stand together on the roof of the Olecko castle while the camera spins around them. Somewhere a Malik song starts playing. This is the moment the whole universe was building up to.')

# ======================================================================
# JASNONIEBIESKIE: dodatki (pacyfikacja, integracja, role w wojsku)
# ======================================================================
f('DEJ_lb_pacify', 'GFX_focus_generic_crush_the_military', 33, 2, pre=[['DEJ_focus_76']], cost=4, avail=WON,
  reward='every_owned_state = {\n\tlimit = { NOT = { is_core_of = ROOT } }\n\tadd_compliance = 10\n}\nadd_political_power = 25',
  ai='base = 40', name='Pacification Squads of Olecko',
  desc='Squads of three men, one van and one portable speaker now tour the newly conquered villages. They hand out flags, fix fences and play Malik at a respectful volume. Resistance usually ends before the second song.')
f('DEJ_lb_integration', 'GFX_focus_generic_annex_country', 33, 3, pre=[['DEJ_lb_pacify']], cost=5,
  reward='every_owned_state = {\n\tlimit = {\n\t\tNOT = { is_core_of = ROOT }\n\t\tcompliance > 49\n\t}\n\tadd_core_of = ROOT\n}\ncustom_effect_tooltip = DEJ_lb_integration_tt',
  ai='base = 40', name='Masurian Integration Office',
  desc='A new office in Elk issues Dejvonian passports to anyone who stands in line long enough. The line is three days long and has its own kebab stand. Those who survive it are Dejvonians now, forever, no refunds.')
f('DEJ_lb_sappers', 'GFX_goal_generic_construct_infrastructure', 34, 4, pre=[['DEJ_lb_integration']], cost=4, filt='FOCUS_FILTER_RESEARCH',
  reward='add_ideas = DEJ_r_sappers\n' + tech('DEJ_lb_sappers', 0.5, 1, 'engineers_tech'),
  ai='base = 30', name='Sawmill Sappers',
  desc='King Dejv knows wood like no other monarch in history. The engineers of the Legio now train in the sawmills on Tartaczna street, learning to build trenches, bridges and bunkers faster than any army in Masuria. Their bridges smell like a furniture shop.')
f('DEJ_lb_marines', 'GFX_focus_generic_naval_invasion', 34, 5, pre=[['DEJ_lb_sappers']], cost=4, filt='FOCUS_FILTER_RESEARCH',
  reward=tech('DEJ_lb_marines', 0.5, 2, 'marine_tech') + '\nnavy_experience = 15',
  ai='base = 15', name='Legio Devonica Marines',
  desc='Dejvonia has a coast now, and a coast needs marines. The first volunteers trained on lake Olecko Wielkie, where they learned to storm beaches, swim in full gear and avoid the one swan that hates the army.')
f('DEJ_lb_caps', 'GFX_focus_generic_diplomatic_treaty', 48, 2, pre=[['DEJ_focus_114']], cost=3,
  reward=tidea('DEJ_r_caps', 365) + '\nadd_political_power = 40',
  ai='base = 30', name='Bottle Caps Diplomacy',
  desc='Every foreign delegation receives a gift box of bottle caps from the royal collection. It is unclear why this works, but three neighbouring governments have already sent back thank-you notes and one of them sent more caps.')

# ======================================================================
# FIOLETOWE: Prawda (lewo) i wieś + Razem (prawo), dopisane do istniejących 85-97
# ======================================================================
f('DEJ_prawda_bunkers', 'GFX_goal_fortify_the_westwall', 34, 10, pre=[['DEJ_focus_89']], cost=4,
  reward='''1083 = {
	add_building_construction = {
		type = bunker
		level = 2
		province = 9327
		instant_build = yes
	}
}
1082 = {
	if = {
		limit = { is_owned_by = ROOT }
		add_building_construction = {
			type = bunker
			level = 2
			province = 11386
			instant_build = yes
		}
	}
}
''' + prawda(15),
  ai='base = 20', name='Wooden Bunkers, Just Like the Furniture',
  desc='Prawda has won the contract for the national fortification programme. The new bunkers are made of solid Masurian pine, assembled with an Allen key and come with a ten year warranty. They look exactly like a wardrobe. Enemy artillery has been reluctant to shoot at something that nice.')
f('DEJ_prawda_employee', 'GFX_focus_generic_full_employment', 33, 11, pre=[['DEJ_focus_85']], cost=4,
  reward=civ(1) + '\nadd_stability = -0.03\n' + prawda(15),
  ai='base = 20', name='Employee of the Month: Everyone',
  desc='Prawda employs more than a thousand people in Olecko, which is roughly everyone who is not in the army. To save money on certificates, all of them were declared employee of the month at once. The bonus was a free chair. The chair has to be assembled after work.')
f('DEJ_prawda_security', 'GFX_focus_RAJ_a_private_military', 35, 11, pre=[['DEJ_prawda_bunkers']], cost=4,
  reward=divs(2, 'Prawda Security') + '\nadd_war_support = -0.03\n' + prawda(15),
  ai='base = 20', name='Prawda Private Security',
  desc='Prawda now has its own security force, with grey uniforms, company badges and better boots than the Legio. Officially they protect the sawmills. Unofficially, nobody remembers the last time they were near a sawmill.')
f('DEJ_prawda_board', 'GFX_focus_BEL_christian_corporatism', 33, 12, pre=[['DEJ_prawda_employee'], ['DEJ_prawda_security']], cost=5,
  allow_branch='has_country_flag = DEJ_prawda_secret', avail='check_variable = { DEJ_prawda_influence > 59 }',
  reward='country_event = { id = DEJ_prawda.2 days = 1 }',
  ai='base = 10', name='The Board Meeting',
  desc='A meeting of the Prawda board was held on Tartaczna 1. King Dejv was not invited. The minutes mention him only once, under the point: what to do about the guy in the crown. This branch should not exist. Dejv should not be reading this.')
f('DEJ_prawda_takeover', 'GFX_focus_RAJ_the_return_of_the_east_india_trading_company', 35, 12, pre=[['DEJ_prawda_board']], cost=7,
  avail='check_variable = { DEJ_prawda_influence > 74 }',
  reward='''recruit_character = DEJ_prawda_board_leader
set_politics = { ruling_party = neutrality }
promote_character = DEJ_prawda_board_leader
add_ideas = DEJ_r_prawda_state
set_country_flag = DEJ_prawda_rules
add_stability = -0.1
news_event = { id = DEJ_prawda.3 days = 1 }''',
  ai='base = 1', name='Hostile Takeover',
  desc='Dejvonia is now a wholly owned subsidiary of Prawda. The crown is still on Dejv, the decisions are not. He is told he is now Chief Vibes Officer and seems happy with the title. The factories run day and night. The people of Olecko have started to miss their old king, who at least called it a kingdom.')
f('DEJ_farm_razem', 'GFX_focus_generic_workers_and_farmers_rise', 37, 11, pre=[['DEJ_focus_90']], cost=4,
  reward=recruit('DEJ_razem_liaison') + '\nadd_popularity = { ideology = democratic popularity = 0.05 }',
  ai='base = 20', name='Partia Razem Round Table',
  desc='For the first time in history King Dejv sits at a table with the left. Partia Razem brings spreadsheets about social housing. Dejv brings gifs. After six hours both sides agree on free school lunches and a ban on scam SMS numbers, which Dejv considers a personal victory.')
f('DEJ_farm_wifi', 'GFX_focus_generic_radio_communication', 39, 11, pre=[['DEJ_focus_96']], cost=4,
  reward='''every_owned_state = {
	limit = {
		is_core_of = ROOT
		is_fully_controlled_by = ROOT
		free_building_slots = {
			building = infrastructure
			size > 0
		}
	}
	random_select_amount = 3
	add_building_construction = {
		type = infrastructure
		level = 1
		instant_build = yes
	}
}
''' + tech('DEJ_farm_wifi', 0.5, 1, 'electronics'),
  ai='base = 20', name='Village Wi-Fi',
  desc='Every village in Dejvonia gets a router on the church tower and free Wi-Fi with the password dejvonia123. Grandmothers now watch cooking reels, farmers check grain prices and kids play Brawlhalla in the fields. Productivity is up. The cows are still unimpressed.')
f('DEJ_farm_pierogi', 'GFX_focus_SOV_breadbasket_of_the_union', 41, 11, pre=[['DEJ_focus_97']], cost=4,
  reward='add_ideas = DEJ_r_pierogi',
  ai='base = 20', name='Grandma Pierogi Supply Chain',
  desc='The Legio no longer eats canned food. Every division is now supplied by a network of grandmothers who make pierogi by the thousand. The logistics are incredible, the portions are excessive and every soldier is asked if he is eating enough.')
f('DEJ_farm_coalition', 'GFX_focus_CZE_coalition_building', 38, 12, pre=[['DEJ_farm_razem']], cost=5,
  reward='add_ideas = DEJ_r_humble\nadd_popularity = { ideology = democratic popularity = 0.05 }\nset_party_name = { ideology = democratic long_name = DEJ_razem_party_long name = DEJ_razem_party }',
  ai='base = 20', name='Coalition of the Humble',
  desc='The Kingdom of Dejvonia now has a coalition government of the crown and the left. Dejv says it is the most wholesome thing he has ever done. Critics say the empire has gone soft. The people say the trains are on time and the bread is cheap, and they do not care about critics.')
f('DEJ_farm_militia', 'GFX_focus_AUS_properly_trained_militias', 40, 12, pre=[['DEJ_farm_wifi'], ['DEJ_farm_pierogi']], cost=4,
  reward='add_manpower = 20000\n' + divs(3, 'Pitchfork Militia'),
  ai='base = 25', name='Farmers Pitchfork Militia',
  desc='The farmers of Masuria have formed a militia. They train on weekends, march in rubber boots and know every field and ditch in the country. Any army that invades Dejvonia will first have to get past a very angry man on a tractor.')

# ======================================================================
# KREMOWE: Silnik Nostalgii (x 42-49, y 7-12): Dejv ciągle zmienia gry
# ======================================================================
f('DEJ_nost_root', 'GFX_focus_generic_phone_alp', 46, 7, cost=3, avail=WON_OR_LOST,
  reward='set_country_flag = DEJ_nostalgia_on\ncustom_effect_tooltip = DEJ_nostalgia_on_tt\ncountry_event = { id = DEJ_nostalgia.1 days = 3 }',
  # AI ma to wziąć najpóźniej do marca 2027 (autor 2026-10-20)
  ai='base = 40\nmodifier = {\n\tfactor = 10\n\tdate > 2026.10.1\n}\nmodifier = {\n\tfactor = 10\n\tdate > 2027.1.1\n}', name='O Kurwa, Dawno w To Nie Gralem',
  desc='Dejv opens a game he has not touched in ten years, screams in joy, plays it for ten minutes, closes it and says: dobra, jebac, idziemy na Minecraft. His friends find it hilarious. For Dejv it is a way of life. For Dejvonia it is now official state policy.')
f('DEJ_nost_minecraft', 'GFX_goal_generic_construction', 44, 8, pre=[['DEJ_nost_root']], cost=3,
  reward=unlock('DEJ_game_gta_ok', 'DEJ_unlock_game_gta_tt') + '\nset_country_flag = DEJ_minecraft_plus\ncustom_effect_tooltip = DEJ_minecraft_plus_tt',
  ai='base = 30', name='Minecraft Is Always the Answer',
  desc='No matter what game Dejv starts, he always ends up back in Minecraft. The government has stopped fighting it. Minecraft now has its own ministry, and its chief architect has been told to build an exact copy of Olecko, one block at a time.')
f('DEJ_nost_steam', 'GFX_focus_generic_central_planning', 46, 8, pre=[['DEJ_nost_root']], cost=3,
  reward=unlock('DEJ_steam_library', 'DEJ_unlock_steam_library_tt'),
  ai='base = 30', name='Steam Library Management',
  desc='The royal Steam library has 1400 games and 41 hours of total playtime. A special office has been set up to help the king choose what to play next. For a small fee in political power, it can even convince him to stay on one game for more than a week.')
f('DEJ_nost_amongus', 'GFX_focus_generic_turning_a_blind_eye', 48, 8, pre=[['DEJ_nost_root']], cost=3,
  reward='set_country_flag = DEJ_amongus_banned\ncustom_effect_tooltip = DEJ_amongus_banned_tt\nadd_stability = 0.03',
  ai='base = 30', name='Among Us: A Love-Hate Story',
  desc='The court has passed a law: nobody may mention Among Us in the presence of the king. The friends of the king immediately started mentioning it more. Dejv now hears the word in his sleep. But at least the law makes the game appear less often.')
f('DEJ_nost_chess', 'GFX_focus_generic_advanced_military_studies', 43, 9, pre=[['DEJ_nost_minecraft']], cost=3,
  reward='add_ideas = DEJ_r_chess_club',
  ai='base = 30', name='Chess Club of Olecko',
  desc='Every Thursday the king plays chess in the town library against pensioners, schoolchildren and one very old general. He loses most of the games and enjoys all of them. The general staff noticed that our battle plans got a lot better after Thursdays.')
f('DEJ_nost_itch', 'GFX_focus_generic_conspiracy', 45, 9, pre=[['DEJ_nost_minecraft', 'DEJ_nost_steam']], cost=3,
  reward=unlock('DEJ_game_itch_ok', 'DEJ_unlock_game_itch_tt'),
  ai='base = 25', name='Itch.io Horror Night',
  desc='Dejv loves free indie horror games from itch.io. Once a week the whole government gathers in the dark castle hall to watch him play one. He screams, they scream, and afterwards everyone is strangely ready to fight a war.')
f('DEJ_nost_brawl', 'GFX_focus_generic_army_attack', 47, 9, pre=[['DEJ_nost_steam']], cost=3,
  reward=unlock('DEJ_game_brawl_ok', 'DEJ_unlock_game_brawl_tt'),
  ai='base = 25', name='Brawlhalla Ranked',
  desc='Dejv loves Brawlhalla in a very specific way that nobody else understands. He plays one weapon, one legend (Rayman, always Rayman) and one strategy, and he defends it like a religion. The army has adopted the same philosophy for its infantry.')
f('DEJ_nost_rock', 'GFX_goal_generic_army_artillery2', 49, 9, pre=[['DEJ_nost_amongus']], cost=3,
  reward=unlock('DEJ_game_rock_ok', 'DEJ_unlock_game_rock_tt'),
  ai='base = 25', name='Rock of Ages Siege Engineering',
  desc='After a night of Rock of Ages the king summoned his engineers and asked one question: can we roll a giant boulder down onto Konigsberg. The engineers said no. The king said try. The artillery corps has never had so much funding.')
f('DEJ_nost_cs', 'GFX_goal_generic_allies_build_infantry', 44, 10, pre=[['DEJ_nost_chess', 'DEJ_nost_itch']], cost=3,
  reward=unlock('DEJ_game_cs_ok', 'DEJ_unlock_game_cs_tt'),
  ai='base = 25', name='CS 1.6 LAN Party',
  desc='A LAN party in the basement of the town hall, CRT monitors, de_dust2 and a lot of energy drinks. The infantry officers learned more about holding a corner in one night than in four years of academy.')
f('DEJ_nost_roblox', 'GFX_focus_generic_self_management', 46, 10, pre=[['DEJ_nost_itch', 'DEJ_nost_brawl']], cost=3,
  reward=unlock('DEJ_game_roblox_ok', 'DEJ_unlock_game_roblox_tt'),
  ai='base = 25', name='Roblox Sword Modes',
  desc='The king discovered a series of terrible Roblox games where you fight with swords. He considers them the best games ever made. The ministry of culture has been ordered to make a Roblox game about Dejvonia. It is terrible. The king loves it.')
f('DEJ_nost_mk', 'GFX_focus_generic_army_doctrines_2', 48, 10, pre=[['DEJ_nost_brawl', 'DEJ_nost_rock']], cost=3,
  reward=unlock('DEJ_game_mk_ok', 'DEJ_unlock_game_mk_tt'),
  ai='base = 25', name='Mortal Kombat Fatality Training',
  desc='The close combat instructors of the Legio now teach finishing moves from Mortal Kombat. None of them work in real life. But the soldiers yell FINISH HIM before every bayonet charge, and the enemy finds it deeply unsettling.')
f('DEJ_nost_overdrive', 'GFX_focus_generic_industral_devlopment_bucket', 46, 11, pre=[['DEJ_nost_cs'], ['DEJ_nost_roblox'], ['DEJ_nost_mk']], cost=5,
  reward='set_country_flag = DEJ_nostalgia_overdrive\nadd_ideas = DEJ_r_nostalgia_overdrive\ncustom_effect_tooltip = DEJ_nostalgia_overdrive_tt',
  ai='base = 30', name='Nostalgia Overdrive',
  desc='The kingdom has fully adapted to the rhythm of its king. Factories switch production lines when he switches games. Generals change doctrine when he changes genre. Experts call it the most unstable system in Europe. It has never worked better.')
f('DEJ_nost_mario', 'GFX_focus_generic_world_peace', 46, 12, pre=[['DEJ_nost_overdrive']], cost=5,
  reward=unlock('DEJ_game_mario_ok', 'DEJ_unlock_game_mario_tt') + '\nset_country_flag = DEJ_game_skyrim_ok\nset_country_flag = DEJ_game_ultrakill_ok\ncustom_effect_tooltip = DEJ_unlock_game_skyrim_tt\ncustom_effect_tooltip = DEJ_unlock_game_ultrakill_tt\nadd_stability = 0.05',
  ai='base = 30', name='Mario Forever',
  desc='At the end of every road there is Mario. The king loves him more than any other game, and a giant statue of the plumber now stands in the main square of Olecko. Every citizen who passes it has to jump once. Wahoo.')

# ======================================================================
# POMARAŃCZOWE: niebo (lewo) i ulice (prawo), x 33-49, y 13-17
# ======================================================================
f('DEJ_air_root', 'GFX_focus_generic_copy_plane_designs', 36, 13, cost=4, avail=WON, filt='FOCUS_FILTER_AIR_XP',
  # autor 2026-10-21: DEJ dostawał bonusy lotnicze bez żadnego samolotu, więc fokus daje sam myśliwiec (CAS przy okazji)
  reward='set_technology = {\n\taa_lmg = 1\n\tiw_small_airframe = 1\n\tbasic_small_airframe = 1\n\tengines_1 = 1\n\tearly_bombs = 1\n}\nair_experience = 25\nadd_ai_strategy = { type = air_factory_balance value = 25 }',
  ai='base = 45', name='Paper Planes over Olecko',
  desc='The Dejvonian air force started with forty paper planes thrown from the castle tower during a parade. Thirty of them landed in the lake. Ten of them reached the market square, which our generals consider an excellent result for a first sortie.')
f('DEJ_air_workshop', 'GFX_focus_generic_aircraft_production', 34, 14, pre=[['DEJ_air_root']], cost=4, filt='FOCUS_FILTER_AIR_XP',
  reward='country_event = { id = DEJ_air.1 days = 1 }',
  ai='base = 45', name='Dejvonian Aeronautical Workshop',
  desc='A garage behind the Prawda sawmill is now officially the Dejvonian Aeronautical Workshop. The first plane prototype has wooden wings, a lawnmower engine and a Malik sticker for luck. It flew. Nobody expected it to fly, least of all the pilot.')
f('DEJ_air_kennel', 'GFX_focus_generic_air_bases', 36, 14, pre=[['DEJ_air_root']], cost=4, filt='FOCUS_FILTER_AIR_XP',
  reward='1083 = {\n\tadd_building_construction = {\n\t\ttype = air_base\n\t\tlevel = 3\n\t\tinstant_build = yes\n\t}\n}\n1082 = {\n\tif = {\n\t\tlimit = { is_owned_by = ROOT }\n\t\tadd_building_construction = {\n\t\t\ttype = air_base\n\t\t\tlevel = 2\n\t\t\tinstant_build = yes\n\t\t}\n\t}\n}',
  ai='base = 40', name='Dako Kennel Airfields',
  desc='Every airfield in Dejvonia is built next to a kennel, because Dako refuses to let the pilots leave without him. He has flown eleven combat missions. He is the only crew member who has never been airsick.')
f('DEJ_air_drones', 'GFX_focus_generic_air_research_boost', 38, 14, pre=[['DEJ_air_root']], cost=4, filt='FOCUS_FILTER_RESEARCH',
  reward=tech('DEJ_air_drones', 0.75, 1, 'light_fighter') + '\n' + tech('DEJ_air_drones_e', 0.5, 1, 'air_equipment'),
  ai='base = 40', name='Machinarium Drone Works',
  desc='Inspired by the little robot from Machinarium, our engineers build small, rusty, very cute machines that fly. Each drone has big eyes painted on the front. Enemy pilots report hesitating before shooting at something that adorable.')
f('DEJ_air_mirror', 'GFX_focus_generic_paratrooper', 33, 15, pre=[['DEJ_air_workshop']], cost=4, filt='FOCUS_FILTER_RESEARCH',
  reward=tech('DEJ_air_mirror', 0.5, 2, 'para_tech'),
  ai='base = 20', name='Mirror Edge Paratroopers',
  desc='Our paratroopers do not use parachutes the normal way. They jump from roof to roof, slide down cables and land in a roll, like in Mirror Edge. The injury rate is high. The style rating is the highest in Europe.')
f('DEJ_air_ultrakill', 'GFX_focus_generic_daytime_bombing', 35, 15, pre=[['DEJ_air_workshop'], ['DEJ_air_kennel']], cost=4, filt='FOCUS_FILTER_AIR_XP',
  reward='add_doctrine_cost_reduction = {\n\tname = DEJ_air_ultrakill\n\tcost_reduction = 0.5\n\tuses = 2\n\tcategory = air_doctrine\n}\nair_experience = 25',
  ai='base = 45', name='Ultrakill Air Doctrine',
  desc='MANKIND IS DEAD. BLOOD IS FUEL. AIR SUPERIORITY IS FULL. The new air doctrine of Dejvonia was written in one night after the king finished Ultrakill on the hardest difficulty. It is aggressive, fast and full of capital letters.')
f('DEJ_air_flak', 'GFX_focus_generic_air_defense', 37, 15, pre=[['DEJ_air_kennel'], ['DEJ_air_drones']], cost=4, filt='FOCUS_FILTER_RESEARCH',
  reward=tech('DEJ_air_flak', 0.5, 2, 'cat_anti_air') + '\n1083 = {\n\tadd_building_construction = {\n\t\ttype = anti_air_building\n\t\tlevel = 3\n\t\tinstant_build = yes\n\t}\n}',
  ai='base = 35', name='Blockade 3D Flak Towers',
  desc='The anti-air towers around Olecko were designed in Blockade 3D, block by block, by a ten year old who won a national contest. They are ugly, square and extremely effective.')
f('DEJ_air_mice', 'GFX_focus_generic_pilot_training', 39, 15, pre=[['DEJ_air_drones']], cost=4, filt='FOCUS_FILTER_AIR_XP',
  reward=tidea('DEJ_r_mouse_pilots', 365) + '\nair_experience = 20',
  ai='base = 35', name='Transformice Mouse Pilots',
  desc='The pilot academy uses Transformice as a training simulator. Hundreds of cadets, each a tiny mouse, learn to cooperate, jump and grab the cheese together. The real planes are harder. The teamwork, surprisingly, transfers.')
f('DEJ_air_pickcraft', 'GFX_goal_generic_air_bomber', 35, 16, pre=[['DEJ_air_ultrakill']], cost=4, filt='FOCUS_FILTER_AIR_XP',
  reward='country_event = { id = DEJ_air.2 days = 1 }',
  ai='base = 40', name='Pickcraft Bomber Command',
  desc='The bombers of Dejvonia drop bombs in a perfectly square pattern, as if the land were made of blocks. Nobody knows who taught them this. The commander only says that he played a lot of Pickcraft as a kid.')
f('DEJ_air_aces', 'GFX_goal_generic_air_fighter', 38, 16, pre=[['DEJ_air_flak'], ['DEJ_air_mice']], cost=4, filt='FOCUS_FILTER_AIR_XP',
  reward='set_technology = { improved_small_airframe = 1 } # następny myśliwiec (autor 2026-10-21)\n' + tech('DEJ_air_aces', 0.5, 1, 'light_fighter') + '\nair_experience = 25',
  ai='base = 40', name='Combat Masters Ace Program',
  desc='The best pilots of the kingdom are selected through a Combat Masters tournament streamed on Twitch. The winner gets a plane, a medal and a sponsorship from an energy drink. The second place gets a plane too, because we need more planes.')
f('DEJ_air_supremacy', 'GFX_focus_generic_air_partners', 36, 17, pre=[['DEJ_air_pickcraft'], ['DEJ_air_aces']], cost=5, filt='FOCUS_FILTER_AIR_XP',
  reward='country_event = { id = DEJ_air.3 days = 1 }',
  ai='base = 50', name='The Rospuda Air Plan',
  desc='The skies over the Rospuda valley will decide the next war. Oritopia has better radars, Dejvonia has more courage and a pilot named Dako. The general staff presents the plan: own the sky, then own Bialystok.')
f('DEJ_st_root', 'GFX_focus_generic_radio_communication', 45, 13, cost=4, avail=WON_OR_LOST,
  reward='add_ideas = DEJ_r_malik',
  ai='base = 35', name='Malik on Every Speaker',
  desc='King Dejv cannot live without rap or phonk playing in the background. Now neither can the country. Every school, factory and barracks has a speaker playing Malik on repeat. Productivity is unclear. Vibes are immaculate.')
f('DEJ_st_rap', 'GFX_focus_generic_public_meetings', 42, 14, pre=[['DEJ_st_root']], cost=3,
  reward='country_event = { id = DEJ_rap.1 days = 1 }',
  ai='base = 25', name='Rap Battle in the Town Hall',
  desc='King Dejv challenged the opposition to a rap battle instead of a parliamentary debate. He loves rapping about street life. He is not very good at it. But he raps with his whole heart, and the crowd always feels it.')
f('DEJ_st_gym', 'GFX_focus_generic_army_attack', 44, 14, pre=[['DEJ_st_root']], cost=3,
  reward=tidea('DEJ_r_gym', 365),
  ai='base = 30', name='The Gym Is Mandatory',
  desc='The king lifts. Therefore the nation lifts. Every barracks now has a gym, every soldier has a training plan and every general is judged by his bench press. Protein shakes have replaced coffee at the staff meetings.')
f('DEJ_st_mafia', 'GFX_focus_ITA_italian_hegemony', 46, 14, pre=[['DEJ_st_root']], cost=3,
  reward='add_offsite_building = { type = industrial_complex level = 1 }\nadd_political_power = 30',
  ai='base = 30', name='The Spaghetti Mafia',
  desc='Nobody knows what the Spaghetti Mafia is, including its members. What we know is this: Dejv is in it, it has an office above a pizzeria, and whenever it asks for something, things get built. Questions are not encouraged.')
f('DEJ_st_insta', 'GFX_focus_generic_phone', 48, 14, pre=[['DEJ_st_root']], cost=3,
  reward='add_political_power = 75\nadd_stability = -0.02',
  ai='base = 30', name='I Know the System',
  desc='Dejv uses Instagram and he is convinced he knows the system. He explains it to his ministers for two hours. Nobody understands what the system is. Still, the royal account gained twenty thousand followers, so maybe there really is a system.')
f('DEJ_st_street', 'GFX_focus_CHL_the_scouts_monarchist_youth_organization', 42, 15, pre=[['DEJ_st_rap']], cost=3,
  reward='add_war_support = 0.05\nadd_popularity = { ideology = neutrality popularity = 0.05 }',
  ai='base = 25', name='Street Life: Olecko Edition',
  desc='The first studio album of King Dejv is out. Twelve tracks about the hard life of the streets of Olecko, which are mostly quiet and very clean. Critics are brutal. The people are moved anyway, because they know he means every word.')
f('DEJ_st_protein', 'GFX_focus_generic_field_hostpital', 44, 15, pre=[['DEJ_st_gym']], cost=3,
  reward='add_manpower = 15000\narmy_experience = 20',
  ai='base = 25', name='Protein Rations',
  desc='Every recruit gets a daily protein ration. After a month the army looks twice as big, partly because it is, and partly because the uniforms no longer fit.')
f('DEJ_st_napoli', 'GFX_focus_befriend_italy', 46, 15, pre=[['DEJ_st_mafia']], cost=3,
  reward='if = {\n\tlimit = { country_exists = ITA }\n\tadd_opinion_modifier = { target = ITA modifier = medium_increase }\n\tITA = { add_opinion_modifier = { target = ROOT modifier = medium_increase } }\n}\nadd_political_power = 40',
  ai='base = 20', name='Napoli Homecoming',
  desc='King Dejv visits Naples, his birthplace, for the first time in years. He eats eleven pizzas, cries at a football stadium and buys a scooter he cannot bring home. The Italian press calls him the most Neapolitan foreign monarch in history.')
f('DEJ_st_wood', 'GFX_focus_CHL_expand_the_forestry', 48, 15, pre=[['DEJ_st_insta']], cost=3,
  reward='add_ideas = DEJ_r_wood_expert',
  ai='base = 25', name='Wood Expert in Chief',
  desc='Ask Dejv about anything and he might get confused. Ask him about wood and he becomes a professor. Oak, pine, birch, moisture content, grain direction: the king knows it all. Every construction site in the kingdom now has to send him a photo of its beams for approval.')
f('DEJ_st_phonk', 'GFX_focus_generic_full_social_mobilization', 43, 16, pre=[['DEJ_st_street'], ['DEJ_st_protein']], cost=4,
  reward='add_ideas = DEJ_r_phonk_conscription',
  ai='base = 30', name='Phonk Conscription',
  desc='Recruitment offices now play phonk at full volume. Young men walk in to ask about the noise and walk out with a uniform. The method is unethical, effective and extremely loud.')
f('DEJ_st_dejvonia', 'GFX_focus_DEJ_viva_dejvonia', 47, 16, pre=[['DEJ_st_napoli'], ['DEJ_st_wood']], cost=4,
  reward='add_political_power = 100\nadd_war_support = 0.05\nadd_stability = 0.03',
  ai='base = 30', name='Dejvonia Is a State of Mind',
  desc='In the friend groups of Olecko the word Dejvonia means something random and absurd: as absurd as if that guy ruled a great empire. Well. He does now. The word has become a national motto, and every absurd thing that works is now called Dejvonia.')
f('DEJ_st_mordeczka', 'GFX_focus_generic_world_peace', 45, 17, pre=[['DEJ_st_phonk'], ['DEJ_st_dejvonia']], cost=5,
  reward='add_ideas = DEJ_r_dobra_mordeczka',
  ai='base = 35', name='Dobra Mordeczka',
  desc='Most people agree that Dejv is a good guy, a dobra mordeczka. He always sees the good even in the worst person, he is honest to a fault, and he laughs at the memes about himself louder than anyone. It turns out a nation can run on that.')

# ======================================================================
# CIEMNONIEBIESKIE: ścieżki po przegranej z NSP (x 52-66)
# ======================================================================
ALTS = ['DEJ_alt2', 'DEJ_alt3', 'DEJ_alt4', 'DEJ_alt5']
def mxalt(me):
    return [a for a in ALTS if a != me]

f('DEJ_alt1', 'GFX_focus_generic_surrender', 61, 0, cost=1, avail='always = no',
  reward='custom_effect_tooltip = DEJ_alt1_tt',
  ai='base = 1', name='The Olecko Rump',
  desc='Dejvonia has fallen. NSP took the north, the forest lords took Ilawa, and Gizycko, Elk and a strange place called the Backrooms declared independence. All that remains is Olecko and a king who refuses to give up. The empire starts again from one town.')
f('DEJ_alt2', 'GFX_focus_POL_polish_revanchism', 53, 1, pre=[['DEJ_alt1']], mx=mxalt('DEJ_alt2'), cost=3,
  reward='add_ideas = DEJ_r_revanche\nadd_war_support = 0.1',
  ai='base = 40', name='Dejv Is Still Here',
  desc='The king did not run. He stood on the balcony of the town hall, took the microphone and said: we lost a war, not Dejvonia. The crowd cheered. Then he started a rap verse and they cheered less, but they stayed.')
f('DEJ_alt2_never', 'GFX_focus_AST_never_gallipoli', 53, 2, pre=[['DEJ_alt2']], cost=4,
  reward='add_state_claim = 1084\nadd_state_claim = 1082\nadd_state_claim = 5\nadd_war_support = 0.05',
  ai='base = 40', name='Never Forget Gizycko',
  desc='Every schoolchild in Olecko now learns the map of the lost lands: Gizycko, Elk, the Backrooms. Every morning they point at it and say: ours. The teachers are unsure if the Backrooms really belong on the map, but the curriculum is the curriculum.')
f('DEJ_alt2_fortress', 'GFX_focus_BEL_eben_emael_fortress', 52, 3, pre=[['DEJ_alt2_never']], cost=4,
  reward='1083 = {\n\tadd_building_construction = {\n\t\ttype = bunker\n\t\tlevel = 3\n\t\tprovince = 9327\n\t\tinstant_build = yes\n\t}\n\tadd_building_construction = {\n\t\ttype = arms_factory\n\t\tlevel = 1\n\t\tinstant_build = yes\n\t}\n\tadd_extra_state_shared_building_slots = 1\n}',
  ai='base = 40', name='Fortress Olecko',
  desc='Olecko is now the most fortified small town in Europe. There are bunkers under the church, bunkers under the school and one bunker under the bunker. Nobody will take the last town of Dejvonia.')
f('DEJ_alt2_diaspora', 'GFX_focus_generic_full_social_mobilization', 54, 3, pre=[['DEJ_alt2_never']], cost=4,
  reward='add_manpower = 15000\n' + divs(3, 'Diaspora Legion'),
  ai='base = 40', name='The Masurian Diaspora',
  desc='Thousands of Dejvonians fled the collapse into the forests and to cousins in Suwalki. Now they come back with old hunting rifles and a lot of anger. The Diaspora Legion is ready.')
f('DEJ_alt2_reconquista', 'GFX_focus_generic_attack_baltics', 53, 4, pre=[['DEJ_alt2_fortress'], ['DEJ_alt2_diaspora']], cost=5,
  extra='will_lead_to_war_with = GZY\nwill_lead_to_war_with = ELK\nwill_lead_to_war_with = BKR',
  reward=war_on('GZY', 'ELK', 'BKR'),
  ai='base = 60', name='Reconquista Masuriae',
  desc='The time of waiting is over. The Legio marches on Gizycko, Elk and the Backrooms. Some soldiers are worried about entering the Backrooms. Command has given them extra flashlights and a strict order not to drink the almond water.')
f('DEJ_alt2_revenge', 'GFX_focus_PAR_revenge_for_the_chaco_war', 53, 5, pre=[['DEJ_alt2_reconquista']], cost=5,
  avail='NOT = { country_exists = GZY }\nNOT = { country_exists = ELK }\nNOT = { country_exists = BKR }',
  extra='will_lead_to_war_with = NSP\nwill_lead_to_war_with = NSE',
  reward=war_on('NSP', 'NSE') + '\n' + tidea('DEJ_r_revenge', 180),
  ai='base = 60', name='Revenge on the Crackhouse',
  desc='Masuria is united again. Only one thing remains: the castle of Konigsberg, where it all went wrong. This time there will be no panic in Olecko. This time Dejv knows the system.')
f('DEJ_alt3', 'GFX_focus_generic_democratic_europe', 57, 1, pre=[['DEJ_alt1']], mx=mxalt('DEJ_alt3'), cost=3,
  reward='recruit_character = DEJ_alt_liberal\nset_politics = { ruling_party = democratic elections_allowed = yes }\npromote_character = DEJ_alt_liberal\nadd_popularity = { ideology = democratic popularity = 0.3 }',
  ai='base = 25', name='The Liberal Spring',
  desc='After the defeat, the liberals of Olecko took to the streets with blue flags and yellow stars. The king, tired and confused, handed power to a provisional government and went to play Minecraft. He says he will be back. The liberals say he can visit.')
f('DEJ_alt3_union', 'GFX_focus_generic_the_council_of_europe', 57, 2, pre=[['DEJ_alt3']], cost=4,
  reward='add_political_power = 50\nif = {\n\tlimit = { country_exists = EUR }\n\tEUR = { country_event = { id = DEJ_alt.3 days = 2 } }\n}',
  ai='base = 30', name='Apply to the Union',
  desc='Dejvonia has officially applied to join the Union of Bartek Lin. The application is two hundred pages long, translated into twenty languages and includes a cover letter from Dejv that only says pls.')
f('DEJ_alt3_grants', 'GFX_focus_generic_american_investments', 56, 3, pre=[['DEJ_alt3_union']], cost=4,
  reward=civ(2) + '\nadd_ideas = DEJ_r_brussels_grants',
  ai='base = 30', name='Brussels Grants',
  desc='European money has arrived. Olecko now has a new bike path, a new fountain and a giant blue sign saying FUNDED BY THE EUROPEAN UNION in front of every pothole. The factories are also new, which is nice.')
f('DEJ_alt3_elections', 'GFX_focus_generic_election', 58, 3, pre=[['DEJ_alt3_union']], cost=4,
  reward='if = {\n\tlimit = { country_exists = ELK }\n\tELK = { country_event = { id = DEJ_alt.1 days = 2 } }\n}\nif = {\n\tlimit = { country_exists = GZY }\n\tGZY = { country_event = { id = DEJ_alt.1 days = 2 } }\n}',
  ai='base = 30', name='Referendum in Elk and Gizycko',
  desc='Dejvonia proposes a peaceful return: free referendums in Elk and Gizycko, international observers and free ice cream at every polling station. The successor states can say no. The ice cream is very persuasive.')
f('DEJ_alt3_reunify', 'GFX_focus_generic_annex_country_2', 57, 4, pre=[['DEJ_alt3_grants'], ['DEJ_alt3_elections']], cost=5,
  extra='will_lead_to_war_with = BKR',
  reward='add_state_claim = 1084\nadd_state_claim = 1082\nadd_state_claim = 5\n' + war_on('GZY', 'ELK', 'BKR'),
  ai='base = 50', name='A Liberal Reunification',
  desc='Whoever did not want to vote will now be liberated anyway, democratically. The Backrooms did not even reply to the referendum letter. A peacekeeping force is on its way, armed with flashlights and the Charter of Fundamental Rights.')
f('DEJ_alt3_peacekeepers', 'GFX_focus_ETH_peacekeeping_forces', 57, 5, pre=[['DEJ_alt3_reunify']], cost=5,
  avail='NOT = { country_exists = GZY }\nNOT = { country_exists = ELK }\nNOT = { country_exists = BKR }',
  extra='will_lead_to_war_with = NSP\nwill_lead_to_war_with = NSE',
  reward=war_on('NSP', 'NSE') + '\n' + tidea('DEJ_r_revenge', 180),
  ai='base = 50', name='Peacekeepers on the Pregola',
  desc='The liberal government declares a peacekeeping operation against NSP, which is a war, but with a very long press release. The soldiers carry blue helmets and old grudges.')
f('DEJ_alt4', 'GFX_focus_ITA_culto_del_duce', 63, 1, pre=[['DEJ_alt1']], mx=mxalt('DEJ_alt4'), cost=3,
  reward='recruit_character = DEJ_alt_mussolini\nset_politics = { ruling_party = fascism elections_allowed = no }\npromote_character = DEJ_alt_mussolini\nadd_popularity = { ideology = fascism popularity = 0.4 }\ncountry_event = { id = DEJ_alt.2 days = 1 }',
  ai='base = 25', name='He Returns from the Grave',
  desc='During a thunderstorm over Olecko, a man in a black shirt climbed out of the ground behind the parish church, dusted off his uniform and asked for a balcony. Benito Mussolini is back. Dejv says he is a big fan. Historians say that is a problem.')
f('DEJ_alt4_spaghetti', 'GFX_focus_ITA_moschettieri_del_duce', 63, 2, pre=[['DEJ_alt4']], cost=4,
  reward='add_ideas = DEJ_r_spaghetti_fascism',
  ai='base = 30', name='Spaghetti Fascism',
  desc='The new regime mixes Italian fascism with Masurian practicality. The black shirts are made by Prawda, the marches end at the pizzeria and the salute is replaced by a chef kiss. It is ridiculous. It is also very well organised.')
f('DEJ_alt4_march', 'GFX_focus_generic_attack_romania', 62, 3, pre=[['DEJ_alt4_spaghetti']], cost=4,
  extra='will_lead_to_war_with = GZY',
  reward='add_state_claim = 1084\n' + war_on('GZY'),
  ai='base = 50', name='March on Gizycko',
  desc='Il Duce has done this before, so he knows the drill: a march, a lot of shouting and a city that gives up before lunch. Gizycko is about fifty kilometres away. The march will take three days, because of the pizza stops.')
f('DEJ_alt4_legio', 'GFX_focus_ITA_albanian_fascist_militia', 64, 3, pre=[['DEJ_alt4_spaghetti']], cost=4,
  reward=divs(3, 'Legio Neapolitana') + '\narmy_experience = 30',
  ai='base = 40', name='Legio Neapolitana',
  desc='A new legion is formed from the descendants of Neapolitans living in Masuria. There are only six of them, so the rest are Masurians who own a moka pot. Close enough.')
f('DEJ_alt4_mare', 'GFX_focus_ITA_italian_hegemony', 63, 4, pre=[['DEJ_alt4_march'], ['DEJ_alt4_legio']], cost=5,
  extra='will_lead_to_war_with = ELK\nwill_lead_to_war_with = BKR',
  reward='add_state_claim = 1082\nadd_state_claim = 5\n' + war_on('ELK', 'BKR'),
  ai='base = 50', name='Mare Nostrum Masurianum',
  desc='The Masurian lakes are our sea now. Il Duce stands on a pedal boat in the middle of lake Niegocin and claims every shore in sight. Elk and the Backrooms are next.')
f('DEJ_alt4_crackhouse', 'GFX_focus_ITA_italian_irredentism', 63, 5, pre=[['DEJ_alt4_mare']], cost=5,
  avail='NOT = { country_exists = GZY }\nNOT = { country_exists = ELK }\nNOT = { country_exists = BKR }',
  extra='will_lead_to_war_with = NSP\nwill_lead_to_war_with = NSE',
  reward=war_on('NSP', 'NSE') + '\n' + tidea('DEJ_r_revenge', 180),
  ai='base = 50', name='Il Duce vs the Crackhouse',
  desc='Two dictators, one castle. Elgorolgo has the walls. Mussolini has experience, a balcony and a king who keeps asking for selfies. The battle for Konigsberg begins.')
f('DEJ_alt5', 'GFX_focus_generic_piracy', 67, 1, pre=[['DEJ_alt1']], mx=mxalt('DEJ_alt5'), cost=3,
  reward='recruit_character = DEJ_alt_pirate\nset_politics = { ruling_party = neutrality elections_allowed = no }\npromote_character = DEJ_alt_pirate\nadd_ideas = DEJ_r_seedbox',
  ai='base = 25', name='The Pirate Party Takes Olecko',
  desc='In the chaos after the defeat, the only organisation that still worked was the internet pirate party, which had been running a torrent tracker from the library basement for years. They took over the town hall with a USB stick and a very good VPN.')
f('DEJ_alt5_torrent', 'GFX_goal_generic_scientific_exchange', 67, 2, pre=[['DEJ_alt5']], cost=4, filt='FOCUS_FILTER_RESEARCH',
  reward=tech('DEJ_alt5_torrent', 0.5, 1, 'industry') + '\n' + tech('DEJ_alt5_torrent_e', 0.5, 1, 'electronics'),
  ai='base = 30', name='Torrent the Economy',
  desc='Why build a factory when you can download one? The new government pirates blueprints, patents and textbooks from every country in Europe. Seeders are national heroes. Leechers are sent to the army.')
f('DEJ_alt5_wifi', 'GFX_focus_generic_phone', 66, 3, pre=[['DEJ_alt5_torrent']], cost=4,
  reward='if = {\n\tlimit = { country_exists = ELK }\n\tELK = { country_event = { id = DEJ_alt.1 days = 2 } }\n}',
  ai='base = 30', name='Free Wi-Fi for Elk',
  desc='The pirates offer Elk free, fast, unlimited Wi-Fi with no logs, if only they would come back to Dejvonia. The router is already installed on the Elk water tower. The password is in the referendum.')
f('DEJ_alt5_seed', 'GFX_focus_generic_full_social_mobilization', 68, 3, pre=[['DEJ_alt5_torrent']], cost=4,
  reward='add_manpower = 12000\n' + divs(2, 'Seeder Battalion'),
  ai='base = 30', name='Seed Ratio Conscription',
  desc='Every citizen must keep a seed ratio of at least 1.0. Those who fall below it are drafted. The army has never been so big, or so good at file sharing.')
f('DEJ_alt5_backrooms', 'GFX_focus_generic_attack_baltics', 67, 4, pre=[['DEJ_alt5_wifi'], ['DEJ_alt5_seed']], cost=5,
  extra='will_lead_to_war_with = GZY\nwill_lead_to_war_with = BKR',
  reward='add_state_claim = 1084\nadd_state_claim = 1082\nadd_state_claim = 5\n' + war_on('GZY', 'ELK', 'BKR'),
  ai='base = 50', name='Raid the Backrooms',
  desc='The pirates have found a way into the Backrooms: a corrupted save file and a lot of noclipping. The Legio goes in first. Everybody else follows the yellow wallpaper.')
f('DEJ_alt5_ahoy', 'GFX_focus_generic_naval_invasion', 67, 5, pre=[['DEJ_alt5_backrooms']], cost=5,
  avail='NOT = { country_exists = GZY }\nNOT = { country_exists = ELK }\nNOT = { country_exists = BKR }',
  extra='will_lead_to_war_with = NSP\nwill_lead_to_war_with = NSE',
  reward=war_on('NSP', 'NSE') + '\n' + tidea('DEJ_r_revenge', 180),
  ai='base = 50', name='Ahoy, Konigsberg',
  desc='The pirate fleet, three ferries and a pedal boat, sails for Konigsberg under the black flag. Elgorolgo has been sent a cease and desist letter. He did not reply. Neither did his lawyers, who were pirated.')
f('DEJ_alt_reforged', 'GFX_focus_DEJ_viva_dejvonia', 59, 7, pre=[['DEJ_alt2_revenge', 'DEJ_alt3_peacekeepers', 'DEJ_alt4_crackhouse', 'DEJ_alt5_ahoy']], cost=5,
  avail=WON,
  reward='remove_ideas = DEJ_r_rump\nadd_stability = 0.1\nadd_political_power = 100\nif = {\n\tlimit = { NOT = { has_completed_focus = NSP_is_no_more } }\n\tcomplete_national_focus = NSP_is_no_more\n}',
  ai='base = 100', name='Dejvonia Reforged',
  desc='From one town back to an empire. Gizycko, Elk and the Backrooms are home again, and the Crackhouse has fallen. The road to the Rospuda is open once more, a little later than planned, but with a lot more experience.')

# AI: boczne drzewka nie mogą opóźnić wojny nad Rospudą (koniec 2030), gracz bez zmian
for d in FO.F:
    if d['id'].startswith(('DEJ_verse_', 'DEJ_nost_', 'DEJ_st_', 'DEJ_lb_', 'DEJ_prawda_', 'DEJ_farm_')):
        d['ai'] += '\nmodifier = {\n\tfactor = 0.3\n\tNOT = { has_completed_focus = DEJ_focus_75 }\n}'
    elif d['id'].startswith('DEJ_air_'):
        d['ai'] += '\nmodifier = {\n\tfactor = 0.7\n\tNOT = { has_completed_focus = DEJ_focus_75 }\n}'

# reguła gry AI DEJ (gen_ai_rules.py): Prawda albo Dejv bez Prawdy
for d in FO.F:
    if d['id'].startswith('DEJ_prawda_'):
        d['ai'] += '\nmodifier = {\n\tfactor = 0\n\tDV_ai_dej_no_prawda = yes\n}\nmodifier = {\n\tfactor = 20\n\tDV_ai_dej_prawda = yes\n}'

# NSP: po wygranej albo przegranej wojnie sub-drzewko się zamyka (ukończone fokusy zostają)
NSP_OPEN = 'NOT = { has_country_flag = DEJ_won_dejvonian_war }\nNOT = { has_country_flag = DEJ_lost_nsp_war }'
for d in FO.F:
    if d['id'].startswith('DEJ_nsp_'):
        d['avail'] = (d['avail'] + '\n' if d['avail'] else '') + NSP_OPEN
# premie z wojny z NSP znikają, gdy wojna się skończy (on_weekly_DEJ)
NSP_WAR_IDEAS = ['DEJ_r_dako_nose', 'DEJ_r_blitz', 'DEJ_r_gambit', 'DEJ_r_phonk', 'DEJ_r_siege',
                 'DEJ_r_spaghetti_logistics', 'DEJ_r_second_wind', 'DEJ_r_panic']

# niebo: fokusy ultrakrótkie, AI prawie ich nie wybiera, bo kolejne kończy event DEJ_air.10
AIR = [d for d in FO.F if d['id'].startswith('DEJ_air_')]
for d in AIR:
    d['cost'] = 1
    d['ai'] = d['ai'].replace('factor = 0.7', 'factor = 0.1')
AIR_NEXT = '\n'.join(
    ('if' if i == 0 else 'else_if') + ' = {\n\tlimit = {\n\t\tNOT = { has_completed_focus = ' + d['id'] + ' }\n' +
    ''.join('\t\tOR = { ' + ' '.join(f'has_completed_focus = {p}' for p in g) + ' }\n' for g in d['pre']) +
    '\t}\n\tcomplete_national_focus = ' + d['id'] + '\n}' for i, d in enumerate(AIR))
AIR_LEFT = 'OR = {\n' + ''.join(f'\tNOT = {{ has_completed_focus = {d["id"]} }}\n' for d in AIR) + '}'

# ======================================================================
# pozycje istniejących fokusów (stare drzewko autora), żółte i różowe
# ======================================================================
POS = {
    'DEJ_focus_28': (6, 0), 'DEJ_focus_29': (5, 1), 'DEJ_focus_30': (7, 1), 'DEJ_focus_31': (6, 2),
    'DEJ_focus_32': (6, 3), 'DEJ_focus_33': (6, 7),
    'DEJ_focus_crisis1': (2, 9), 'DEJ_focus_crisis2': (1, 10), 'DEJ_focus_crisis3': (3, 10),
    'DEJ_focus_crisis4': (3, 11), 'DEJ_focus_crisis5': (1, 11), 'DEJ_focus_crisis6': (2, 12),
}

# ======================================================================
# IDEE
# ======================================================================
I = ID.idea
I('DEJ_r_dako_nose', 'generic_spy_intel', 'recon_factor = 0.25\narmy_intel_factor = 0.2', 'Dako Nose', 'The best scout in the army has four legs and a very wet nose.')
I('DEJ_r_blitz', 'generic_logistics', 'army_speed_factor = 0.1\narmy_attack_factor = 0.1\narmy_org_factor = -0.05', 'Hood Irony Blitzkrieg', 'Fast, loud and ironic. Nobody knows if we are serious, until we are behind their lines.')
I('DEJ_r_gambit', 'generic_army_war_college', 'planning_speed = 0.25\nmax_planning = 0.1\narmy_defence_factor = 0.1', 'The Magnus Gambit', 'Every pawn has a purpose. Even the ones Dejv forgot about.')
I('DEJ_r_phonk', 'generic_radio_concern', 'army_attack_factor = 0.08\narmy_morale_factor = 0.05', 'Phonk Offensive', 'Bass boosted warfare.')
I('DEJ_r_siege', 'generic_fortify_the_borders', 'army_attack_factor = 0.15', 'Siege of the Crackhouse', 'Ladders, artillery and a lot of hand sanitiser.')
I('DEJ_r_spaghetti_logistics', 'generic_supply_lines', 'supply_consumption_factor = -0.15\nland_reinforce_rate = 0.02', 'Spaghetti Logistics', 'Every line crosses every other line twice. It arrives al dente.')
I('DEJ_r_second_wind', 'generic_infantry_bonus', 'army_defence_factor = 0.2\narmy_attack_factor = 0.1\narmy_org_factor = 0.1', 'Second Wind of the Legio', 'The front almost broke. Then somebody played Malik on the radio.')
I('DEJ_r_panic', 'generic_disjointed_gov', 'army_attack_factor = -0.25\narmy_defence_factor = -0.2\nstability_factor = -0.1\nsurrender_limit = -0.2', 'Panic in Olecko', 'Something is very wrong. The NSP army is not the one from the intel reports. Nobody knows what Elgorolgo took, but everyone wants to know where he got it.')
I('NSP_r_rats_in_supply', 'generic_supply_lines', 'supply_consumption_factor = 0.15\nattrition = 0.05', 'Rats in the Supply Depot', 'Obsraniec and Burger ate the bread, the cables and one map.')
I('NSE_r_doubts', 'generic_disjointed_gov', 'army_morale_factor = -0.1\nwar_support_factor = -0.1', 'A Letter from the King', 'The forest lords keep reading the letter from Dejv. It has six gifs of a dancing cat.')
I('NSP_r_paranoia', 'generic_disjointed_gov', 'army_org_factor = -0.1\npolitical_power_gain = -0.3', 'There Is an Impostor', 'Officers vote each other out of the castle every evening.')
I('NSP_r_zugzwang', 'generic_army_war_college', 'army_defence_factor = -0.15', 'Zugzwang', 'Every move makes it worse.')
I('NSP_r_elgorolgo_overdrive', 'generic_infantry_bonus', 'army_attack_factor = 0.35\narmy_defence_factor = 0.35\narmy_org_factor = 0.2\nweekly_manpower = 1500\nsupply_consumption_factor = -0.2', 'Elgorolgo Last Trip', 'Nobody knows what Elgorolgo found in the basement of the Crackhouse. Since that night the NSP army fights like a raid boss on hard mode.')
I('NSE_r_warmian_fury', 'generic_infantry_bonus', 'army_attack_factor = 0.2\narmy_defence_factor = 0.2', 'Fury of the Warmian Forest', 'The trees themselves seem to fight for NSE.')
I('DEJ_r_rump', 'generic_disjointed_gov', 'stability_factor = -0.1\nwar_support_factor = 0.15\nindustrial_capacity_factory = -0.1\npolitical_power_gain = 0.25', 'The Olecko Rump', 'One town, one king and a lot of unfinished business.')
I('DEJ_r_nsp_occupation', 'generic_disjointed_gov', 'political_power_factor = -1\nresearch_speed_factor = -0.5\nproduction_speed_buildings_factor = -0.5', 'NSP Occupation', 'NSP officers sit in the throne room of Olecko and eat the royal pierogi. King Dejv is allowed to watch.')
I('DEJ_r_revanche', 'generic_army_war_college', 'army_attack_factor = 0.1\nwar_support_factor = 0.1\nconscription_factor = 0.15', 'Revanche', 'We lost a war, not Dejvonia.')
I('DEJ_r_revenge', 'generic_infantry_bonus', 'army_attack_factor = 0.15\narmy_core_attack_factor = 0.1', 'Revenge on the Crackhouse', 'This time we know the system.')
I('DEJ_r_brussels_grants', 'generic_foreign_capital', 'consumer_goods_factor = -0.03\nproduction_speed_buildings_factor = 0.1\nstability_factor = 0.05', 'Brussels Grants', 'Funded by the European Union. It says so on every pothole.')
I('DEJ_r_spaghetti_fascism', 'generic_fascism_rising', 'war_support_factor = 0.15\narmy_attack_factor = 0.1\nconscription_factor = 0.1', 'Spaghetti Fascism', 'Black shirts by Prawda, marches end at the pizzeria.')
I('DEJ_r_seedbox', 'generic_research_bonus', 'research_speed_factor = 0.1\nstability_factor = -0.05\nencryption_factor = 0.2', 'The Seedbox State', 'Everything is free, nothing is legal.')
I('DEJ_r_stock_exchange', 'generic_foreign_capital', 'consumer_goods_factor = -0.03\nproduction_factory_max_efficiency_factor = 0.05', 'The Olecko Stock Exchange', 'Traded: pine, rats, among us hats and Prawda shares.')
I('DEJ_r_dog_hat', 'generic_infantry_bonus', 'army_morale_factor = 0.05\nrecon_factor = 0.15', 'Dog in a Hat Battalion', 'A dog. In a hat. Leading a battalion. With Dako.')
I('DEJ_r_assembled', 'generic_morale_bonus', 'political_power_gain = 0.15\nstability_factor = 0.05\narmy_attack_factor = 0.05\nresearch_speed_factor = 0.03', 'The Dejvoniverse Assembled', 'Soldier, Baku, Magnus, Neco Arc, the Thinker and the dog in a hat. Phase Two starts now.')
I('DEJ_r_exorcised', 'generic_morale_bonus', 'stability_factor = 0.05\ndrift_defence_factor = 0.15', 'Evil Dejv Exorcised', 'The red eye has been painted over. For now.')
I('DEJ_r_caps', 'generic_flexible_foreign_policy', 'improve_relations_maintain_cost_factor = -0.25\ntrade_opinion_factor = 0.2', 'Bottle Caps Diplomacy', 'Nobody knows why it works.')
I('DEJ_r_sappers', 'generic_build_infrastructure', 'dig_in_speed_factor = 0.2\nproduction_speed_bunker_factor = 0.15', 'Sawmill Sappers', 'Their bridges smell like a furniture shop.')
I('DEJ_r_prawda_state', 'generic_foreign_capital', 'industrial_capacity_factory = 0.15\nproduction_speed_buildings_factor = 0.15\nstability_factor = -0.1\nconsumer_goods_factor = -0.04\nwar_support_factor = -0.05', 'Prawda Incorporated', 'Dejvonia is now a wholly owned subsidiary. Dejv is Chief Vibes Officer.')
I('DEJ_r_humble', 'generic_morale_bonus', 'stability_factor = 0.1\nwar_support_factor = -0.03\npolitical_power_gain = 0.1', 'Coalition of the Humble', 'The trains are on time and the bread is cheap.')
I('DEJ_r_pierogi', 'generic_agrarian_society', 'supply_consumption_factor = -0.1\nmonthly_population = 0.1', 'Grandma Pierogi Supply Chain', 'Are you eating enough?')
I('DEJ_r_chess_club', 'generic_army_war_college', 'planning_speed = 0.1\nmax_planning = 0.05', 'Chess Club of Olecko', 'Thursdays at the library.')
I('DEJ_r_nostalgia_overdrive', 'generic_morale_bonus', 'stability_factor = 0.03\npolitical_power_factor = 0.1', 'Nostalgia Overdrive', 'The country switches with the king.')
I('DEJ_r_mouse_pilots', 'generic_air_bonus', 'air_training_xp_gain_factor = 0.25\nexperience_gain_air_factor = 0.15', 'Transformice Mouse Pilots', 'Grab the cheese together.')
I('DEJ_r_skies', 'generic_air_bonus', 'air_attack_factor = 0.1\nair_defence_factor = 0.1\nair_ace_generation_chance_factor = 0.5\nexperience_gain_air_factor = 0.2', 'The Rospuda Air Plan', 'Own the sky, then own Bialystok.')
I('DEJ_r_malik', 'generic_radio_concern', 'war_support_factor = 0.05\npolitical_power_gain = 0.05', 'Malik on Every Speaker', 'The background music of a nation.')
I('DEJ_r_gym', 'generic_infantry_bonus', 'army_org_factor = 0.05\nexperience_gain_army_factor = 0.1', 'The Gym Is Mandatory', 'Generals are judged by their bench press.')
I('DEJ_r_wood_expert', 'generic_build_infrastructure', 'production_speed_buildings_factor = 0.1', 'Wood Expert in Chief', 'Every beam needs royal approval.')
I('DEJ_r_phonk_conscription', 'generic_manpower_bonus', 'conscription_factor = 0.15\ntraining_time_factor = -0.1', 'Phonk Conscription', 'Walk in to ask about the noise, walk out in uniform.')
I('DEJ_r_dobra_mordeczka', 'generic_morale_bonus', 'stability_factor = 0.1\npolitical_power_gain = 0.1\nwar_support_factor = 0.05', 'Dobra Mordeczka', 'He sees the good even in the worst person. It turns out a nation can run on that.')
I('DEJ_r_legio_momentum', 'generic_infantry_bonus', 'army_attack_factor = 0.12\narmy_speed_factor = 0.05', 'Momentum of the Legio', 'The Rospuda crossing went better than anyone expected.')
I('DEJ_r_legio_rallies', 'generic_infantry_bonus', 'army_defence_factor = 0.2\narmy_attack_factor = 0.1\nweekly_manpower = 1000', 'The Legio Rallies', 'Dejvonia will not fall at the Rospuda.')
I('ORI_r_rospuda_miracle', 'generic_morale_bonus', 'army_defence_factor = 0.15\narmy_core_defence_factor = 0.1\nweekly_manpower = 1000', 'Miracle on the Rospuda', 'The bridges were blown on time. For once, everything in Bialystok went according to plan.')
I('ORI_r_last_stand', 'generic_morale_bonus', 'army_defence_factor = 0.25\narmy_core_defence_factor = 0.15\nweekly_manpower = 2000\nwar_support_factor = 0.1', 'Last Stand of Bialystok', 'A metropole where millions live does not give up. Everyone who can hold a rifle is on the streets.')
I('DEJ_r_successor', 'generic_disjointed_gov', 'stability_factor = -0.05\nsurrender_limit = 0.1', 'Successor State', 'Born from the collapse of Dejvonia, unsure what to do next.')
I('DEJ_r_evil_sabotage', 'generic_disjointed_gov', 'stability_factor = -0.03\npolitical_power_gain = -0.1', 'Evil Dejv Is Watching', 'Somebody keeps painting red eyes on official portraits.')

# gry dla Silnika Nostalgii: (klucz, flaga odblokowania albo None, obrazek, modyfikatory, nazwa, opis eventu, odpowiedź)
GAMES = [
    ('minecraft', None, 'generic_build_infrastructure', 'production_speed_buildings_factor = 0.1\nproduction_speed_infrastructure_factor = 0.15', 'Minecraft', 'idziemy na Minecraft. Again. The ministers sigh, open the launcher and start building. Construction across the kingdom speeds up for no logical reason.', 'Dobra, jebac, Minecraft'),
    ('tf2', None, 'generic_infantry_bonus', 'army_attack_factor = 0.05\narmy_morale_factor = 0.03', 'Team Fortress 2', 'Dejv is back in TF2, playing Soldier and rocket jumping into every meeting. The army copies his aggression.', 'MAGGOTS!'),
    ('chess', None, 'generic_army_war_college', 'planning_speed = 0.15\nmax_planning = 0.05', 'Chess', 'The king is on chess.com again, playing bullet games until 3 am. The general staff has never planned so carefully.', 'En passant, bro'),
    ('amongus', None, 'generic_disjointed_gov', 'stability_factor = -0.05\npolitical_power_gain = 0.15', 'Among Us', 'Somebody mentioned Among Us. The king is furious, the ministers are laughing, and somehow he is playing it anyway. Love-hate. Mostly hate.', 'Kurwa, nie znowu'),
    ('gta', 'DEJ_game_gta_ok', 'generic_logistics', 'army_speed_factor = 0.05\nproduction_factory_efficiency_gain_factor = 0.05', 'GTA San Andreas', 'Grove Street. Home. The king does the cheat codes from memory and the logistics corps drives like CJ.', 'Ah shit, here we go again'),
    ('itch', 'DEJ_game_itch_ok', 'generic_morale_bonus', 'war_support_factor = 0.08', 'Itch.io Horror', 'A free horror game with three reviews and a cursed thumbnail. The king screams for an hour. The nation feels strangely ready for war.', 'Dlaczego to robie'),
    ('brawl', 'DEJ_game_brawl_ok', 'generic_infantry_bonus', 'army_morale_factor = 0.08', 'Brawlhalla', 'Rayman. It is always Rayman. One legend, one weapon, one strategy. The king plays Brawlhalla in his very specific way and the infantry copies his stubbornness.', 'Ranked, lets go'),
    ('rock', 'DEJ_game_rock_ok', 'generic_artillery_regiments', 'army_artillery_attack_factor = 0.1', 'Rock of Ages', 'Big boulder, big hill, small enemy. The artillery corps takes notes.', 'ROLL'),
    ('cs', 'DEJ_game_cs_ok', 'generic_infantry_bonus', 'army_defence_factor = 0.06', 'CS 1.6', 'de_dust2, CRT monitor, AWP. Holding a corner has never been so national.', 'Rush B, nie zatrzymuj sie'),
    ('roblox', 'DEJ_game_roblox_ok', 'generic_morale_bonus', 'political_power_factor = 0.1\nresearch_speed_factor = -0.03', 'Roblox Sword Modes', 'A terrible Roblox game about swords. The best game ever made, according to the crown.', 'Kocham ta gre'),
    ('mk', 'DEJ_game_mk_ok', 'generic_infantry_bonus', 'army_core_attack_factor = 0.08', 'Mortal Kombat', 'FINISH HIM. The king practices fatalities and the bayonet charges get louder.', 'Get over here'),
    ('mario', 'DEJ_game_mario_ok', 'generic_morale_bonus', 'stability_factor = 0.06\npolitical_power_gain = 0.1', 'Super Mario', 'Wahoo. The king is happy, and when the king is happy the country is happy.', 'Its-a me'),
    ('skyrim', 'DEJ_game_skyrim_ok', 'generic_army_war_college', 'experience_gain_army_factor = 0.15', 'Skyrim', 'Another new character, another two hours in the character creator, another arrow in the knee. The army learns from every quest.', 'Fus ro dah'),
    ('ultrakill', 'DEJ_game_ultrakill_ok', 'generic_air_bonus', 'air_attack_factor = 0.08\narmy_speed_factor = 0.03', 'Ultrakill', 'MANKIND IS DEAD. BLOOD IS FUEL. The king is in a very aggressive mood and so is the air force.', 'BLOOD IS FUEL'),
]
for k, flag, pic, mods, nm, d, a in GAMES:
    I(f'DEJ_game_{k}', pic, mods, f'Now Playing: {nm}', f'King Dejv is currently obsessed with {nm}. This will last about two weeks.')

# ======================================================================
# EVENTY
# ======================================================================
for n in ['DEJ_nsp', 'DEJ_collapse', 'DEJ_verse', 'DEJ_evil', 'DEJ_nostalgia', 'DEJ_air', 'DEJ_rap', 'DEJ_prawda', 'DEJ_alt', 'DEJ_rospuda', 'DEJ_crisis2']:
    EV.namespace(n)
e = EV.ev

e('DEJ_nsp.2', 'Emergency Meeting in Konigsberg', 'Reports from the Crackhouse say the NSP high command spent the whole night in a meeting. Three colonels were voted out, one general was ejected through a window, and Elgorolgo accused his own reflection of venting. Our agents are thrilled. King Dejv is livid that it worked.', [('Its sus man', 'add_political_power = 25')], pic='GFX_report_event_generic_rally')
e('DEJ_nsp.3', 'Something Is Wrong in Konigsberg', 'The NSP army is not the army from our intel reports. They attack at night, they never sleep, they eat their rations raw. Elgorolgo was seen on the walls of the Crackhouse laughing at the moon. Panic spreads through the barracks of Olecko. Nobody knows what he took, but everyone wants to know where he got it.', [('Whatafuck? Thats not okay', '')], pic='GFX_report_event_dead_soldiers')
e('DEJ_nsp.4', 'Second Wind', 'The front was about to break. Then a radio operator in Ilawa put Malik on the field radio, by accident, at full volume. The whole line heard it. Nobody retreated after that.', [('Slava Dejvonii!', '')], pic='GFX_report_event_soldiers_marching' if 'GFX_report_event_soldiers_marching' in gfx.event else 'GFX_report_event_generic_rally')
e('DEJ_nsp.5', 'A Letter from King Dejv', 'A messenger from Olecko delivered a letter to the forest lords. It contains a plea for peace, six gifs of a dancing cat and an invitation to a chess game. The council of NSE has been arguing about it for three days. Half of them want to reply. The other half want to know where the gifs came from.', [('Ignore it', 'add_stability = -0.02', 'base = 50'), ('Write back, but do not stop fighting', 'add_political_power = -25', 'base = 50')], pic='GFX_report_event_generic_rally')

COLLAPSE_EFF = 'DEJ_nsp_collapse = yes'
e('DEJ_collapse.1', 'Dejvonia Falls Apart', 'It is over. The Legio broke on the road to Olecko, NSP banners fly over Tylza and Warmia, and the forest lords have taken Ilawa. In the confusion Gizycko and Elk declared independence, and something called the Backrooms Area took control of the old Masurian province. Nobody knows who runs it. Nobody who went to ask has come back.' + NL + NL + 'King Dejv stands on the balcony of the town hall of Olecko, the last town of his empire. He takes the microphone. The crowd waits.', [('We lost a war, not Dejvonia', '')], immediate=COLLAPSE_EFF, pic='GFX_report_event_dead_soldiers', major=False)
e('DEJ_collapse.2', 'The Fall of Dejvonia', 'The empire of King Dejv has collapsed after a disastrous war with NSP. Olecko holds out alone. Gizycko, Elk and the mysterious Backrooms Area are now independent, while NSP and the forest lords of NSE divide the north. Analysts say Dejvonia is finished. Analysts have said that before.', [('Joever', '')], kind='news_event', pic='GFX_news_event_dv_dej_collapse_2')
e('DEJ_collapse.3', 'W.I.P', 'W.I.P', [('W.I.P', '')], immediate='if = {\n\tlimit = { country_exists = NSP is_subject_of = NSP }\n\tNSP = { end_puppet = DEJ }\n}\nremove_ideas = DEJ_r_nsp_occupation\ncomplete_national_focus = DEJ_alt1', pic='GFX_report_event_dead_soldiers')

e('DEJ_verse.1', 'Herobrine Spotted?', 'The night patrol near Gizycko confirms it: a figure with white eyes, perfect tunnels and torches placed in strange patterns. He did not attack. He just stood there, watching our men. The general staff has two ideas. Hire him, or remove him from the game once and for all.', [
    ('Hire him. White eyes, great vision', 'recruit_character = DEJ_herobrine', 'base = 50'),
    ('Removed in the next patch', 'add_stability = 0.05\nadd_war_support = 0.03', 'base = 50')], pic='GFX_report_event_generic_rally')
e('DEJ_verse.2', 'Someone Said Among Us', 'At the cabinet meeting, the new head of internal security was introduced. He is a small red crewmate. Before anyone could stop him, a minister said the forbidden words: when the imposter is sus. King Dejv left the room. He came back an hour later, still angry, but determined to make it work.', [('Nie chce o tym slyszec', 'add_political_power = -20\nadd_stability = 0.02')], pic='GFX_report_event_generic_rally')
e('DEJ_verse.3', 'Ambassador Joe', 'Joe Biden has taken his post at the Dejvonian foreign ministry. On his first day he shook hands with three ambassadors, a coat stand and Dako. He also promised Dejvonia a lot of things nobody can confirm. King Dejv likes him, even though they had a short beef about ice cream flavours.', [('No dobra, to mamy drame', 'add_political_power = 30')], pic='GFX_report_event_generic_rally')

e('DEJ_evil.1', 'The Red Eye in Paint', 'The portrait was found in the throne room on Monday morning. King Dejv, smiling, crown on his head, and one eye painted over in bright red with the MS Paint brush tool. Badly. Very badly. Since then red eyes have appeared on posters all over Olecko. Some say it is a joke. Many believe it is Evil Dejv, the devil incarnate, here to destroy Dejvonia from within.', [('Hunt him down', 'set_country_flag = DEJ_evil_dejv_active\nadd_ideas = DEJ_r_evil_sabotage\ncustom_effect_tooltip = DEJ_evil_hunt_tt\ncountry_event = { id = DEJ_evil.2 days = 45 random_days = 15 }')], pic='GFX_report_event_generic_rally')
e('DEJ_evil.2', 'Evil Dejv Strikes Again', 'Another act of sabotage. This time Evil Dejv logged into the royal Instagram, posted an Among Us meme and changed the password. The citizens are confused. The real Dejv is furious. The hunt must go on.', [('Kurwa, znowu on', '''random_list = {
	30 = { add_political_power = -40 }
	30 = { add_stability = -0.03 }
	20 = { add_equipment_to_stockpile = { type = infantry_equipment amount = -300 } }
	20 = { add_war_support = -0.03 }
}
if = {
	limit = { has_country_flag = DEJ_evil_dejv_active }
	country_event = { id = DEJ_evil.2 days = 45 random_days = 20 }
}''')], trigger='has_country_flag = DEJ_evil_dejv_active', pic='GFX_report_event_generic_rally')
e('DEJ_evil.3', 'Evil Dejv Exorcised', 'The trap worked. Evil Dejv could not resist a perfectly timed gif. He was cornered in the old cinema of Olecko, where Baku opened Parsec and deleted the red eye pixel by pixel. The kingdom celebrates. Somewhere, a single red pixel survives in the recycle bin.', [('Dejvonia is safe. For now', 'clr_country_flag = DEJ_evil_dejv_active\nset_country_flag = DEJ_evil_dejv_defeated\nremove_ideas = DEJ_r_evil_sabotage\nadd_ideas = DEJ_r_exorcised\nadd_political_power = 50')], pic='GFX_report_event_generic_rally')

# rotacja gier: .1 ukryty losuje, .10+ pokazuje i podmienia ideę
roll = ['random_list = {']
for i, (k, flag, pic, mods, nm, d, a) in enumerate(GAMES):
    w = 30 if k == 'minecraft' else 10
    mods_ai = []
    if flag:
        mods_ai.append(f'modifier = {{\n\t\tfactor = 0\n\t\tNOT = {{ has_country_flag = {flag} }}\n\t}}')
    if k == 'minecraft':
        mods_ai.append('modifier = {\n\t\tfactor = 2\n\t\thas_country_flag = DEJ_minecraft_plus\n\t}')
    if k == 'amongus':
        mods_ai.append('modifier = {\n\t\tfactor = 0.2\n\t\thas_country_flag = DEJ_amongus_banned\n\t}')
    mods_ai.append(f'modifier = {{\n\t\tfactor = 0\n\t\thas_idea = DEJ_game_{k}\n\t}}')
    roll.append(f'\t{w} = {{\n\t\t' + '\n\t\t'.join(mods_ai) + f'\n\t\tcountry_event = {{ id = DEJ_nostalgia.{10 + i} }}\n\t}}')
roll.append('}')
e('DEJ_nostalgia.1', hidden=True, immediate='if = {\n\tlimit = { has_country_flag = DEJ_nostalgia_on }\n\tDEJ_nostalgia_roll = yes\n\tif = {\n\t\tlimit = { has_country_flag = DEJ_nostalgia_overdrive }\n\t\tcountry_event = { id = DEJ_nostalgia.1 days = 30 random_days = 10 }\n\t}\n\telse = {\n\t\tcountry_event = { id = DEJ_nostalgia.1 days = 45 random_days = 15 }\n\t}\n}')
for i, (k, flag, pic, mods, nm, d, a) in enumerate(GAMES):
    e(f'DEJ_nostalgia.{10 + i}', f'O Kurwa, {nm}!', f'King Dejv suddenly remembers {nm}. O kurwa, boze, jak ja dawno w to nie gralem. He launches it and... ' + d,
      [(a, f'DEJ_nostalgia_clear = yes\nadd_ideas = DEJ_game_{k}')], pic='GFX_report_event_generic_rally')

e('DEJ_air.1', 'The Workshop Delivers', 'The garage behind the sawmill has produced its first real prototypes. The engineers ask the king which programme to fund first. Dejv looks at both drawings, says they both look sick, and then picks one by coin toss. The coin landed on its edge. They had to ask again.', [
    ('Fighters, we own the sky', tech('DEJ_air_ws_f', 0.75, 2, 'light_fighter') + '\nadd_ai_strategy = { type = equipment_production_factor id = fighter value = 40 }', 'base = 60'),
    ('Ground attack, support the Legio', tech('DEJ_air_ws_c', 0.75, 2, 'cas_bomber') + '\nadd_ai_strategy = { type = equipment_production_factor id = cas value = 30 }', 'base = 40')], pic='GFX_report_event_airplane_factory')
e('DEJ_air.2', 'Square Bombs', 'The first exercise of Pickcraft Bomber Command was a success. The bombs fell in a perfect grid over the training range near Kowale Oleckie. The range now looks like a chessboard. King Dejv wants to frame the aerial photo.', [
    ('Tactical bombers, more!', tech('DEJ_air_pc', 0.5, 2, 'tactical_bomber') + '\nadd_ai_strategy = { type = equipment_production_factor id = tactical_bomber value = 25 }\nair_experience = 25')], pic='GFX_report_event_airplane_factory')
e('DEJ_air.3', 'The Rospuda Air Plan', 'The plan is on the table. Fighters from Olecko and Elk sweep the Rospuda valley, bombers hit the bridges, and every factory that can build a plane builds a plane. Oritopia has the radars. Dejvonia has numbers, courage and Dako. The sky over Podlasie will be ours.', [
    ('Full throttle', 'add_ideas = DEJ_r_skies\nair_experience = 50\nadd_ai_strategy = { type = equipment_production_factor id = fighter value = 50 }\nadd_ai_strategy = { type = air_factory_balance value = 40 }\n' + tech('DEJ_air_plan', 0.5, 1, 'air_doctrine'))], pic='GFX_report_event_airplane_factory')
# niebo: comiesięczny raport kończy kolejny fokus lotniczy (z on_weekly_DEJ)
e('DEJ_air.10', 'Report from the Hangar', 'The Aeronautical Workshop sends its regular report. As always it is forty pages long, half of it is drawings of planes with flames on the sides and one page is a complaint about Dako eating a propeller. Somewhere in the middle there is a finished project waiting for a royal signature.', [
    ('Sign it', AIR_NEXT, 'base = 100'),
    ('Later, I am busy', '', 'base = 0')], pic='GFX_report_event_airplane_factory')

e('DEJ_rap.1', 'Rap Battle in the Town Hall', 'The whole town came to see it. King Dejv against the leader of the opposition, eight bars each, a beat from a phone speaker. Dejv raps about the hard streets of Olecko, his mom, his dog Dako and his rats. He forgets a line, improvises, rhymes Olecko with Olecko and keeps going with total conviction.', [
    ('Mic drop (hopefully)', 'random_list = {\n\t60 = { add_stability = 0.05 add_war_support = 0.05 }\n\t40 = { add_political_power = -30 add_stability = 0.02 }\n}', 'base = 50')], pic='GFX_report_event_generic_rally')

e('DEJ_prawda.1', 'A Meeting Without the King', 'Prawda has become the largest power in Dejvonia after the crown. Its security, its factories and its bunkers are everywhere. Our informants report that the board has started meeting on Tartaczna 1 without inviting King Dejv. The minutes are secret. The coffee is excellent.', [('Its fine. Its fine', 'custom_effect_tooltip = DEJ_prawda_secret_tt')], pic='GFX_report_event_generic_rally')
e('DEJ_prawda.2', 'The Board Makes an Offer', 'The chairman of the Prawda board slides a contract across the table. Dejv will keep his crown, his title and his gaming setup. Prawda will keep everything else. The pen is made of very expensive wood. Dejv admires the grain for a long time.', [
    ('Sign it. The pen is nice', 'add_political_power = 50\ncustom_effect_tooltip = DEJ_prawda_offer_tt', 'base = 30\nmodifier = { factor = 0 DV_ai_dej_no_prawda = yes }\nmodifier = { factor = 100 DV_ai_dej_prawda = yes }'),
    ('Throw them out of the castle', 'set_temp_variable = { dej_pi_add = -40 }\nDEJ_prawda_influence_add = yes\nadd_stability = 0.05\nadd_political_power = -50', 'base = 70\nmodifier = { factor = 0 DV_ai_dej_prawda = yes }')], pic='GFX_report_event_generic_rally')
e('DEJ_prawda.3', 'Dejvonia Incorporated', 'In a quiet ceremony on Tartaczna street, the board of Prawda took control of the Kingdom of Dejvonia. King Dejv keeps his crown and the new title of Chief Vibes Officer. He is reportedly happy, because nobody told him what it means.', [('Furniture rules the world now', '')], kind='news_event', pic='GFX_news_event_dv_dej_prawda_3')

e('DEJ_alt.1', 'An Offer from Olecko', 'Olecko proposes that we return to Dejvonia peacefully. They promise free elections, free ice cream and free Wi-Fi. The people in the streets seem to like the idea. The government is less sure.', [
    ('Return to Dejvonia', 'set_country_flag = DEJ_alt_joined\nDEJ = { annex_country = { target = ROOT transfer_troops = yes } }', 'base = 60'),
    ('We stay independent', 'add_stability = -0.05', 'base = 40')], pic='GFX_report_event_generic_sign_treaty1')
e('DEJ_alt.2', 'He Returns from the Grave', 'There was lightning over the parish church, then silence, then a voice demanding a balcony. Benito Mussolini has risen in Olecko. He shook hands with King Dejv, who said he is a big fan, and then he took over the government in twenty minutes. Dejv is now Minister of Pizza.', [('Mamma mia', '')], pic='GFX_report_event_generic_rally')
e('DEJ_alt.3', 'Dejvonia Applies to the Union', 'The provisional liberal government of Dejvonia has applied to join our Union. The application includes two hundred pages of reforms and a cover letter from former King Dejv that only says pls. Bartek Lin asks what we should do.', [
    ('Guarantee their independence', 'give_guarantee = DEJ\nDEJ = { add_political_power = 50 }', 'base = 70'),
    ('Too much drama', '', 'base = 30')], pic='GFX_report_event_generic_sign_treaty1')

e('DEJ_rospuda.1', 'Momentum of the Legio', 'The opening days of the war go better than anyone in Olecko dared to hope. The bridges over the Rospuda were taken intact, and the first Oritopian lines broke before the second song on the radio.', [('Gloria Dejvoniae', '')], pic='GFX_report_event_generic_rally')
e('DEJ_rospuda.2', 'Miracle on the Rospuda', 'For once, everything in Bialystok went according to plan. The bridges were blown on time, the reserves arrived on time, and the Dejvonian vanguard is stuck in the marshes of the Rospuda valley.', [('OriOver? Not today', '')], pic='GFX_report_event_generic_rally')
e('DEJ_rospuda.3', 'Last Stand of Bialystok', 'The front is collapsing. But Bialystok, a metropole where millions live, will not give up. Students, pensioners and the regulars of club U Volodya take up arms. The city becomes a fortress.', [('Not one step back', '')], pic='GFX_report_event_generic_rally')
e('DEJ_rospuda.4', 'The Legio Rallies', 'Dejvonia stands on the edge of defeat. King Dejv goes to the front himself, gives a speech nobody understands, and puts Malik on the field radio. Somehow, the line holds.', [('Not like this', '')], pic='GFX_report_event_generic_rally')

e('DEJ_crisis2.1', 'Among Us Hats: Refund Request', 'The support team of Among Us replied to our formal refund request. They want proof of age. King Dejv confidently typed thirteen. Again. The account is now locked, the hats are still unusable and the treasury has learned an important lesson about entering your real age.', [('Nie no, kurwa', 'add_political_power = 60\nadd_stability = 0.02')], pic='GFX_report_event_generic_rally')
e('DEJ_crisis2.2', 'The System Works?', 'The king posted a reel about the economy with a trending phonk sound. It got two million views. Investors from around the world have no idea what is going on in Dejvonia, but they want in. The crisis eases.', [('I KNOW THE SYSTEM', '')], pic='GFX_report_event_generic_rally')
e('DEJ_crisis2.3', 'The System Knew Him', 'The economic reel of King Dejv was flagged as a scam, the royal account was shadowbanned and three ministers fell for a fake giveaway in the comments. The system was real. It just was not on our side.', [('Bro got scammed again', '')], pic='GFX_report_event_generic_rally')

# ======================================================================
# DECYZJE
# ======================================================================
DE.cat('DEJ_r_parsec_category', 'Parsec Remote Session', 'Maksymilian Baku can take control of the royal computer from his own desk and fix whatever King Dejv broke this time.',
       'icon = GFX_decision_category_generic_industry\nallowed = { original_tag = DEJ }\nvisible = { has_country_flag = DEJ_parsec_unlocked }')
DE.cat('DEJ_r_evil_category', 'Hunt for Evil Dejv', 'Red eyes keep appearing on official portraits. Find Evil Dejv before he ruins everything.',
       'icon = GFX_decision_category_generic_fascism\nallowed = { original_tag = DEJ }\nvisible = { has_country_flag = DEJ_evil_dejv_active }')
DE.cat('DEJ_r_steam_category', 'The Royal Steam Library', 'King Dejv owns 1400 games and has finished four. Current obsession changes every few weeks. With some political power, the ministry can choose the next one for him.',
       'icon = GFX_decision_category_generic_propaganda\nallowed = { original_tag = DEJ }\nvisible = { has_country_flag = DEJ_steam_library }')
DE.cat('DEJ_r_prawda_category', 'Prawda Boardroom', 'Prawda influence in Dejvonia: [?DEJ_prawda_influence|0]/100. The more contracts we sign, the stronger the industry, and the weaker the crown.',
       'icon = GFX_decision_category_generic_industry\nallowed = { original_tag = DEJ }\nvisible = { OR = { has_country_flag = choosed_urban check_variable = { DEJ_prawda_influence > 0 } } }')
d = DE.d
d('DEJ_r_parsec_category', 'DEJ_parsec_fix', 'Baku Takes Over the PC', '''cost = 50
days_re_enable = 120
complete_effect = {
	random_list = {
		45 = { ''' + tech('DEJ_parsec_fix', 0.5, 1, 'industry', 'electronics').replace('\n', ' ') + ''' }
		35 = { add_stability = 0.03 add_political_power = 40 }
		20 = { add_political_power = -20 custom_effect_tooltip = DEJ_parsec_virus_tt }
	}
}
ai_will_do = { base = 5 }''', desc='Baku opens Parsec. The cursor moves on its own. Something good will probably happen.', icon='GFX_decision_generic_research')
d('DEJ_r_parsec_category', 'DEJ_parsec_vietnam', 'Recover the Account via Vietnamese Support', '''cost = 30
fire_only_once = yes
days_remove = 30
remove_effect = {
	add_political_power = 120
	add_stability = 0.02
}
ai_will_do = { base = 5 }''', desc='The royal account was banned after Dejv entered a contest for a graphics card and said he was thirteen. The only way back leads through Vietnamese customer support. Baku is ready.', icon='GFX_decision_generic_political_discourse')
d('DEJ_r_evil_category', 'DEJ_evil_clue1', 'Check the Paint Layers', '''cost = 25
fire_only_once = yes
complete_effect = { set_country_flag = DEJ_evil_clue1 }
ai_will_do = { base = 10 }''', desc='Baku opens the portrait in Paint and checks the layers. There are no layers. It is Paint.', icon='GFX_decision_generic_research')
d('DEJ_r_evil_category', 'DEJ_evil_clue2', 'Play Malik at Max Volume', '''cost = 25
fire_only_once = yes
available = { has_country_flag = DEJ_evil_clue1 }
complete_effect = { set_country_flag = DEJ_evil_clue2 }
ai_will_do = { base = 10 }''', desc='Evil Dejv cannot stand Malik. The real Dejv cannot live without him. Somewhere in Olecko, someone will cover their ears.', icon='GFX_decision_generic_propaganda' if 'GFX_decision_generic_propaganda' in gfx.decision else 'GFX_decision_generic_political_discourse')
d('DEJ_r_evil_category', 'DEJ_evil_trap', 'Lure Him with a Perfect Gif', '''cost = 50
fire_only_once = yes
available = { has_country_flag = DEJ_evil_clue2 }
complete_effect = { country_event = { id = DEJ_evil.3 days = 3 } }
ai_will_do = { base = 10 }''', desc='No version of Dejv, good or evil, can resist the perfect reaction gif.', icon='GFX_decision_generic_political_discourse')
for i, (k, flag, pic, mods, nm, dd, a) in enumerate(GAMES):
    av = f'available = {{\n\thas_country_flag = {flag}\n\tNOT = {{ has_idea = DEJ_game_{k} }}\n}}' if flag else f'available = {{ NOT = {{ has_idea = DEJ_game_{k} }} }}'
    d('DEJ_r_steam_category', f'DEJ_force_{k}', f'Launch {nm}', f'''cost = 30
days_re_enable = 30
{av}
complete_effect = {{ country_event = {{ id = DEJ_nostalgia.{10 + i} }} }}
ai_will_do = {{ base = 0 }}''', icon='GFX_decision_generic_political_discourse')
d('DEJ_r_prawda_category', 'DEJ_prawda_contract', 'Sign a Prawda Contract', '''cost = 40
days_re_enable = 90
visible = { NOT = { has_country_flag = DEJ_prawda_rules } }
complete_effect = {
	''' + civ(1).replace('\n', '\n\t') + '''
	add_stability = -0.02
	''' + prawda(10).replace('\n', '\n\t') + '''
}
ai_will_do = {
	base = 3
	modifier = { factor = 0 DV_ai_dej_no_prawda = yes }
	modifier = { factor = 10 DV_ai_dej_prawda = yes }
}''', desc='Prawda builds what we ask for. Prawda also remembers who asked.', icon='GFX_decision_generic_construction')
d('DEJ_r_prawda_category', 'DEJ_prawda_buyback', 'Buy Back Shares', '''cost = 75
days_re_enable = 60
visible = { NOT = { has_country_flag = DEJ_prawda_rules } }
available = { check_variable = { DEJ_prawda_influence > 9 } }
complete_effect = {
	add_stability = 0.03
	''' + prawda(-15).replace('\n', '\n\t') + '''
}
ai_will_do = {
	base = 2
	modifier = { factor = 0 DV_ai_dej_prawda = yes }
	modifier = { factor = 5 DV_ai_dej_no_prawda = yes }
}''', desc='The crown buys back a piece of the company. Expensive, but the throne feels safer.', icon='GFX_decision_generic_political_discourse')

# ======================================================================
# SKRYPTY: efekty, on_actions, postacie, cechy, nowe kraje
# ======================================================================
CRASH = ['DEJ_crash', 'DEJ_crash1', 'DEJ_crash2', 'DEJ_crash3', 'DEJ_crash4']
adv = []
for a, b in zip(CRASH, CRASH[1:]):
    adv.append(f'{"if" if not adv else "else_if"} = {{\n\t\tlimit = {{ has_idea = {a} }}\n\t\tswap_ideas = {{ remove_idea = {a} add_idea = {b} }}\n\t}}')
clear = '\n\t'.join(f'if = {{ limit = {{ has_idea = DEJ_game_{k} }} remove_ideas = DEJ_game_{k} }}' for k, *_ in GAMES)
SUCC = [('GZY', 1084, 'GZY_mayor', 'neutrality', 'Militia of Gizycko'),
        ('ELK', 1082, 'ELK_council', 'democratic', 'Elk City Guard'),
        ('BKR', 5, 'BKR_manager', 'neutrality', 'Level 0 Wanderers')]
succ = []
for t, s, ch, ide, mil in SUCC:
    succ.append(f'''if = {{
		limit = {{ {s} = {{ is_owned_by = ROOT }} }}
		{s} = {{ add_core_of = {t} }}
		release = {t}
		{t} = {{
			recruit_character = {ch}
			set_politics = {{ ruling_party = {ide} elections_allowed = no }}
			promote_character = {ch}
			add_ideas = DEJ_r_successor
			division_template = {{
				name = "{mil}"
				regiments = {{
					infantry = {{ x = 0 y = 0 }}
					infantry = {{ x = 0 y = 1 }}
					infantry = {{ x = 0 y = 2 }}
					infantry = {{ x = 1 y = 0 }}
					infantry = {{ x = 1 y = 1 }}
					infantry = {{ x = 1 y = 2 }}
				}}
			}}
			capital_scope = {{
				create_unit = {{
					division = "name = \\"{mil}\\" division_template = \\"{mil}\\" start_experience_factor = 0.2 start_equipment_factor = 1.0"
					owner = PREV
					count = 4
				}}
			}}
		}}
	}}''')
effects = f'''# DEJ remake: efekty (generowane przez generatory/gen_dej.py)

# kryzys DEJ_crash: jeden etap w stronę rozwiązania
DEJ_crash_advance = {{
	{chr(10).join(adv)}
}}

# wpływy Prawdy: temp dej_pi_add, przy 60 odsłania sekretną ścieżkę
DEJ_prawda_influence_add = {{
	add_to_variable = {{ DEJ_prawda_influence = dej_pi_add }}
	clamp_variable = {{ var = DEJ_prawda_influence min = 0 max = 100 }}
	if = {{
		limit = {{
			check_variable = {{ DEJ_prawda_influence > 59 }}
			NOT = {{ has_country_flag = DEJ_prawda_secret }}
		}}
		set_country_flag = DEJ_prawda_secret
		country_event = {{ id = DEJ_prawda.1 days = 1 }}
	}}
}}

# Silnik Nostalgii
DEJ_nostalgia_clear = {{
	{clear}
}}
DEJ_nostalgia_roll = {{
	{chr(10).join(roll)}
}}

# przegrana z NSP: DEJ zostaje w Olecku (1083), reszta się rozpada
DEJ_nsp_collapse = {{
	set_country_flag = DEJ_lost_nsp_war
	if = {{
		limit = {{ country_exists = NSP has_war_with = NSP }}
		NSP = {{ white_peace = {{ tag = DEJ }} }}
	}}
	if = {{
		limit = {{ country_exists = NSE has_war_with = NSE }}
		NSE = {{ white_peace = {{ tag = DEJ }} }}
	}}
	if = {{
		limit = {{ country_exists = NSP }}
		if = {{ limit = {{ 1086 = {{ is_owned_by = ROOT }} }} NSP = {{ transfer_state = 1086 }} }}
		if = {{ limit = {{ 1085 = {{ is_owned_by = ROOT }} }} NSP = {{ transfer_state = 1085 }} }}
		if = {{ limit = {{ 1105 = {{ is_owned_by = ROOT }} }} NSP = {{ transfer_state = 1105 }} }}
	}}
	if = {{
		limit = {{ 1106 = {{ is_owned_by = ROOT }} }}
		if = {{
			limit = {{ country_exists = NSE }}
			NSE = {{ transfer_state = 1106 }}
		}}
		else_if = {{
			limit = {{ country_exists = NSP }}
			NSP = {{ transfer_state = 1106 }}
		}}
	}}
	# podbite wcześniej stany NSP/NSE wracają do nich
	every_owned_state = {{
		limit = {{
			NOT = {{ state = 1083 }}
			OR = {{ is_core_of = NSP is_core_of = NSE }}
		}}
		if = {{
			limit = {{ is_core_of = NSE NOT = {{ is_core_of = NSP }} }}
			NSE = {{ transfer_state = PREV }}
		}}
		else = {{
			NSP = {{ transfer_state = PREV }}
		}}
	}}
	{chr(10).join(succ)}
	if = {{ limit = {{ has_idea = DEJ_fas }} remove_ideas = DEJ_fas }}
	if = {{ limit = {{ has_idea = DEJ_fas1 }} remove_ideas = DEJ_fas1 }}
	if = {{ limit = {{ has_idea = DEJ_r_panic }} remove_ideas = DEJ_r_panic }}
	add_ideas = DEJ_r_rump
	# okupacja NSP (autor 2026-10-27): 14 dni marionetką bez PP, DEJ_alt1 dopiero w DEJ_collapse.3
	if = {{
		limit = {{ country_exists = NSP }}
		NSP = {{ puppet = DEJ }}
	}}
	add_ideas = DEJ_r_nsp_occupation
	country_event = {{ id = DEJ_collapse.3 days = 14 }}
	every_country = {{
		limit = {{ NOT = {{ tag = ROOT }} }}
		news_event = {{ id = DEJ_collapse.2 days = 1 }}
	}}
}}

# wojna nad Rospudą: rzut monetą na start (wywoływane w DEJ_focus_75)
DEJ_rospuda_fortune_roll = {{
	random_list = {{
		50 = {{
			add_timed_idea = {{ idea = DEJ_r_legio_momentum days = 120 }}
			country_event = {{ id = DEJ_rospuda.1 days = 7 }}
		}}
		50 = {{
			if = {{
				limit = {{ country_exists = ORI }}
				ORI = {{
					add_timed_idea = {{ idea = ORI_r_rospuda_miracle days = 120 }}
					country_event = {{ id = DEJ_rospuda.2 days = 7 }}
				}}
			}}
		}}
	}}
}}
'''
onact = '''# DEJ remake: los wojny z NSP (10% na pecha), przegrana, wyrównywanie wojny nad Rospudą
on_actions = {
	on_startup = {
		effect = {
			DEJ = {
				random = {
					chance = 10
					set_country_flag = DEJ_nsp_bad_fortune
				}
			}
		}
	}
	on_capitulation_immediate = {
		effect = {
			if = {
				limit = {
					tag = DEJ
					has_war_with = NSP
					NOT = { has_country_flag = DEJ_won_dejvonian_war }
					NOT = { has_country_flag = DEJ_lost_nsp_war }
				}
				# pokój od razu, żeby nie było konferencji pokojowej
				if = {
					limit = { country_exists = NSP }
					NSP = { white_peace = { tag = DEJ } }
				}
				if = {
					limit = { country_exists = NSE has_war_with = NSE }
					NSE = { white_peace = { tag = DEJ } }
				}
				country_event = { id = DEJ_collapse.1 }
			}
		}
	}
	on_weekly_DEJ = {
		effect = {
			# koniec wojny z NSP: premie z sub-drzewka znikają
			if = {
				limit = {
					OR = {
						has_country_flag = DEJ_won_dejvonian_war
						has_country_flag = DEJ_lost_nsp_war
					}
					NOT = { has_country_flag = DEJ_nsp_war_ideas_cleared }
				}
				set_country_flag = DEJ_nsp_war_ideas_cleared
''' + ''.join(f'\t\t\t\tif = {{ limit = {{ has_idea = {i} }} remove_ideas = {i} }}\n' for i in NSP_WAR_IDEAS) + '''			}
			# niebo: co kilka tygodni raport z hangaru kończy kolejny fokus lotniczy
			if = {
				limit = {
					has_country_flag = DEJ_won_dejvonian_war
					''' + AIR_LEFT.replace('\n', '\n\t\t\t\t\t') + '''
					NOT = { has_country_flag = DEJ_air_report_cd }
				}
				random = {
					chance = 15
					set_country_flag = { flag = DEJ_air_report_cd days = 21 value = 1 }
					country_event = { id = DEJ_air.10 days = 1 }
				}
			}
			if = {
				limit = {
					has_war_with = NSP
					NOT = { has_country_flag = DEJ_nsp_fortune_applied }
				}
				set_country_flag = DEJ_nsp_fortune_applied
				if = {
					limit = { has_country_flag = DEJ_nsp_bad_fortune }
					NSP = { add_timed_idea = { idea = NSP_r_elgorolgo_overdrive days = 300 } }
					if = {
						limit = { country_exists = NSE }
						NSE = { add_timed_idea = { idea = NSE_r_warmian_fury days = 300 } }
					}
					add_timed_idea = { idea = DEJ_r_panic days = 240 }
					country_event = { id = DEJ_nsp.3 days = 2 }
				}
			}
			# bez pecha DEJ dostaje drugi oddech, gdy front się sypie
			if = {
				limit = {
					has_war_with = NSP
					NOT = { has_country_flag = DEJ_nsp_bad_fortune }
					NOT = { has_country_flag = DEJ_nsp_second_wind }
					surrender_progress > 0.15
				}
				set_country_flag = DEJ_nsp_second_wind
				add_timed_idea = { idea = DEJ_r_second_wind days = 150 }
				country_event = { id = DEJ_nsp.4 }
			}
			# wyłączone 2026-10-27 (autor): rozpad dopiero po pełnej kapitulacji, nie po stracie Olecka
			#if = {
			#	limit = {
			#		has_war_with = NSP
			#		NOT = { has_country_flag = DEJ_won_dejvonian_war }
			#		NOT = { has_country_flag = DEJ_lost_nsp_war }
			#		1083 = {
			#			OR = {
			#				is_controlled_by = NSP
			#				is_controlled_by = NSE
			#			}
			#		}
			#	}
			#	country_event = { id = DEJ_collapse.1 }
			#}
			# Rospuda: jednorazowy zryw strony, która przegrywa
			if = {
				limit = {
					has_global_flag = rospuda_war_active
					NOT = { has_global_flag = rospuda_war_over }
				}
				if = {
					limit = {
						NOT = { has_global_flag = rospuda_band_ori }
						country_exists = ORI
						ORI = { surrender_progress > 0.35 }
					}
					set_global_flag = rospuda_band_ori
					ORI = {
						add_timed_idea = { idea = ORI_r_last_stand days = 150 }
						country_event = { id = DEJ_rospuda.3 }
					}
				}
				if = {
					limit = {
						NOT = { has_global_flag = rospuda_band_dej }
						surrender_progress > 0.35
					}
					set_global_flag = rospuda_band_dej
					add_timed_idea = { idea = DEJ_r_legio_rallies days = 150 }
					country_event = { id = DEJ_rospuda.4 }
				}
			}
		}
	}
}
'''

# postacie: (id, imię, slot, cecha, portret duży, mały, extra)
ADV = [
    ('DEJ_maksymilian_baku', 'Maksymilian Baku', 'political_advisor', 'DEJ_walking_wikipedia', 'research_speed_factor = 0.05\npolitical_power_factor = 0.05', 'Walking Wikipedia', 'male_03', 'GFX_idea_generic_political_advisor_europe_1'),
    ('DEJ_soldier_tf2', 'Soldier', 'high_command', 'DEJ_maggots', 'army_attack_factor = 0.07\narmy_morale_factor = 0.05', 'Rocket Jumper', 'male_07', 'GFX_idea_europe_generic_land_1'),
    ('DEJ_crewmate', 'Red Crewmate', 'political_advisor', 'DEJ_sus', 'civilian_intel_factor = 0.2\narmy_intel_factor = 0.2\nstability_factor = -0.02', 'Kinda Sus', 'male_09', 'GFX_idea_generic_political_advisor_europe_2'),
    ('DEJ_magnus_carlsen', 'Magnus Carlsen', 'army_chief', 'DEJ_grandmaster', 'planning_speed = 0.2\nmax_planning = 0.1', 'Grandmaster', 'male_05', 'GFX_idea_europe_generic_land_2'),
    ('DEJ_neco_arc', 'Neco Arc', 'political_advisor', 'DEJ_burunyuu', 'improve_relations_maintain_cost_factor = -0.3\ntrade_opinion_factor = 0.2\npolitical_power_gain = 0.05', 'Burunyuu', 'female_03', 'GFX_idea_generic_political_advisor_europe_3'),
    ('DEJ_nerd_emoji', 'Nerd Emoji', 'theorist', 'DEJ_erm_actually', 'research_speed_factor = 0.05', 'Erm, Actually', 'male_11', 'GFX_idea_generic_political_advisor_europe_1'),
    ('DEJ_the_thinker', 'The Thinker', 'political_advisor', 'DEJ_deep_thought', 'political_power_gain = 0.15', 'Deep Thought', 'male_12', 'GFX_idea_generic_political_advisor_europe_2'),
    ('DEJ_pato_coach', 'Pato Coach', 'political_advisor', 'DEJ_pep_talk', 'war_support_factor = 0.1\nstability_factor = 0.02', 'Pep Talk', 'male_04', 'GFX_idea_generic_political_advisor_europe_3'),
    ('DEJ_niko', 'Niko', 'political_advisor', 'DEJ_carries_the_sun', 'stability_factor = 0.07', 'Carries the Sun', 'female_05', 'GFX_idea_generic_political_advisor_europe_1'),
    ('DEJ_juniorky', 'Juniorky', 'political_advisor', 'DEJ_collab_video', 'political_power_factor = 0.1\nwar_support_factor = 0.03', 'Collab Video', 'male_06', 'GFX_idea_generic_political_advisor_europe_2'),
    ('DEJ_nikodem_ozzy', 'Nikodem Fanta Ozzy Baby', 'political_advisor', 'DEJ_fanta_economics', 'consumer_goods_factor = -0.03', 'Fanta Economics', 'male_08', 'GFX_idea_generic_political_advisor_europe_3'),
    ('DEJ_joe_biden', 'Joe Biden', 'political_advisor', 'DEJ_ice_cream_diplomacy', 'trade_opinion_factor = 0.3\nimprove_relations_maintain_cost_factor = -0.2', 'Ice Cream Diplomacy', 'male_10', 'GFX_idea_generic_political_advisor_europe_1'),
    ('DEJ_herobrine', 'Herobrine', 'high_command', 'DEJ_removed_in_patch', 'army_core_defence_factor = 0.1\narmy_defence_factor = 0.03\nstability_factor = -0.02', 'Removed in a Patch', 'male_02', 'GFX_idea_europe_generic_land_3'),
    ('DEJ_razem_liaison', 'Razem Liaison', 'political_advisor', 'DEJ_razem_trait', 'stability_factor = 0.05\nmonthly_population = 0.1', 'Social Spreadsheet', 'female_07', 'GFX_idea_generic_political_advisor_europe_2'),
]
LEADERS = [
    ('DEJ_prawda_board_leader', 'The Board of Prawda', 'oligarchism', 'DEJ_shareholder_value', 'industrial_capacity_factory = 0.1\nstability_factor = -0.05', 'Shareholder Value', 'male_13'),
    ('DEJ_alt_liberal', 'Bartosz Mlynarczyk', 'liberalism', 'DEJ_pls_brussels', 'stability_factor = 0.05\nimprove_relations_maintain_cost_factor = -0.2', 'Pls, Brussels', 'male_14'),
    ('DEJ_alt_mussolini', 'Benito Mussolini', 'fascism_ideology', 'DEJ_back_from_the_grave', 'war_support_factor = 0.1\narmy_attack_factor = 0.05', 'Back from the Grave', None),
    ('DEJ_alt_pirate', 'Captain Seedbox', 'anarchism', 'DEJ_no_logs', 'research_speed_factor = 0.05\nencryption_factor = 0.2', 'No Logs', 'male_15'),
    ('GZY_mayor', 'Mayor of Gizycko', 'despotism', 'DEJ_lake_lord', 'naval_speed_factor = 0.05', 'Lord of the Lakes', 'male_16'),
    ('ELK_council', 'Elk City Council', 'liberalism', 'DEJ_city_council', 'stability_factor = 0.05', 'Endless Committee', 'female_09'),
    ('BKR_manager', 'The Manager of Level 0', 'oligarchism', 'DEJ_yellow_wallpaper', 'army_defence_factor = 0.1\nstability_factor = -0.05', 'Yellow Wallpaper', 'male_01'),
]
TAGOF = {'GZY_mayor': 'GZY', 'ELK_council': 'ELK', 'BKR_manager': 'BKR'}
chars = ['# DEJ remake: postacie z uniwersum Dejva (portrety ogólne, do podmiany) i liderzy ścieżek\ncharacters = {']
traits = ['# DEJ remake: cechy doradców i liderów (generowane przez gen_dej.py)\nleader_traits = {']
for cid, nm, slot, tr, mods, trn, por, small in ADV:
    ledger = '\n\t\t\tledger = army' if slot in ('high_command', 'army_chief', 'theorist') else ''
    chars.append(f'''	{cid} = {{
		name = {cid}
		portraits = {{
			civilian = {{
				large = {klasyczny('europe_' + por)}
				small = {small}
			}}
		}}
		advisor = {{
			slot = {slot}
			idea_token = {cid}_token{ledger}
			allowed = {{ original_tag = DEJ }}
			traits = {{ {tr} }}
			cost = 100
			ai_will_do = {{ factor = 1 }}
		}}
	}}''')
    traits.append(f'\t{tr} = {{\n\t\trandom = no\n' + ind(mods, 2) + '\n\t\tai_will_do = { factor = 1 }\n\t}')
    loc.add(cid, nm)
    loc.add(tr, trn)
for cid, nm, ide, tr, mods, trn, por in LEADERS:
    large = 'GFX_portrait_ITA_benito_mussolini' if por is None else klasyczny('europe_' + por)
    chars.append(f'''	{cid} = {{
		name = {cid}
		portraits = {{
			civilian = {{
				large = {large}
			}}
		}}
		country_leader = {{
			ideology = {ide}
			traits = {{ {tr} }}
			expire = "2150.1.1"
		}}
	}}''')
    traits.append(f'\t{tr} = {{\n\t\trandom = no\n' + ind(mods, 2) + '\n\t\tai_will_do = { factor = 1 }\n\t}')
    loc.add(cid, nm)
    loc.add(tr, trn)
chars.append('}\n')
traits.append('}\n')

# custom tooltipy
TT = {
    'DEJ_prawda_plus_15_tt': 'Prawda influence: §R+15§!',
    'DEJ_prawda_plus_10_tt': 'Prawda influence: §R+10§!',
    'DEJ_prawda_minus_15_tt': 'Prawda influence: §G-15§!',
    'DEJ_air_drones_e': 'Machinarium Drone Works', 'DEJ_alt5_torrent_e': 'Torrent the Economy',
    'DEJ_air_ws_f': 'Aeronautical Workshop', 'DEJ_air_ws_c': 'Aeronautical Workshop',
    'DEJ_air_pc': 'Pickcraft Bomber Command', 'DEJ_air_plan': 'The Rospuda Air Plan',
    'DEJ_prawda_secret_tt': '§RA secret branch has appeared in the Prawda tree.§!',
    'DEJ_prawda_offer_tt': 'The §YHostile Takeover§! focus will become available at 75 Prawda influence.',
    'DEJ_crisis_insta_tt': '§Y50%§!: the crisis eases by one stage. §Y50%§!: the system knew him (§R-60§! political power, §R-3%§! stability).',
    'DEJ_unlock_parsec_tt': 'Unlocks the §YParsec Remote Session§! decisions.',
    'DEJ_parsec_virus_tt': 'A brazilian virus survived the cleanup.',
    'DEJ_evil_hunt_tt': 'Unlocks the §YHunt for Evil Dejv§! decisions. Until he is caught, §REvil Dejv§! will sabotage us every few weeks.',
    'DEJ_nostalgia_on_tt': 'Every §Y45-60§! days King Dejv switches to a different game, which gives a different national spirit.',
    'DEJ_nostalgia_overdrive_tt': 'King Dejv switches games every §Y30-40§! days instead.',
    'DEJ_minecraft_plus_tt': '§YMinecraft§! comes up twice as often.',
    'DEJ_amongus_banned_tt': '§YAmong Us§! comes up five times less often.',
    'DEJ_unlock_steam_library_tt': 'Unlocks §YThe Royal Steam Library§! decisions: choose the next game for §Y30§! political power.',
    'DEJ_lb_integration_tt': 'Every owned non-core state with at least §Y50%§! compliance becomes a core.',
    'DEJ_alt1_tt': 'Dejvonia collapsed after losing the war with NSP.',
}
for g in ['gta', 'itch', 'brawl', 'rock', 'cs', 'roblox', 'mk', 'mario', 'skyrim', 'ultrakill']:
    nm = [x[4] for x in GAMES if x[0] == g][0]
    TT[f'DEJ_unlock_game_{g}_tt'] = f'§Y{nm}§! joins the rotation of the Nostalgia Engine.'
for k, v in TT.items():
    loc.add(k, v)
# stare fokusy kryzysu (różowe) nie miały tekstów
for k, nm, ds in [
    ('DEJ_focus_crisis1', 'The Great American Crash', 'America is at war with itself and the dollar went down with it. In Olecko the price of kebab has tripled overnight. The treasury has a plan. It has several plans, actually, and they all start with: dobra, to mamy drame.'),
    ('DEJ_focus_crisis2', 'Trickle Down Dejvonomics', 'Give money to the rich, the rich buy furniture from Prawda, Prawda pays the workers, the workers buy kebab. Somewhere in that chain the money is supposed to reach everyone. It mostly reaches the kebab stand.'),
    ('DEJ_focus_crisis3', 'Emergency Industry Bucket', 'Every factory that can still work gets a bucket of state money and a note from the king: pls dont close. Most of them read the note and stay open out of pity.'),
    ('DEJ_focus_crisis4', 'Recovery Through Wood', 'The world has no dollars, but it still needs chairs. Dejvonia sells pine, birch and oak to anyone who pays in anything, including euros, gold and in one case a used car.'),
    ('DEJ_focus_crisis5', 'The Masurian Monetary Union', 'Dejvonia ties its currency to a basket of goods: pine boards, kebab and bottle caps. Economists are horrified. The exchange rate has never been so stable.'),
    ('DEJ_focus_crisis6', 'The Crisis Is Over (Probably)', 'The worst is behind us. The king announces the end of the crisis on Instagram with a phonk remix and a picture of Dako. Prices are almost normal again. The kebab still costs more, and it always will.'),
]:
    loc.add(k, nm)
    loc.add(k + '_desc', ds)
loc.add('DEJ_razem_party', 'Razem')
loc.add('DEJ_razem_party_long', 'Partia Razem (Coalition of the Humble)')
# nazwy nowych krajów
for t, nm, adj in [('GZY', 'Gizycko', 'Gizyckan'), ('ELK', 'Free City of Elk', 'Elkian'), ('BKR', 'Backrooms Area', 'Backroomish')]:
    loc.add(t, nm)
    loc.add(t + '_DEF', nm)
    loc.add(t + '_ADJ', adj)

# ======================================================================
# ZAPIS
# ======================================================================
TREE = MOD + '/common/national_focus/05_DEJ.txt'
raw = open(TREE, encoding='utf-8', newline='').read()
crlf = '\r\n' in raw
t = raw.replace('\r\n', '\n')

# jednorazowe zmiany w drzewku autora
if '# DEJ remake' not in t:
    # stare puste alt-y zakomentowane, nowe wersje w bloku generatora
    for a in ['DEJ_alt1', 'DEJ_alt2', 'DEJ_alt3', 'DEJ_alt4', 'DEJ_alt5']:
        m = re.search(r'\n\tfocus = \{\n\t\tid = ' + a + r'\n.*?\n\t\}\n', t, re.S)
        assert m, a
        blk = m.group(0)
        com = '\n\t# DEJ remake: stara wersja, zastąpiona w bloku generatora\n' + '\n'.join('#' + l for l in blk.strip('\n').split('\n')) + '\n'
        t = t.replace(blk, com)
    # NSP_is_no_more i DEJ_alt1 nie wykluczają się: po zjednoczeniu ścieżki alt otwierają główne drzewko
    t = t.replace('\t\tmutually_exclusive = { focus = DEJ_alt1 }\n', '\t\t#mutually_exclusive = { focus = DEJ_alt1 } # DEJ remake: wyłączone, alt kończy się ukończeniem tego fokusu\n', 1)
    # its DONE po oblężeniu Crackhouse albo po Manifest dejvonizm
    m = re.search(r'(\t\tid = DEJ_focus_33\n.*?)\t\tprerequisite = \{ focus = DEJ_focus_32 \}\n', t, re.S)
    assert m
    t = t[:m.start()] + m.group(1) + '\t\tprerequisite = { focus = DEJ_nsp_siege focus = DEJ_focus_32 } # DEJ remake\n' + t[m.end():]
    # rzut monetą przy wypowiedzeniu wojny nad Rospudą
    t = t.replace('\t\tset_global_flag = rospuda_war_declared #', '\t\thidden_effect = { DEJ_rospuda_fortune_roll = yes } # DEJ remake: los wojny 50/50\n\t\tset_global_flag = rospuda_war_declared #', 1)
    assert 'DEJ_rospuda_fortune_roll' in t
    t = t.rstrip()
    assert t.endswith('}')
    t = t[:-1].rstrip('\n') + '\n\n\t# DEJ remake GEN START\n\t# DEJ remake GEN END\n}\n'

# pozycje
for fid, (x, y) in POS.items():
    m = re.search(r'\t\tid = ' + fid + r'\n(.*?)\n\t\tx = -?\d+\n\t\ty = -?\d+\n', t, re.S)
    assert m and 'focus = {' not in m.group(1), fid
    t = t[:m.start()] + f'\t\tid = {fid}\n{m.group(1)}\n\t\tx = {x}\n\t\ty = {y}\n' + t[m.end():]

# blok generatora
gen = FO.text()
t = re.sub(r'\t# DEJ remake GEN START[^\n]*\n.*?\t# DEJ remake GEN END\n', lambda _:'\t# DEJ remake GEN START (generatory/gen_dej.py, nie edytuj ręcznie)\n' + gen + '\n\t# DEJ remake GEN END\n', t, flags=re.S)

# kontrola kolizji z fokusami autora (bez zakomentowanych)
live = re.sub(r'(?m)^#.*\n', '', t)
taken = {}
existing = set()
for chunk in re.split(r'\n\s*focus = \{', live)[1:]:
    mi = re.match(r'\s*\n\s*id = (\S+)', chunk)
    if not mi:
        continue
    fid = mi.group(1)
    existing.add(fid)
    if any(fid == d['id'] for d in FO.F):
        continue
    mx = re.search(r'\n\s*x = (-?\d+)\s*\n\s*y = (-?\d+)', chunk)
    if mx:
        k = (int(mx.group(1)), int(mx.group(2)))
        assert k not in taken, ('kolizja autora', fid, taken[k])
        taken[k] = fid
FO.check(extra_ids=existing, taken=taken)

write_script(TREE, t, crlf)
write_script(MOD + '/common/ideas/DEJ_remake.txt', ID.text('# DEJ remake: idee (generowane przez generatory/gen_dej.py)\n'))
write_script(MOD + '/events/DEJ_remake_events.txt', EV.text('# DEJ remake: eventy (generowane przez generatory/gen_dej.py)\n'))
write_script(MOD + '/common/decisions/categories/DEJ_remake_categories.txt', DE.cats_text('# DEJ remake: kategorie decyzji\n'))
write_script(MOD + '/common/decisions/DEJ_remake_decisions.txt', DE.text('# DEJ remake: decyzje (generowane przez generatory/gen_dej.py)\n'))
write_script(MOD + '/common/scripted_effects/DEJ_remake_effects.txt', effects)
write_script(MOD + '/common/on_actions/DEJ_remake_on_actions.txt', onact)
write_script(MOD + '/common/characters/DEJ_universe.txt', '\n'.join(chars))
write_script(MOD + '/common/country_leader/DEJ_traits.txt', '\n'.join(traits))

# nowe kraje po rozpadzie
write_script(MOD + '/common/country_tags/02_DEJ_collapse_countries.txt', '# kraje po przegranej DEJ z NSP\nGZY = "countries/Gizycko.txt"\nELK = "countries/Elk.txt"\nBKR = "countries/Backrooms Area.txt"\n')
COL = {'GZY': (70, 130, 180), 'ELK': (200, 160, 40), 'BKR': (210, 200, 110)}
for t2, fn in [('GZY', 'Gizycko'), ('ELK', 'Elk'), ('BKR', 'Backrooms Area')]:
    c = COL[t2]
    write_script(MOD + f'/common/countries/{fn}.txt', f'graphical_culture = western_european_gfx\ngraphical_culture_2d = western_european_2d\n\ncolor = {{ {c[0]} {c[1]} {c[2]} }}\n')
    write_script(MOD + f'/history/countries/{t2} - {fn}.txt', f'# powstaje po przegranej DEJ z NSP (DEJ_nsp_collapse)\ncapital = {dict(GZY=1084, ELK=1082, BKR=5)[t2]}\nset_research_slots = 2\nset_stability = 0.5\nset_war_support = 0.3\nset_politics = {{\n\truling_party = {"democratic" if t2 == "ELK" else "neutrality"}\n\tlast_election = "2025.1.1"\n\telection_frequency = 48\n\telections_allowed = no\n}}\nset_popularities = {{\n\tdemocratic = {60 if t2 == "ELK" else 20}\n\tfascism = 5\n\tcommunism = 5\n\tneutrality = {30 if t2 == "ELK" else 70}\n}}\n')

loc.write(MOD + '/localisation/english/DEJ_remake_l_english.yml')
print(len(FO.F), 'fokusów,', len(EV.E), 'eventów')
