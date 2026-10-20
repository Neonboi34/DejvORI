import sys
MOD = sys.argv[1]

def factories(btype, n, amount=1):
    return f'''random_owned_controlled_state = {{
			limit = {{
				is_core_of = ROOT
				free_building_slots = {{
					building = {btype}
					size > 0
					include_locked = yes
				}}
			}}
		}}
		every_owned_state = {{
			limit = {{
				is_core_of = ROOT
				is_fully_controlled_by = ROOT
				free_building_slots = {{
					building = {btype}
					size > 0
					include_locked = yes
				}}
			}}
			random_select_amount = {n}
			add_extra_state_shared_building_slots = {amount}
			add_building_construction = {{
				type = {btype}
				level = {amount}
				instant_build = yes
			}}
		}}'''

def fac(btype, n):
    # bez pustego random_owned_controlled_state
    return f'''every_owned_state = {{
			limit = {{
				is_core_of = ROOT
				is_fully_controlled_by = ROOT
				free_building_slots = {{
					building = {btype}
					size > 0
					include_locked = yes
				}}
			}}
			random_select_amount = {n}
			add_extra_state_shared_building_slots = 1
			add_building_construction = {{
				type = {btype}
				level = 1
				instant_build = yes
			}}
		}}'''

def capfac(btype, n=1):
    return f'''capital_scope = {{
			add_extra_state_shared_building_slots = {n}
			add_building_construction = {{
				type = {btype}
				level = {n}
				instant_build = yes
			}}
		}}'''

def infra(n):
    return f'''every_owned_state = {{
			limit = {{
				is_core_of = ROOT
				is_fully_controlled_by = ROOT
				free_building_slots = {{
					building = infrastructure
					size > 0
				}}
			}}
			random_select_amount = {n}
			add_building_construction = {{
				type = infrastructure
				level = 1
				instant_build = yes
			}}
		}}'''

def tech(name, bonus, uses, *cats):
    c = '\n'.join(f'\t\t\tcategory = {x}' for x in cats)
    return f'''add_tech_bonus = {{
			name = {name}
			bonus = {bonus}
			uses = {uses}
{c}
		}}'''

def doctrine(name, red, uses):
    return f'''add_doctrine_cost_reduction = {{
			name = {name}
			cost_reduction = {red}
			uses = {uses}
			category = land_doctrine
		}}'''

def repo(R, dc, dd, tt):
    return f'''custom_effect_tooltip = {tt}
		hidden_effect = {{
			set_temp_variable = {{ cbe_dc = {dc} }}
			set_temp_variable = {{ cbe_dd = {dd} }}
			CBE_repo_apply_{R} = yes
		}}'''

def belarus(sov, frm='bls'):
    # sov zyskuje, frm traci (bls albo ori)
    return f'''if = {{
			limit = {{
				OR = {{
					country_exists = BLS
					ORI_holds_belarus = yes
				}}
				check_variable = {{ global.{frm}_belarus_influence > {sov - 1} }}
			}}
			custom_effect_tooltip = CBE_belarus_plus_{sov}_from_{frm}_tt
			add_to_variable = {{ global.sov_belarus_influence = {sov} }}
			add_to_variable = {{ global.{frm}_belarus_influence = -{sov} }}
			CBE_belarus_repair = yes
		}}'''

# (id, icon, x, y, prereq [[or-group],...], mutex [..], available, bypass, cost, filter, reward, ai, name, desc)
F = []
def f(id, icon, x, y, pre=(), mx=(), avail='', bypass='', cost=7, filt='FOCUS_FILTER_POLITICAL', reward='', ai='base = 10', name='', desc=''):
    F.append(dict(id=id, icon=icon, x=x, y=y, pre=pre, mx=mx, avail=avail, bypass=bypass, cost=cost, filt=filt, reward=reward, ai=ai, name=name, desc=desc))

# ================= POLITYKA: KERNEL (x 0-4) =================
f('CBE_boot_sequence', 'GFX_goal_generic_political_pressure', 3, 0, cost=5,
  reward='add_political_power = 50\n\t\tadd_stability = 0.03',
  name='Boot Sequence',
  desc='The great empire wakes up every morning the same way: fans spin, boilers hiss, and a green cursor blinks in the Kremlin server room. Entropia types one command, waits patiently, and the state comes back online. Nobody else knows the password. Nobody else is supposed to.')
f('CBE_read_the_manual', 'GFX_focus_generic_self_management', 2, 1, pre=[['CBE_boot_sequence']],
  reward='swap_ideas = {\n\t\t\tremove_idea = CBE_unpatched_kernel_1\n\t\t\tadd_idea = CBE_unpatched_kernel_2\n\t\t}',
  name='Read the Fucking Manual',
  desc='Half of the ministries crash because nobody has ever read the documentation. Entropia printed it, bound it in leather and placed a copy in every office next to the portrait. The bureaucrats now read three pages a day. Two of them are about how to read the other ones.')
f('CBE_quiet_administration', 'GFX_goal_generic_consumer_goods', 4, 1, pre=[['CBE_boot_sequence']],
  reward='add_country_leader_trait = CBE_quiet_sysadmin\n\t\tadd_stability = 0.05',
  name='The Quiet Administrator',
  desc='Entropia does not shout, does not give four-hour speeches and does not ride shirtless on a bear. Entropia answers tickets. Calmly, politely, in order of priority. Foreign analysts call it the most terrifying style of rule in Eastern Europe.')
f('CBE_uptime_doctrine', 'GFX_goal_generic_scientific_exchange', 3, 2, pre=[['CBE_read_the_manual'], ['CBE_quiet_administration']],
  reward='set_country_flag = CBE_uptime_flag\n\t\tadd_dynamic_modifier = { modifier = CBE_uptime_modifier }\n\t\tCBE_update_uptime = yes\n\t\tcustom_effect_tooltip = CBE_uptime_doctrine_tt',
  name='The Uptime Doctrine',
  desc='A state, like a server, is judged by one number: how long since the last crash. From today the national uptime counter hangs above Red Square in glowing steam-powered digits. Every month without a kernel panic is a month of glory. Every crash is somebody\'s fault.')
f('CBE_mandatory_backups', 'GFX_goal_generic_construct_infrastructure', 2, 3, pre=[['CBE_uptime_doctrine']],
  reward='set_country_flag = CBE_backups_flag\n\t\tadd_stability = 0.03\n\t\tcustom_effect_tooltip = CBE_mandatory_backups_tt',
  name='Mandatory Backups',
  desc='Every ministry must now keep three copies of everything: one on the server, one on a tape in a bunker in the Urals, and one handwritten by an old babushka who remembers it all anyway. The babushka is the only one that has never failed.')
