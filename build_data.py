# Trip data -> docs/data.json + docs/img/*.jpg (resized, re-encoded, no EXIF/GPS)
import json, os, math
from PIL import Image, ImageOps
try:
    import pillow_heif; pillow_heif.register_heif_opener()
except ImportError: pass
from proj import P, gc, K

TH=json.load(open('thumbs.json'))            # candidate photos (no faces or Luke only), in time order
photos={p['uuid']:p for p in json.load(open('photos.json'))}
C=json.load(open('coords.json'))
RT=json.load(open('routes.json')); A={k:tuple(v) for k,v in RT['anchors'].items()}; R=RT['routes']
os.makedirs('docs/img',exist_ok=True)
def ll(k): return tuple(C[k]) if k in C else A[k]
def pt(lat,lon): return list(P(lat,lon))

def img(i, cap, en):
    t=TH[i]; p=photos[t['uuid']]; u=t['uuid'][:8]
    ders=[x for x in (p.get('path_derivatives') or []) if os.path.exists(x)]
    src=max(ders,key=os.path.getsize)
    big_f,sm_f=f'docs/img/{u}.jpg',f'docs/img/{u}_s.jpg'
    if not (os.path.exists(big_f) and os.path.exists(sm_f)):
        im=ImageOps.exif_transpose(Image.open(src)).convert('RGB')
        big=im.copy(); big.thumbnail((1280,1280)); big.save(big_f,'JPEG',quality=72,optimize=True,progressive=True)
        sm=im.copy(); sm.thumbnail((420,420)); sm.save(sm_f,'JPEG',quality=70,optimize=True)
    w,h=Image.open(big_f).size
    return {'id':u,'t':t['date'][11:16],'cap':cap,'en':en,'w':w,'h':h,'v':bool(p['ismovie'])}

# ---------------- days ----------------
DAYS=[
 # seg, date, dow, title, en, summary zh, summary en
 (0,'9/2','TUE · 週二','台北 → 舊金山 → 芝加哥 → Albany','Taipei → San Francisco → Chicago → Albany',
  '一天之內轉兩次機：舊金山、芝加哥，深夜落地紐約州首府 Albany。','Two connections in one day, San Francisco and Chicago, and a late-night landing in Albany, the capital of New York State.'),
 (0,'9/3','WED · 週三','喬治湖、展望山、Saratoga Springs','Lake George, Prospect Mountain, Saratoga Springs',
  '往北開到 Adirondack 山區邊上的喬治湖，上山看湖，回程經過 Saratoga Springs。','North to Lake George at the edge of the Adirondacks, up a mountain for the view, and back by way of Saratoga Springs.'),
 (0,'9/4','THU · 週四','紐約州議會大廈、帝國州廣場、划獨木舟','The State Capitol, Empire State Plaza, and a kayak',
  '上午參觀州議會大廈，再上 42 樓的觀景台看 Hudson 河；下午到湖上划獨木舟。','A morning inside the State Capitol and a look at the Hudson from the 42nd floor; an afternoon on the water in a kayak.'),
 (0,'9/5','FRI · 週五','Thacher 州立公園、Schuyler 宅邸、USS Slater','Thacher Park, Schuyler Mansion, USS Slater',
  '走懸崖下的 Indian Ladder 步道，再看兩處歷史現場：獨立戰爭時代的宅邸，和二戰的護航驅逐艦。','The Indian Ladder Trail under the cliffs, then two pieces of history: a Revolutionary-era mansion and a World War II destroyer escort.'),
 (0,'9/6','SAT · 週六','Troy 老城與 Emma Willard School','Old Troy and Emma Willard School',
  '週六早上的 Troy：紀念碑廣場的市集、老銀行樓上的音樂廳、Hudson 河邊，然後是山坡上的石造校園。','Saturday morning in Troy: the market at Monument Square, the old bank with a concert hall upstairs, the Hudson riverfront, and a stone campus on the hill.'),
 (0,'9/7','SUN · 週日','Mohawk 河、Latham','The Mohawk River and Latham',
  '上午在 Rexford 的高處看 Mohawk 河；下午在 Latham 一間教室上課。','The Mohawk River from the bluffs at Rexford in the morning; a class in Latham in the afternoon.'),
 (1,'9/8','MON · 週一','開車到波士頓','The drive to Boston',
  '沿 I-90 往東開大約 250 公里，下午到 Brookline，傍晚到 Malden 的華夏文化協會。','About 250 kilometers east on I-90 to Brookline, then to the Chinese Culture Connection in Malden in the evening.'),
 (1,'9/9','TUE · 週二','哈佛天文物理中心、MIT','Harvard CfA and MIT',
  '上午在哈佛的天文物理中心，搭紅線地鐵到 Kendall，下午走 MIT 校園。','The Center for Astrophysics at Harvard in the morning, the Red Line to Kendall, and an afternoon walk across MIT.'),
 (1,'9/10','WED · 週三','Burlington、Malden','Burlington and Malden',
  '上午在 Burlington 的書店，下午到晚上都在 Malden。','A bookstore in Burlington in the morning, then the afternoon and evening in Malden.'),
 (2,'9/11','THU · 週四','波士頓 → 洛杉磯','Boston → Los Angeles',
  '清早從 Logan 機場飛洛杉磯，中午落地，往東開到山腳下的小鎮 Sierra Madre。','An early flight from Logan to Los Angeles, then east to Sierra Madre, a small town at the foot of the mountains.'),
 (2,'9/12','FRI · 週五','Sierra Madre 小鎮、洛杉磯郡植物園','Sierra Madre and the LA County Arboretum',
  '早上在小鎮散步，中午逛植物園，晚上在 Pasadena 吃飯。','A morning walk in town, the arboretum at midday, and dinner in Pasadena.'),
 (2,'9/13','SAT · 週六','Pasadena、好萊塢、太平洋海岸公路','Pasadena, Hollywood, and the Pacific Coast Highway',
  '從 Pasadena 開到好萊塢，再沿 Sunset 大道到海邊，從 405 公路繞回來。','From Pasadena to Hollywood, along Sunset Boulevard to the ocean, and back by way of the 405.'),
 (3,'9/14','SUN · 週日','往南到橘郡：Huntington、Newport、Laguna 海灘','South to Orange County: Huntington, Newport, and Laguna',
  '搬到 Huntington Beach，下午一路沿海往南，在 Laguna 山上看日落。','A move to Huntington Beach, then down the coast all afternoon, ending with the sunset above Laguna.'),
 (3,'9/15','MON · 週一','華人文化中心、UC Irvine、Bolsa Chica 濕地','A Chinese cultural center, UC Irvine, and Bolsa Chica',
  '下午去爾灣的南海岸中華文化中心和 UC Irvine，傍晚在 Bolsa Chica 濕地看夕陽。','A Chinese cultural center and UC Irvine in the afternoon, and the sunset at the Bolsa Chica wetlands.'),
 (3,'9/16','TUE · 週二','Fountain Valley 的三所學校','Three schools in Fountain Valley',
  '早上連看了 Fountain Valley 的高中、初中、小學各一所，再到 Huntington Central Park。','A morning round of three Fountain Valley schools, high school, middle school, and elementary, then Huntington Central Park.'),
 (4,'9/17','WED · 週三','洛杉磯 → 舊金山 → 台北','Los Angeles → San Francisco → Taipei',
  '天剛亮往洛杉磯機場，在舊金山轉機回台灣，隔天 9/18 晚上到家。','To LAX at first light, a connection in San Francisco, and home to Taiwan on the evening of 9/18.'),
]

