"""Hand-kept character list + terms -> characters.json, terms.json (run: py -3.11 work/glossary/make_glossary.py)"""
import json,os
H=os.path.dirname(os.path.abspath(__file__)); W='https://en.wikipedia.org/wiki/List_of_Sgt._Frog_characters'
C=[ # jp,en,nick,gender,role,voice,source
('ケロロ','Keroro','Sergeant (軍曹), Uncle/Mister (おじさま, from Mois)','male','Leader, sword','Pompous, silly, cowardly, lovable. "de arimasu" -> occasional crisp soldier phrasing ("sir!", "it is!", "Affirmative!"). Laughs "Gero gero". Calls himself "I" / "yours truly" (我輩).',W),
('タママ','Tamama','Private Tamama, Tama-chan, "Tama" (タマ公)','male','Private 2nd class, fists','Cute, childish, "-desu" sweetness; adores Keroro ("Mr. Sergeant" 軍曹さん); switches to violent jealousy. Laughs "Tama tama".',W),
('ギロロ','Giroro','Corporal (伍長), Red','male','Corporal, guns','Gruff hard-boiled soldier, short sentences, short fuse, sweet on Natsumi. Laughs "Giro giro".',W),
('クルル','Kururu','Sergeant Major (曹長)','male','Sergeant Major, ROM discs','Sly, lazy, sarcastic drawl; "Ku ku ku..." laugh. Never excited.',W),
('ドロロ','Dororo','Lance Corporal (兵長)','male','Lance corporal, ninja knives','Formal samurai/ninja speech ("de gozaru" -> "I am", "indeed", mild archaism, no thee/thou). Gets forgotten; trauma mode.',W),
('モア','Mois','Angol Mois','female','Supports the platoon from the real world','Polite schoolgirl. Verbal tic "っていうか + 四字熟語" -> "Or should I say, <pithy phrase>?". Calls Keroro "Uncle" (おじさま).',W),
('もあ乃','Moano','','female','Mois of the warrior land','As Mois.','game'),('モアーナ','Moana','','female','Mois of the pirate land','As Mois.','game'),('モアンヌ','Moanne','','female','Mois of the knight land','As Mois.','game'),
('夏美','Natsumi','Natsumi Hinata','female','Human girl','Bossy, blunt. "Stupid frog!" (ボケガエル).',W),('冬樹','Fuyuki','Fuyuki Hinata','male','Human boy','Gentle. Calls Keroro "Sergeant".',W),
('アレア','Alea','','female','Demon King general (alea = dice games)','Elegant ojou-sama: "My, my", "I shall".','game'),
('イリンクス','Ilinx','','female','Demon King general (ilinx = vertigo games)','Fiery, cocky, rough big-sister speech.','game'),
('ミミクリ','Mimicry','','female (card text: youngest of three sisters; says "boku")','Demon King general (mimicry = role play)','Playful bratty kid, sing-song.','game'),
('魔王アゴン','King Agon','Agon','unknown; "he"/title as Demon King','Demon King (agon = competition)','Grandiose.','game'),
('魔王ゲムム','King Gemumu','Gemumu','male','Demon King, Keronian','Cold, grand; "I", "fools" (我/キサマ).','game'),
('お雪','Oyuki','','female','Shinobi Village kunoichi (Koyuki counterpart)','Bright, sincere.','game'),('参之丞','Sannojo','','male','Young lord of the warrior land','Easy-going, then dignified.','game'),
('山神','Mountain God','Kawazuhiko (カワヅヒコ)','male','God of the mountain','Crusty old man (わし, じゃ), comic arrogance.','game'),
('Ｃ･フロッグ','Capt. Frog','Captain Frog, Captain','male','Pirate captain','Brash sailor, "ya", swagger.','game'),
('ヴィンター','Vinter','','male','Boy who loves the occult (Fuyuki counterpart)','Curious, excited, kind.','game'),
('モモエル','Momoel','','female','Mermaid princess (Momoka counterpart)','Split personality: shy polite / foul-mouthed delinquent. Keep both.','game'),
('サマー','Summer','','female','Princess (Natsumi counterpart)','Strong, bossy, warm.','game'),('レイン','Rain','','male','Royal knight','Proud, cool, stiff; loyal to the princess.','game'),
('ケルロス','Kerulos','','male','Knight captain','Archaic, solemn "I" (我).','game'),
('ダソヌマソ','Dasonu Maso','','male','Balloon mini-game host','Disco MC, hair puns, "Miaow-so!"',W),
('556','556','Kogoro','male','Space detective','Loud hot-blooded hero.',W),('ラビィ','Lavie','','female',"556's little sister",'Always apologising: "I\'m so sorry! I\'m so sorry!"',W),
('ガルル','Garuru','','male',"Giroro's elder brother, sniper",'Calm soldier.',W),('プルル','Pururu','','female','Nurse, childhood friend','Friendly big sister.',W),
('アリサ','Alisa','Alisa Southerncross','female','Dark-race hunter','Flat, quiet.',W),('ネブラ','Nebula','','male',"Alisa's father (hair band)",'Fatherly, grave.',W),
('ケロル・カペル','Kerol Kapel','','unknown','Cameo (Tales of Vesperia Karol)','Boyish.','game')]
T={'魔王':'Demon King','勇者':'Hero','伝説の勇者':'Legendary Hero','ペコポン':'Pekopon (Earth)','ペコポン人':'Pekoponian','ケロン人':'Keronian','ケロロ小隊':'Keroro Platoon','ケロボール':'Kero Ball','ガンプラ':'Gunpla','ケロカ':'KeroCard','ケロカだいずかん':'KeroCard Album','ケパロウ':'Keparou','神器':'Sacred Treasure','宝珠':'orb','ガーディアン':'Guardian','ガーディアンストーン':'Guardian Stone','わざ/技':'Skill','ひおうぎ/秘奥義':'Mystic Arte','コードネーム':'Code Name','たいれつ':'Formation','さくせん':'Strategy','そうび':'Equip','りょうり':'Cooking','レシピ':'Recipe','しょくざい':'Ingredients','どうぐ':'Items','サポート':'Support','ブレイジングライズ':'Blazing Rise (BR)','きほんこうどう':'Basic Action','ゆうせんこうどう':'Priority Action','こうげき':'Attack','ぼうぎょ':'Defense','すばやさ':'Speed','うんせい':'Luck','ドク':'Poison','マヒ':'Paralysis','セキカ':'Petrify (Stone)','ヨワキ':'Timid','キゼツ':'Stun','戦闘不能':"KO'd",'CC':'CC','ケロ':'kero (money)','さいころ':'dice','ケロモン':'Keromon','ペコポン侵略':'invasion of Pekopon','日向家':'the Hinata House','軍曹':'Sergeant','隊長':'Captain/leader','むしゃ/武者':'samurai','騎士':'knight','海賊':'pirate','忍びの里':'Shinobi Village','さんぞく/山賊':'bandit','おじさま':'Uncle','モンスターずかん':'Monster Book','ガイドブック':'Guidebook','セーブ':'Save','ロード':'Load'}
json.dump([dict(zip(('jp','en','nickname','gender','position','voice','source'),x)) for x in C],open(H+'/characters.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
json.dump(T,open(H+'/terms.json','w',encoding='utf-8'),ensure_ascii=False,indent=1); print(len(C),'characters',len(T),'terms')