f('CBE_cron_jobs_of_state', 'GFX_focus_generic_industrial_experts', 4, 3, pre=[['CBE_uptime_doctrine']],
  reward='add_political_power = 75\n\t\tadd_to_variable = { CBE_uptime = 10 }\n\t\tCBE_update_uptime = yes\n\t\tcustom_effect_tooltip = CBE_uptime_plus_10_tt',
  name='Cron Jobs of the State',
  desc='Parades happen at 0 9 * * 1. Tax collection runs at 0 0 1 * *. The national anthem plays every hour on the hour, unless the script fails, in which case an alarm in Entropia\'s office plays it instead. The country has never been so punctual.')
f('CBE_panic_drill', 'GFX_goal_generic_army_doctrines', 0, 4, pre=[['CBE_mandatory_backups']],
  reward='add_to_variable = { CBE_uptime = 20 }\n\t\tCBE_update_uptime = yes\n\t\tcustom_effect_tooltip = CBE_uptime_plus_20_tt\n\t\tadd_political_power = 30',
  name='Quarterly Kernel Panic Drill',
  desc='Once every quarter the sirens howl, the screens go blue, and every citizen calmly walks to the nearest reboot shelter. The drill lasts four minutes. Last year somebody actually rebooted the power grid of Tula. Tula reported it as an improvement.')
f('CBE_root_access', 'GFX_goal_generic_major_alliance', 2, 4, pre=[['CBE_mandatory_backups', 'CBE_cron_jobs_of_state']], mx=['CBE_open_source_state'],
  reward='add_ideas = CBE_root_access_idea\n\t\tset_country_flag = CBE_root_access_flag\n\t\tcustom_effect_tooltip = CBE_root_access_tt',
  ai='base = 10',
  name='sudo make me a country',
  desc='Some problems are solved with patience. Others are solved with sudo. The ministries receive root access to every subsystem of the realm, and the republics of the Repository will feel the difference. They will not like it, but they will compile.')
f('CBE_open_source_state', 'GFX_focus_generic_support_the_left_right', 4, 4, pre=[['CBE_mandatory_backups', 'CBE_cron_jobs_of_state']], mx=['CBE_root_access'],
  reward='add_ideas = CBE_open_source_state_idea\n\t\tset_country_flag = CBE_open_source_flag\n\t\tcustom_effect_tooltip = CBE_open_source_tt',
  ai='base = 15',
  name='The Open Source State',
  desc='The budget, the laws and the five-year plans are now published on a public repository. Anyone can read them. Anyone can open an issue. Nobody can merge anything without Entropia\'s review, but the feeling of participation is wonderful.')
f('CBE_long_term_support', 'GFX_goal_generic_national_unity', 3, 5, pre=[['CBE_root_access', 'CBE_open_source_state']],
  reward='if = {\n\t\t\tlimit = { has_idea = CBE_unpatched_kernel_1 }\n\t\t\tremove_ideas = CBE_unpatched_kernel_1\n\t\t}\n\t\tif = {\n\t\t\tlimit = { has_idea = CBE_unpatched_kernel_2 }\n\t\t\tremove_ideas = CBE_unpatched_kernel_2\n\t\t}\n\t\tadd_ideas = CBE_lts_release',
  cost=10, name='Long Term Support Release',
  desc='No more nightly builds of the state. CyberEntropia 26.04 LTS is officially released: five years of security updates, no new features and absolutely no surprises. The people celebrate quietly, which is exactly how Entropia likes it.')
f('CBE_no_systemd_in_my_country', 'GFX_focus_generic_crush_the_military', 3, 6, pre=[['CBE_long_term_support']],
  reward='country_event = { id = CBE.3 }',
  name='The Init Wars',
  desc='The deepest political conflict of the realm is not left versus right. It is the eternal schism over what process starts first when the country boots. Fistfights have broken out in three oblasts and on two forums. Entropia has decided to settle this once and for all, gently.')
f('CBE_entropy_is_order', 'GFX_goal_generic_more_territorial_claims', 3, 7, pre=[['CBE_no_systemd_in_my_country']], cost=10,
  reward='add_ideas = CBE_entropy_is_order_idea\n\t\tadd_stability = 0.05\n\t\tcountry_event = { id = CBE.4 }',
  name='Entropy Is Order',
  desc='Physicists say entropy always grows. Our scientists say: correct, and it grows under supervision. The national philosophy is complete. The universe falls apart in a controlled, documented and fully backed-up way.')

# ================= GOSPODARKA (x 8-13) =================
f('CBE_steam_and_silicon', 'GFX_goal_generic_production', 10, 0, cost=5, filt='FOCUS_FILTER_INDUSTRY',
  reward=capfac('industrial_complex') + '\n\t\t' + tech('CBE_steam_and_silicon', 0.5, 1, 'industry'),
  name='Steam and Silicon',
  desc='Our economy runs on two great inventions: the steam engine and the internet. Western economists say they do not go together. Our engineers bolted them together anyway, and the result is the only data center in the world with a chimney.')
f('CBE_boilers_for_data_centers', 'GFX_goal_generic_construct_civ_factory', 9, 1, pre=[['CBE_steam_and_silicon']], filt='FOCUS_FILTER_INDUSTRY',
  reward=fac('industrial_complex', 2),
  name='Boilers for Data Centers',
  desc='Every server rack needs cooling and every boiler needs something to heat. Our new combined facilities do both. The servers run warm, the boilers run on server heat, and the whole thing runs on vibes and coal.')
f('CBE_fibre_through_the_taiga', 'GFX_goal_generic_construct_infrastructure', 11, 1, pre=[['CBE_steam_and_silicon']], filt='FOCUS_FILTER_INDUSTRY',
  reward=infra(3),
  name='Fibre Through the Taiga',
  desc='Ten thousand kilometres of fibre optic cable laid along the railways. The bears have already chewed through four hundred of them. The Ministry of Communications has declared the bears an official stress test.')
f('CBE_coal_powered_cloud', 'GFX_focus_generic_coal_mining', 8, 2, pre=[['CBE_boilers_for_data_centers']], filt='FOCUS_FILTER_INDUSTRY',
  reward='capital_scope = {\n\t\t\tadd_resource = {\n\t\t\t\ttype = steel\n\t\t\t\tamount = 8\n\t\t\t}\n\t\t}',
  name='The Coal-Powered Cloud',
  desc='In the West the cloud is a metaphor. In CyberEntropia the cloud is real, it is black, and it hangs over every server farm from Kuzbass to Vorkuta. The steel mills are happy. The lungs are less happy, but lungs do not file tickets.')
f('CBE_mirror_servers_in_siberia', 'GFX_focus_research', 10, 2, pre=[['CBE_boilers_for_data_centers'], ['CBE_fibre_through_the_taiga']], filt='FOCUS_FILTER_RESEARCH',
  reward=tech('CBE_mirror_servers', 1.0, 1, 'computing_tech') + '\n\t\t' + tech('CBE_mirror_servers_2', 0.5, 1, 'electronics'),
  name='Mirror Servers in Siberia',
  desc='A full copy of the national internet now lives in a bunker in Siberia, where it is naturally cooled to minus forty. If Moscow ever goes down, Norilsk will take over. Norilsk is very excited about this and keeps asking when Moscow is going down.')