# ---------------- stops ----------------
# day, id, time, zh, sub, coord key or (lat,lon) or None, [(thumb idx, zh, en)], note zh, note en
S=[
 (0,'tpe','08:48–12:50','桃園機場第二航廈','Taoyuan Airport T2',None,[(1,'登機門外的聯合航空','A United jet at the gate'),(2,'飛機上看書','Reading on the plane')],
  '從第二航廈出發，搭聯合航空飛舊金山。','Out of Terminal 2 on a United flight to San Francisco.'),
 (0,'sfo','07:57','舊金山國際機場','San Francisco International (SFO)',(37.6152,-122.3900),[(0,'在登機門邊充電、打字','Charging up and typing at the gate')],
  '飛了十一個多小時，在舊金山落地，還是 9 月 2 日的早上。在這裡轉機往芝加哥。','More than eleven hours in the air and still the morning of September 2. A connection here for Chicago.'),
 (0,'ord','17:14','芝加哥 O\'Hare 機場','Chicago O\'Hare (ORD)',(41.9786,-87.9048),[],
  '傍晚在芝加哥第一航廈再轉一次機，往東飛 Albany。','One more connection in the late afternoon at Terminal 1, then east to Albany.'),
 (0,'alb','21:58–22:37','Albany 國際機場','Albany International (ALB)',(42.7483,-73.8017),[(3,'第一晚的房間','The room on the first night')],
  '晚上十點落地。從台北算起，路上將近三十小時。','Wheels down at 10 p.m., almost thirty hours after leaving Taipei.'),
 (1,'lakegeorge','11:17–11:54','喬治湖','Lake George',(43.4220,-73.7120),[(4,'Lake George 海灘的建築','The Lake George Beach building'),(6,'湖邊碼頭','On the dock'),(10,'湖畔步道','The lakeside walk'),(14,'沙灘和遊船碼頭','The beach and the boat pier')],
  'Adirondack 山區南端的長湖，湖邊有沙灘、碼頭和觀光遊船。','A long lake at the southern edge of the Adirondacks, with a beach, docks, and sightseeing steamboats.'),
 (1,'prospect','12:54–13:02','展望山山頂','Prospect Mountain summit','prospect',[(18,'從山頂看喬治湖','Lake George from the summit'),(19,'山頂自拍','A selfie at the top'),(25,'投幣望遠鏡旁','By the coin-operated viewer'),(23,'山頂的萬壽菊','Marigolds at the summit')],
  '開車上 Prospect Mountain 的紀念公路，從山頂往下看整個喬治湖。','Up the Prospect Mountain Veterans Memorial Highway for a view down the whole lake.'),
 (1,'congress','15:34–15:46','Saratoga Springs 國會公園','Congress Park, Saratoga Springs','congress',[(28,'國會公園的池塘','The pond in Congress Park'),(31,'Historic Congress Park 牌子','The Historic Congress Park sign'),(34,'Broadway 上的街鐘','The street clock on Broadway')],
  '以溫泉和賽馬出名的小城，公園裡有池塘和噴泉，旁邊就是 Broadway 大街。','A town known for its springs and horse racing. The park has a pond and fountain, with Broadway right next to it.'),
 (1,'ccc1','19:30','華人社區中心（Latham）','Chinese Community Center, Latham','ccc_latham',[(37,'11 Avis Drive 的招牌','The sign at 11 Avis Drive')],
  '晚上到 Latham 的華人社區中心（美國紐約首府華社）。','In the evening, the Chinese Community Center of the Capital District in Latham.'),
 (2,'esp','09:33–09:36','帝國州廣場','Empire State Plaza','esp',[(43,'廣場上的四棟塔樓','The four towers on the plaza'),(47,'「蛋」表演廳','The Egg')],
  '州政府的大廣場，長長的水池兩側是辦公大樓，一端是 Corning Tower，另一端是州議會大廈。','The state government plaza: a long reflecting pool flanked by office towers, with the Corning Tower at one end and the Capitol at the other.'),
 (2,'capitol','09:44–11:19','紐約州議會大廈','New York State Capitol','capitol_in',[(58,'議會大廈西側','The west side of the Capitol'),(61,'州教育廳大樓的柱廊','The colonnade of the State Education Building'),(67,'大廈裡的長廊','A long corridor inside'),(72,'參議院議場','The Senate Chamber'),(75,'在參議院議場','In the Senate Chamber'),(85,'眾議院議場','The Assembly Chamber'),(90,'西大階梯的天窗','The skylight over the Great Western Staircase'),(102,'彩繪天花板','A painted ceiling'),(111,'石造樓梯','A stone staircase')],
  '十九世紀蓋了三十多年才完成的議會大廈。跟著導覽看了參議院、眾議院議場和雕滿石刻的西大階梯。','A Capitol that took more than thirty years to build in the nineteenth century. The tour covered the Senate and Assembly chambers and the carved Great Western Staircase.'),
 (2,'tower','11:32–11:49','Corning Tower 42 樓觀景台','Corning Tower Observation Deck','tower',[(120,'從 42 樓往下看 Albany 和 Hudson 河','Albany and the Hudson from the 42nd floor'),(118,'在觀景台窗邊','At the observation deck window'),(129,'回到地面，議會大廈東側','Back on the ground: the east side of the Capitol')],
  '免費開放的觀景台，Albany 市區和 Hudson 河一覽無遺。','A free observation deck with all of Albany and the Hudson below.'),
 (2,'kayak','14:37–16:00','Rensselaer Lake 划獨木舟','Kayaking on Rensselaer Lake','kayak',[(136,'岸邊的獨木舟','Kayaks on the shore'),(135,'下水前','Before setting out'),(153,'湖面','Out on the lake'),(167,'划進樹蔭下的水道','Into a shaded channel'),(170,'穿著救生衣','In a life jacket')],
  'Albany 西邊的 Six Mile Waterworks 公園。從湖面一路划到樹蔭下的小水道，還從高速公路的橋下鑽過去。','Six Mile Waterworks Park on the west side of Albany. Across the lake, into a narrow channel under the trees, and even under a highway bridge.'),
 (3,'thacher','09:51–10:55','Thacher 州立公園 Indian Ladder 步道','Thacher State Park, Indian Ladder Trail','thacher',[(176,'懸崖邊看出去的 Hudson 河谷','The Hudson Valley from the escarpment'),(178,'觀景台','At the overlook'),(184,'懸崖下的步道','The trail under the cliff'),(198,'石灰岩壁','Limestone walls'),(203,'木棧道','The boardwalk'),(214,'岩壁下的蜘蛛','A spider under the ledge')],
  'Helderberg 斷崖上的州立公園。Indian Ladder 步道沿著石灰岩壁底下走，岩壁裡有化石和小瀑布。','A state park on the Helderberg Escarpment. The Indian Ladder Trail runs along the base of limestone cliffs full of fossils and small waterfalls.'),
 (3,'schuyler','12:19–13:48','Schuyler 宅邸','Schuyler Mansion','schuyler',[(220,'宅邸外觀','The mansion'),(221,'大廳','The front hall'),(222,'客廳裡的大鍵琴','A harpsichord in the parlor'),(228,'餐廳','The dining room'),(245,'宅邸裡','Inside the mansion')],
  '獨立戰爭時期 Philip Schuyler 將軍的家，Alexander Hamilton 就是在這裡結婚的。','The home of General Philip Schuyler during the Revolutionary War, where Alexander Hamilton was married.'),
 (3,'slater','13:59–15:12','USS Slater 驅逐護航艦','USS Slater','slater',[(247,'停在 Hudson 河上的 USS Slater','USS Slater on the Hudson'),(254,'水兵的鋪位','Crew bunks'),(265,'艙內的辦公室','An office below deck'),(261,'在甲板上','On deck'),(283,'深水炸彈架','Depth charge racks'),(290,'艦旁留影','Beside the ship')],
  '二戰時護送運輸船隊的驅逐護航艦，現在是船艦博物館，艙房、廚房、砲位都還在。','A World War II destroyer escort that guarded Atlantic convoys, now a museum ship with its bunks, galley, and gun mounts intact.'),
 (4,'troysq','09:10–09:13','Troy 紀念碑廣場','Monument Square, Troy','troy_sq',[(297,'廣場上的週六市集','The Saturday market on the square'),(296,'藝術中心','The Arts Center')],
  '週六早上的農夫市集。Troy 自稱「山姆大叔的家鄉」。','The Saturday farmers market. Troy calls itself the home of Uncle Sam.'),
 (4,'music','09:38','Troy 儲蓄銀行音樂廳','Troy Savings Bank Music Hall','troy_music',[(298,'音樂廳外觀','The Music Hall')],
  '1875 年蓋的銀行大樓，樓上是以音響效果出名的音樂廳。','An 1875 bank building with a concert hall upstairs, known for its acoustics.'),
 (4,'troyriver','09:53','Hudson 河邊','The Hudson riverfront, Troy','troy_river',[(301,'河邊步道','On the riverwalk')],
  '走到河邊，對岸就是 Green Island。','Down to the river, with Green Island across the water.'),
 (4,'emma','10:58–11:31','Emma Willard School','Emma Willard School','emma',[(304,'主樓前的紅色椅子','Red chairs in front of the main hall'),(307,'拱廊下','Under the arcade'),(311,'校園','The campus'),(323,'大廳','The great hall'),(326,'表演藝術中心','The performing arts center'),(333,'自然標本室','A natural history room')],
  '1814 年創立的女子寄宿學校，灰色石造的哥德式校舍。','A girls\' boarding school founded in 1814, with gray stone Gothic buildings.'),
 (5,'rexford','10:23–10:44','Rexford 的 Mohawk 河','The Mohawk River at Rexford','rexford',[(349,'河上的水力發電廠','The hydroelectric plant on the river'),(352,'水力發電廠的說明牌','The hydroelectric plant sign'),(354,'Rexford 大橋和遊艇碼頭','The Rexford bridge and marina'),(357,'河邊高處','On the bluff')],
  '從河岸高處看 Mohawk 河、水壩和 Rexford 大橋。','The Mohawk River, the dam, and the Rexford bridge from the bluff.'),
 (5,'bare','12:04','Clifton Park','Clifton Park','bare',[(361,'午餐的果昔店','A smoothie shop for lunch')],
  '中午在 Clifton Park 吃果昔碗。','A smoothie bowl for lunch in Clifton Park.'),
 (5,'class','13:29–14:10','Latham 的教室','A classroom in Latham','ccc_class',[(362,'上課中','Teaching'),(364,'教室一角','A corner of the classroom')],
  '下午在 Latham 一間教室上課。','A class in Latham in the afternoon.'),
 (5,'ccc2','16:19','華人社區中心（Latham）','Chinese Community Center, Latham','ccc_latham',[(365,'華人社區中心','The Chinese Community Center')],
  '再到華人社區中心一趟。','Another stop at the Chinese Community Center.'),
 (6,'egb','11:45','East Greenbush','East Greenbush','egb',[(367,'出發往波士頓','Setting off for Boston')],
  '過了 Hudson 河往東，上 I-90。','Across the Hudson and east onto I-90.'),
 (6,'brookline','14:29','Brookline','Brookline','brookline',[],
  '下午到 Brookline。在波士頓這幾天住在這一帶（不標位置）。','Brookline in the afternoon, the base for the Boston days (location not marked).'),
 (6,'malden1','17:57–18:30','華夏文化協會（Malden）','Chinese Culture Connection, Malden','malden1',[(369,'Malden 街頭','A street in Malden'),(370,'「華夏文化協會」字幅','The Chinese Culture Connection scroll')],
  '傍晚到 Malden 市中心，華夏文化協會在這裡。','Malden Center in the evening, home of the Chinese Culture Connection.'),
 (7,'cfa','10:21–10:37','哈佛-史密森天文物理中心','Center for Astrophysics | Harvard & Smithsonian','cfa',[(385,'CfA 的牌子','The CfA sign'),(395,'研討會的歡迎牌','A welcome board for a conference'),(398,'Phillips 講堂前','In front of the Phillips Auditorium building'),(384,'附近的白色尖塔','A white steeple nearby')],
  'Garden Street 60 號。那幾天這裡在開宇宙磁場與宇宙射線的研討會。','60 Garden Street. That week it was hosting a conference on magnetic fields and cosmic rays.'),
 (7,'kendall','11:30–11:40','Kendall/MIT 站','Kendall/MIT Station','kendall',[(402,'紅線地鐵進站','A Red Line train pulling in'),(403,'Kendall 站出口','The Kendall station entrance'),(404,'站旁的玻璃大樓','Glass towers by the station')],
  '從哈佛廣場搭紅線地鐵三站到 Kendall。','Three stops on the Red Line from Harvard Square to Kendall.'),
 (7,'mit','11:43–12:15','MIT 校園','MIT campus','mit',[(406,'Calder 的紅色雕塑','Calder\'s red sculpture'),(412,'大圓頂前的草坪','The lawn below the Great Dome'),(418,'麻省大道 77 號','77 Massachusetts Avenue'),(422,'「無限長廊」','The Infinite Corridor'),(423,'航太系走廊','The AeroAstro hallway'),(408,'Green Building','The Green Building')],
  '從東側的 Green Building 走到 Killian Court 的大圓頂，再從麻省大道 77 號的正門進去走「無限長廊」。','From the Green Building on the east side to the Great Dome over Killian Court, then in through 77 Massachusetts Avenue and down the Infinite Corridor.'),
 (7,'sloan','12:28–12:43','MIT Sloan 管理學院','MIT Sloan School of Management','sloan',[(438,'Tang Center 的石刻','The Tang Center inscription'),(441,'Sloan 的大門','The Sloan entrance'),(442,'Kendall 一帶的新大樓','New buildings around Kendall')],
  '最後走到 Sloan 管理學院。','Last stop on campus: the Sloan School of Management.'),
 (8,'bn','09:47–10:10','Burlington','Burlington','bn',[(480,'Burlington 的市界石碑','The Burlington town marker'),(481,'Barnes & Noble 書店','Barnes & Noble'),(487,'童書區','The children\'s section')],
  '上午在 Barnes & Noble 逛書店。','A morning at Barnes & Noble.'),
 (8,'malden2','13:47–18:17','Malden 市中心','Malden Center','malden2',[(488,'Pleasant Street 6 號','6 Pleasant Street'),(491,'Malden 市徽前自拍','A selfie with the Malden city seal'),(492,'華夏文化協會的志工招募海報','A Chinese Culture Connection volunteer poster'),(493,'協會辦公室','The association office'),(495,'晚餐','Dinner')],
  '下午到晚上都在 Malden，最後在附近的餐廳吃晚餐。','The afternoon and evening in Malden, ending with dinner nearby.'),
 (9,'bos','05:44–05:55','波士頓 Logan 機場','Boston Logan (BOS)','bos',[(497,'清晨出門','An early start'),(498,'B 航廈報到大廳','The Terminal B check-in hall'),(500,'登機門','The gate area'),(501,'在雲上','Above the clouds')],
  '清晨五點出門，從 B 航廈飛洛杉磯，橫越整個美國大約六個小時。','Out the door at 5 a.m. and a flight from Terminal B to Los Angeles, about six hours across the country.'),
 (9,'lax','11:12–11:39','洛杉磯國際機場','Los Angeles International (LAX)','lax',[(502,'LAX 停機坪','The LAX apron'),(504,'接機處','Passenger pickup')],
  '中午落地，手機時區從 −4 跳到 −7。','A midday landing, and the phone clock jumps from UTC−4 to UTC−7.'),
 (9,'sm','12:56','Sierra Madre','Sierra Madre','sm_center',[(508,'到了住的地方','Settled in')],
  '聖蓋博山腳下的小鎮。在洛杉磯這幾天住在這裡（不標位置）。','A small town at the foot of the San Gabriel Mountains, the base for the Los Angeles days (location not marked).'),
 (10,'smtown','07:43–08:24','Sierra Madre 小鎮散步','A morning walk in Sierra Madre','sm_town',[(524,'Sierra Madre Playhouse','The Sierra Madre Playhouse'),(527,'白色尖頂教堂','A white-steepled church'),(516,'棕櫚樹','Palm trees'),(522,'小鎮的學校','A school in town'),(530,'墨西哥小吃店','A taco shop')],
  '早上沿著 Sierra Madre 大道走，有老劇院、教堂和小店。','Along Sierra Madre Boulevard in the morning: an old playhouse, churches, and small shops.'),
 (10,'arbor','11:28–13:27','洛杉磯郡植物園','LA County Arboretum','arbor',[(534,'植物園的地圖','The arboretum map'),(541,'仙人掌','Cactus'),(542,'竹林','A bamboo grove'),(546,'睡蓮池','The lily pond'),(548,'小瀑布','A small waterfall'),(555,'孔雀','A peacock')],
  '在 Arcadia，佔地五十多公頃，園裡的孔雀到處走。','In Arcadia, more than fifty hectares, with peacocks wandering everywhere.'),
 (10,'dinner','19:30–20:26','Pasadena 晚餐','Dinner in Pasadena','pasadena_dinner',[(561,'餐廳外','Outside the restaurant'),(562,'晚餐','Dinner')],
  '晚上在 Pasadena 東邊吃飯。','Dinner on the east side of Pasadena.'),
 (11,'pasadena','12:09–13:44','Pasadena','Pasadena','pas_wf',[(566,'超市裡的南瓜','Pumpkins at the market'),(569,'疙瘩南瓜','Knucklehead pumpkins'),(573,'Pasadena City College','Pasadena City College')],
  '九月中，超市已經擺滿秋天的南瓜。','By mid-September the market was already full of fall pumpkins.'),
 (11,'hollywood','14:31–15:54','好萊塢','Hollywood','hwood',[(580,'The Wilcox','The Wilcox'),(587,'好萊塢標誌','The Hollywood Sign'),(590,'好萊塢大道','Hollywood Boulevard'),(591,'杜比劇院','The Dolby Theatre'),(592,'Enigma Coffee','Enigma Coffee')],
  '開進好萊塢，從巷子裡看到山上的 HOLLYWOOD 字樣，再到星光大道和杜比劇院。','Into Hollywood: the sign on the hill from a side street, then the Walk of Fame and the Dolby Theatre.'),
 (11,'pch','16:03–17:16','太平洋海岸公路','Pacific Coast Highway','pch',[(595,'海邊的懸崖','Cliffs along the coast'),(596,'405 公路','The 405')],
  '沿 Sunset 大道開到海邊，上太平洋海岸公路，再從 405 公路翻過山回來。','Sunset Boulevard to the ocean, a stretch of the Pacific Coast Highway, and back over the hills on the 405.'),
 (11,'myvegan','17:44–17:54','Pasadena 的蔬食餐廳','A vegan restaurant in Pasadena','myvegan',[(599,'My Vegan','My Vegan')],
  '晚餐吃蔬食。','A vegan dinner.'),
 (12,'kersting','11:12','Sierra Madre Kersting Court','Kersting Court, Sierra Madre','kersting',[(604,'稻草人節的海報','A poster for the Scarecrow Festival')],
  '離開 Sierra Madre 前，在小鎮中心看到秋天稻草人節的海報。','Before leaving Sierra Madre, a poster for the fall Scarecrow Festival in the town center.'),
 (12,'hbpier','14:09–14:15','Huntington Beach 海灘','Huntington Beach','pacific',[(619,'Pacific City','Pacific City'),(620,'海灘和棕櫚樹','The beach and palms'),(621,'海邊','By the ocean')],
  '中午到 Huntington Beach。在橘郡這幾天住在這一帶（不標位置）。號稱「衝浪城」。','Huntington Beach at midday, the base for the Orange County days (location not marked). It calls itself Surf City.'),
 (12,'npier','16:04–16:22','Newport 碼頭','Newport Pier','npier',[(623,'街角的地球雕塑','A globe sculpture on the corner'),(624,'海灘','The beach'),(626,'碼頭上','On the pier'),(629,'碼頭上留影','On the pier')],
  'Newport Beach 的木造長碼頭。','The long wooden pier at Newport Beach.'),
 (12,'balboa','16:45–16:54','Newport 港','Newport Harbor','balboa',[(630,'遊艇港','The marina'),(633,'港務服務處','Marina services'),(637,'港灣裡的小沙灘','A small beach in the harbor')],
  '港灣這一側很平靜，停滿遊艇。','The calm harbor side, lined with boats.'),
 (12,'crystal','18:05–18:10','Crystal Cove 州立公園','Crystal Cove State Park','crystal',[(645,'海岸步道看出去','From the bluff trail'),(646,'傍晚的海邊','The coast in the evening')],
  '沿一號公路往南，在海岸峭壁上看傍晚的海。','South on Highway 1 to watch the evening sea from the bluffs.'),
 (12,'laguna','18:22','Laguna Beach','Laguna Beach','laguna',[(650,'Main Beach 的救生員塔','The lifeguard tower at Main Beach')],
  '藝術家小鎮的主海灘。','The main beach of an artists\' town.'),
 (12,'topworld','18:27–18:38','Laguna 山頂看日落','Sunset above Laguna','topworld',[(658,'山頂步道','The hilltop trail'),(659,'遠方的海','The ocean in the distance'),(662,'Carolyn Wood Knoll','Carolyn Wood Knoll')],
  '開上山到 Aliso and Wood Canyons 荒野公園的步道口，看太陽沉進雲裡。','Up the hill to a trailhead of Aliso and Wood Canyons Wilderness Park to watch the sun go down into the clouds.'),
 (12,'fv','19:35','Fountain Valley 晚餐','Dinner in Fountain Valley','fv665',[(665,'餐廳','The restaurant')],
  '晚上在 Fountain Valley 吃飯。','Dinner in Fountain Valley.'),
 (13,'gg','13:35–13:41','Garden Grove','Garden Grove','scccc',[(675,'中式門樓前','In front of a Chinese gate')],
  '下午先到 Garden Grove。','Garden Grove first in the afternoon.'),
 (13,'ics','16:14–16:23','南海岸中華文化中心','South Coast Chinese Cultural Center','ics',[(677,'南海岸中華文化中心／爾灣中文學校','South Coast Chinese Cultural Center and Irvine Chinese School'),(680,'中心外觀','The center')],
  '1976 年成立的爾灣中文學校就在這裡。','Home of the Irvine Chinese School, founded in 1976.'),
 (13,'uci','16:49–17:20','UC Irvine','UC Irvine','uci',[(681,'校園','The campus'),(682,'工學院','The School of Engineering'),(683,'大樓入口','A building entrance')],
  '加州大學爾灣分校的工學院。','The engineering school at the University of California, Irvine.'),
 (13,'bolsa','18:22–19:05','Bolsa Chica 生態保護區','Bolsa Chica Ecological Reserve','bolsa',[(686,'保護區入口','The reserve entrance'),(687,'濕地','The wetlands'),(691,'木棧橋','The boardwalk'),(690,'夕陽','Sunset'),(695,'太陽下山','The sun going down')],
  '海邊的鹹水濕地，走在木棧橋上看太陽下山。','Saltwater wetlands by the sea, with the sunset from the boardwalk.'),
 (13,'tptea','20:04–20:50','爾灣的台灣茶飲店','A Taiwanese tea shop in Irvine','tptea',[(698,'TP TEA','TP TEA'),(697,'杯蓋','The cup lid')],
  '晚上在爾灣喝台灣來的手搖飲。','A Taiwanese tea in Irvine at night.'),
 (14,'fvhs','08:06–08:35','Fountain Valley 高中','Fountain Valley High School','fvhs',[(699,'學校門口','At the school entrance'),(700,'黃色校車','A yellow school bus')],
  '早上八點，學生正在進校門。','Eight in the morning, with students arriving.'),
 (14,'fulton','08:48','Fulton 初中','Fulton Middle School','fulton',[(704,'學校門口','At the school entrance')],
  '接著是附近的初中。','Next, a middle school nearby.'),
 (14,'courreges','08:55–09:00','Courreges 小學','Courreges Elementary School','courreges',[(706,'學校前','In front of the school')],
  '再到旁邊的小學。','Then the elementary school next door.'),
 (14,'hcp','09:07','Huntington Central Park','Huntington Central Park','hcp',[(708,'公園','The park'),(709,'公園的樹','Trees in the park')],
  '橘郡最大的市立公園之一。','One of the largest city parks in Orange County.'),
 (15,'lb','06:44','往機場的路上','On the way to the airport','lb',[(722,'天剛亮的高速公路','The freeway at first light')],
  '天剛亮就上高速公路往洛杉磯機場。','On the freeway to LAX as the sky got light.'),
 (15,'lax2','07:40','洛杉磯國際機場','Los Angeles International (LAX)','lax',[],
  '從第七航廈搭聯合航空飛舊金山。','A United flight from Terminal 7 to San Francisco.'),
 (15,'sfo2','11:51–14:15','舊金山國際機場','San Francisco International (SFO)',(37.6152,-122.3900),[(723,'要飛回台灣的飛機','The plane home to Taiwan'),(724,'機上看書','Reading on board'),(725,'準備回家','Ready to go home')],
  '在國際航廈轉機，下午兩點登機回台灣。','A connection in the International Terminal and boarding at 2 p.m. for Taiwan.'),
]

