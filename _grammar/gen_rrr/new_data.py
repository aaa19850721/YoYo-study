# -*- coding: utf-8 -*-
"""238/239/240三课的精编课程数据(从xlsx正文+词库构造)。
输出 new_<num>.json: 含 CORE/KEY/ANIMALS/PHRASES/SENTS/FRAMES/SEGS 的JS数组字符串 + LS。
"""
import re, json, os, base64, io
from PIL import Image
import pymupdf

BASE = r"D:\YoYo\YoYo-study\YoYo-study"
GEN = os.path.join(BASE, "_grammar", "gen_rrr")
PDF_DIR = r"D:\YoYo\蒙彼利埃小学\英语\红火箭\红火箭原书PDF\10 Early 3 非虚构（蓝色）"

LESSONS = {
 238: {
  "file": "238_Early 3_46_Look in the Mirror.pdf",
  "LS": "look_in_the_mirror_review_v1",
  "CORE": [
   ("small","/smɔːl/","小的","small mirrors 小镜子"),
   ("things","/θɪŋz/","东西","see things 看东西"),
   ("put","/pʊt/","放","put them into 放进"),
   ("back","/bæk/","后面；回","look back 回头看"),
   ("their","/ðeə/","他们的","their cars 他们的车"),
   ("people","/ˈpiːpl/","人们","in their houses 在人们家里"),
   ("there","/ðeə/","那里；有","there are 有"),
   ("what","/wɒt/","什么","what they look like 他们长什么样"),
  ],
  "KEY": [
   ("mirror","/ˈmɪrə/","镜子","🪞","look in a mirror 照镜子"),
   ("dentist","/ˈdentɪst/","牙医","🦷","mirrors for dentists 牙医用的镜子"),
   ("driver","/ˈdraɪvə/","司机","🚗","drivers look back 司机回头看"),
   ("pet","/pet/","宠物","🐾","some pets 一些宠物"),
   ("cage","/keɪdʒ/","笼子","🪜","a bird in a cage 笼子里的鸟"),
   ("telescope","/ˈtelɪskəʊp/","望远镜","🔭","mirrors in telescopes 望远镜里的镜子"),
   ("teeth","/tiːθ/","牙齿","🦷","look at teeth 看牙齿"),
   ("lake","/leɪk/","湖","🏞️","water in a lake 湖水"),
  ],
  "ANIMALS": [
   ("mirrors","/ˈmɪrəz/","镜子","🪞","镜子"),
   ("cars","/kɑːz/","汽车","🚗","汽车"),
   ("dentists","/ˈdentɪsts/","牙医","🦷","牙医"),
   ("pets","/pets/","宠物","🐾","宠物"),
   ("birds","/bɜːdz/","鸟","🐦","鸟"),
   ("monkeys","/ˈmʌŋkiz/","猴子","🐒","猴子"),
   ("telescopes","/ˈtelɪskəʊps/","望远镜","🔭","望远镜"),
   ("lakes","/leɪks/","湖","🏞️","湖"),
  ],
  "PHRASES": [
   ("look in","照；往里看","People like to look in mirrors in their houses.","🪞"),
   ("look like","看起来像","They can see what they look like in mirrors.","👀"),
   ("look back","回头看","There are mirrors on cars so drivers can look back.","🚗"),
   ("at the back of","在……后面","They can see things at the back of their cars.","🔙"),
   ("look at","看","There are small mirrors for dentists to look at teeth.","🦷"),
  ],
  "SENTS": [
   ("People like to look in mirrors in their houses.","人们喜欢在家里照镜子。","🪞"),
   ("They can see what they look like in mirrors.","他们能在镜子里看到自己长什么样。","👀"),
   ("There are mirrors on cars so drivers can look back.","汽车上有镜子，这样司机可以回头看。","🚗"),
   ("They can see things at the back of their cars.","他们能看到车后面的东西。","🔙"),
   ("There are small mirrors for dentists to look at teeth.","有牙医用来看牙齿的小镜子。","🦷"),
   ("They put them into people's mouths to see their teeth.","他们把镜子放进 people 嘴里看牙齿。","😁"),
   ("Some pets like to look in a mirror.","有些宠物喜欢照镜子。","🐾"),
   ("They see a picture that looks like them.","它们看到一个看起来像自己的影像。","🖼️"),
   ("A mirror can be fun for a bird in a cage.","镜子能给笼子里的鸟带来乐趣。","🐦"),
   ("It can see a bird looking back from the mirror.","它能看到镜子里有一只鸟在看它。","🪞"),
   ("There are mirrors at the zoo for monkeys to play with.","动物园里有镜子给猴子玩。","🐒"),
   ("They can see what they look like in mirrors.","它们能在镜子里看到自己长什么样。","👀"),
   ("There are mirrors in telescopes out in space.","太空中的望远镜里有镜子。","🔭"),
   ("They make things in space look big.","它们让太空中的东西看起来很大。","🌌"),
   ("Sometimes water in a lake is like a big mirror.","有时湖水像一面大镜子。","🏞️"),
  ],
  "SEGS": [
   "People like to look in mirrors in their houses. They can see what they look like in mirrors.",
   "There are mirrors on cars so drivers can look back. They can see things at the back of their cars.",
   "There are small mirrors for dentists to look at teeth. They put them into people's mouths to see their teeth.",
   "Some pets like to look in a mirror. They see a picture that looks like them.",
   "A mirror can be fun for a bird in a cage. It can see a bird looking back from the mirror.",
   "There are mirrors at the zoo for monkeys to play with. They can see what they look like in mirrors.",
   "There are mirrors in telescopes out in space. They make things in space look big.",
   "Sometimes water in a lake is like a big mirror.",
  ],
  "FRAMES": [
   ("People like to look in mirrors in their houses.","look in",["look in","look at","look back"],"照；往里看","Key Words"),
   ("They can see what they look like in mirrors.","like",["like","at","back"],"像","Key Words"),
   ("There are mirrors on cars so drivers can look back.","back",["back","things","their"],"回；后面","Key Words"),
   ("They can see things at the back of their cars.","things",["things","people","mirrors"],"东西","Key Words"),
   ("They put them into people's mouths.","put",["put","see","like"],"放","Key Words"),
   ("There are mirrors on cars.","There",["There","They","Their"],"有","Key Words"),
   ("They can see what they look like.","what",["what","that","which"],"什么","Key Words"),
   ("There are small mirrors for dentists to look at teeth.","dentists",["drivers","dentists","pet"],"牙医","词汇表"),
   ("Some pets like to look in a mirror.","pets",["pets","birds","cars"],"宠物","词汇表"),
   ("There are mirrors in telescopes out in space.","telescopes",["telescopes","mirrors","houses"],"望远镜","词汇表"),
   ("Sometimes water in a lake is like a big mirror.","lake",["lake","cage","mouth"],"湖","词汇表"),
   ("They can see things at the back of their cars.","drivers",["drivers","dentists","monkeys"],"司机","本课新单词"),
   ("A mirror can be fun for a bird in a cage.","cage",["cage","lake","cars"],"笼子","本课新单词"),
   ("There are mirrors on cars so drivers can look back.","cars",["cars","teeth","pets"],"汽车","本课新单词"),
  ],
 },
 239: {
  "file": "239_Early 3_47_Ringing Bells.pdf",
  "LS": "ringing_bells_review_v1",
  "CORE": [
   ("work","/wɜːk/","工作","when to work 什么时候工作"),
   ("find","/faɪnd/","找到","find his cow 找到他的牛"),
   ("people","/ˈpiːpl/","人们","tell people 告诉人们"),
   ("say","/seɪ/","说","bells say 铃说"),
   ("stop","/stɒp/","停","tell people to stop 叫人们停下"),
   ("tell","/tel/","告诉","tell the time 报时"),
   ("when","/wen/","什么时候","when a train is coming 火车来时"),
   ("way","/weɪ/","路","get out of the way 让开"),
  ],
  "KEY": [
   ("bell","/bel/","铃","🔔","bells ring 铃响"),
   ("crossing","/ˈkrɒsɪŋ/","道口","🚂","at a crossing 在道口"),
   ("clock","/klɒk/","钟","🕐","a big clock 大钟"),
   ("town","/taʊn/","城镇","🏘️","in town 在镇上"),
   ("rider","/ˈraɪdə/","骑车人","🚴","the rider 骑车人"),
   ("visitor","/ˈvɪzɪtə/","访客","👥","there are visitors 有访客"),
   ("phone","/fəʊn/","电话","📱","on a phone 在电话上"),
   ("farmer","/ˈfɑːmə/","农民","👨‍🌾","the farmer 农民"),
  ],
  "ANIMALS": [
   ("bells","/belz/","铃","🔔","铃"),
   ("cows","/kaʊz/","牛","🐄","牛"),
   ("cats","/kæts/","猫","🐱","猫"),
   ("birds","/bɜːdz/","鸟","🐦","鸟"),
   ("trains","/treɪnz/","火车","🚂","火车"),
   ("bikes","/baɪks/","自行车","🚲","自行车"),
   ("children","/ˈtʃɪldrən/","孩子们","🧒","孩子们"),
   ("horses","/ˈhɔːsɪz/","马","🐴","马"),
  ],
  "PHRASES": [
   ("at school","在学校","Bells ring at school to tell the time.","🏫"),
   ("tell the time","报时","Bells ring on a big clock in town.","🕐"),
   ("get out of","让开；从……出来","It tells people to get out of the way.","🚲"),
   ("on the way","在路上","get out of the way 让开","🛤️"),
   ("at the door","在门口","A bell rings at the door of a house.","🚪"),
  ],
  "SENTS": [
   ("Bells ring at school to tell the time.","学校的铃响是为了报时。","🔔"),
   ("They ring to tell children when to work or play.","铃响告诉孩子们什么时候学习或玩耍。","🧒"),
   ("Bells ring at a crossing when a train is coming.","火车来时道口的铃会响。","🚂"),
   ("They ring to tell people to stop.","铃响告诉人们停下来。","🛑"),
   ("Bells ring on a big clock in town.","镇上大钟的铃会响。","🕐"),
   ("They ring to tell people the time.","铃响告诉人们时间。","⏰"),
   ("A cat can have a bell on its neck.","猫的脖子上可以有铃。","🐱"),
   ("It rings to tell birds when a cat is coming.","铃响告诉鸟猫来了。","🐦"),
   ("A cow can have a bell on its neck.","牛的脖子上可以有铃。","🐄"),
   ("It rings so the farmer can find his cow.","铃响这样农民能找到他的牛。","👨‍🌾"),
   ("A bike has a bell for the rider to ring.","自行车有铃给骑车人按。","🚲"),
   ("It tells people to get out of the way.","它告诉人们让开。","🚶"),
   ("A bell rings at the door of a house.","房子的门口有铃响。","🚪"),
   ("It rings to say that there are visitors.","铃响表示有访客。","👥"),
   ("A bell rings on a phone, too. Hello!","电话上也有铃。你好！","📱"),
  ],
  "SEGS": [
   "Bells ring at school to tell the time. They ring to tell children when to work or play.",
   "Bells ring at a crossing when a train is coming. They ring to tell people to stop.",
   "Bells ring on a big clock in town. They ring to tell people the time.",
   "A cat can have a bell on its neck. It rings to tell birds when a cat is coming.",
   "A cow can have a bell on its neck. It rings so the farmer can find his cow.",
   "A bike has a bell for the rider to ring. It tells people to get out of the way.",
   "A bell rings at the door of a house. It rings to say that there are visitors.",
   "A bell rings on a phone, too. Hello!",
  ],
  "FRAMES": [
   ("Bells ring at school to tell the time.","ring",["ring","sing","thing"],"响铃","Key Words"),
   ("They ring to tell children when to work or play.","work",["work","word","way"],"工作/学习","Key Words"),
   ("They ring to tell people to stop.","stop",["stop","say","find"],"停","Key Words"),
   ("It tells people to get out of the way.","way",["way","way","day"],"路","Key Words"),
   ("Bells ring at a crossing when a train is coming.","when",["when","what","where"],"什么时候","Key Words"),
   ("They ring to tell people the time.","tell",["tell","say","find"],"告诉","Key Words"),
   ("They ring to tell people to stop.","people",["people","children","visitors"],"人们","Key Words"),
   ("A bike has a bell for the rider to ring.","rider",["rider","farmer","visitor"],"骑车人","词汇表"),
   ("It tells people to get out of the way.","bike",["bike","bell","crossing"],"自行车","词汇表"),
   ("A bell rings at the door of a house.","visitors",["visitors","children","farmers"],"访客","词汇表"),
   ("A cow can have a bell on its neck.","cow",["cow","cat","bird"],"牛","词汇表"),
   ("Bells ring at a crossing when a train is coming.","crossing",["crossing","school","town"],"道口","本课新单词"),
   ("They ring to tell people the time.","clock",["clock","bell","phone"],"钟","本课新单词"),
   ("A bell rings on a phone, too.","phone",["phone","bell","clock"],"电话","本课新单词"),
  ],
 },
 240: {
  "file": "240_Early 3_48_Water from Rain.pdf",
  "LS": "water_from_rain_review_v1",
  "CORE": [
   ("things","/θɪŋz/","东西","makes things grow 让东西生长"),
   ("all","/ɔːl/","全部","all people 所有人"),
   ("people","/ˈpiːpl/","人们","all people 所有人"),
   ("back","/bæk/","回","goes back 回去"),
   ("very","/ˈveri/","非常","very cold rain 很冷的雨"),
   ("down","/daʊn/","向下","comes down 落下"),
   ("need","/niːd/","需要","need water 需要水"),
   ("take","/teɪk/","带走","take water away 把水带走"),
  ],
  "KEY": [
   ("rain","/reɪn/","雨","🌧️","comes from rain 来自雨"),
   ("water","/ˈwɔːtə/","水","💧","need water 需要水"),
   ("clouds","/klaʊdz/","云","☁️","from clouds 从云里"),
   ("puddle","/ˈpʌdl/","水坑","🕳️","makes puddles 形成水坑"),
   ("steam","/stiːm/","蒸汽","♨️","makes steam 产生蒸汽"),
   ("hail","/heɪl/","冰雹","🧊","cold rain makes hail 冷雨形成冰雹"),
   ("snow","/snəʊ/","雪","❄️","snow is made 雪形成"),
   ("river","/ˈrɪvə/","河","🏞️","big rivers 大河"),
  ],
  "ANIMALS": [
   ("rain","/reɪn/","雨","🌧️","雨"),
   ("clouds","/klaʊdz/","云","☁️","云"),
   ("streams","/striːmz/","小溪","🏞️","小溪"),
   ("rivers","/ˈrɪvəz/","河","🌊","河"),
   ("sea","/siː/","海","🌊","海"),
   ("puddles","/ˈpʌdlz/","水坑","🕳️","水坑"),
   ("plants","/plɑːnts/","植物","🌱","植物"),
   ("animals","/ˈænɪmlz/","动物","🐾","动物"),
  ],
  "PHRASES": [
   ("come down","落下","Rain comes down from clouds.","🌧️"),
   ("go down","下沉","It goes down into the ground.","⬇️"),
   ("go into","进入","Some rain goes into lakes.","🏞️"),
   ("take away","带走","The streams take water away.","🌊"),
   ("be made of","由……制成","Hail is made of ice.","🧊"),
   ("be made from","由……制成","Snow is made from very cold rain.","❄️"),
  ],
  "SENTS": [
   ("All people and animals need water.","所有人和动物都需要水。","💧"),
   ("Water is good to drink.","水适合饮用。","🥤"),
   ("Plants need water, too.","植物也需要水。","🌱"),
   ("It makes things grow.","水让万物生长。","🌿"),
   ("All of the water in the world comes from rain.","世界上所有的水都来自雨。","🌍"),
   ("Rain comes down from clouds.","雨从云里落下来。","☁️"),
   ("Where does the water go?","水去了哪里？","❓"),
   ("It goes down into the ground.","它渗到地下。","⬇️"),
   ("Some rain makes puddles.","有些雨水形成水坑。","🕳️"),
   ("Some rain goes into lakes and little streams.","有些雨水流进湖泊和小溪。","🏞️"),
   ("The streams take water away to big rivers.","小溪把水带到大河里。","🌊"),
   ("The rivers take water away to the sea.","大河把水带到海里。","🌊"),
   ("The hot sun makes some water into steam.","炎热的太阳把一些水变成蒸汽。","☀️"),
   ("The steam goes up from the sea.","蒸汽从海面升起。","♨️"),
   ("It makes clouds up in the sky.","它在天空中形成云。","☁️"),
   ("The clouds make rain. The rain comes down.","云形成雨，雨落下来。","🌧️"),
   ("It goes back into the ground.","水又回到地下。","🔄"),
   ("Cold rain makes hail.","冷雨形成冰雹。","🧊"),
   ("Hail is made of ice.","冰雹是冰做的。","🧊"),
   ("Snow is made from very cold rain.","雪是很冷的雨形成的。","❄️"),
   ("People get all of their water from rain.","人们所有的水都来自雨。","💧"),
  ],
  "SEGS": [
   "All people and animals need water. Water is good to drink.",
   "Plants need water, too. It makes things grow. All of the water in the world comes from rain.",
   "Rain comes down from clouds. Where does the water go? It goes down into the ground. Some rain makes puddles.",
   "Some rain goes into lakes and little streams. The streams take water away to big rivers. The rivers take water away to the sea. The hot sun makes some water into steam.",
   "The steam goes up from the sea. It makes clouds up in the sky.",
   "The clouds make rain. The rain comes down. It goes back into the ground.",
   "Cold rain makes hail. Hail is made of ice. Snow is made from very cold rain.",
   "People get all of their water from rain.",
  ],
  "FRAMES": [
   ("All people and animals need water.","need",["need","take","make"],"需要","Key Words"),
   ("Water is good to drink.","good",["good","back","down"],"好的","Key Words"),
   ("All of the water in the world comes from rain.","all",["all","very","some"],"全部","Key Words"),
   ("Where does the water go?","Where",["Where","What","When"],"哪里","Key Words"),
   ("It goes down into the ground.","down",["down","back","away"],"向下","Key Words"),
   ("The rivers take water away to the sea.","take",["take","make","go"],"带走","Key Words"),
   ("Some rain makes puddles.","things",["puddles","things","people"],"东西","Key Words"),
   ("The hot sun makes some water into steam.","very",["very","all","back"],"非常","Key Words"),
   ("Rain comes down from clouds.","clouds",["clouds","rivers","streams"],"云","词汇表"),
   ("Some rain goes into lakes and little streams.","streams",["streams","sea","rain"],"小溪","词汇表"),
   ("The rivers take water away to the sea.","sea",["sea","river","lake"],"海","词汇表"),
   ("Hail is made of ice.","hail",["hail","snow","steam"],"冰雹","本课新单词"),
   ("The hot sun makes some water into steam.","steam",["steam","hail","rain"],"蒸汽","本课新单词"),
   ("Some rain makes puddles.","puddle",["puddle","river","sea"],"水坑","本课新单词"),
  ],
 },
}