f('CBE_samovar_industrial_complex', 'GFX_goal_generic_construct_mil_factory', 12, 2, pre=[['CBE_fibre_through_the_taiga']], filt='FOCUS_FILTER_INDUSTRY',
  reward=fac('arms_factory', 2),
  name='The Samovar-Industrial Complex',
  desc='The same factories that make our famous steam samovars can make steam tanks with a few small changes. The tanks still have a little tap on the side. Crews say the tea is excellent, the armour less so.')
f('CBE_compile_from_source', 'GFX_focus_generic_modernize_industry', 9, 3, pre=[['CBE_coal_powered_cloud', 'CBE_mirror_servers_in_siberia']], filt='FOCUS_FILTER_INDUSTRY',
  reward='add_ideas = CBE_compiled_from_source',
  name='Compile From Source',
  desc='Real patriots do not use pre-built binaries. Every factory in the country will now compile its own production lines from source. It takes longer to start, but once it runs, it runs faster than anything in the decadent binary West.')
f('CBE_state_package_manager', 'GFX_goal_generic_construct_civilian', 11, 3, pre=[['CBE_mirror_servers_in_siberia', 'CBE_samovar_industrial_complex']], filt='FOCUS_FILTER_INDUSTRY',
  reward=fac('industrial_complex', 2) + '\n\t\tadd_political_power = 25',
  name='The State Package Manager',
  desc='Need bread? apt install bread. Need a tractor? apt install tractor. Need freedom? Package not found. The new state distribution system delivers goods to every oblast with dependency resolution, mostly.')
f('CBE_overclock_the_academy', 'GFX_goal_generic_radar', 13, 4, pre=[['CBE_state_package_manager']], filt='FOCUS_FILTER_RESEARCH',
  reward=tech('CBE_overclock', 0.75, 2, 'electronics', 'radar_tech'),
  name='Overclock the Academy',
  desc='The Academy of Sciences has been overclocked. Professors now work at 4.8 gigahertz, supported by liquid cooling and an unlimited supply of energy drinks. Two have melted. The other ones have invented a radar.')
f('CBE_steampunk_academy', 'GFX_focus_generic_industrial_experts', 10, 4, pre=[['CBE_compile_from_source'], ['CBE_state_package_manager']], filt='FOCUS_FILTER_RESEARCH', cost=10,
  reward='add_research_slot = 1',
  name='The Steampunk Academy of Sciences',
  desc='A new academy where brass gears meet machine learning. The building has a clock tower, a server room and a pneumatic tube system that delivers coffee directly into the hands of researchers. Science has never been so beautiful or so loud.')
f('CBE_rolling_release_economy', 'GFX_goal_generic_construction', 9, 5, pre=[['CBE_steampunk_academy']], mx=['CBE_stable_release_economy'], filt='FOCUS_FILTER_INDUSTRY',
  reward='add_ideas = CBE_rolling_release',
  name='Rolling Release Economy',
  desc='Always the newest version of everything. Factories are rebuilt every week, plans updated every day, and the economy is never the same twice. Things break constantly, but they break in the most modern way possible.')
f('CBE_stable_release_economy', 'GFX_goal_generic_construction2', 11, 5, pre=[['CBE_steampunk_academy']], mx=['CBE_rolling_release_economy'], filt='FOCUS_FILTER_INDUSTRY', ai='base = 15',
  reward='add_ideas = CBE_stable_release',
  name='Stable Release Economy',
  desc='Why fix what is not broken. The economy will be updated once every two years, after long testing in the Novosibirsk oblast. Grandpa still uses the 2014 version of the economy and he is perfectly happy.')
f('CBE_cyber_five_year_plan', 'GFX_focus_generic_industry_3', 10, 6, pre=[['CBE_rolling_release_economy', 'CBE_stable_release_economy']], filt='FOCUS_FILTER_INDUSTRY', cost=10,
  reward=fac('industrial_complex', 3) + '\n\t\t' + fac('arms_factory', 2),
  name='The Cyber Five-Year Plan',
  desc='A plan so ambitious it had to be written in a spreadsheet with forty thousand rows. It survived three Excel crashes, one LibreOffice conversion and an argument about tabs versus spaces. It is now law.')
# rozbudowa gospodarki (2026-10-16)
f('CBE_tundra_server_farms', 'GFX_goal_generic_construct_civilian', 9, 7, pre=[['CBE_cyber_five_year_plan']], filt='FOCUS_FILTER_INDUSTRY', cost=5,
  reward=fac('industrial_complex', 2) + '\n\t\t' + tech('CBE_tundra_server_farms', 0.5, 1, 'electronics'),
  name='Tundra Server Farms',
  desc='Why pay for air conditioning when the whole of Siberia is a free fridge? Two new server farms open in the tundra, cooled by nature and guarded by reindeer. The engineers work in shifts of four hours, because after that the keyboards freeze to their fingers.')
f('CBE_samovar_pipeline', 'GFX_focus_generic_coal_mining', 11, 7, pre=[['CBE_cyber_five_year_plan']], filt='FOCUS_FILTER_INDUSTRY', cost=5,
  reward=fac('synthetic_refinery', 2) + '\n\t\tadd_fuel = 2000',
  name='The Great Samovar Pipeline',
  desc='A pipeline from the coal mines of Kuzbass to every boiler in the realm, with a small tap every hundred kilometres for tea. Officially it carries synthetic fuel. Unofficially half of it is tea. The tanks do not seem to notice the difference.')

# ================= WOJSKO (x 15-20) =================
f('CBE_parovoz_army', 'GFX_goal_generic_allies_build_infantry', 18, 0, cost=5, filt='FOCUS_FILTER_ARMY_XP',
  reward='army_experience = 25\n\t\t' + doctrine('CBE_parovoz_army', 0.5, 1),
  name='The Parovoz Army',
  desc='The army of CyberEntropia moves on steam, thinks on silicon and fights on willpower. Its soldiers carry rifles, ruggedized laptops and a spare kettle. Every regiment has a chaplain and a sysadmin. They are often the same person.')
f('CBE_steam_tank_works', 'GFX_goal_generic_army_tanks', 17, 1, pre=[['CBE_parovoz_army']], filt='FOCUS_FILTER_RESEARCH',
  reward=tech('CBE_steam_tanks', 0.5, 2, 'armor') + '\n\t\t' + capfac('arms_factory'),
  name='Steam Tank Works',
  desc='The Parovoz tank series is the pride of our engineers: thick armour, a powerful gun and a boiler that must be fed every forty kilometres. The crews have learned to fight, cook and refuel at the same time.')
f('CBE_drone_operators_from_the_forum', 'GFX_goal_generic_air_fighter', 19, 1, pre=[['CBE_parovoz_army']], filt='FOCUS_FILTER_ARMY_XP',
  reward='add_ideas = CBE_forum_drone_operators',
  name='Drone Operators from the Forum',
  desc='The best drone pilots in the realm were not trained in academies. They were found on a forum where they argued for eleven years about the correct FPV goggles. They now argue in uniform, and they are incredibly accurate.')
