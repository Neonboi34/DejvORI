# Update świata (2026-10-20, lista autora): Biden w USA i cła na Dejvonię, beef Dejva z Trumpem, Bartek Lin (lore),
# news o upadku Polski i potyczce o Olecko, Mołdawia w rumuńskiej wojnie domowej, napięcie światowe za wojny.
# Napięcie dawane tu (on_war_relation_added) albo w samych eventach wojen domowych (YUG, ROM, USA, EUR, BRA).
# użycie: python -I gen_world.py "<folder moda>"
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdxgen import *

MOD = sys.argv[1]
M = lambda *p: os.path.join(MOD, *p)
gfx = Gfx(MOD)
loc = Loc()
EV = Events(gfx, loc)
DE = Decisions(gfx, loc)
ID = Ideas(gfx, loc)
P = NL + NL
HDR = '# wygenerowane przez gen_world.py (generatory), nie edytuj ręcznie\n'


def J(*a):
    return '\n'.join(x for x in a if x)


def p(*a):
    return P.join(a)


def pick(pool, *names):
    for n in names:
        if n in pool:
            return n
    raise AssertionError(('brak gfx', names))


_tt = set()


def TT(key, text):
    if key not in _tt:
        _tt.add(key)
        loc.add(key, text)
    return f'custom_effect_tooltip = {key}'


EV.namespace('DV_world')

# =====================================================================
# USA: AI Biden i cła na Dejvonię
# =====================================================================
ID.idea('DEJ_us_tariffs', 'generic_disjointed_gov',
        'consumer_goods_factor = 0.05\nproduction_speed_buildings_factor = -0.05\npolitical_power_gain = -0.05',
        'The Biden Tariffs', 'Washington has put a 350 percent tariff on Dejvonian wood, furniture and anything that looks like it came out of Prawda. Nobody in America was buying it anyway, but now it is official. The tariffs stay until somebody in Washington remembers why they were introduced. Nobody will.',
        allowed='original_tag = DEJ')

EV.ev('DV_world.1', hidden=True,
      immediate=J('if = {', '\tlimit = { country_exists = DEJ }', '\tnews_event = { id = DV_world.2 hours = 6 }',
                  '\tDEJ = { country_event = { id = DV_world.3 days = 1 } }', '}'))
EV.ev('DV_world.2', 'Washington Tariffs the Wood',
      p('In a short address from the Oval Office, President Biden announced new tariffs on the Kingdom of Dejvonia. Wood, furniture, chairs, garden benches and "anything made in Olecko" will now cost 350 percent more in the United States. The speech was perfectly smooth, perfectly calm and lasted exactly four minutes. Some journalists say it was the real Biden. Some say it was the AI one. The White House said "yes".',
        'Asked why Dejvonia, a country most Americans cannot find on a map, a spokesman explained that "the President has concerns about Masurian pine". In Olecko, the Prawda furniture company reported that its American exports have fallen from two chairs a year to zero chairs a year.'),
      [('the chairs, joe. not the chairs.', '')],
      kind='news_event', major=True, pic=pick(gfx.event, 'GFX_news_event_generic_read_write', 'GFX_news_event_generic_rally'))
EV.ev('DV_world.3', '350 Percent on Chairs',
      p('The news reached Olecko during the morning meeting at Prawda. The President of the United States has put tariffs on Dejvonian wood. Dejv read the headline three times, then asked Baku what 350 percent means. Baku explained. Dejv said "o japierdole".',
        'The ministers argue about what to do. One wants to tariff American ice cream back. Another one says Dejvonia never sold anything to America anyway and that the King should go back to his chess game. Dejv is already halfway to the gym.'),
      [('o japierdole', 'add_ideas = DEJ_us_tariffs\nadd_political_power = 25', 'base = 50'),
       ('Tariff their ice cream. 1000 percent.', 'add_ideas = DEJ_us_tariffs\nadd_war_support = 0.03\nadd_stability = 0.02\nadd_political_power = -10', 'base = 50')],
      pic=pick(gfx.event, 'GFX_report_event_generic_stock_traders', 'GFX_report_event_generic_factory'))

# =====================================================================
# Dejv vs Trump: beef o nic (Dejv lubi Trumpa, ale ma z nim beefy)
# =====================================================================
EV.ev('DV_world.4', hidden=True,
      immediate=J('if = {', '\tlimit = { country_exists = DEJ }', '\tDEJ = { country_event = { id = DV_world.5 } }', '}'))
