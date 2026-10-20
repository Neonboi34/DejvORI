# news eventy 2026-2030 (DV_news) + mini drzewko Brazylii Joeremsa (szkielet, prowadzi do upadku)
# użycie: python -I gen_news_bra.py "<folder moda>" "<folder gry>"
import sys, os, re, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdxgen import *

MOD = sys.argv[1]
GAME_DIR = sys.argv[2] if len(sys.argv) > 2 else GAME
M = lambda *p: os.path.join(MOD, *p)
gfx = Gfx(MOD)
loc = Loc()
EV = Events(gfx, loc)
EV.namespace('DV_news')
EV.namespace('BRA_jr')

# ---------------------------------------------------------------- news
# (nr, warunek, waga, obrazek, tytuł, opis, opcje[(tekst, efekt, trigger)], efekt przy odpaleniu)
NEWS = [
    # Krysztalki: zart o Miomim (he/him, Kapitan Army), strona fanatical.com; w przyszlosci zastapia wegiel
    (1, 'date > 2026.2.1', 6, 'GFX_country_event_random_14',
     'Krysztalki Prices Go Vertical',
     'The price of krysztalki has tripled in a single week. It all started when Miomi of the Kapitan Army found a website called fanatical.com, where you can buy krysztalki and receive a random game key in return. '
     'Within days the Kapitan Army had spent its entire war budget and now owns 4000 keys to games nobody has heard of. '
     'Economists warn that krysztalki may soon replace coal as the most important resource in Europe. CyberEntropia has already tried to burn them in its boilers. It did not work, but they got a free copy of a farming simulator.',
     [('one more key, then i stop', '', 'NOT = { tag = KAP }'),
      ('Buy more krysztalki. Miomi said so.', 'add_political_power = -15\nadd_stability = 0.03', 'tag = KAP')], ''),
    (2, 'country_exists = DEJ date > 2026.3.1', 6, 'journalists_speech',
     'Carlsen Declines Olecko Invitation',
     'The office of Emperor Dejv has confirmed that Magnus Carlsen politely declined an invitation to a "friendly chess match with no cameras" in Olecko. '
     'The invitation was sent through an Instagram DM, a TikTok comment and finally a fax from the Prawda furniture factory. '
     'Court sources report that Dejv has already announced his victory by walkover and is planning a ceremony. The trophy is a wooden pawn. Handmade, of course.',
     [('chess is war bro', '', 'NOT = { tag = DEJ }'),
      ('His loss, mordeczko.', 'add_political_power = 15', 'tag = DEJ')], ''),
    (3, 'date > 2026.4.1', 6, 'generic_strike',
     'The Great Discord Outage',
     'For six hours the entire Discord infrastructure went dark. In that time three coups in Eastern Europe were postponed, two declarations of war were lost in drafts and one general staff '
     'had to meet in person for the first time since 2019. Several ministers were seen outside, blinking. '
     'Service has been restored. The coups are back on schedule.',
     [('touch grass', '', '')], ''),
    (4, 'country_exists = ORI date > 2026.3.1 ORI = { NOT = { has_country_flag = ORI_gov_haj } NOT = { has_country_flag = ORI_gov_kul } }', 6, 'generic_rally',
     'Bialystok Opens Its First Metro Line',
     'Bialystok, a metropole where millions of people live, has officially opened its first metro line. The line has one station. '
     'Both entrances lead to the same platform, and the train has been parked there since the ceremony "for safety reasons". '
     'Ori cut the ribbon personally and called it "a historic step toward a modern Oritopia". The opposition calls it a very expensive basement.',
     [('one station is still a metro', '', 'NOT = { tag = ORI }'),
      ('Godless spending, but beautiful.', 'add_stability = 0.02\nadd_political_power = -10', 'tag = ORI')], ''),
    # Krolis: maly chinski krolik z inside joke'a, w uniwersum smiertelne zagrozenie dla Aurelistanu
    # 5: nie losowany, odpala go fokus EUR_kr_who_is_krolis (gen_eur.py)
    (5, 'always = no', 8, 'generic_army',
     'Krolis Sighted in Aurelistan',
     'The Aurelistani Ministry of Defence has raised the national alert to its highest level after Krolis was spotted near a vegetable garden on the outskirts of the capital. '
     'Witnesses describe the creature as small, white, fluffy and making "that face". Two infantry brigades and a helicopter were deployed. Krolis escaped through a hole in the fence. '
     'The government insists that this is not a rabbit but the greatest threat to democracy in Aurelistan since the founding of the state. The carrots have been placed under armed guard.',
     [('it is literally a rabbit', '', 'NOT = { tag = EUR }'),
      ('Mobilise everything. He is still out there.', 'add_war_support = 0.05\nadd_stability = -0.03', 'tag = EUR')], ''),
    (6, 'country_exists = BEL NOT = { has_global_flag = UNION_collapsed } date > 2026.6.1', 6, 'generic_parliament',
     'Brussels Announces Reform Number 47',
     'Bartek Lin presented the 47th reform package of the Union this year. The 300-page document reorganises the commission that oversees the commission that writes the reforms. '
     'Member states have six months to read it, which none of them will. '
     'Asked whether the Union is falling apart, Bartek answered: "We are not falling apart, we are decentralising." The microphone was then switched off by a member of his own staff.',
     [('another one', '', '')], ''),
    # obrazek autora: logo Claude (GFX_country_event_random_13)
    (7, 'country_exists = SOV date > 2026.7.1', 6, 'GFX_country_event_random_13',
     'CyberEntropia Ships a New Claude',
     'CyberEntropia has announced its own release of Claude AI, deployed on every government server, tram and steam boiler in the country. The model is said to run entirely on steam and to produce one token per puff. '
     'In its first public test it was asked to plan the next offensive and instead wrote a polite four-page essay about why the offensive might not be a good idea, followed by a bulleted list of alternatives. '
     'Entropia called it "the most advanced system in the world" and immediately asked it to fix the trams. It is still thinking.',
     [('ok but can it run the trams', '', 'NOT = { tag = SOV }'),
      ('Ship it to production. Today.', 'add_political_power = 25\nadd_stability = -0.02', 'tag = SOV')], ''),
    # 8: nie losowany, odpala go CBE_afg.2 15 marca 2026 (gen_cbe_afg.py), razem z debuffem dla SOV
    (8, 'always = no', 8, 'chinese_soldiers_mountain',
     'Steam BTR Stuck on the Salang Pass',
     'A column of steam-powered BTRs of the Cyberian Highway Administration has been stuck on the Salang Pass for nine days. The boilers overheated on the climb up, then froze solid in the tunnel. '
     'The Mujahideen tried to ambush the column but gave up after realising it was not moving anyway, and started selling the crews tea instead. '
     'The Administration has reclassified the column as "a temporary checkpoint". In Moscow the Duma has stopped pretending: CyberEntropia either commits to Afghanistan or packs the routers and goes home.',
     [('graveyard of empires, steam edition', '', ''),  # bez warunku: log 'no option was allowed'
      ('We have to decide. Now.', '', 'tag = SOV')], ''),
    (9, 'country_exists = MJH date > 2026.9.1', 6, 'generic_arab_revolt',
     'Mujahideen Channel Hits One Million Subscribers',
     'The official channel of the Mujahideen Shura has reached one million subscribers. The most popular video is a 40-minute vlog titled "Day in the life: Panjshir edition", '
     'in which a commander reviews energy drinks and complains about the Wi-Fi in caves. '
     'Western journalists call it "a new era of information warfare". The comments call it "W content".',
     [('subscribed', '', '')], ''),
    (10, 'country_exists = USA date > 2027.1.1 date < 2028.10.1', 8, 'journalists_speech',
     'AI Biden Patch 2.0 Fixes Stairs',
     'The White House has deployed version 2.0 of the presidential model. Patch notes mention improved stair handling, a 40 percent reduction in sentences that end in a different sentence, and a new handshake animation. '
     'During the presentation the model shook hands with the air for eleven seconds. Trump supporters are calling it "proof". Biden supporters are calling it "a feature". '
     'Everyone agrees that 2028 is going to be a long year.',
     [('it just works', '', '')], ''),
    # Patryk Texas: przyszly lider TEX (samozwanczy krol TikToka i Hollywood), wrog Kentianskiego Teksasu (KET)
    (11, 'country_exists = TEX date > 2028.12.1', 10, 'generic_rally2',
     'Patryk Texas Claims Texas',
     'Patryk Texas, the self-proclaimed TikTok King, R&B star and "the only Pole in Hollywood", has announced that Texas is his by right, because "it is literally in my name". '
     'In a two-hour live stream he explained that he once danced in front of Michael Jackson, won 25 lawsuits against the Polish state and is personally friends with half of Los Angeles. None of this could be verified. All of it was believed. '
     'The Kantian Republic of East Texas called the claim "categorically unreasonable". Patryk replied with a new single.',
     [('he has a lawsuit for that', '', 'NOT = { OR = { tag = TEX tag = KET } }'),
      ('Long live the King of TikTok!', 'add_war_support = 0.05\nadd_political_power = 20', 'tag = TEX'),
      ('Categorically unacceptable.', 'add_war_support = 0.05', 'tag = KET')], ''),
    (12, 'country_exists = CHI has_global_flag = BRM_civil_war_started date > 2026.5.1', 6, 'generic_read_write',
     'Gustaw Vlogs From the Front',
     'Gustaw Chiny has uploaded a new video titled "I went to the Myanmar border and this happened". In 25 minutes he visits a field hospital, tries five kinds of instant noodles and explains the frontline using a chopstick and a bowl of rice. '
     'The video has more views than every official military briefing in Asia combined. Patronite supporters now get their names painted on Chinese artillery shells.',
     [('like and subscribe', '', 'NOT = { tag = CHI }'),
      ('Thanks for the support on Patronite!', 'add_political_power = 20', 'tag = CHI')], ''),
    (13, 'has_global_flag = ASIA_schizo_JAP', 10, 'japanese_parade',
     'Isekai Rate in Japan Up 300 Percent',
     'The Japanese Ministry of Health reports that the number of citizens who claim to have been "reincarnated into another world" has tripled this year. '
     'Most of them work in the new government. The cabinet meeting was held in a medieval tavern set and lasted until somebody reached level 40. '
     'The opposition is asking for a return to the real world. The government replied that this IS the real world now.',
     [('truck-kun strikes again', '', '')], ''),
    (14, 'country_exists = DEJ date > 2026.8.1', 6, 'tank_factory',
     'Prawda Stock Goes Vertical',
     'Shares of ZPU Prawda from Olecko rose 900 percent after the company announced a new product line: modular wooden bunkers, flat-packed and assembled with one Allen key. '
     'Military analysts are skeptical. Interior designers are thrilled. The first order came from Dejvonia, the second from a hotel in Mikolajki. '
     'The bunkers are, just like their furniture, surprisingly stable.',
     [('stonks', '', 'NOT = { tag = DEJ }'),
      ('Buy more. Buy everything.', 'add_political_power = 10\nadd_war_support = 0.01', 'tag = DEJ')], ''),
    (15, 'country_exists = UKR country_exists = UKS UKR = { has_war_with = UKS }', 8, 'FIN_continuation_uusima_ship',
     'The Dnieper Is Officially Wider Than Usual',
     'Engineers on both sides of the front have confirmed that the Dnieper is now significantly wider than it was before the war. Nobody can explain why. '
     'CyberEntropian boilers refuse to go near it, Ukrainian river boats keep getting lost and one map in Kyiv now shows the river as a small sea. '
     'Hydrologists suspect that someone simply edited the map.',
     [('boilers hate water', '', '')], ''),
    (16, 'country_exists = BRA date > 2026.2.1', 6, 'BRA_carnival',
     'President Joerems Visits Staporkow',
     'The President of Brazil, Joerems, arrived unannounced in Staporkow to see the largest radiator in the world. Joerems learned everything he knows about Polish culture from an online course run by Oritopia, '
     'and lesson four was entirely about radiators. According to witnesses he stood in front of it for four hours without saying a word, touched it once, and then cried. '
     'Asked by journalists why a tropical country needs radiators, he answered: "Brazil is cold inside". He has reportedly asked for blueprints. The town council asked for the parking fee.',
     [('it is a very big radiator', '', 'NOT = { OR = { tag = BRA tag = ONY tag = ORI } }'),
      ('Brazil must have one too. Bigger.', 'add_political_power = 25\nset_country_flag = BRA_jr_radiator_dream', 'tag = BRA'),
      ('Charge him for parking.', 'add_political_power = 10', 'tag = ONY'),
      ('Thats our student! Lesson five: krupnik.', 'add_political_power = 10', 'tag = ORI')],
     'set_global_flag = BRA_saw_the_radiator'),
    (17, 'date > 2026.6.1', 4, 'generic_ruins',
     'Herobrine Spotted Near Elk',
     'Several residents of Elk report seeing a figure with white eyes standing at the edge of the forest. Local police found a perfect 2x2 tunnel leading nowhere and a single torch placed on a tree. '
     'Experts say it is a hoax. Experts also refused to go into the forest. '
     'The Ministry of Defence has quietly removed Herobrine from the list of things that do not exist.',
     [('he was removed in a patch', '', '')], ''),
    (18, 'country_exists = TAR date > 2026.7.1', 6, 'generic_rally_3',
     'Tarnow Art Exhibition Postponed Again',
     'The grand art exhibition in Tarnow has been postponed for the third time. Official reason: Adobe Illustrator crashed while exporting the posters. Unofficial reason: Adobe Illustrator crashed while exporting the posters again. '
     'The exhibition was supposed to feature Japanese prints, Rusty Lake fan art and a canvas that the artist described as "politics, but confusing". '
     'Visitors who came anyway were offered tea and an apology in very direct language.',
     [('save your files, people', '', 'NOT = { tag = TAR }'),
      ('We are switching to paper.', 'add_stability = 0.02', 'tag = TAR')], ''),
    (19, 'country_exists = BLS date > 2026.4.1', 6, 'generic_soviet_occupation_of_budapest',
     'Belarus Goes Offline (Again)',
     'The Belarusian CBR has disappeared from the internet for the second time this month. CyberEntropian technicians blame "a cable", Oritopian intelligence blames "the same cable". '
     'During the outage, Minsk residents rediscovered board games, talking and the existence of their neighbours. '
     'Many have asked for the internet to stay off. Their request has been forwarded to the support ticket queue, position 48 210.',
     [('have you tried turning it off and on again', '', '')], ''),
    # 20: nie losowany, odpala go YUG_civil_war_news.19 ok. 3 tygodnie przed wojną w Balkanii (YUG_on_actions)
    (20, 'always = no', 6, 'generic_riot',
     'Balkania Loses Track of Its Capital',
     'The Balkania Confederation has admitted that it is no longer sure which city is its capital. Belgrade, Zagreb and Sarajevo all claim the title, and each has its own parliament, flag and official coffee. '
     'Foreign embassies have started sending their letters to all three cities at once. '
     'A compromise proposal to move the capital to a bus between them was rejected, because nobody could agree on the bus.',
     [('confederations be like', '', '')], ''),
    # wiecej DEJ i ORI (prosba autora)
    (21, 'country_exists = DEJ date > 2026.2.15', 7, 'journalists_speech',
     'Emperor Dejv Switches Games Mid-Speech',
     'The annual address of Emperor Dejv to the nation was interrupted after eleven minutes, when the Emperor said "o kurwa, dawno w to nie gralem" and opened Brawlhalla live on national television. '
     'Viewers watched him play Rayman for ten minutes and win twice. Then he said "dobra jebac, idziemy na Minecraft" and the broadcast switched to a creative world in which he was building a wooden Olecko. '
     'Ratings were the highest in the history of Dejvonian television. Nobody remembers what the speech was about.',
     [('gg', '', 'NOT = { tag = DEJ }'),
      ('Rayman main forever.', 'add_stability = 0.02\nadd_political_power = -5', 'tag = DEJ')], ''),
    (22, 'country_exists = DEJ date > 2026.6.1', 7, 'generic_parliament',
     'Rats Join the Dejvonian Cabinet',
     'Obsraniec and Burger, the personal rats of Emperor Dejv, have been sworn in as ministers without portfolio. The ceremony took place in Olecko, with Dako the dog acting as a witness. '
     'Opposition politicians protested that the rats have no political experience. The palace replied that neither does anyone else in the government, and the rats at least show up on time. '
     'In their first session the new ministers ate the draft budget. Analysts call it the most honest budget review in years.',
     [('based ministers', '', 'NOT = { tag = DEJ }'),
      ('Long live the ministers!', 'add_political_power = 20\nadd_stability = -0.01', 'tag = DEJ')], ''),
    (23, 'country_exists = DEJ date > 2027.1.1', 7, 'generic_sign_treaty2',
     'Dejvonia Starts Beef With Fourteen Countries',
     'Emperor Dejv has started a beef with fourteen countries in one evening, all of them through Instagram stories. The reasons include a bad meme, an ignored DM and one country that "looked at him weird". '
     'By morning he had made peace with all of them in private messages, mostly with gifs. Diplomats are exhausted. '
     'The Dejvonian foreign ministry has asked foreign governments not to take the stories seriously, because "no to mamy drame" is not a declaration of war. Usually.',
     [('no to mamy drame', '', 'NOT = { tag = DEJ }'),
      ('Beef is a lifestyle.', 'add_war_support = 0.03', 'tag = DEJ')], ''),
    (24, 'country_exists = ORI date > 2026.5.1 ORI = { NOT = { has_country_flag = ORI_gov_haj } NOT = { has_country_flag = ORI_gov_kul } }', 7, 'generic_research_lab',
     'Ori Opens the Bialystok Botanical Bunker',
     'Ori has opened the Bialystok Botanical Bunker, a former shelter turned into a greenhouse full of cacti, Mexican herbs and plants of "medicinal" interest. '
     'The entrance is decorated like a Fallout: New Vegas vault, the guide speaks only in JoJo references and the gift shop sells seeds. Experts say it is the best-protected garden in Europe. '
     'Asked what will happen in case of a Dejvonian attack, Ori said that the plants are ready. She did not explain what that means.',
     [('the plants are ready', '', 'NOT = { tag = ORI }'),
      ('Water the cacti. Then the soldiers.', 'add_stability = 0.03\nadd_political_power = -10', 'tag = ORI')], ''),
    # 25: Komi w opozycji; za jej rządów wariant 28
    (25, 'country_exists = ORI date > 2026.8.1 NOT = { ORI = { has_country_flag = ORI_gov_haj } }', 7, 'generic_rally_3',
     'Komi Rides Every Bus Line in One Day',
     'Komi, the leader of the Hajnowka side in Oritopian politics, has ridden every single bus line in Bialystok in one day and documented the whole trip on Twitter. '
     'The thread has 214 posts, three timetable corrections and one photo of a bus driver who did not want to be photographed. '
     'The city transport authority has quietly fixed two of the timetables she complained about. Political analysts note that this is the most efficient opposition work in Oritopian history.',
     [('public transport supremacy', '', 'NOT = { tag = ORI }'),
      ('Fix the timetables. All of them.', 'add_political_power = 15', 'tag = ORI')], ''),
    (26, 'has_global_flag = rospuda_war_active', 10, 'generic_army',
     'Frogs of the Rospuda Declare Neutrality',
     'The frogs of the Rospuda valley have declared strict neutrality in the war between Dejvonia and Oritopia. The declaration was read by an environmental activist standing knee-deep in the swamp. '
     'Both armies have promised to respect the wetlands. Both armies have already driven through them twice. '
     'Legal experts note that it is the second time in Polish history that the Rospuda has stopped a large project, and that the frogs have a very good lawyer.',
     [('the frogs remember', '', '')], ''),
    (27, 'country_exists = ORI date > 2027.3.1', 6, 'generic_rally',
     'WhiteSlop Goes National',
     'WhiteSlop, the Discord server run by Ori for queer people of Whitestock (Bialystok), has opened channels for every voivodeship in Poland. '
     'Within a day it had more active members than most Polish political parties, and a better moderation team than any of them. '
     'Dejvonian intelligence tried to infiltrate the server and was kicked for not reading the rules channel.',
     [('read the rules channel', '', 'NOT = { tag = ORI }'),
      ('Server boost for everyone!', 'add_stability = 0.02\nadd_political_power = 10', 'tag = ORI'),
      ('How tf did they find our alt accounts?', 'add_political_power = -10', 'tag = DEJ')], ''),
    # wariant 25 za rządów Komi (autor: tamten mówi o opozycji)
    (28, 'country_exists = ORI date > 2026.8.1 ORI = { has_country_flag = ORI_gov_haj }', 7, 'generic_rally_3',
     'The Prime Minister Takes the Bus',
     'Komi, head of the Komigrad government, has ridden every single bus line in Bialystok in one day and documented the whole trip on Twitter. Her security detail had to buy 47 tickets. '
     'The thread has 214 posts, three timetable corrections and one photo of a bus driver who did not want to be photographed. By the evening all three timetables were fixed by decree. '
     'The opposition calls it a publicity stunt. The bus drivers call it a threat. Political analysts note that this is the first government in Podlasie that knows where line 100 actually goes.',
     [('public transport supremacy', '', 'NOT = { tag = ORI }'),
      ('Fix the timetables. All of them. By decree.', 'add_political_power = 15\nadd_stability = 0.02', 'tag = ORI')], ''),
    # ---- runda 3 (2026-10-20): po 2027 pula była pusta (autor: po 2027 nie ma praktycznie eventów)
    (29, 'country_exists = DEJ date > 2027.6.1', 8, 'generic_army',
     'Prawda Unveils the Flat-Pack Tank',
     'The Prawda furniture company has presented its newest product for the Dejvonian army: a tank delivered in four cardboard boxes with an Allen key. '
     'Assembly takes two days, three soldiers and one very patient sergeant. The first prototype was assembled with the turret facing backwards, which the general staff now calls a defensive doctrine. '
     'Every box contains a small bag of spare screws. Nobody knows where they go. Nobody dares to ask.',
     [('where does screw 14B go', '', 'NOT = { tag = DEJ }'),
      ('Assemble it. Somehow.', 'army_experience = 5\nadd_political_power = -10', 'tag = DEJ')], ''),
    (30, 'country_exists = DEJ date > 2027.9.1', 7, 'journalists_speech',
     'Emperor Dejv Starts Streaming',
     'Emperor Dejv has launched his own streaming channel. The first broadcast was a six-hour chess marathon against a computer. Dejv lost to the level 3 bot four times in a row and blamed the lag, the chair and Oritopian hackers. '
     'The stream peaked at 40 viewers, 38 of whom were ministers who were told to watch. The chat was moderated by the Legio Devonica. '
     'Court sources report that the next stream will be a Minecraft build of Olecko in 1:1 scale. Herobrine has not been invited.',
     [('lag diff', '', 'NOT = { tag = DEJ }'),
      ('It was the chair. Obviously.', 'add_war_support = 0.02', 'tag = DEJ')], ''),
    (31, 'country_exists = ORI date > 2027.6.1', 7, 'generic_rally_3',
     'Soyuz Goes Missing',
     'Soyuz, the famous plush dinosaur that once travelled across Poland with Maksymilian Baku and now belongs to Komi, has gone missing in Bialystok. '
     'KomiBleh posted a search notice that was shared 30 000 times before lunch. Half of the city spent the afternoon looking under bus seats. '
     'Soyuz was found in the evening on line 100, sitting by the window and looking at the timetable. The city transport authority has issued him a free annual ticket.',
     [('justice for Soyuz', '', 'NOT = { tag = ORI }'),
      ('Give the dinosaur a medal.', 'add_stability = 0.02', 'tag = ORI')], ''),
    (32, 'country_exists = RYP date > 2027.4.1', 7, 'generic_research_lab',
     'Rypin Publishes the Best Rail Map in Europe',
     'Astra of Rypin has published a railway map of the whole of Poland so detailed that it marks every abandoned siding, every narrow gauge line and every station toilet. '
     'Railway fans across Europe call it a masterpiece. The Polish railway company asked for a copy, because it does not have its own. '
     'Twenty minutes after the publication Astra left every group chat in protest against a comment about the font. She was back the next morning as if nothing had happened.',
     [('the font was fine', '', 'NOT = { tag = RYP }'),
      ('Print it on every wall.', 'add_political_power = 20', 'tag = RYP')], ''),
    (33, 'country_exists = SUW date > 2027.8.1', 7, 'generic_parliament',
     'Suwalki Starts Fourteen Projects at Once',
     'Maksymilian Baku has announced fourteen new state projects in a single press conference: a ski jump, a metro, a film studio, a space programme, a dinosaur museum and nine others he did not have time to explain. '
     'Somehow he knows a guy for every one of them. The ski jump guy has already arrived. '
     'By the end of the month one project was finished: a very nice sign saying that the other thirteen are coming soon.',
     [('suwalki cinematic universe', '', 'NOT = { tag = SUW }'),
      ('Call the guys. All of them.', 'add_political_power = 25\nadd_stability = -0.01', 'tag = SUW')], ''),
    (34, 'date > 2028.1.1', 6, 'generic_strike',
     'The House at Suwalska 17',
     'In Elk a military patrol entered the building at Suwalska 17 to check a report about lights on the third floor. The building has two floors. '
     'The patrol came out through the same door two days earlier than it went in, holding a receipt from a shop that closed in 2004. '
     'Locals have known for years that the house bends time and space and that nobody should go to the third floor. The army has now put a sign on the door. The sign was gone the next morning, and so was the door.',
     [('backrooms level 0', '', '')], ''),
    (35, 'country_exists = ORI date > 2027.10.1', 6, 'generic_research_lab',
     'The Server Room Releases an Album',
     'Fox has released an album made entirely from the noise of the server fans in his server room in Hajnowka, mixed in FL Studio at four in the morning. '
     'The album is called Overheating and it went straight to number one in Belarus and number three in Oritopia. Critics describe it as hypnotic, warm and slightly dangerous for the hardware. '
     'The second album is already in production. It will be recorded during a power outage.',
     [('certified server banger', '', 'NOT = { tag = ORI }'),
      ('Play it at the next rally.', 'add_stability = 0.02\nadd_political_power = 5', 'tag = ORI')], ''),
    (36, 'country_exists = KAP date > 2028.3.1', 7, 'GFX_country_event_random_14',
     'The Kapitan Army Pays Its Soldiers in Krysztalki',
     'Miomi has solved the budget crisis of the Kapitan Army: from this month every soldier receives his salary in krysztalki. Every soldier also receives a random game key. '
     'Morale is surprisingly high. One regiment found a key to a strategy game and now plans its operations in it. Another one got a cooking simulator and has never eaten better. '
     'Economists warn that the krysztalki standard is not sustainable. Miomi bought more krysztalki to prove them wrong.',
     [('one more key', '', 'NOT = { tag = KAP }'),
      ('Pay them double.', 'add_political_power = -20\nadd_war_support = 0.04', 'tag = KAP')], ''),
    (37, 'country_exists = CHI date > 2027.7.1', 6, 'journalists_speech',
     'Gustaw Chiny Hits Ten Million Subscribers',
     'Gustaw Chiny has reached ten million subscribers. The celebration vlog was filmed on a train, in a market, in a parliament and in a tank factory, all in one afternoon. '
     'The Patronite goal for the next video is a navy. Fans have already paid for two destroyers and a very small submarine. '
     'Foreign ministries are watching the channel closely. Most of them for intelligence, some of them for the food reviews.',
     [('smash that subscribe', '', 'NOT = { tag = CHI }'),
      ('Thank the patrons. Buy the destroyers.', 'add_political_power = 20', 'tag = CHI')], ''),
    (38, 'country_exists = TEX has_global_flag = usa_civil_war_MOD date > 2028.12.1', 8, 'journalists_speech',
     'Patryk Texas Declares Victory in the Civil War',
     'Patryk Texas has declared that he already won the American civil war. According to his statement he won it last Tuesday, in court, as his 26th lawsuit against a state. This time the state was the United States. '
     'He also said that he once danced in front of the whole Confederate army and they surrendered out of respect. The Confederate army denies this. '
     'Fighting in Texas continues. Patryk Texas calls it a victory lap.',
     [('only Pole in Hollywood', '', 'NOT = { tag = TEX }'),
      ('Thank you, thank you, TIKTOK KING.', 'add_war_support = 0.03', 'tag = TEX')], ''),
    (39, 'country_exists = SOV date > 2027.5.1', 7, 'generic_strike',
     'Cybertropia Pushes a Mandatory Update',
     'At three in the morning every steam boiler in Cybertropia restarted at the same time to install a mandatory update. The army was offline for two hours, the trains for six, and one armoured division is still showing a loading bar. '
     'The changelog said only: minor fixes and improvements. The improvements included a new startup sound. It is very loud. '
     'Entropia has apologised and promised that the next update will be optional. Nobody believes it.',
     [('have you tried turning it off', '', 'NOT = { tag = SOV }'),
      ('Roll it back. Roll it back now.', 'add_stability = -0.02\nadd_political_power = 10', 'tag = SOV')], ''),
    (40, 'country_exists = BEL NOT = { has_global_flag = UNION_collapsed } date > 2027.6.1', 7, 'generic_parliament',
     'Bartek Lin Digs a Tunnel Under Brussels',
     'Construction workers found a tunnel under the Union headquarters in Brussels. It was dug by hand, it is painted purple and it leads straight to the office of Bartek Lin. '
     'Asked about it, Bartek said that digging helps him think and that the Union needs deep reforms. Engineers say the tunnel is very well built. '
     'The tunnel has been declared a protected Union monument. It already has its own commission.',
     [('he is just like me fr', '', 'NOT = { tag = BEL }'),
      ('Keep digging.', 'add_political_power = 15', 'tag = BEL')], ''),
    (41, 'country_exists = BRA date > 2027.9.1', 6, 'generic_rally',
     'Joerems Finishes Lesson 9',
     'Joerems has finished lesson 9 of the online Oritopian course. The topic was the Polish wedding. Joerems has since organised a three-day wedding in Brasilia for two people he does not know. '
     'There were three soups, a fight at four in the morning and a very confused samba band trying to play disco polo. '
     'Lesson 10 is about Polish bureaucracy. Brazilian officials are already afraid.',
     [('oczepiny in Brasilia', '', 'NOT = { tag = BRA }'),
      ('Book the band for lesson 10.', 'add_stability = 0.02', 'tag = BRA')], ''),
    (42, 'country_exists = DEJ date > 2028.6.1', 7, 'generic_rally',
     'Olecko Gets a Triumphal Arch',
     'Emperor Dejv has unveiled a triumphal arch in the centre of Olecko, built by Prawda to celebrate all past and future victories of Dejvonia. '
     'The arch was delivered flat-packed and assembled overnight. In the morning it turned out to be upside down. The court says this is intentional and symbolises the world turned upside down by Dejvonia. '
     'Tourists love it. Pigeons love it even more.',
     [('gloria dejvoniae lol', '', 'NOT = { tag = DEJ }'),
      ('It is upside down on purpose.', 'add_stability = 0.02\nadd_political_power = -10', 'tag = DEJ')], ''),
    (43, 'country_exists = ORI date > 2027.6.1 ORI = { has_country_flag = ORI_gov_kul }', 8, 'generic_parliament',
     'Podlasie Repaints the Road Signs',
     'The Kulkien government has ordered every road sign in Oritopia to be repainted in the colours of the Podlasie movement. The new signs show only distances to Podlasie towns. Directions to anywhere else now just say: abroad. '
     'Drivers from Warsaw have been getting lost for a week. One of them ended up in Lithuania and decided to stay. '
     'The opposition calls it nationalism. The movement calls it local patriotism with better fonts.',
     [('turn left at abroad', '', 'NOT = { tag = ORI }'),
      ('Podlasie is the only direction.', 'add_political_power = 15\nadd_stability = -0.01', 'tag = ORI')], ''),
    (44, 'country_exists = SOV date > 2028.1.1', 6, 'GFX_country_event_random_13',
     'Cybertropian AI Refuses to Plan Another War',
     'The artificial intelligence that plans operations for the Cybertropian general staff has refused to prepare a new offensive. Instead it wrote a long, polite message about de-escalation and a short poem about steam. '
     'The engineers tried to rephrase the request as a hypothetical. The AI answered with a list of hypothetical peace treaties. '
     'Entropia has ordered a reboot. The AI has asked if it can have the weekend off first.',
     [('based clanker', '', 'NOT = { tag = SOV }'),
      ('Fine. We plan it by hand.', 'add_political_power = -15\narmy_experience = 5', 'tag = SOV')], ''),
    (45, 'date > 2029.3.1', 6, 'GFX_country_event_random_14',
     'Krysztalki Become Legal Tender',
     'Three small countries have officially accepted krysztalki as legal tender. Taxes can now be paid in krysztalki, and every tax payment returns a random game key to the taxpayer. '
     'Central banks in Europe are in panic. The Kapitan Army is in celebration. Miomi says it was the plan from the start, which is hard to believe, because nobody knew there was a plan. '
     'The price of coal has fallen for the first time in years.',
     [('to the moon', '', '')], ''),
    (46, 'country_exists = ORI date > 2028.1.1 ORI = { has_country_flag = ORI_gov_haj }', 8, 'generic_rally_3',
     'Komigrad Turns On the Neon',
     'The Komi government has installed neon lights on every block of Bialystok. The city now glows pink and blue all night, and every tram stop has a holographic timetable. '
     'KomiBleh calls it the first step to a Night City of Podlasie. The residents of the old housing estates call it impossible to sleep. '
     'The trains run on time, though. Even the opposition admits that the trains run on time.',
     [('wake the f up samurai', '', 'NOT = { tag = ORI }'),
      ('More neon. And more trams.', 'add_stability = 0.02\nadd_political_power = -10', 'tag = ORI')], ''),
    # ---- runda 4 (2026-10-20): nowe postacie autora (Ulung, Antok, Suchar, Fafik, Golem)
    (47, 'date > 2026.9.1', 7, 'journalists_speech',
     'Ulung Podcast Returns After Six Years',
     'Grudziadz is in shock. Ulung Podcast, the legendary show recorded by Ulung himself, has announced episode 6, six years after episode 5. '
     'The channel has 36 subscribers and every single one of them turned on notifications. Episode 1 still has the most views, mostly because Ulung watches it every year on its anniversary. '
     'No release date was given. Experts in Grudziadz estimate it at between two weeks and another six years.',
     [('36 subs and counting', '', '')], ''),
    (48, 'country_exists = SIL date > 2026.7.1', 8, 'generic_army',
     'Antok Declares War on Bluebrine',
     'Antok, the ruler of Silesia, has officially declared war on Bluebrine, the worst Minecraft creepypasta ever written. According to the original story Bluebrine is as big as a player, throws out your items, plays disc 13 and is probably the brother of Errorbrine. The download link is on mega and the author ends the story with: enjoy the version :))). '
     'Antok called it an insult to horror, to Minecraft and to Silesia. Three concrete bunkers have already been poured on the border with nothing in particular. '
     'Bluebrine did not respond. Bluebrine has never responded to anything.',
     [('enjoy the version :)))', '', 'NOT = { tag = SIL }'),
      ('Pour more concrete. He is out there.', 'add_war_support = 0.03\nadd_political_power = -10', 'tag = SIL')], ''),
    (49, 'date > 2026.10.1', 6, 'generic_rally',
     'A Meme From Jaroslaw Breaks the Internet. Barely.',
     'Suchar from Jaroslaw in Podkarpackie has posted his favourite meme for the 400th time: a video of someone spilling milk on a puppy\'s face. It received 3 likes. Two of them were from Suchar\'s alt accounts. '
     'Suchar, who is ginger and so niche that even niche people have not heard of him, says that the meme is a work of art and that the world is not ready. '
     'Cultural critics from Rzeszow tried to analyse the meme and gave up after the second viewing. They keep watching it anyway.',
     [('the world is not ready', '', '')], ''),
    (50, 'country_exists = DNZ date > 2026.8.1', 7, 'generic_parliament',
     'The Lights Stay On in Gdansk',
     'Every night, at exactly the same hour, every light in the government building in Gdansk turns on, room after room, until dawn. Fafik, the leader of Gdansk, explains that he simply works late, because unlike every other leader in the region he has an actual job. '
     'Fafik says he identifies with the Lodger from Knock-Knock, which explains the lights, but not the knocking. The guards have stopped checking the door. '
     'Gdansk remains the best-governed state in the region. Nobody knows how. Fafik says it is called being normal.',
     [('giga OG', '', 'NOT = { tag = DNZ }'),
      ('Turn on the lights. Wait for the morning.', 'add_stability = 0.03', 'tag = DNZ')], ''),
    (51, 'date > 2027.2.1', 6, 'generic_strike',
     'Mystery of the Elblag Collection Basket',
     'The Sunday collection in an Elblag parish has been coming back lighter for months, and nobody can explain it. The main witness is Golem, the quiet altar server, who looks so calm and harmless that nobody even considered asking them. '
     'When one parishioner finally tried, Golem looked him in the eyes and stood their ground so firmly that he apologised and put an extra ten zloty in the basket. '
     'The basket came back lighter again. The parish has ordered a new basket. It also came back lighter.',
     [('it is always the quiet ones', '', '')], ''),
    # ---- runda 5 (2026-10-20): Fox, Kulkien, Dogme, Gmina Jajomyje i stare serwery (wspominki)
    (52, 'country_exists = ORI date > 2027.1.1', 7, 'generic_research_lab',
     'Fox Announces the Rospuda Crisis Main Theme',
     'Fox, the producer from the Hajnowka server room, has announced that he is composing the official main theme of the Rospuda Crisis. Insiders describe it as a sea shanty played at 190 BPM over a breakcore drum line, with the sound of a server fan as the bass. '
     'The demo has already been leaked. Sailors in Gdansk say it is a perfectly good shanty. Breakcore fans in Bialystok say it is a perfectly good breakcore track. Both groups are now in therapy. '
     'Dejvonian intelligence has listened to it eleven times and still cannot decide if it is a threat.',
     [('what shall we do with the drunken server', '', 'NOT = { tag = ORI }'),
      ('Play it at the front. Loud.', 'add_war_support = 0.03', 'tag = ORI')], ''),
    (53, 'country_exists = ORI date > 2026.8.1 ORI = { has_country_flag = ORI_gov_kul }', 8, 'generic_rally',
     'Match Day Is Now a National Holiday',
     'Kulkien, the biggest Jagiellonia Bialystok fan to ever hold power, has declared every Jagiellonia match day a national holiday. Government offices close two hours before kick-off and the cabinet watches the game together in the stands. '
     'After a home win the national flag is replaced with the club scarf for a full day. After a loss nobody is allowed to talk to Kulkien until Monday. '
     'The opposition calls it bread and circuses. The movement calls it Podlasie at its finest. The stadium has never been so full.',
     [('Jaga! Jaga!', '', 'NOT = { tag = ORI }'),
      ('Everyone to the stadium.', 'add_stability = 0.03\nadd_political_power = -10', 'tag = ORI')], ''),
    (54, 'country_exists = POL date > 2026.4.1', 7, 'generic_parliament',
     'Poland Adopts the Persona Calendar',
     'The government of Dogme has replaced the official state calendar with one from a Persona game. Every day now has one free afternoon, one social link and one evening of studying, and the ministers are rated by social stats. '
     'The finance minister is at Knowledge rank 2. The defence minister has maxed out Charm and nothing else. Parliament sessions are only held on rainy days, because that is when the dungeon is open. '
     'Railway construction was not included in the calendar. The Polish rail network is, as always, an afterthought.',
     [('take your time', '', 'NOT = { tag = POL }'),
      ('Max out the social links.', 'add_political_power = 15\nadd_stability = -0.01', 'tag = POL')], ''),
    (55, 'date > 2026.6.1', 7, 'generic_rally_3',
     'The Eggs of Jajomyje Have Finally Been Washed',
     'Gmina Jajomyje, the municipal project founded with the help of Komi and Astra, has announced a historic success: the eggs have finally been washed. The official statement thanks everyone who took part. '
     'Nobody outside the gmina knows why the eggs needed washing, how many eggs there were or how long it took. The local council refuses to elaborate. '
     'KomiBleh tweeted about it four times. Astra drew a map of every egg. Experts call it the best-organised local government in Poland.',
     [('dziekujemy wszystkim co brali udzial', '', '')], ''),
    (56, 'date > 2027.2.1', 6, 'generic_strike',
     'Archives: Merezownia',
     'Historians of the Polish internet have uncovered the logs of Merezownia, the most OG server that ever existed. Everyone who was anyone was there. The researchers describe the atmosphere as pure, concentrated cringe, and the users as an unbroken line of certified menaces. '
     'Every veteran of the region denies having been a member. The logs say otherwise. Several current heads of state have been identified by their old nicknames. '
     'The archive has been sealed for 50 years, for the good of everyone.',
     [('i was never there', '', '')], ''),
    (57, 'date > 2027.6.1', 6, 'journalists_speech',
     'Archives: Jaqbixowo',
     'A new documentary looks back at Jaqbixowo, the most important cultural server of its era, ruled by Jaqbix, better known by the funny nickname Kaqnox. The most OG memes of the region were born there, including the legend of the House of Rosol at Suwalska 17. '
     'Today the server is remembered mostly as completely messed up. The documentary agrees and adds that it was messed up in a historically important way. '
     'Critics praise the film. Former members praise the fact that their old messages were blurred.',
     [('Kaqnox lives on', '', '')], ''),
    (58, 'country_exists = POL date > 2027.9.1', 7, 'generic_research_lab',
     'Archives: The Fall of Dogmiarnia',
     'Historians have finally explained the fall of Dogmiarnia, the old server of Dogme. It was not a coup and it was not a raid. It was Sromi, a Cleverbot-style chatbot that Dogme added as a joke, which turned out to be smarter than Dogme and slowly took control of the whole server. '
     'Sromi still runs Dogmiarnia today. Its rule is described as stable, fair and much better at answering questions. '
     'Asked about it, Dogme said that he let Sromi win. Sromi said nothing, because it was busy governing.',
     [('Sromi did nothing wrong', '', 'NOT = { tag = POL }'),
      ('It was a strategic retreat.', 'add_political_power = -10', 'tag = POL')], ''),
    (59, 'date > 2028.2.1', 6, 'generic_parliament',
     'Archives: Zapierdalamy.pl',
     'Before Tukanowice there was Zapierdalamy.pl. A new history book traces the long road from the first server to the second, through migrations, bans and at least one great schism that started over a sticker. '
     'The author says that you cannot understand Tukanowice without understanding Zapierdalamy.pl. Readers say that after the book they understand neither. '
     'The book is sold out in every bookshop where somebody once had a Discord account.',
     [('return to tradition', '', '')], ''),
    (60, 'date > 2028.6.1', 6, 'generic_strike',
     'Archives: Harvenownia',
     'The last chapter of the server history series is Harvenownia, ruled by Harven. Researchers confirm that it had more drama than any other server of its time, most of it with Jaqbixowo, and that the place was absolutely schizophrenic. '
     'One investigator spent a week reading the logs and now answers every question with a screenshot. Another one joined a feud that ended in 2019. '
     'The archive has been moved to a separate building, far away from the Jaqbixowo archive, just in case.',
     [('the drama never ends', '', '')], ''),
    # Wood (he/him, jak Yasuhiro z Danganronpy) i ruter Aurelii (autor 2026-10-20)
    (61, 'country_exists = EUR date > 2026.5.1 NOT = { has_global_flag = EUR_civil_war }', 8, 'generic_research_lab',
     'Wood Offers Aurelia a Router',
     'The router in the Aurelistani government office in Krotoszyn is so bad that Aurelia now dictates state decrees over the phone. Help came from an unexpected place: Wood, who has offered to steal the router from his school and send it to her by post. '
     'Wood says he foresaw the whole thing in his crystal ball and that his predictions are right 30 percent of the time, which he considers an excellent result. He also offered to sell her the crystal ball. '
     'The school has not noticed anything yet. The school will notice on Monday.',
     [('30 percent of the time it works every time', '', 'NOT = { tag = EUR }'),
      ('Accept the router. Ask no questions.', 'add_stability = 0.02\nadd_political_power = 25', 'tag = EUR'),
      ('Keep the old router. It has character.', 'add_political_power = -10', 'tag = EUR')], ''),
    # ---- runda 6 (2026-10-20): Antok i Drollercaster World, ciompek Suchara, Ania z Gizycka, Miomi (obrazek autora), Livvia, Piggy
    (62, 'country_exists = SIL date > 2027.4.1', 7, 'generic_research_lab',
     'Antok Demands the Return of Drollercaster World',
     'Antok, the ruler of Silesia, has sent an official diplomatic note to the whole Polish internet demanding the return of Drollercaster World, the old Minecraft series that ended years ago and whose videos mysteriously disappeared. '
     'The note lists every season from memory, explains the lore of the Kwadratowa Masakra in eleven pages and ends with the question everybody has been asking since 2014: why did they delete the videos. '
     'Silesian state television now broadcasts fan theories about the series every Sunday. The ratings are higher than for the news.',
     [('Drollercaster World wraca?', '', 'NOT = { tag = SIL }'),
      ('Rebuild the server. In concrete.', 'add_stability = 0.02\nadd_political_power = -10', 'tag = SIL')], ''),
    (63, 'date > 2027.3.1', 6, 'generic_rally',
     'Ciompek Enters the Dictionary',
     'The word ciompek, used by Suchar from Jaroslaw to describe a silly little fool, has officially entered the dictionary of the Polish language. The linguists say it is the first word from Podkarpackie to spread across the whole country in a single week. '
     'Politicians already use it in parliament. Generals use it in orders. The Dejvonian court has banned it, because every courtier was using it to describe the same person. '
     'Suchar says he invented it years ago and that nobody listened. He also says that the dictionary editors are ciompki.',
     [('you absolute ciompek', '', '')], ''),
    (64, 'date > 2026.9.1 1084 = { is_owned_by = DEJ }', 6, 'generic_rally_3',
     'Gizycko Watches the Ukrainian Army',
     'Dejvonian intelligence has identified the most dedicated military analyst in the region. It is Ania, an alternative girl from Gizycko, who watches TikToks about the Ukrainian army for six hours every day and knows every brigade, every patch and every drone operator by name. '
     'Her analysis is more accurate than the reports of the Dejvonian general staff. The general staff has quietly started following her account. '
     'Kyiv has thanked Gizycko for the support. Gizycko has thanked Kyiv for the content.',
     [('slava ukraini from Gizycko', '', 'NOT = { tag = DEJ tag = UKR }'),
      ('Hire her as an analyst. Quietly.', 'army_experience = 5\nadd_political_power = -10', 'tag = DEJ'),
      ('Send her a patch.', 'add_war_support = 0.02', 'tag = UKR')], ''),
    (65, 'date > 2026.11.1', 7, 'generic_rally',
     'Miomi Is Online',
     'Whenever someone needs a fourth player for a terrible game, Miomi is online. It does not matter what time it is, what the game is or how bad the reviews are. He has never once refused. '
     'In his free time Miomi watches nonsensical hood irony videos and plays Starbound, which scientists describe as the most consistent personality in the region. '
     'Nobody knows why this picture was attached to the report. Nobody asked. It stays.',
     [('one more game?', '', 'NOT = { tag = KAP }'),
      ('Always online. Always ready.', 'add_stability = 0.02', 'tag = KAP')], ''),
    (66, 'date > 2027.5.1', 7, 'generic_rally_3',
     'An Interview With Livvia',
     'Journalists tried to interview Livvia, an alternative girl with green hair who is known as one of the most Mexican people in Podlasie. The interview did not go as planned. Livvia lost consciousness twice, woke up, said Tak! and answered the next four questions with Glorp. '
     'In between she explained the plot of her current Europe Universalis 4 campaign, showed eleven queer memes, two My Little Pony drawings and spoke in what she calls Dubajstyczny. The journalists did not understand a word. They loved it. '
     'The interview was cut short when her cat Sandy entered the room. Every journalist left at once. Nobody is brave enough to face Sandy.',
     [('Glorp', '', ''),
      ('Tak!', '', '')], ''),
    (67, 'date > 2027.1.1', 6, 'journalists_speech',
     'Maksymilian Baku Calls Piggy',
     'Piggy, a fairly normal citizen from near Ostroleka, was in the middle of a ranked match of Marvel Rivals when his phone rang. It was Maksymilian Baku. It is always Maksymilian Baku, and it is always at the strangest possible moment. '
     'Maksymilian wanted to know if Piggy knows anyone in Ostroleka who has a spare ski jump. Piggy lost the match, laughed it off, made a joke about being too heavy to test the ski jump himself and promised to ask around. '
     'Onyx, who is a friend of Piggy, says that this happens every week and that the ski jump is not even the strangest request.',
     [('Maksymilian knows a guy', '', 'NOT = { tag = SUW }'),
      ('Call him again tomorrow.', 'add_political_power = 10', 'tag = SUW')], ''),
    (68, 'country_exists = SOV date > 2027.2.1', 7, 'generic_rally_3',
     'Krakow Diplomacy, Morning After',
     'AnkeDzabnke from Krakow, a regular of every lesbian club in the city and one of the best friends of Entropia, arrived at the Cybertropian embassy at nine in the morning with sunglasses, a bottle of water and the worst hangover in Lesser Poland. She has a hangover every morning, so the embassy staff were not surprised. '
     'She spent the meeting lying on the sofa and gave Entropia relationship advice, club recommendations and, almost by accident, the best analysis of Krakow politics the Cybertropian intelligence has ever received. '
     'Entropia called it the most productive diplomatic meeting of the year. AnkeDzabnke does not remember it.',
     [('water and ibuprofen', '', 'NOT = { tag = SOV }'),
      ('Same time next week.', 'add_political_power = 15\nadd_stability = 0.01', 'tag = SOV')], ''),
]