f('CBE_commissar_sysadmins', 'GFX_focus_generic_military_mission', 16, 2, pre=[['CBE_steam_tank_works']], filt='FOCUS_FILTER_ARMY_XP',
  reward='add_ideas = CBE_commissar_sysadmins_idea\n\t\tcustom_effect_tooltip = CBE_unlock_commissars_tt',
  name='Commissar-Sysadmins',
  desc='Every unit now has a political officer with root privileges. They check morale, loyalty and whether the soldiers updated their firmware. A soldier who has not rebooted in 90 days is shot. Fortunately, the bullet has a turn-it-off-and-on-again setting.')
f('CBE_mass_assault_with_ping', 'GFX_goal_generic_army_doctrines', 18, 2, pre=[['CBE_steam_tank_works'], ['CBE_drone_operators_from_the_forum']], filt='FOCUS_FILTER_RESEARCH',
  reward=doctrine('CBE_mass_assault_ping', 0.5, 2),
  name='Mass Assault, Low Ping',
  desc='The old doctrine said: send waves of soldiers. The new doctrine says: send waves of soldiers, but synchronized over a low-latency network. The result is the same, but the reports look much nicer.')
f('CBE_railway_troops', 'GFX_focus_generic_steel', 20, 2, pre=[['CBE_drone_operators_from_the_forum']], filt='FOCUS_FILTER_RESEARCH',
  reward=tech('CBE_railway_troops', 0.5, 2, 'train_tech', 'logistics_tech'),
  name='Railway Troops of the Realm',
  desc='In a country this big, the railway is the army. Our armoured trains have heated seats, onboard Wi-Fi and a tank turret in the dining car. Delays are punished by the Commissar-Sysadmins, which is why they are rarely delayed by more than six hours.')
f('CBE_vk_recruitment_campaign', 'GFX_goal_generic_propaganda', 15, 3, pre=[['CBE_commissar_sysadmins']], filt='FOCUS_FILTER_MANPOWER',
  reward='add_ideas = CBE_vk_recruitment',
  name='The Recruitment Meme Campaign',
  desc='Our recruitment posters are now memes. The best performing one shows a steam tank with the caption "your boiler or mine?". Nobody knows what it means, but enlistment went up by thirty percent.')
f('CBE_steam_artillery', 'GFX_goal_generic_army_artillery', 17, 3, pre=[['CBE_commissar_sysadmins', 'CBE_mass_assault_with_ping']], filt='FOCUS_FILTER_RESEARCH',
  reward=tech('CBE_steam_artillery', 0.5, 2, 'artillery'),
  name='Steam Artillery',
  desc='Our guns fire shells using compressed steam instead of powder. It is quieter, cheaper and leaves the enemy confused and slightly humid. The gunners can also make tea with the exhaust between salvos.')
f('CBE_winter_is_a_feature', 'GFX_goal_generic_defence', 19, 3, pre=[['CBE_mass_assault_with_ping', 'CBE_railway_troops']], filt='FOCUS_FILTER_ARMY_XP',
  reward='add_ideas = CBE_winter_is_a_feature_idea',
  name='Winter Is a Feature, Not a Bug',
  desc='Every invader in history has filed the same bug report: it is too cold. Our generals have closed the ticket as "works as intended". Our soldiers are equipped with heated felt boots that plug into the steam network of the trench.')
f('CBE_strategic_reserve_of_boilers', 'GFX_focus_generic_military_industry', 18, 4, pre=[['CBE_steam_artillery'], ['CBE_winter_is_a_feature']], filt='FOCUS_FILTER_INDUSTRY', cost=10,
  reward=fac('arms_factory', 2) + '\n\t\tarmy_experience = 15',
  name='Strategic Reserve of Boilers',
  desc='Deep in the Urals, thousands of spare boilers wait for the day of need. Each one is greased, numbered and listed on a public spreadsheet. The spreadsheet is the most classified public document in the world.')
f('CBE_red_team_doctrine', 'GFX_focus_generic_army_doctrines_2', 17, 5, pre=[['CBE_strategic_reserve_of_boilers']], filt='FOCUS_FILTER_ARMY_XP',
  reward='add_ideas = CBE_red_team_doctrine_idea',
  name='Red Team Doctrine',
  desc='Before every operation, a team of officers is ordered to try to break the plan. If they succeed, the plan is fixed. If they fail, they are promoted. If they succeed too often, they are promoted even faster, to somewhere very far from Moscow.')
f('CBE_great_firewall_of_the_east', 'GFX_goal_generic_secret_weapon', 19, 5, pre=[['CBE_strategic_reserve_of_boilers']], filt='FOCUS_FILTER_RESEARCH',
  reward='add_ideas = CBE_great_firewall\n\t\t' + tech('CBE_firewall', 0.5, 1, 'encryption_tech'),
  name='The Great Firewall of the East',
  desc='A digital wall around the realm, maintained by ten thousand admins and one very old router in Smolensk. Foreign spies can no longer get in. Our own citizens can no longer get out, except to Reddit, which is unblocked every Friday evening as a gesture of goodwill.')
# czołgi Entropii (2026-10-16): ciężki czołg, potem wybór stylu pancernego
f('CBE_samovar_heavy_tank', 'GFX_goal_generic_army_tanks', 18, 6, pre=[['CBE_strategic_reserve_of_boilers']], filt='FOCUS_FILTER_RESEARCH', cost=5,
  reward=tech('CBE_samovar_heavy_tank', 1.0, 2, 'armor') + '\n\t\t' + capfac('arms_factory') + '\n\t\tarmy_experience = 15',
  name='The Samovar Heavy Tank',
  desc='Sixty tons of steel, a boiler the size of a small apartment and a samovar welded to the turret. It is slow, it is loud and it can make tea for a whole platoon while firing. Western analysts called it obsolete. Then they saw one drive through a forest without noticing the forest.')
f('CBE_boiler_blitz', 'GFX_focus_generic_combined_arms', 17, 7, pre=[['CBE_samovar_heavy_tank']], mx=['CBE_armoured_samovars'], filt='FOCUS_FILTER_ARMY_XP', cost=5,
  reward='add_ideas = CBE_boiler_blitz_idea\n\t\t' + doctrine('CBE_boiler_blitz', 0.25, 1),
  name='Boiler Blitz',
  desc='Open all the valves, throw all the coal and do not stop until the pressure gauge breaks. The Boiler Blitz doctrine has one rule: if the tank is still hot, it is still attacking. Mechanics call it reckless. Generals call it efficient. The tanks call it nothing, because they are on fire.')
