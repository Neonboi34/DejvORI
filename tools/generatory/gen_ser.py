# Serbia (2026-10-20, autor): mały buff i małe drzewko na wojnę z Balkanią (YUG).
# Serbia powstaje w YUG_civil_war.2; zamach zaplanowano na serwerze Discorda z 14 członkami (3 to boty).
# użycie: python -I gen_ser.py "<folder moda>"
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdxgen import *

MOD = sys.argv[1]
gfx = Gfx(MOD)
loc = Loc()
FO = Focuses(gfx, loc)
ID = Ideas(gfx, loc)
HDR = '# wygenerowane przez gen_ser.py (generatory), nie edytuj ręcznie\n'


def J(*a):
    return '\n'.join(x for x in a if x)


_tt = set()


def TT(key, text):
    if key not in _tt:
        _tt.add(key)
        loc.add(key, text)
    return f'custom_effect_tooltip = {key}'


def spawn(n, tmpl, exp):
    return 'capital_scope = {\n' + '\n'.join(
        f'\tcreate_unit = {{\n\t\tdivision = "division_template = \\"{tmpl}\\" start_experience_factor = {exp}"\n\t\towner = ROOT\n\t}}' for _ in range(n)) + '\n}'


WAR = 'country_exists = YUG\nhas_war_with = YUG'
FO.f('SER_logged_in', 'GFX_goal_generic_national_unity', 5, 0, cost=3,
     reward=J('add_political_power = 75', 'add_war_support = 0.10'),
     ai='base = 100', name='Logged In',
     desc='The government of Serbia is fourteen people on a Discord server. Three of them are bots. The first official act of the new state is to change the server icon to the national flag.')
FO.f('SER_ping_everyone', 'GFX_focus_generic_manpower', 3, 1, pre=[['SER_logged_in']], cost=5, filt='FOCUS_FILTER_MANPOWER',
     reward=J('add_manpower = 40000', 'add_ideas = SER_at_everyone'),
     ai='base = 60', name='@everyone',
     desc='Somebody pinged everyone. Not only on the server: in the whole country. Forty thousand men showed up at the recruitment offices, mostly to ask who pinged them.')
FO.f('SER_mod_the_generals', 'GFX_goal_generic_army_doctrines', 7, 1, pre=[['SER_logged_in']], cost=5, filt='FOCUS_FILTER_ARMY_XP',
     reward=J('army_experience = 30', 'add_command_power = 30'),
     ai='base = 50', name='Give the Generals Mod Rights',
     desc='The old Yugoslav officers get the moderator role. They can now mute privates, pin orders and delete messages about the last war. Discipline improves immediately.')
FO.f('SER_bot_battalions', 'GFX_goal_generic_allies_build_infantry', 1, 2, pre=[['SER_ping_everyone']], cost=5, filt='FOCUS_FILTER_ARMY_XP',
     avail=WAR, reward=J(TT('SER_bot_battalions_tt', 'Two §YBot Battalion§! divisions appear in the capital.'),
                         'hidden_effect = {\n\tdivision_template = {\n\t\tname = "Bot Battalion"\n\t\tregiments = {\n'
                         '\t\t\tinfantry = { x = 0 y = 0 }\n\t\t\tinfantry = { x = 0 y = 1 }\n\t\t\tinfantry = { x = 0 y = 2 }\n'
                         '\t\t\tinfantry = { x = 1 y = 0 }\n\t\t\tinfantry = { x = 1 y = 1 }\n\t\t\tinfantry = { x = 1 y = 2 }\n\t\t}\n'
                         '\t\tsupport = {\n\t\t\tartillery = { x = 0 y = 0 }\n\t\t\tengineer = { x = 0 y = 1 }\n\t\t}\n\t}\n' + ind(spawn(2, 'Bot Battalion', 0.5), 1) + '\n}'),
     ai='base = 70', name='Bot Battalions',
     desc='The three bots of the server are promoted to colonels and each gets a battalion. Nobody noticed that one of them only answers in memes. His battalion has the best morale in the army.')
FO.f('SER_server_boost', 'GFX_goal_generic_construct_mil_factory', 3, 2, pre=[['SER_ping_everyone']], cost=5, filt='FOCUS_FILTER_INDUSTRY',
     reward='capital_scope = {\n\tadd_extra_state_shared_building_slots = 2\n\tadd_building_construction = { type = arms_factory level = 2 instant_build = yes }\n}',
     ai='base = 50', name='Server Boost',
     desc='Every member of the server buys a boost. The money goes into two arms factories near Belgrade. The factories get animated emoji and a custom banner.')