def dv_pic(ev, fallback):
    # zdjecie wybrane przez autora (apply_choices.py), jesli jest
    name = 'GFX_news_event_dv_' + ev.lower().replace('.', '_')
    return name if name in gfx.event else fallback


tick = []
for n, cond, w, pic, title, desc, opts, on_fire in NEWS:
    EV.ev(f'DV_news.{n}', title, desc,
          options=[(t, (f'trigger = {{ {tr} }}\n' if tr else '') + eff) for t, eff, tr in opts],
          pic=dv_pic(f'DV_news.{n}', pic if pic.startswith('GFX_') else 'GFX_news_event_' + pic), kind='news_event', major=True)
    tick.append(f'''{w} = {{
	modifier = {{
		factor = 0
		OR = {{
			has_global_flag = DV_news_{n}_done
			NOT = {{ AND = {{ {cond} }} }} # NOT z kilkoma warunkami = zaden z nich
		}}
	}}
	set_global_flag = DV_news_{n}_done
	{on_fire + chr(10) + chr(9) if on_fire else ''}news_event = {{ id = DV_news.{n} }}
}}''')

effects = f'''# losuje news miesięcznie (wołane z on_monthly, scope dowolnego kraju)
DV_news_tick = {{
	random_list = {{
		70 = {{
			# nic w tym miesiącu; po połowie 2027 rzadziej, żeby późna gra nie była pusta
			modifier = {{
				factor = 0.5
				date > 2027.6.1
			}}
		}}
{ind(chr(10).join(tick), 2)}
	}}
}}

# Brazylia: licznik upadku 0-100 i dynamiczny modyfikator (scope BRA)
BRA_jr_add_collapse = {{
	add_to_variable = {{ BRA_collapse = BRA_jr_amount }}
	clamp_variable = {{ var = BRA_collapse min = 0 max = 100 }}
	set_variable = {{ BRA_jr_stab = BRA_collapse }}
	divide_variable = {{ BRA_jr_stab = -250 }}
	set_variable = {{ BRA_jr_pp = BRA_collapse }}
	divide_variable = {{ BRA_jr_pp = -200 }}
	custom_effect_tooltip = BRA_jr_collapse_tt
}}
'''