f('CBE_armoured_samovars', 'GFX_goal_generic_defence', 19, 7, pre=[['CBE_samovar_heavy_tank']], mx=['CBE_boiler_blitz'], filt='FOCUS_FILTER_ARMY_XP', cost=5, ai='base = 15',
  reward='add_ideas = CBE_armoured_samovars_idea\n\t\t' + doctrine('CBE_armoured_samovars', 0.25, 1),
  name='Armoured Samovars',
  desc='Why rush when you can stay? Our heavy tanks will dig in, keep the boilers warm and wait for the enemy to come to them. The crews have kettles, blankets and four hundred episodes of a Soviet cartoon on a hard drive. They can wait forever.')

# ================= REPOZYTORIUM I BLISKA ZAGRANICA (x 22-27) =================
f('CBE_repository_of_republics', 'GFX_goal_generic_major_alliance', 25, 0, cost=5,
  reward='set_country_flag = CBE_repository_flag\n\t\tcustom_effect_tooltip = CBE_unlock_repository_tt\n\t\thidden_effect = {\n\t\t\tadd_to_variable = { CBE_ctrl_UKS = 5 }\n\t\t\tadd_to_variable = { CBE_ctrl_BLS = 5 }\n\t\t\tCBE_repo_clamp = yes\n\t\t}\n\t\tcustom_effect_tooltip = CBE_repo_both_plus_5_tt',
  ai='base = 30',
  name='The Repository of Republics',
  desc='On paper the Ukrainian and Belarusian Cyber Republics are fully independent. In practice they run our software, use our package servers and call our helpdesk every time something breaks. It is time to formalise this relationship. Gently. With documentation.')
f('CBE_kyiv_branch', 'GFX_focus_generic_support_the_left_right', 23, 1, pre=[['CBE_repository_of_republics']],
  bypass='NOT = { country_exists = UKS }',
  reward=repo('UKS', 10, 0, 'CBE_ctrl_UKS_plus_10_tt') + '\n\t\tUKS = {\n\t\t\t' + capfac('industrial_complex').replace('\n', '\n\t') + '\n\t\t}',
  name='The Kyiv Branch',
  desc='Our friends in Kyiv receive a new branch of the state repository: faster mirrors, better support and a brand new civilian factory. All we ask in return is that they stop forking our national anthem and adding drum and bass to it.')
f('CBE_dependency_resolution', 'GFX_goal_generic_trade', 25, 1, pre=[['CBE_repository_of_republics']],
  reward=repo('UKS', 0, -10, 'CBE_dis_both_minus_10_tt') + '\n\t\thidden_effect = {\n\t\t\tset_temp_variable = { cbe_dc = 0 }\n\t\t\tset_temp_variable = { cbe_dd = -10 }\n\t\t\tCBE_repo_apply_BLS = yes\n\t\t}\n\t\tcustom_effect_tooltip = CBE_unlock_subsidies_tt',
  name='Dependency Resolution',
  desc='The republics depend on us for steam, bandwidth and spare parts. We depend on them for wheat, potatoes and the occasional reminder that we are not the centre of the universe. Resolving these dependencies peacefully will take money. Lots of money.')
f('CBE_minsk_branch', 'GFX_focus_generic_hydroelectric_energy', 27, 1, pre=[['CBE_repository_of_republics']],
  bypass='NOT = { country_exists = BLS }',
  reward=repo('BLS', 10, 0, 'CBE_ctrl_BLS_plus_10_tt') + '\n\t\t' + belarus(5, 'bls'),
  name='The Minsk Branch',
  desc='A shiny new office opens in Minsk with free Wi-Fi, free tea and a very friendly representative who asks a lot of questions. Oritopia calls it an espionage centre. We call it customer support. Both are correct.')
f('CBE_galician_problem', 'GFX_focus_generic_army_attack', 22, 2, pre=[['CBE_kyiv_branch']],
  avail='country_exists = UKR', bypass='NOT = { country_exists = UKR }',
  reward='set_country_flag = CBE_escalation_flag\n\t\tcustom_effect_tooltip = CBE_unlock_escalation_tt\n\t\tUKS = { army_experience = 10 }',
  name='The Galician Problem',
  desc='In Lviv, a stubborn government with three laptops and a flag still claims to be the only real Ukraine. They drink too much coffee and they make memes about us. Our friends in Kyiv are nervous. We will help them, but carefully. Entropia hates escalation almost as much as Entropia hates Windows.')
f('CBE_terms_of_service', 'GFX_goal_generic_forceful_treaty', 24, 2, pre=[['CBE_dependency_resolution']],
  reward='set_country_flag = CBE_tos_flag\n\t\tcustom_effect_tooltip = CBE_unlock_tos_tt',
  name='The Terms of Service',
  desc='A 312-page document that the republics have already agreed to by using our steam. Article 41 says that continued use of the national grid constitutes acceptance of Article 42. Article 42 says they are ours now. Nobody ever reads it.')
f('CBE_telegram_channels_of_minsk', 'GFX_goal_generic_propaganda', 27, 2, pre=[['CBE_minsk_branch']],
  reward='custom_effect_tooltip = CBE_unlock_telegram_tt\n\t\t' + belarus(5, 'bls'),
  name='Telegram Channels of Minsk',
  desc='Four hundred anonymous Telegram channels about Belarusian politics have opened in one week. All of them post at exactly the same time. All of them hate Oritopia. All of them love potatoes. Pure coincidence.')
f('CBE_proxy_patch_notes', 'GFX_goal_generic_small_arms', 22, 3, pre=[['CBE_galician_problem']],
  reward='if = {\n\t\t\tlimit = { country_exists = UKS }\n\t\t\tUKS = { army_experience = 15 }\n\t\t\tsend_equipment = {\n\t\t\t\tequipment = infantry_equipment\n\t\t\t\tamount = 1000\n\t\t\t\ttarget = UKS\n\t\t\t}\n\t\t}',
  name='Proxy Patch Notes',
  desc='Version 2.1 of the Ukrainian Cyber Republic army is out. Changelog: fixed a bug where soldiers ran out of bullets, added 1000 new rifles, improved morale by 15 percent. Known issues: the Galicians.')
f('CBE_sysadmins_without_borders', 'GFX_focus_generic_military_mission', 25, 3, pre=[['CBE_terms_of_service']],
  reward='set_country_flag = CBE_halved_decay_flag\n\t\tcustom_effect_tooltip = CBE_halved_decay_tt',
  name='Sysadmins Without Borders',
  desc='A humanitarian organisation of volunteers who fix servers, routers and governments across the near abroad. They arrive with toolboxes, leave with signed contracts and never, ever explain what they changed in the config.')
f('CBE_belarusian_potato_protocol', 'GFX_focus_generic_farmland', 27, 3, pre=[['CBE_telegram_channels_of_minsk']],
  reward=belarus(5, 'ori') + '\n\t\t' + repo('BLS', 5, 0, 'CBE_ctrl_BLS_plus_5_tt'),
  name='The Belarusian Potato Protocol',
  desc='A new communication protocol based on the oldest network of Belarus: the potato trade. Every sack of potatoes from Minsk now carries a small QR code. Every QR code leads to our website. Oritopia has started inspecting potatoes at the border. The potatoes are offended.')