AIR={'TPE':(25.0797,121.2342),'SFO':(37.6152,-122.3900),'ORD':(41.9786,-87.9048),'ALB':(42.7483,-73.8017),'BOS':(42.3656,-71.0096),'LAX':(33.9425,-118.4081)}
def flight(a,b): pts,km=gc(AIR[a],AIR[b],48); return pts,round(km)

# legs: day, after(stop id or 'start'), mode, coords(latlon list) , zh, en, km
L=[]
def car(day,after,key,i0,i1,zh,en):
    r=R[key]; c=r['coords']
    # split by leg index using cumulative distance proportion is fiddly; use nearest coord to waypoint
    L.append((day,after,'car',c if i0 is None else None,zh,en,r['km'] if i0 is None else sum(r['legs'][i0:i1]),key,i0,i1))
def straight(day,after,mode,pts,zh,en):
    km=sum(math.dist(P(*a),P(*b)) for a,b in zip(pts,pts[1:]))/K
    L.append((day,after,mode,pts,zh,en,round(km,1),None,None,None))
def fl(day,after,a,b,zh,en):
    pts,km=flight(a,b); L.append((day,after,'flight' if a!='TPE' and b!='TPE' else 'intl',pts,zh,en,km,None,None,None))

fl(0,'tpe','TPE','SFO','聯合航空 桃園 → 舊金山','United, Taipei → San Francisco')
fl(0,'sfo','SFO','ORD','舊金山 → 芝加哥','San Francisco → Chicago')
fl(0,'ord','ORD','ALB','芝加哥 → Albany','Chicago → Albany')
car(1,'start','alb_lg',None,None,'Albany 一帶 → 喬治湖','Albany area → Lake George')
car(1,'lakegeorge','d2',0,1,'喬治湖 → 展望山','Lake George → Prospect Mountain')
car(1,'prospect','d2',1,2,'展望山 → Saratoga Springs','Prospect Mountain → Saratoga Springs')
car(1,'congress','d2',2,3,'Saratoga Springs → Latham','Saratoga Springs → Latham')
straight(2,'esp','walk',[ll('esp'),ll('capitol_ext'),ll('capitol_in')],'廣場 → 議會大廈','Plaza → Capitol')
straight(2,'capitol','walk',[ll('capitol_in'),ll('tower')],'議會大廈 → Corning Tower','Capitol → Corning Tower')
car(2,'tower','d3k',None,None,'市中心 → Rensselaer Lake','Downtown → Rensselaer Lake')
car(3,'thacher','d4a',0,1,'Thacher 公園 → Schuyler 宅邸','Thacher Park → Schuyler Mansion')
car(3,'schuyler','d4a',1,2,'Schuyler 宅邸 → USS Slater','Schuyler Mansion → USS Slater')
straight(4,'troysq','walk',[ll('troy_sq'),ll('troy_music')],'廣場 → 音樂廳','Square → Music Hall')
straight(4,'music','walk',[ll('troy_music'),ll('troy_river')],'音樂廳 → 河邊','Music Hall → riverfront')
car(4,'troyriver','d5',None,None,'河邊 → Emma Willard School','Riverfront → Emma Willard School')
car(5,'rexford','d6',0,1,'Rexford → Clifton Park','Rexford → Clifton Park')
car(5,'bare','d6',1,2,'Clifton Park → Latham','Clifton Park → Latham')
car(5,'class','d6',2,3,'教室 → 華人社區中心','Classroom → Community Center')
car(6,'egb','d7',None,None,'I-90 東行，Albany → Brookline','East on I-90, Albany → Brookline')
car(6,'brookline','d7b',None,None,'Brookline → Malden','Brookline → Malden')
HSQ=(42.3734,-71.1189);CEN=(42.3654,-71.1037);KEN=(42.3625,-71.0862)
straight(7,'cfa','walk',[ll('cfa'),(42.3790,-71.1235),HSQ],'CfA → 哈佛廣場','CfA → Harvard Square')
straight(7,'cfa','subway',[HSQ,(42.3700,-71.1130),CEN,(42.3640,-71.0960),KEN],'紅線地鐵 哈佛 → Kendall/MIT','Red Line, Harvard → Kendall/MIT')
straight(7,'kendall','walk',[ll('kendall'),ll('mit')],'Kendall → MIT 主校區','Kendall → main campus')
straight(7,'mit','walk',[ll('mit'),ll('sloan')],'主校區 → Sloan','Main campus → Sloan')
car(8,'bn','d9',None,None,'Burlington → Malden','Burlington → Malden')
fl(9,'bos','BOS','LAX','波士頓 → 洛杉磯','Boston → Los Angeles')
car(9,'lax','d10',None,None,'LAX → Sierra Madre','LAX → Sierra Madre')
car(10,'smtown','d11',0,1,'Sierra Madre → 植物園','Sierra Madre → Arboretum')
car(10,'arbor','d11',1,2,'植物園 → Pasadena','Arboretum → Pasadena')
car(11,'pasadena','d12',0,3,'Pasadena → 好萊塢','Pasadena → Hollywood')
car(11,'hollywood','d12',3,4,'Sunset 大道 → 海邊','Sunset Boulevard to the ocean')
car(11,'pch','d12',4,5,'405 公路 → Pasadena','The 405 → Pasadena')
car(12,'kersting','d13',0,1,'Sierra Madre → Huntington Beach','Sierra Madre → Huntington Beach')
car(12,'hbpier','d13',1,2,'Huntington → Newport','Huntington → Newport')
car(12,'npier','d13',2,3,'碼頭 → 港灣','Pier → harbor')
car(12,'balboa','d13',3,4,'一號公路往南','South on Highway 1')
car(12,'crystal','d13',4,5,'Crystal Cove → Laguna','Crystal Cove → Laguna')
car(12,'laguna','d13',5,6,'上山','Up the hill')
car(12,'topworld','d13',6,7,'Laguna → Fountain Valley','Laguna → Fountain Valley')
car(13,'gg','d14',0,1,'Garden Grove → 爾灣','Garden Grove → Irvine')
car(13,'ics','d14',1,2,'→ UC Irvine','To UC Irvine')
car(13,'uci','d14',2,3,'UC Irvine → Bolsa Chica','UC Irvine → Bolsa Chica')
car(13,'bolsa','d14',3,4,'Bolsa Chica → 爾灣','Bolsa Chica → Irvine')
car(14,'fvhs','d15',0,1,'高中 → 初中','High school → middle school')
car(14,'fulton','d15',1,2,'初中 → 小學','Middle school → elementary')
car(14,'courreges','d15',2,3,'→ Huntington Central Park','To Huntington Central Park')
car(15,'lb','d16',None,None,'405 公路 → LAX','The 405 → LAX')
fl(15,'lax2','LAX','SFO','洛杉磯 → 舊金山','Los Angeles → San Francisco')
fl(15,'sfo2','SFO','TPE','聯合航空 舊金山 → 桃園','United, San Francisco → Taipei')