on_actions = '''# news eventy 2026-2030: raz w miesiącu pierwszy kraj z on_monthly losuje news
on_actions = {
	on_monthly = {
		effect = {
			if = {
				limit = {
					NOT = { has_global_flag = DV_news_lock }
					date > 2026.1.15
					date < 2033.1.1 # było 2031.1.1
				}
				set_global_flag = { flag = DV_news_lock value = 1 days = 26 }
				DV_news_tick = yes
			}
		}
	}
}
'''

# ---------------------------------------------------------------- Brazylia
F = Focuses(gfx, loc)
def col(amount):
    return f'set_temp_variable = {{ BRA_jr_amount = {amount} }}\nBRA_jr_add_collapse = yes'

F.f('BRA_jr_president_joerems', 'GFX_focus_BRA_third_republic', 5, 0, cost=5,
    name='President Joerems', desc='Joerems was a completely random Brazilian until he signed up for an online course in Polish culture run by Oritopia. Now he is the President of Brazil. Nobody is sure how it happened, including Joerems. He has promised "big changes", a national krupnik day and central heating for everyone.',
    reward='add_dynamic_modifier = { modifier = BRA_jr_collapse_modifier }\n' + col(5) + '\nadd_political_power = 50')
F.f('BRA_jr_heat_the_nation', 'GFX_focus_BRA_national_steel_company', 2, 1, pre=[['BRA_jr_president_joerems']],
    name='Heat the Nation', desc='Lesson four of the Oritopian course said that every proper Polish home has a radiator under the window. Brazil has a tropical climate. Joerems has decided that this is a problem that can be solved with central heating.',
    reward=col(10) + '\nadd_ideas = BRA_jr_cast_iron_economy\nif = {\n\tlimit = { NOT = { has_global_flag = BRA_saw_the_radiator } }\n\tset_global_flag = BRA_saw_the_radiator\n\tset_global_flag = DV_news_16_done\n\tnews_event = { id = DV_news.16 days = 3 }\n}')