EV.ev('DV_world.5', 'Trump Has Seen Dejvonia',
      p('At 3:12 in the morning Donald Trump posted about Dejvonia. "Dejvonia? Very small country. TINY. Made of wood, I hear. Their King is a nice guy, people say, but he does not know how to make a deal. I would never put tariffs on chairs. I would put BIGGER tariffs on chairs. Sad!"',
        'Dejv actually likes Trump. He has said so on Instagram many times, usually under a gif. But nobody calls Dejvonia tiny. Not in Olecko. The court is waiting for his reply, and somebody already started a phonk beat in the next room.'),
      [('Diss track. Tonight.', 'add_war_support = 0.05\nadd_political_power = 20\nnews_event = { id = DV_world.6 hours = 12 }', 'base = 70'),
       ('Nah, he is still a mordeczka', 'add_stability = 0.03\nadd_political_power = 40', 'base = 30')],
      pic=pick(gfx.event, 'GFX_report_event_journalists_speech', 'GFX_report_event_generic_rally'))
EV.ev('DV_world.6', 'The Olecko-Mar-a-Lago Beef',
      p('King Dejv of Dejvonia has answered Donald Trump with a diss track. "Tariff Freestyle" is two minutes and forty seconds of street rap about the hard life in Olecko over a Malik phonk beat. The flow is rough, the rhymes are rougher and one verse is just Dejv shouting "WOOD IS FOREVER", but critics agree it comes from the heart.',
        'Trump replied within an hour: "Heard the song. Not bad, actually. I have better songs. Many people say my songs are the best." Dejv shared the post with three fire emojis. Analysts in Washington and Olecko are still trying to work out whether the beef is over, or whether it ever started.'),
      [('this is the realest beef of the decade', '')],
      kind='news_event', major=True, pic=pick(gfx.event, 'GFX_news_event_journalists_speech', 'GFX_news_event_generic_rally'))

# =====================================================================
# Upadek Polski (z POL_civil_war.1) i potyczka o Olecko (z ORI_bop.3)
# =====================================================================
EV.ev('DV_world.7', 'The Fall of Poland',
      p('Poland is gone. Not conquered, not occupied, simply gone, like a Discord server after the owner leaves. Warsaw stopped answering, the government vanished into a bunker nobody knew about, and by the evening six different governments were claiming to be the real Poland.',
        'War Slop City, the PKP Militia, Bobsuki, the Zule, Plantas and Doblotyda have already started painting their own flags on the bus stops. Bialystok, Olecko and Torun watch from across the border with fear, with popcorn and, in some cases, with a warehouse full of rifles. The map makers of Europe have stopped answering their phones too.'),
      [('poland.exe has stopped working', '')],
      kind='news_event', major=True, pic=pick(gfx.event, 'GFX_news_event_battle_for_the_bosporus', 'GFX_news_event_generic_riot'))
EV.ev('DV_world.8', 'Shots Fired Near Olecko',
      p('The first shots of the Dejvonian-Oritopian conflict have been fired near Olecko. According to Bialystok, a Dejvonian patrol crossed the border looking for a lost dog. According to Olecko, an Oritopian patrol crossed the border looking for a kebab place. Both patrols were lost. Both patrols opened fire.',
        'Nobody was killed. Three trees were badly hurt, one of them was going to be a Prawda wardrobe. King Dejv called it "an act of war against furniture". Ori called it "a regrettable incident" and then quietly put the army on alert. The whole of Masuria is holding its breath.'),
      [('it begins', ''), ('over a dog?', '')],
      kind='news_event', major=True, pic=pick(gfx.event, 'GFX_news_event_soldiers_marching', 'GFX_news_event_generic_rally'))
# brakujący loc samego eventu potyczki (ORI_events.txt, ręczny)
loc.add('ORI_bop.3.t', 'The Olecko Skirmish')
loc.add('ORI_bop.3.d', p('Our border patrol near Olecko got into a firefight with Dejvonian soldiers this morning. Nobody knows who shot first. Our boys say the Dejvonians were looking for a dog. The Dejvonians say we were looking for a kebab place. Both stories are probably true.',
                         'Nobody died, but Olecko is calling it an act of war and King Dejv is already on Instagram. The people of Bialystok are scared. The army is angry. Ori has to say something, and whatever she says, the war is a little bit closer now.'))