def split_route(key,i0,i1):
    """cut the OSRM polyline between waypoint i0 and i1 using waypoint nearest-points"""
    r=R[key]; c=r['coords']
    wps=r['wp']
    def near(p,start):
        best=start;bd=1e18
        for j in range(start,len(c)):
            d=(c[j][0]-p[0])**2+(c[j][1]-p[1])**2
            if d<bd: bd,best=d,j
        return best
    idx=[0];
    for w in wps[1:-1]: idx.append(near(w,idx[-1]))
    idx.append(len(c)-1)
    return c[idx[i0]:idx[i1]+1]

out={'days':[],'stops':[],'legs':[],'stats':{}}
SEGC=['Albany','Boston','Los Angeles','Orange County','Home']
for i,(seg,d,dow,t,en,s,sen) in enumerate(DAYS):
    out['days'].append({'seg':seg,'d':d,'dow':dow,'title':t,'en':en,'sum':s,'sumEn':sen})
shown=0
for day,sid,t,zh,sub,key,ph,note,note_en in S:
    if key is None: xy=None
    elif isinstance(key,tuple): xy=pt(*key)
    else: xy=pt(*ll(key))
    photos_=[img(i,c,e) for i,c,e in ph]; shown+=len(photos_)
    out['stops'].append({'day':day,'id':sid,'t':t,'zh':zh,'sub':sub,'xy':xy,'photos':photos_,'note':note,'en':note_en})