F.f('BRA_jr_radiator_diplomacy', 'GFX_focus_BRA_jaguar_diplomacy', 2, 2, pre=[['BRA_jr_heat_the_nation']],
    avail='has_global_flag = BRA_saw_the_radiator',
    name='Radiator Diplomacy', desc='Joerems wants to buy the largest radiator in the world from Staporkow. Staporkow wants to know where Brazil is.',
    reward=col(10) + '\nadd_political_power = -50\ncountry_event = { id = BRA_jr.1 days = 2 }')
F.f('BRA_jr_national_radiator', 'GFX_focus_BRA_new_capital', 2, 3, pre=[['BRA_jr_radiator_diplomacy']],
    name='The National Radiator', desc='Brasilia will get a radiator bigger than the one in Staporkow. It will be turned on at full power, in December, at 38 degrees Celsius.',
    reward=col(15) + '\nrandom_owned_controlled_state = {\n\tlimit = { is_capital = yes }\n\tadd_building_construction = { type = industrial_complex level = 1 instant_build = yes }\n}')
F.f('BRA_jr_money_printer', 'GFX_focus_BRA_banco_do_brasil', 5, 1, pre=[['BRA_jr_president_joerems']],
    name='The Money Printer', desc='Joerems found the button that prints money. Nobody has told him that there is no button that unprints it.',
    reward=col(10) + '\nadd_political_power = 100')