FO.f('SER_rifles_from_the_attic', 'GFX_goal_generic_small_arms', 6, 2, pre=[['SER_mod_the_generals']], cost=5,
     reward=J('add_equipment_to_stockpile = { type = infantry_equipment amount = 2000 producer = SER }',
              'add_equipment_to_stockpile = { type = support_equipment amount = 200 producer = SER }',
              'add_equipment_to_stockpile = { type = artillery_equipment amount = 100 producer = SER }'),
     ai='base = 50', name='Rifles From the Attic',
     desc='Every Serbian grandfather has one in the attic. Some of them have three. The government asks nicely for them, and the attics of the nation are emptied in a week.')
FO.f('SER_hold_the_border', 'GFX_goal_fortify_the_westwall', 8, 2, pre=[['SER_mod_the_generals']], cost=5,
     reward=J('add_ideas = SER_pinned_border',
              'every_owned_state = {\n\tlimit = { any_neighbor_state = { is_owned_by = YUG } }\n\tadd_building_construction = { type = bunker level = 2 province = { all_provinces = yes limit_to_border = yes } instant_build = yes }\n}'),
     ai='base = 40', name='Pin the Border',
     desc='The border with Balkania is now a pinned message. Nobody can delete it, nobody can edit it and every new member has to read it before crossing.')
FO.f('SER_thumbs_up_offensive', 'GFX_focus_generic_army_attack', 2, 3, pre=[['SER_bot_battalions'], ['SER_server_boost']], cost=7, filt='FOCUS_FILTER_ARMY_XP',
     avail=WAR, reward='add_timed_idea = { idea = SER_thumbs_up days = 180 }',
     ai='base = 70', name='The Thumbs-Up Offensive',
     desc='The revolution started with a thumbs-up emoji. So will the offensive. The order is posted at 06:00, gets fourteen reactions and the whole army moves at once.')
FO.f('SER_voice_channel_hq', 'GFX_goal_generic_intelligence_exchange', 7, 3, pre=[['SER_rifles_from_the_attic'], ['SER_hold_the_border']], cost=7,
     reward='add_ideas = SER_voice_channel',
     ai='base = 50', name='Headquarters in the Voice Channel',
     desc='The general staff never leaves the voice channel. Orders are given live, maps are screen-shared and everyone can hear the chief of staff eating dinner. Coordination has never been better.')
FO.f('SER_road_to_belgrade', 'GFX_goal_generic_demand_territory', 5, 4, pre=[['SER_thumbs_up_offensive'], ['SER_voice_channel_hq']], cost=10,
     reward=J('every_state = {\n\tlimit = { is_owned_by = YUG is_core_of = YUG }\n\tadd_claim_by = ROOT\n}', 'army_experience = 25', 'add_war_support = 0.10',
              TT('SER_belgrade_tt', 'Serbia claims every state of §YBalkania§!. The server is getting bigger.')),
     ai='base = 100', name='Fifteen Members',
     desc='For the first time in the history of the server, a fifteenth member joins: the whole Serbian nation. The admin changes the server name to "Greater Serbia" and starts drawing on the map.')
FO.check(strict=True)

ID.idea('SER_at_everyone', 'generic_manpower_bonus', 'conscription_factor = 0.15\nweekly_manpower = 400', '@everyone',
        'Somebody pinged everyone. Everyone came.')
ID.idea('SER_pinned_border', 'generic_fortify_the_borders', 'army_core_defence_factor = 0.15\nmax_dig_in_factor = 0.20', 'The Pinned Border',
        'Read before crossing. Nobody can delete it.')
ID.idea('SER_thumbs_up', 'generic_morale_bonus', 'army_attack_factor = 0.15\nbreakthrough_factor = 0.15\narmy_speed_factor = 0.10', 'The Thumbs-Up Offensive',
        'Fourteen reactions, one army.')
ID.idea('SER_voice_channel', 'generic_intel_bonus', 'army_org_factor = 0.10\nland_reinforce_rate = 0.03\nplanning_speed = 0.25', 'HQ in the Voice Channel',
        'Everyone can hear the chief of staff eating dinner.')

loc.add('SER_war', 'The Server Goes to War')
loc.add('SER_war_desc', 'Fourteen members, three bots, one country. Every soldier has the Discord app open and nobody plans to log off before Belgrade.')

TREE = HDR + '''focus_tree = {
	id = SER_focus_tree
	country = {
		factor = 0
		modifier = {
			add = 30
			original_tag = SER
		}
	}
	default = no
	continuous_focus_position = { x = 50 y = 800 }

''' + FO.text() + '\n}\n'
write_script(f'{MOD}/common/national_focus/SER.txt', TREE)
write_script(f'{MOD}/common/ideas/SER_tree.txt', ID.text(HDR))
loc.write(f'{MOD}/localisation/english/SER_l_english.yml')
print('fokusy', len(FO.F))