ground=0;air=0
for day,after,mode,pts,zh,en,km,key,i0,i1 in L:
    if mode=='car' and pts is None: pts=split_route(key,i0,i1)
    elif mode=='car': pass
    c=[[round(x,1),round(y,1)] for x,y in (P(*p) for p in pts)] if mode!='intl' else []
    if mode=='car' and len(c)>2:
        from shapely.geometry import LineString as _LS
        c=[[round(x,1),round(y,1)] for x,y in _LS(c).simplify(0.25).coords]
    # drop consecutive duplicates
    cc=[];[cc.append(p) for p in c if not cc or p!=cc[-1]]
    out['legs'].append({'day':day,'after':after,'mode':mode,'c':cc,'label':zh,'en':en,'km':round(km,1) if km<100 else round(km)})
    if mode in('flight','intl'): air+=km
    else: ground+=km
out['stats']={'days':16,'ground_km':round(ground),'flight_km':round(air),'total_km':round(ground+air),'photos':1086,'shown':shown}

# overview inset: Pacific from Taiwan to the US (equirectangular, lon shifted to 0..360)
topo=json.load(open('osm/land-50m.json'))
sc,tr=topo['transform']['scale'],topo['transform']['translate']
arcs=[]
for a in topo['arcs']:
    x=y=0;pts=[]
    for dx,dy in a: x+=dx;y+=dy;pts.append((x*sc[0]+tr[0],y*sc[1]+tr[1]))
    arcs.append(pts)