loc.add('ORI_bop.3.a', 'We will not forget Olecko')

# =====================================================================
# Mołdawia w rumuńskiej wojnie domowej (ok. 60 dni po ROM_civil_war.3)
# =====================================================================
JOIN = J('every_country = {',
         '\tlimit = {',
         '\t\tis_ROM_cw_faction = yes',
         '\t\tNOT = { tag = ROOT }',
         '\t\tROM_cw_at_war = yes',
         '\t\tNOT = { has_war_with = ROOT }',
         '\t}',
         '\tROOT = { declare_war_on = { target = PREV type = annex_everything } }',
         '}',
         'add_war_support = 0.10',
         'news_event = { id = DV_world.10 hours = 6 }')
EV.ev('DV_world.9', 'The War Next Door',
      p('For two months Chisinau has watched Romania tear itself apart. Gypsy kings, oil barons, a Hungarian militia and three different governments in Bucharest are fighting for every village between the Carpathians and the Black Sea, and nobody has invited Moldova.',
        'The generals say that this is the chance of the century: Romania was always going to swallow us, so we should swallow Romania first. The Parliament says the army has four tanks and one of them is a museum. The President has to decide before the wine harvest.'),
      [('Moldova enters the chat', JOIN, 'base = 60'),
       ('We stay home and make wine', 'add_stability = 0.05\nadd_political_power = 25', 'base = 40')],
      trigger='country_exists = MOL\nany_country = {\n\tis_ROM_cw_faction = yes\n\tNOT = { tag = MOL }\n\tROM_cw_at_war = yes\n}',
      pic=pick(gfx.event, 'GFX_report_event_soldiers_marching', 'GFX_report_event_generic_rally'))
EV.ev('DV_world.10', 'Moldova Joins the Romanian Civil War',
      p('Two months into the Romanian Civil War, Moldova has decided that it wants a piece too. The Moldovan army crossed the Prut this morning with four tanks, a lot of enthusiasm and a supply train made mostly of wine.',
        'Every faction in Romania has received the same declaration of war. Bucharest calls it "a stab in the back". Chisinau calls it "a family reunion". The rest of the Balkans has stopped pretending to be surprised by anything.'),
      [('the Balkans are balkaning', '')],
      kind='news_event', major=True, pic=pick(gfx.event, 'GFX_news_event_soldiers_marching', 'GFX_news_event_generic_rally'))

# =====================================================================
# Bartek Lin (lore autora 2026-10-20): fiolet, Kaito Momota, kopanie i górnictwo, muzyka bez wiary w siebie,
# woli swoją grupę, najlepszy przyjaciel Essu, mówi zagadkami, nie bierze rzeczy na serio, dobry ziomek
# =====================================================================
BART = 'has_country_leader = { character = BEL_Bartek ruling_only = yes }'
DE.cat('BEL_bartek_cat', "Bartek's Corner",
       'Bartek Lin runs the Union, a Discord server with twenty countries and one admin who would rather be digging. The fate of Europe is important, sure. But have you seen how deep the new tunnel under Brussels goes?',
       J('allowed = { original_tag = BEL }', f'visible = {{ {BART} }}', 'priority = 20'))
DE.d('BEL_bartek_cat', 'BEL_bartek_dig', 'Dig Under Brussels',
     J(f'allowed = {{ original_tag = BEL }}', f'available = {{ {BART} }}', 'visible = {\n\tcheck_variable = { BEL_bartek_digs < 5 }\n}',
       'cost = 25', 'days_re_enable = 90',
       'complete_effect = {\n' + ind(J('add_to_variable = { BEL_bartek_digs = 1 }',
                                       'capital_scope = { add_resource = { type = steel amount = 3 } }',
                                       'add_stability = 0.01'), 1) + '\n}',
       'ai_will_do = { base = 30 }'),
     desc='Bartek takes a pickaxe and goes down to the basement of the Berlaymont. The official reason is "a structural survey". The real reason is that he loves digging more than anything in the world. Every trip he comes back with dirt on his purple jacket, a big smile and, somehow, more iron ore.',
     icon='GFX_decision_generic_industry')