f('CBE_special_network_operation', 'GFX_focus_generic_combined_arms', 22, 4, pre=[['CBE_proxy_patch_notes']], cost=10,
  reward='custom_effect_tooltip = CBE_unlock_sno_tt\n\t\tadd_war_support = 0.05',
  name='Special Network Operation',
  desc='A plan for the worst case. If Kyiv is about to fall, CyberEntropia will not declare war. It will launch a special network operation. The difference is mostly in the wording, but our lawyers say the wording is very important.')
f('CBE_merge_upstream', 'GFX_goal_generic_national_unity', 25, 4, pre=[['CBE_sysadmins_without_borders']], cost=10,
  reward='set_country_flag = CBE_merge_flag\n\t\tcustom_effect_tooltip = CBE_unlock_merge_tt',
  name='Merge Upstream',
  desc='Every fork eventually comes home. When the republics are fully patched, fully loyal and fully quiet, their code will be merged into the main branch of the realm. The pull request is already open. It has been open for thirty years.')
# odbudowa zachodu UKS po wojnie (2026-10-16)
f('CBE_galician_reconstruction', 'GFX_goal_generic_construct_civ_factory', 22, 5, pre=[['CBE_special_network_operation']], cost=5,
  avail='country_exists = UKS\n\t\t\tNOT = { has_war_with = UKS }', bypass='NOT = { country_exists = UKS }',
  reward=repo('UKS', 10, 0, 'CBE_ctrl_UKS_plus_10_tt') + '\n\t\tUKS = {\n\t\t\tevery_owned_state = {\n\t\t\t\tlimit = {\n\t\t\t\t\tis_fully_controlled_by = UKS\n\t\t\t\t\tfree_building_slots = {\n\t\t\t\t\t\tbuilding = industrial_complex\n\t\t\t\t\t\tsize > 0\n\t\t\t\t\t\tinclude_locked = yes\n\t\t\t\t\t}\n\t\t\t\t}\n\t\t\t\trandom_select_amount = 2\n\t\t\t\tadd_extra_state_shared_building_slots = 1\n\t\t\t\tadd_building_construction = {\n\t\t\t\t\ttype = industrial_complex\n\t\t\t\t\tlevel = 1\n\t\t\t\t\tinstant_build = yes\n\t\t\t\t}\n\t\t\t}\n\t\t}',
  name='Galician Reconstruction',
  desc='The war is over, the drones are back in their boxes and western Ukraine looks like a server room after a flood. Our engineers arrive with steam cranes, fibre cables and a very long invoice addressed to Kyiv. Kyiv is grateful. Kyiv is also reading the invoice.')

# ================= KRAKÓW I TRIM (x 29-33) =================
f('CBE_wallpaper_of_wawel', 'GFX_focus_generic_self_management', 31, 0, cost=5,
  reward='add_stability = 0.02\n\t\tcountry_event = { id = CBE.10 }',
  name='A Wallpaper of Wawel',
  desc='On the desktop of the most powerful computer in the realm there is no flag, no eagle and no portrait. There is a slightly blurry photo of Wawel castle at sunset, taken years ago on an old phone. Nobody dares to ask about it.')
f('CBE_a_message_from_trim', 'GFX_goal_generic_scientific_exchange', 30, 1, pre=[['CBE_wallpaper_of_wawel']],
  reward='country_event = { id = CBE.20 }',
  name='A Message from Trim',
  desc='An encrypted message arrives on a channel that officially does not exist. It is signed with a single word: Trim. It contains the opening hours of a milk bar on Grodzka street, the current mood of Białystok politicians and a perfectly valid PGP key. Who is this?')
f('CBE_the_obwarzanek_question', 'GFX_goal_generic_consumer_goods', 32, 1, pre=[['CBE_wallpaper_of_wawel']],
  reward='add_ideas = CBE_obwarzanek_rations',
  name='The Obwarzanek Question',
  desc='The Ministry of Food has spent four months trying to bake a proper Kraków obwarzanek in Moscow. Every attempt was rejected by Entropia with the same quiet comment: "close, but no". The current version is the closest we have. It is now rationed and treated as a national treasure.')
f('CBE_trims_network', 'GFX_focus_generic_secret_agent_operative', 29, 2, pre=[['CBE_a_message_from_trim']],
  reward='if = {\n\t\t\tlimit = { country_exists = ORI }\n\t\t\tadd_intel = {\n\t\t\t\ttarget = ORI\n\t\t\t\tcivilian_intel = 2\n\t\t\t}\n\t\t}\n\t\tcustom_effect_tooltip = CBE_unlock_bialystok_reports_tt',
  name="Trim's Network",
  desc='Trim knows a guy in Białystok. The guy knows a lady in the city council. The lady knows the cleaner of the Oritopian Ministry of Defence. The cleaner knows everything. Trim says he is "just a friend from Kraków". Our intelligence service has stopped asking.')
f('CBE_cultural_exchange_with_krakow', 'GFX_goal_support_democracy', 32, 2, pre=[['CBE_the_obwarzanek_question']],
  avail='country_exists = ONY\n\t\t\tNOT = { has_war_with = ONY }', bypass='NOT = { country_exists = ONY }',
  reward='ONY = { country_event = { id = CBE.30 days = 2 } }\n\t\tcustom_effect_tooltip = CBE_cultural_exchange_tt',
  name='Cultural Exchange with Kraków',
  desc='We offer Kraków a cultural exchange: our steampunk ballet for their street musicians, our cyber poets for their jazz cellars. And maybe, just maybe, a short tourist visa for a certain quiet administrator who would like to see the Planty park again.')
f('CBE_visa_application', 'GFX_goal_generic_forceful_treaty', 31, 3, pre=[['CBE_a_message_from_trim'], ['CBE_cultural_exchange_with_krakow']],
  reward='country_event = { id = CBE.11 }',
  name='The Visa Application',
  desc='The most powerful person in the realm fills in a form. Purpose of visit: tourism. Duration: three days. Have you ever been involved in the governing of a foreign empire: [  ]. Entropia stares at the checkbox for a very long time.')
f('CBE_dragon_of_wawel_initiative', 'GFX_goal_generic_secret_weapon', 29, 3, pre=[['CBE_trims_network']], filt='FOCUS_FILTER_RESEARCH',
  reward=tech('CBE_dragon_of_wawel', 0.75, 1, 'rocketry', 'jet_technology'),
  name='The Dragon of Wawel Initiative',
  desc='A secret research project inspired by the old Kraków legend: a mechanical dragon that breathes steam and runs Arch Linux. Trim sent the blueprints. Nobody knows where he got them. The dragon has already eaten two test sheep, which is historically accurate.')