def arc(i): return arcs[i] if i>=0 else arcs[~i][::-1]
def Q(lon,lat):
    if lon<0: lon+=360
    return (round((lon-110)*2.2,1), round((58-lat)*2.6,1))
from shapely.geometry import Polygon, box
segs=[]
clip=box(108,10,300,60)
for g in topo['objects']['land']['geometries']:
    polys=g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']]
    for poly in polys:
        pts=[p for i in poly[0] for p in arc(i)]
        sh=[(lo+360 if lo<0 else lo,la) for lo,la in pts]
        if max(x for x,_ in sh)-min(x for x,_ in sh)>180: continue
        pg=Polygon(sh).buffer(0).intersection(clip).simplify(0.4)
        for g2 in ([pg] if pg.geom_type=='Polygon' else list(getattr(pg,'geoms',[]))):
            if g2.is_empty or g2.geom_type!='Polygon' or g2.area<0.5: continue
            segs.append('M'+'L'.join(f'{Q(*c)[0]},{Q(*c)[1]}' for c in g2.exterior.coords)+'Z')
def arcpts(a,b): return [list(Q(lo,la)) for la,lo in gc(AIR[a],AIR[b],40)[0]]
out['overview']={'land':''.join(segs),'go':arcpts('TPE','SFO'),'back':arcpts('SFO','TPE'),'tpe':Q(121.23,25.08),'us':[Q(-125,49),Q(-66,25)],'vb':[0,0,round((300-110)*2.2),round((58-10)*2.6)]}