DE.d('BEL_bartek_cat', 'BEL_bartek_essu', 'Call Essu',
     J('allowed = { original_tag = BEL }', f'available = {{ {BART} }}', 'cost = 15', 'days_re_enable = 120',
       'complete_effect = {\n' + ind(J('add_stability = 0.03', 'add_political_power = 30'), 1) + '\n}',
       'ai_will_do = { base = 20 }'),
     desc='The summit is going badly, the Union is cracking and three prime ministers want to talk to him. Bartek leaves the room and calls Essu, his best friend. Nobody knows what they talk about. Bartek comes back an hour later, calm, and says something nobody understands. Somehow it works.',
     icon='GFX_decision_generic_civil_support')
DE.d('BEL_bartek_cat', 'BEL_bartek_album', 'The Album That Could Be',
     J('allowed = { original_tag = BEL }', f'available = {{ {BART} }}', 'cost = 20', 'days_re_enable = 180',
       'complete_effect = {\n\tcountry_event = { id = DV_world.11 }\n}',
       'ai_will_do = { base = 5 }'),
     desc='Bartek has a folder on his laptop called "maybe". It is full of beats he made at three in the morning and never showed to anyone. Maybe this time.',
     icon='GFX_decision_generic_political_discourse')
ID.idea('BEL_purple_starlight', 'generic_pp_unity_bonus',
        'stability_factor = 0.05\npolitical_power_factor = 0.10\nwar_support_factor = 0.03',
        'Purple Starlight', 'Bartek finally released a song. It is purple, it is about the stars and it has one line nobody can decode. The whole Union has it on repeat. Bartek says it is "not that serious". It is the most serious thing he ever did.',
        allowed='original_tag = BEL')
EV.ev('DV_world.11', 'The Folder Called Maybe',
      p('It is three in the morning in Brussels. The summit ended hours ago and the building is empty, except for one office with purple lights. Bartek Lin opens the folder called "maybe". There is one beat in it that he likes. Kind of. He thinks it sounds like the stars, the way the Luminary of the Stars would say it.',
        'He could send it to Essu. He could post it. He could also close the laptop, go home and pretend he never made it, like the last eleven times. He mumbles something about a comet that does not know it is falling, which is either a metaphor or a very bad astronomy fact.'),
      [('Post it. Believe in the you that believes in yourself.',
        'random_list = {\n\t30 = {\n\t\tif = {\n\t\t\tlimit = { NOT = { has_idea = BEL_purple_starlight } }\n\t\t\tadd_ideas = BEL_purple_starlight\n\t\t}\n\t\tadd_political_power = 50\n\t}\n\t70 = {\n\t\tadd_political_power = 10\n\t\tadd_stability = -0.01\n\t}\n}',
        'base = 50'),
       ('nah, not yet', 'add_political_power = 15', 'base = 50')],
      pic=pick(gfx.event, 'GFX_report_event_generic_read_write', 'GFX_report_event_generic_rally'))
EV.ev('DV_world.12', 'The Purple Leader',
      p('Journalists in Brussels have tried for years to work out who Bartek Lin really is. They found out that he loves the colour purple, that he digs tunnels under the Berlaymont at the weekends and that he keeps a picture of an anime astronaut with a goatee on his desk. He has never played the game the astronaut is from. He says he does not need to: "that guy is just me".',
        'He hates meeting new people, so every summit is a small nightmare. He would rather sit with his own crew and his best friend Essu. When he speaks to the press he says things like "the stars do not ask the sky for permission", and twenty translators quietly panic. But everyone who knows him says the same thing: Bartek is a good guy.'),
      [('the Luminary of the Union', ''), ('what did he mean by that', '')],
      kind='news_event', major=True, pic=pick(gfx.event, 'GFX_news_event_journalists_speech', 'GFX_news_event_generic_rally'))