f('CBE_pull_request_to_krakow', 'GFX_goal_generic_major_alliance', 30, 4, pre=[['CBE_visa_application']], mx=['CBE_restore_order_in_the_old_town'],
  avail='country_exists = ONY\n\t\t\tONY = { is_subject = no }\n\t\t\tNOT = { has_war_with = ONY }',
  reward='ONY = { country_event = { id = CBE.31 days = 2 } }\n\t\tcustom_effect_tooltip = CBE_pull_request_tt',
  ai='base = 20',
  name='A Pull Request to Kraków',
  desc='No tanks, no ultimatums. Just a polite, well-documented pull request: "Merge Kraków into the realm (optional, please review)". It comes with full test coverage, a changelog and a promise that the Cloth Hall will never be turned into a data center.')
f('CBE_restore_order_in_the_old_town', 'GFX_focus_generic_army_attack', 32, 4, pre=[['CBE_visa_application']], mx=['CBE_pull_request_to_krakow'],
  avail='country_exists = ONY\n\t\t\tcustom_trigger_tooltip = {\n\t\t\t\ttooltip = CBE_krakow_chaos_tt\n\t\t\t\tONY = {\n\t\t\t\t\tOR = {\n\t\t\t\t\t\thas_war = yes\n\t\t\t\t\t\thas_stability < 0.3\n\t\t\t\t\t}\n\t\t\t\t}\n\t\t\t}',
  reward='88 = { add_claim_by = ROOT }\n\t\tcreate_wargoal = {\n\t\t\ttype = annex_everything\n\t\t\ttarget = ONY\n\t\t}',
  ai='base = 5',
  name='Restore Order in the Old Town',
  desc='Entropia would never start a war over a city. But Kraków is burning, the trams have stopped and someone has put pineapple on a zapiekanka. Somebody has to restore order. It is not conquest. It is a hotfix.')
f('CBE_home_sweet_home', 'GFX_goal_generic_national_unity', 31, 5, pre=[['CBE_pull_request_to_krakow', 'CBE_restore_order_in_the_old_town']], cost=10,
  avail='custom_trigger_tooltip = {\n\t\t\t\ttooltip = CBE_home_req_tt\n\t\t\t\t88 = {\n\t\t\t\t\tOR = {\n\t\t\t\t\t\tis_controlled_by = ROOT\n\t\t\t\t\t\towner = { is_subject_of = ROOT }\n\t\t\t\t\t}\n\t\t\t\t}\n\t\t\t}',
  reward='add_ideas = CBE_home_at_last\n\t\tadd_country_leader_trait = CBE_came_home\n\t\tnews_event = { id = CBE_news.6 hours = 6 }',
  name='Home Sweet Home',
  desc='The old apartment block on the outskirts of Kraków is still there. The bench by the playground is still there. The quiet administrator of an empire sits on it for an hour, eats an obwarzanek, and for the first time in years does not check the uptime.')

# ================= DYPLOMACJA OPEN SOURCE (x 35-37) =================
# przerobione 2026-10-16: realne mechaniki (decyzje celowane, frakcja, wargoal na ORI, Białoruś)
# na razie wyłączone (prośba autora 2026-10-16): fokus nigdy niedostępny
f('CBE_open_source_diplomacy', 'GFX_goal_generic_trade', 36, 0, cost=5,
  avail='always = no # na razie wyłączone',
  reward='add_ideas = CBE_open_source_diplomacy_idea\n\t\tcustom_effect_tooltip = CBE_unlock_usb_tt',
  name='Open Source Diplomacy',
  desc='Our foreign policy is now licensed under the GPL. Anyone may copy it, modify it and redistribute it, as long as they also share their changes with us. The Oritopian ambassador has asked what happens if they refuse. Our ambassador smiled and said: "then you are violating the license".')
f('CBE_free_as_in_freedom', 'GFX_goal_support_democracy', 35, 1, pre=[['CBE_open_source_diplomacy']],
  reward='if = {\n\t\t\tlimit = { country_exists = UKS }\n\t\t\tadd_opinion_modifier = { target = UKS modifier = CBE_free_software }\n\t\t\treverse_add_opinion_modifier = { target = UKS modifier = CBE_free_software }\n\t\t}\n\t\tif = {\n\t\t\tlimit = { country_exists = BLS }\n\t\t\tadd_opinion_modifier = { target = BLS modifier = CBE_free_software }\n\t\t\treverse_add_opinion_modifier = { target = BLS modifier = CBE_free_software }\n\t\t}\n\t\t' + repo('UKS', 0, -10, 'CBE_dis_both_minus_10_tt') + '\n\t\thidden_effect = {\n\t\t\tset_temp_variable = { cbe_dc = 0 }\n\t\t\tset_temp_variable = { cbe_dd = -10 }\n\t\t\tCBE_repo_apply_BLS = yes\n\t\t}\n\t\t' + belarus(5, 'ori'),
  name='Free as in Freedom',
  desc='We remind our brothers in Kyiv and Minsk that they are free. Free as in freedom, not free as in beer. The beer still costs money and comes from our breweries. The distinction has been explained to them in a 90-minute video.')
f('CBE_long_term_support_contracts', 'GFX_goal_generic_defence', 37, 1, pre=[['CBE_open_source_diplomacy']],
  reward='if = {\n\t\t\tlimit = { is_in_faction = no }\n\t\t\tset_rule = { can_create_factions = yes }\n\t\t\tcreate_faction = CBE_lts_consortium\n\t\t}\n\t\t'
         + '\n\t\t'.join(f'if = {{\n\t\t\tlimit = {{\n\t\t\t\tis_faction_leader = yes\n\t\t\t\tcountry_exists = {R}\n\t\t\t\t{R} = {{\n\t\t\t\t\tis_subject_of = ROOT\n\t\t\t\t\tis_in_faction = no\n\t\t\t\t}}\n\t\t\t}}\n\t\t\tadd_to_faction = {R}\n\t\t}}\n\t\tif = {{\n\t\t\tlimit = {{\n\t\t\t\tcountry_exists = {R}\n\t\t\t\t{R} = {{ is_subject = no }}\n\t\t\t}}\n\t\t\tgive_guarantee = {R}\n\t\t}}' for R in ('UKS', 'BLS'))
         + '\n\t\tcustom_effect_tooltip = CBE_unlock_lts_tt',
  name='Long Term Support Contracts',
  desc='Every friendly republic is offered a support contract: five years of security updates, guaranteed. If anyone attacks them, our engineers will come and patch the attacker. The contract is free of charge. The cancellation fee is not.')