def js_arr(items, kind):
    if kind == "core":
        return "[" + ",".join('{w:%s,ipa:%s,cn:%s,use:%s}' % tuple(json.dumps(x, ensure_ascii=False) for x in it) for it in items) + "]"
    if kind == "key":
        return "[" + ",".join('{w:%s,ipa:%s,cn:%s,e:%s,use:%s}' % tuple(json.dumps(x, ensure_ascii=False) for x in it) for it in items) + "]"
    if kind == "animal":
        return "[" + ",".join('{w:%s,ipa:%s,cn:%s,e:%s,cs:%s}' % tuple(json.dumps(x, ensure_ascii=False) for x in it) for it in items) + "]"
    if kind == "phrase":
        return "[" + ",".join('{p:%s,cn:%s,full:%s,e:%s}' % tuple(json.dumps(x, ensure_ascii=False) for x in it) for it in items) + "]"
    if kind == "sent":
        return "[" + ",".join('{en:%s,cn:%s,e:%s}' % tuple(json.dumps(x, ensure_ascii=False) for x in it) for it in items) + "]"
    if kind == "frame":
        return "[" + ",".join('{sent:%s,knock:%s,opts:%s,cn:%s,src:%s}' % (json.dumps(it[0],ensure_ascii=False),json.dumps(it[1],ensure_ascii=False),json.dumps(it[2],ensure_ascii=False),json.dumps(it[3],ensure_ascii=False),json.dumps(it[4],ensure_ascii=False)) for it in items) + "]"