# map labels: zh, lat, lon, kind, show when view width <= maxW and >= minW (map units, 10 per km)
LAB=[('紐約州',43.1,-75.6,'big',90000,7000),('麻州',42.25,-72.2,'big',90000,7000),('加州',37.2,-119.6,'big',90000,7000),('伊利諾州',40.2,-89.3,'big',90000,7000),
 ('太平洋',31.0,-122.5,'sea',90000,3000),('大西洋',38.2,-68.5,'sea',90000,3000),
 ('舊金山',37.95,-122.42,'',90000,3000),('芝加哥',42.15,-87.63,'',90000,3000),('Albany',42.40,-73.76,'',90000,3000),('波士頓',42.15,-71.06,'',90000,2600),('洛杉磯',33.75,-118.24,'',90000,3000),
 ('Albany',42.6526,-73.7562,'',2600,150),('Troy',42.7284,-73.6918,'',2600,150),('Saratoga Springs',43.0831,-73.7846,'',2600,150),('Lake George',43.4262,-73.7123,'',2600,150),('Schenectady',42.8142,-73.9396,'',2600,150),
 ('波士頓',42.3601,-71.0589,'',2400,100),('Cambridge',42.3736,-71.1097,'',1500,100),('Brookline',42.3318,-71.1212,'',1500,100),('Malden',42.4251,-71.0662,'',1500,100),('Burlington',42.5048,-71.1956,'',1500,100),('麻薩諸塞灣',42.40,-70.88,'sea',2400,200),
 ('洛杉磯市中心',34.0522,-118.2437,'',2600,120),('Pasadena',34.1478,-118.1445,'',2600,120),('Sierra Madre',34.1617,-118.0528,'',700,60),('好萊塢',34.0983,-118.3267,'',2600,120),('Santa Monica',34.0195,-118.4912,'',2600,120),('Long Beach',33.7701,-118.1937,'',2600,120),
 ('Huntington Beach',33.6595,-117.9988,'',2600,100),('Newport Beach',33.6189,-117.9298,'',2600,100),('爾灣',33.6846,-117.8265,'',2600,100),('Laguna Beach',33.5427,-117.7854,'',2600,100),('Fountain Valley',33.7092,-117.9536,'',900,60),('Garden Grove',33.7743,-117.9380,'',1200,60)]
out['labels']=[[zh,*P(la,lo),kind,mx,mn] for zh,la,lo,kind,mx,mn in LAB]
json.dump(out,open('docs/data.json','w'),ensure_ascii=False,separators=(',',':'))
geo=json.load(open('geo.json'))
json.dump(geo,open('docs/geo.json','w'),separators=(',',':'))
print(out['stats'], os.path.getsize('docs/data.json'), os.path.getsize('docs/geo.json'))