# cechy Bartka (common/country_leader) i opis postaci
TRAITS = [
    ('BEL_luminary_of_the_stars', 'Luminary of the Stars', 'research_speed_factor = 0.03\narmy_morale_factor = 0.05',
     'Bartek never played the game, but he is sure: that purple astronaut is him.'),
    ('BEL_born_to_dig', 'Born to Dig', 'local_resources_factor = 0.10\nproduction_speed_bunker_factor = 0.10',
     'Every problem looks better from the bottom of a tunnel.'),
    ('BEL_riddle_speaker', 'Speaks in Riddles', 'political_power_factor = 0.05\nimprove_relations_maintain_cost_factor = 0.10',
     'Nobody knows what he means. Sometimes not even Bartek.'),
    ('BEL_own_crew', 'Only the Old Crew', 'stability_factor = 0.05\ntrade_opinion_factor = -0.10',
     'New people? No thanks. He has Essu.'),
    ('BEL_not_that_serious', 'Not That Serious', 'war_support_factor = -0.05\nstability_factor = 0.03',
     'The Union is falling apart. Bartek says it is fine.'),
]
tr = [HDR + 'leader_traits = {']
for k, name, mods, d in TRAITS:
    tr.append(f'\t{k} = {{\n\t\trandom = no\n' + ind(mods, 2) + '\n\t\tai_will_do = {\n\t\t\tfactor = 1\n\t\t}\n\t}')
    loc.add(k, name)
    loc.add(k + '_desc', d)
tr.append('}')
write_script(M('common', 'country_leader', 'BEL_traits.txt'), '\n'.join(tr) + '\n')
# pierwszy akapit: biografia od autora (2026-10-20), przetłumaczona
loc.add('BEL_bartek_desc', p('Unlike the others, Lin Bartek Obecniak won the hearts of his country not with knowledge or intelligence, but with an attitude that showed human perseverance and the drive to reach a goal. He was never a bureaucrat sitting behind a desk and giving orders. In the darkest times for his homeland he took up a pickaxe with his own hands and dug for the resources the war effort needed. It was only one more pair of hands, but the attitude, the motivation and the faith people saw in him were priceless, and they proved decisive in a hard war that ended in victory. Soon after he became leader, however, his lack of knowledge and experience slowly began to leave its mark.',
                             'Leader of the Union, lover of the colour purple and of digging, in that order. Bartek does not take most things seriously, which is a strange quality in the man holding twenty countries together. He speaks in riddles and trusts only his own crew and his best friend Essu.',
                             'He wants to make music, but does not believe in himself enough to try. He thinks he is exactly like Kaito Momota, the Luminary of the Stars although he has never played Danganronpa. Everyone who knows him agrees he is a good guy.'))

# =====================================================================
# Biden: postać USA (USA nie ma pliku historii w modzie, więc lider z on_startup)
# =====================================================================
write_script(M('common', 'characters', 'USA_biden.txt'), HDR + '''characters = {
	USA_joe_biden = {
		name = USA_joe_biden
		portraits = {
			civilian = {
				large = "gfx/leaders/DV_world/USA_joe_biden.dds"
			}
		}
		country_leader = {
			desc = USA_joe_biden_desc
			ideology = liberalism
			traits = {
				USA_ai_or_not
			}
			expire = "2150.1.1"
		}
	}
}
''')
loc.add('USA_joe_biden', 'Joe Biden')
loc.add('USA_joe_biden_desc', 'President of the United States. Or the AI version of him, nobody is sure anymore and the White House will not say. He gives perfect four minute speeches, never gets tired and once answered a question that had not been asked yet. He really, really does not like Dejvonian chairs.')
write_script(M('common', 'country_leader', 'USA_traits.txt'), HDR + '''leader_traits = {
	USA_ai_or_not = {
		random = no
		political_power_factor = 0.05
		stability_factor = -0.05
		ai_will_do = {
			factor = 1
		}
	}
}
''')
loc.add('USA_ai_or_not', 'Real or AI?')
loc.add('USA_ai_or_not_desc', 'He blinks at exactly the right moments. That is the problem.')

# =====================================================================
# Napięcie światowe (lista autora 2026-10-20)
# =====================================================================
WT = [  # (klucz, nazwa w historii napięcia, wartość)
    ('DV_wt_start_afg', 'Afghan Civil War', None), ('DV_wt_start_brm', 'Burmese Civil War', None),
    ('DV_wt_yug', 'Yugoslav Civil War', None), ('DV_wt_rom', 'Romanian Civil War', None), ('DV_wt_bra', 'Brazilian Civil War', None),
    ('DV_wt_sov_afg', 'CyberEntropian Invasion of Afghanistan', 3),
    ('DV_wt_sov_blr', 'CyberEntropian Invasion of Belarus', 5),
    ('DV_wt_kul_blr', 'Podlasian Invasion of Belarus', 5),
    ('DV_wt_ukr_uks', 'Ukrainian Offensive on Kyiv', 5),
    ('DV_wt_ukr_sov', 'Ukrainian War on CyberEntropia', 15),
    ('DV_wt_pacific', 'The Pacific War', 15),
    ('DV_wt_dej_baltic', 'Dejvonian Invasion of the Baltics', 5),
]
for k, n, _ in WT:
    loc.add(k, n)