f('CBE_enforce_the_license', 'GFX_goal_generic_forceful_treaty', 35, 2, pre=[['CBE_free_as_in_freedom']],
  avail='country_exists = ORI\n\t\t\tNOT = { has_war_with = ORI }\n\t\t\tcustom_trigger_tooltip = {\n\t\t\t\ttooltip = CBE_ori_belarus_10_tt\n\t\t\t\tcheck_variable = { global.ori_belarus_influence > 9 }\n\t\t\t}',
  bypass='NOT = { country_exists = ORI }',
  reward='create_wargoal = {\n\t\t\ttype = topple_government\n\t\t\ttarget = ORI\n\t\t}\n\t\tadd_war_support = 0.05',
  ai='base = 3',
  name='Enforce the License',
  desc='Oritopia took our open source democracy, forked it, rebranded it as "freedom" and is now distributing it in Minsk without publishing a single line of their changes. This is a clear violation of the GPL. Our lawyers have prepared a cease and desist letter. Our generals have prepared a different kind of letter.')
f('CBE_upstream_contributions', 'GFX_focus_research', 37, 2, pre=[['CBE_long_term_support_contracts']], filt='FOCUS_FILTER_RESEARCH',
  reward='add_ideas = CBE_upstream_contributions_idea\n\t\t' + tech('CBE_upstream_contributions', 0.5, 1, 'electronics', 'industry'),
  name='Upstream Contributions',
  desc='Every partner of the consortium is kindly reminded that patches go upstream. Engineers from Kyiv, Minsk and beyond now send us their best ideas, their best code and occasionally their best engineers, who somehow never find the return ticket.')
f('CBE_linux_on_every_desktop', 'GFX_goal_generic_more_territorial_claims', 36, 3, pre=[['CBE_enforce_the_license', 'CBE_upstream_contributions']], cost=10,
  reward='swap_ideas = {\n\t\t\tremove_idea = CBE_open_source_diplomacy_idea\n\t\t\tadd_idea = CBE_open_source_diplomacy_idea_2\n\t\t}\n\t\tevery_neighbor_country = {\n\t\t\tadd_opinion_modifier = { target = ROOT modifier = CBE_free_software }\n\t\t}\n\t\tadd_political_power = 50',
  name='The Year of Linux on the Desktop',
  desc='For thirty years the prophets said: this is the year. This year it finally is. Every neighbour of the realm has been gifted a free installation USB. Most of them used it to boot Windows again, but they think about us fondly now.')

# skrócone z 49 do 35 dni (prośba autora 2026-10-16), głównie ekonomia
SHORT = {
    'CBE_boilers_for_data_centers', 'CBE_fibre_through_the_taiga', 'CBE_coal_powered_cloud',
    'CBE_mirror_servers_in_siberia', 'CBE_samovar_industrial_complex', 'CBE_compile_from_source',
    'CBE_state_package_manager', 'CBE_overclock_the_academy', 'CBE_rolling_release_economy',
    'CBE_stable_release_economy',
    'CBE_read_the_manual', 'CBE_quiet_administration', 'CBE_cron_jobs_of_state', 'CBE_panic_drill',
    'CBE_steam_tank_works', 'CBE_drone_operators_from_the_forum', 'CBE_railway_troops', 'CBE_steam_artillery',
    'CBE_kyiv_branch', 'CBE_minsk_branch', 'CBE_dependency_resolution', 'CBE_the_obwarzanek_question',
    # druga tura skracania (notatki z testów 2026-10-16)
    'CBE_uptime_doctrine', 'CBE_mandatory_backups', 'CBE_commissar_sysadmins', 'CBE_mass_assault_with_ping',
    'CBE_vk_recruitment_campaign', 'CBE_winter_is_a_feature', 'CBE_galician_problem', 'CBE_telegram_channels_of_minsk',
    'CBE_proxy_patch_notes', 'CBE_a_message_from_trim', 'CBE_trims_network', 'CBE_free_as_in_freedom',
    'CBE_long_term_support_contracts',
}
# z 70 do 49 dni
SHORT10 = {'CBE_strategic_reserve_of_boilers', 'CBE_long_term_support', 'CBE_entropy_is_order'}
ids_all = {d['id'] for d in F}
assert SHORT <= ids_all, SHORT - ids_all
assert SHORT10 <= ids_all, SHORT10 - ids_all
for d in F:
    if d['id'] in SHORT:
        assert d['cost'] == 7, d['id']
        d['cost'] = 5
    elif d['id'] in SHORT10:
        assert d['cost'] == 10, d['id']
        d['cost'] = 7

# ======================================================

def block(d):
    lines = [f'\tfocus = {{', f'\t\tid = {d["id"]}', f'\t\ticon = {d["icon"]}', f'\t\tx = {d["x"]}', f'\t\ty = {d["y"]}', f'\t\tcost = {d["cost"]}']
    for g in d['pre']:
        lines.append('\t\tprerequisite = { ' + ' '.join(f'focus = {p}' for p in g) + ' }')
    if d['mx']:
        lines.append('\t\tmutually_exclusive = { ' + ' '.join(f'focus = {p}' for p in d['mx']) + ' }')
    if d['avail']:
        lines.append('\t\tavailable = {\n\t\t\t' + d['avail'] + '\n\t\t}')
    if d['bypass']:
        lines.append('\t\tbypass = {\n\t\t\t' + d['bypass'] + '\n\t\t}')
    lines.append(f'\t\tsearch_filters = {{ {d["filt"]} }}')
    lines.append('')
    lines.append('\t\tcompletion_reward = {\n\t\t' + d['reward'] + '\n\t\t}')
    lines.append('')
    lines.append('\t\tai_will_do = {\n\t\t\t' + d['ai'] + '\n\t\t}')
    lines.append('\t}')
    return '\n'.join(lines)

head = '''# CyberEntropia (SOV): drzewko Entropii, generowane przez Documents/ibuki modding/generatory/gen_focus.py (zmiany rób tam)
focus_tree = {
	id = CBE_focus_tree

	country = {
		factor = 0
		modifier = {
			add = 10
			original_tag = SOV
		}
	}

	default = no
	continuous_focus_position = { x = 50 y = 1200 }

'''
body = '\n\n'.join(block(d) for d in F)
open(MOD + '/common/national_focus/SOV_cyberentropia.txt', 'w', encoding='utf-8', newline='\n').write(head + body + '\n}\n')

# lokalizacja fokusów
loc = ['﻿l_english:', '']
for d in F:
    n = d['name'].replace('"', "'")
    ds = d['desc'].replace('"', "'")
    loc.append(f' {d["id"]}: "{n}"')
    loc.append(f' {d["id"]}_desc: "{ds}"')
open(MOD + '/localisation/english/CBE_focus_l_english.yml', 'w', encoding='utf-8', newline='\n').write('\n'.join(loc) + '\n')

# kontrola: id, prereq, pozycje
ids = {d['id'] for d in F}
pos = {}
for d in F:
    for g in d['pre']:
        for p in g:
            assert p in ids, ('brak prereq', d['id'], p)
    for p in d['mx']:
        assert p in ids, ('brak mx', d['id'], p)
    k = (d['x'], d['y'])
    assert k not in pos, ('kolizja', d['id'], pos.get(k))
    pos[k] = d['id']
print(len(F), 'fokusów')
print('ICONS', ' '.join(sorted({d['icon'] for d in F})))