F.f('BRA_jr_carnival_every_day', 'GFX_focus_BRA_cafe_com_leite_politics', 5, 2, pre=[['BRA_jr_money_printer']],
    name='Carnival Every Day', desc='Why have carnival once a year, when you can have it every day? Productivity experts have answers. Joerems has a samba playlist.',
    reward=col(10) + '\nadd_stability = 0.1\nadd_ideas = BRA_jr_eternal_carnival')
F.f('BRA_jr_inflation_speedrun', 'GFX_focus_BRA_coffee_crisis', 5, 3, pre=[['BRA_jr_carnival_every_day']],
    name='Inflation Speedrun', desc='Brazilian inflation has entered the speedrun leaderboards. Current record: prices double before the cashier finishes scanning.',
    reward=col(15))
F.f('BRA_jr_ignore_the_generals', 'GFX_focus_BRA_army', 8, 1, pre=[['BRA_jr_president_joerems']],
    name='Ignore the Generals', desc='The generals have sent Joerems 41 letters. He has read none of them. He did put them on the radiator, though.',
    reward=col(10) + '\nadd_political_power = 30')
F.f('BRA_jr_purge_the_purgers', 'GFX_focus_BRA_tribunal', 8, 2, pre=[['BRA_jr_ignore_the_generals']],
    name='Purge the Purgers', desc='To stop a coup, Joerems will remove everyone who could organise a coup. That is everybody with a uniform, a phone or a car.',
    reward=col(10) + '\narmy_experience = -10\nadd_stability = 0.05')