WTV = {k: v for k, _, v in WT}


def wt(key, cond):
    # raz na grę (globalna flaga), ROOT = atakujący, FROM = obrońca
    return J('if = {', '\tlimit = {', ind(cond, 2), f'\t\tNOT = {{ has_global_flag = {key} }}', '\t}',
             f'\tset_global_flag = {key}', f'\tadd_named_threat = {{ threat = {WTV[key]} name = {key} }}', '}')


WAR = J(
    wt('DV_wt_sov_afg', 'original_tag = SOV\nFROM = { OR = { original_tag = AFG original_tag = MJH } }'),
    wt('DV_wt_sov_blr', 'original_tag = SOV\nFROM = { OR = { original_tag = BLR original_tag = BLS } }'),
    wt('DV_wt_kul_blr', 'original_tag = ORI\nhas_country_flag = ORI_gov_kul\nFROM = { OR = { original_tag = BLR original_tag = BLS } }'),
    wt('DV_wt_ukr_uks', 'original_tag = UKR\nFROM = { original_tag = UKS }'),
    # SOV wchodzi do wojny jako opiekun UKS: to nie jest osobna wojna z CyberEntropią
    wt('DV_wt_ukr_sov', 'original_tag = UKR\nFROM = { original_tag = SOV }\nNOT = {\n\tAND = {\n\t\tcountry_exists = UKS\n\t\thas_war_with = UKS\n\t}\n}'),
    wt('DV_wt_pacific', 'has_global_flag = ASIA_pacific_war_started\nOR = {\n\toriginal_tag = JAP\n\toriginal_tag = MON\n\toriginal_tag = RAJ\n}\nFROM = { original_tag = CHI }'),
    wt('DV_wt_dej_baltic', 'original_tag = DEJ\nFROM = { OR = { original_tag = LIT original_tag = LAT original_tag = EST } }'),
)

ONA = HDR + '''on_actions = {
	on_startup = {
		effect = {
			USA = {
				# AI Biden jest prezydentem (autor 2026-10-20), FDR z vanilli odchodzi
				# recruit_character = USA_joe_biden # teraz w historii USA (gen_world_leaders.py), on_startup nie widac w lobby
				# promote_character = USA_joe_biden # teraz w historii USA (gen_world_leaders.py), on_startup nie widac w lobby
				country_event = { id = DV_world.1 days = 50 } # cła na Dejvonię, ok. 20 lutego 2026
				country_event = { id = DV_world.4 days = 130 } # beef Dejva z Trumpem, ok. 10 maja 2026
			}
			BEL = { news_event = { id = DV_world.12 days = 20 } } # kim jest Bartek Lin
		}
	}
	# ROOT = atakujący, FROM = obrońca
	on_war_relation_added = {
		effect = {
''' + ind(WAR, 3) + '''
		}
	}
	# cła znikają razem z USA
	on_monthly = {
		effect = {
			if = {
				limit = {
					has_idea = DEJ_us_tariffs
					OR = {
						has_global_flag = usa_civil_war_MOD
						NOT = { country_exists = USA }
					}
				}
				remove_ideas = DEJ_us_tariffs
			}
		}
	}
}
'''

write_script(M('common', 'on_actions', 'DV_world_on_actions.txt'), ONA)
write_script(M('events', 'DV_world_events.txt'), EV.text(HDR))
write_script(M('common', 'ideas', 'DV_world.txt'), ID.text(HDR))
write_script(M('common', 'decisions', 'DV_world_decisions.txt'), DE.text(HDR))
write_script(M('common', 'decisions', 'categories', 'DV_world_categories.txt'), DE.cats_text(HDR))
loc.write(M('localisation', 'english', 'DV_world_l_english.yml'))
print('eventy', len(EV.E), '| loc', len(loc.rows))