def render_pages(pdf_name):
    """渲染PDF第3-17页(0-indexed 3..17)为jpeg base64宽1000"""
    p = os.path.join(PDF_DIR, pdf_name)
    d = pymupdf.open(p)
    matrix = pymupdf.Matrix(1000 / 437.04, 1000 / 437.04)
    imgs = []
    for i in range(3, 18):
        if i >= len(d):
            break
        pix = d[i].get_pixmap(matrix=matrix)
        im = Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB")
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=82)
        imgs.append("data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode())
    d.close()
    return imgs

for num, L in LESSONS.items():
    d = {
        "CORE": js_arr(L["CORE"], "core"),
        "KEY": js_arr(L["KEY"], "key"),
        "ANIMALS": js_arr(L["ANIMALS"], "animal"),
        "PHRASES": js_arr(L["PHRASES"], "phrase"),
        "SENTS": js_arr(L["SENTS"], "sent"),
        "FRAMES": js_arr(L["FRAMES"], "frame"),
        "SEGS": json.dumps(L["SEGS"], ensure_ascii=False),
        "PAGE_IMGS": json.dumps(render_pages(L["file"]), ensure_ascii=False),
        "LS": L["LS"],
    }
    with open(os.path.join(GEN, "new_%d.json" % num), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)
    print(num, L["file"], "图", len(d["PAGE_IMGS"]) if isinstance(d["PAGE_IMGS"], list) else "?", "写new_%d.json" % num)