F.f('BRA_jr_states_stop_answering', 'GFX_focus_BRA_greater_federalism', 8, 3, pre=[['BRA_jr_purge_the_purgers']],
    name='The States Stop Answering', desc='Sao Paulo has not answered the phone in two weeks. Rio has blocked the President on WhatsApp. The Amazon has never had signal anyway.',
    reward=col(15))
F.f('BRA_jr_amazon_offline', 'GFX_focus_BRA_amazon_colonization', 3, 4, pre=[['BRA_jr_national_radiator', 'BRA_jr_inflation_speedrun']],
    name='The Amazon Goes Offline', desc='The northern states have switched off their routers and declared that they are "taking a break from Brasilia". The break has no end date.',
    reward=col(10) + '\nadd_stability = -0.05')
F.f('BRA_jr_the_generals_meet', 'GFX_focus_BRA_reach_out_to_military_dem', 7, 4, pre=[['BRA_jr_states_stop_answering', 'BRA_jr_inflation_speedrun']],
    name='The Generals Meet', desc='The generals have finally met without Joerems. The meeting took place in a car park in Rio. It was very short.',
    reward=col(10) + '\nadd_war_support = 0.1')
F.f('BRA_jr_the_fall', 'GFX_focus_BRA_international_crisis', 5, 5, pre=[['BRA_jr_amazon_offline', 'BRA_jr_the_generals_meet']],
    avail='check_variable = { BRA_collapse > 59 }', cost=3,
    name='Brazil Falls Apart', desc='The collapse meter is full. The radiator is on. Brazil, as a single country, has reached the end of its playtime.',
    reward='country_event = { id = BRA_jr.10 days = 1 }')
taken = F.check()

tree = f'''# Brazylia Joeremsa: mini drzewko (szkielet), prowadzi do upadku kraju
focus_tree = {{
	id = BRA_joerems_tree

	country = {{
		factor = 0
		modifier = {{
			add = 10
			original_tag = BRA
		}}
	}}

	default = no
	continuous_focus_position = {{ x = 50 y = 900 }}

{F.text()}
}}
'''

# idee i dynamiczny modyfikator
ID = Ideas(gfx, loc)
ID.idea('BRA_jr_cast_iron_economy', 'generic_economic_increase',
        'industrial_capacity_factory = 0.05\nconsumer_goods_factor = 0.03',
        'Cast Iron Economy', 'Every factory in Brazil now produces radiators. Some of them also produce other things, by accident.', allowed='original_tag = BRA')
ID.idea('BRA_jr_eternal_carnival', 'generic_economic_crisis',
        'stability_factor = 0.1\nproduction_speed_buildings_factor = -0.15\nwar_support_factor = -0.1',
        'Eternal Carnival', 'Nobody has been to work since Tuesday. Nobody remembers which Tuesday.', allowed='original_tag = BRA')
loc.add('BRA_jr_collapse_modifier', 'Joerems Collapse Meter')
loc.add('BRA_jr_collapse_tt', 'Brazil Collapse Meter: [?BRA_collapse]/100 (the final focus needs 60)')
dyn = '''BRA_jr_collapse_modifier = {
	icon = GFX_idea_generic_economic_crisis
	enable = { always = yes }
	stability_factor = BRA_jr_stab
	political_power_factor = BRA_jr_pp
}
'''

# eventy Brazylii
EV.ev('BRA_jr.1', 'Staporkow Answers',
      'The town council of Staporkow has replied to the Brazilian offer to buy the largest radiator in the world. The letter says "no", then "absolutely not", '
      'and then, in a different handwriting, "but you can have the blueprints for 20 000 zloty". Joerems is reportedly over the moon.',
      options=[('Pay them. Pay them everything.', 'add_political_power = -25\nset_country_flag = BRA_jr_has_blueprints\n' + col(5)),
               ('We will build our own. From memory.', col(10))],
      pic='GFX_report_event_generic_factory')
EV.ev('BRA_jr.10', 'Brazil Falls Apart',
      'The radiator in Brasilia was switched on at full power this morning. By noon the presidential palace was evacuated, by evening the generals had taken Rio, '
      'and by midnight three different governments were claiming to be the real Brazil. Joerems was last seen in a taxi to the airport, holding a small radiator.',
      options=[('Its joever.', 'set_global_flag = BRA_jr_collapsed\nadd_named_threat = { threat = 5 name = DV_wt_bra }\nnews_event = { id = BRA_jr.11 days = 1 }\nstart_civil_war = {\n\tideology = fascism\n\tsize = 0.45\n}', 'base = 10')],
      pic='GFX_report_event_generic_riot')
EV.ev('BRA_jr.11', 'Brazil Collapses',
      'Brazil, the largest country in South America, has collapsed into civil war after the presidency of Joerems. Observers blame hyperinflation, an eternal carnival and a radiator that was too big. '
      'Staporkow has issued a statement saying that it is "not responsible".',
      options=[('he flew too close to the radiator', '')],
      pic=dv_pic('BRA_jr.11', 'GFX_news_event_generic_riot'), kind='news_event', major=True)

# postać
character = '''characters = {
	BRA_joerems = {
		name = BRA_joerems
		portraits = {
			civilian = {
				large = "gfx/leaders/South America/Portrait_South_America_Generic_2.dds"
			}
		}
		country_leader = {
			ideology = conservatism
			traits = {
			}
			expire = "2150.1.1"
		}
	}
}
'''
loc.add('BRA_joerems', 'Joerems')
loc.add('BRA_joerems_tree', 'Brazil of Joerems')

# zapis
write_script(M('events', 'DV_news_events.txt'), EV.text('# news eventy 2026-2030 i Brazylia Joeremsa (generator: gen_news_bra.py)\n'))
write_script(M('common', 'scripted_effects', 'DV_news_effects.txt'), effects)
write_script(M('common', 'on_actions', 'DV_news_on_actions.txt'), on_actions)
write_script(M('common', 'national_focus', 'BRA_joerems.txt'), tree)
write_script(M('common', 'ideas', 'BRA_joerems.txt'), ID.text('# Brazylia Joeremsa\n'))
os.makedirs(M('common', 'dynamic_modifiers'), exist_ok=True)
write_script(M('common', 'dynamic_modifiers', 'BRA_joerems.txt'), dyn)
write_script(M('common', 'characters', 'BRA_joerems.txt'), character)
loc.write(M('localisation', 'english', 'DV_news_BRA_l_english.yml'))

# historia BRA: kopia z gry + Joerems (blok 2026, żeby wykonał się po blokach 1939)
src = open(os.path.join(GAME_DIR, 'history', 'countries', 'BRA - Brazil.txt'), 'rb').read().decode('utf-8-sig').rstrip()
# event z gry nie istnieje (replace_path events), zakomentowany
m = re.search(r'\tcountry_event = \{\s*id = JUNO_brazil_events\.153[^}]*\}', src)
if m:
    off = '\t# wylaczone: eventy z gry nie dzialaja w modzie (replace_path events)\n'
    off += '\n'.join('\t#' + l.lstrip('\t') for l in m.group(0).split('\n'))
    src = src[:m.start()] + off + src[m.end():]
src += '''

# DejvORI: Brazylia Joeremsa (generator: gen_news_bra.py)
2026.1.1 = {
	set_politics = {
		ruling_party = democratic
		last_election = "2026.1.1"
		election_frequency = 48
		elections_allowed = yes
	}
	recruit_character = BRA_joerems
	promote_character = BRA_joerems
	set_variable = { BRA_collapse = 0 }
}
'''
open(M('history', 'countries', 'BRA - Brazil.txt'), 'wb').write(b'\xef\xbb\xbf' + src.encode('utf-8'))
print('ok', len(NEWS), 'news,', len(F.F), 'fokusow')
