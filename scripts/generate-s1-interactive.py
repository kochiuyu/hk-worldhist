#!/usr/bin/env python3
"""Generate S1 interactive map simulations and SVG diagrams."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAP_DIR = ROOT / "src" / "data" / "simulations"
SIM_DIR = ROOT / "src" / "data" / "s1" / "simulations"
DIAG_DIR = ROOT / "src" / "data" / "s1" / "interactive-diagrams"

MAPS = {
    "afro-eurasia-rivers": json.loads((MAP_DIR / "afro-eurasia-rivers-base-map.json").read_text()),
    "mediterranean-europe": json.loads((MAP_DIR / "mediterranean-europe-base-map.json").read_text()),
    "middle-east-silk-road": json.loads((MAP_DIR / "middle-east-silk-road-base-map.json").read_text()),
    "hong-kong-prd": json.loads((MAP_DIR / "hong-kong-prd-base-map.json").read_text()),
}

COLORS = [
    ("#c45c26", "#fffdf8"),
    ("#0e3d4a", "#fffdf8"),
    ("#7a2e24", "#fffdf8"),
    ("#3d6b4f", "#fffdf8"),
    ("#8a6230", "#fffdf8"),
    ("#3d4f7a", "#fffdf8"),
    ("#6b3d6e", "#fffdf8"),
    ("#2f6f7a", "#fffdf8"),
]


def L(en, hk, cn):
    return {"en": en, "zh-HK": hk, "zh-CN": cn}


def project(lon, lat, box):
    p = box["projection"]
    x = (lon - p["west"]) / (p["east"] - p["west"]) * 960
    y = (p["north"] - lat) / (p["north"] - p["south"]) * 640
    return round(x, 1), round(y, 1)


def box_path(west, south, east, north, box):
    pts = [
        project(west, south, box),
        project(east, south, box),
        project(east, north, box),
        project(west, north, box),
    ]
    d = f"M{pts[0][0]} {pts[0][1]}" + "".join(f"L{x} {y}" for x, y in pts[1:]) + "Z"
    cx = round(sum(p[0] for p in pts) / 4, 1)
    cy = round(sum(p[1] for p in pts) / 4, 1)
    return d, {"x": cx, "y": cy}


def faction(fid, en, hk, cn, i):
    color, ink = COLORS[i % len(COLORS)]
    return {"id": fid, "name": L(en, hk, cn), "color": color, "ink": ink}


def territory(tid, faction_id, boxmap, geo, name, note, annexed=None, capital=None):
    d, label = box_path(*geo, boxmap)
    item = {
        "id": tid,
        "faction": faction_id,
        "name": name,
        "capitalId": capital,
        "annexedYear": annexed,
        "d": d,
        "label": label,
        "labelEn": label,
        "showLabel": True,
        "note": note,
    }
    return item


def capital(cid, faction_id, tid, lon, lat, boxmap, name, note, dx=10, dy=-10):
    x, y = project(lon, lat, boxmap)
    item = {
        "id": cid,
        "faction": faction_id,
        "name": name,
        "x": x,
        "y": y,
        "label": {"dx": dx, "dy": dy},
        "labelEn": {"dx": dx, "dy": dy},
        "note": note,
    }
    if tid:
        item["territoryId"] = tid
    return item


def arrow(aid, a, b, boxmap, label, kind="campaign", bend=18):
    x1, y1 = project(*a, boxmap)
    x2, y2 = project(*b, boxmap)
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2 - bend
    return {
        "id": aid,
        "from": [x1, y1],
        "to": [x2, y2],
        "controlPoint": [round(mx, 1), round(my, 1)],
        "label": label,
        "labelOffset": {"x": 0, "y": -16},
        "labelOffsetEn": {"x": 0, "y": -16},
        "kind": kind,
    }


def phase(pid, year, year_label, step, label, summary, takeaway, ownership, arrows, highlights, figures, fallen=None, note=None):
    item = {
        "id": pid,
        "year": year,
        "yearLabel": year_label,
        "stepLabel": step,
        "fallen": fallen,
        "label": label,
        "summary": summary,
        "keyTakeaway": takeaway,
        "ownership": ownership,
        "arrows": arrows,
        "highlightCapitals": highlights,
        "relatedFigures": figures,
    }
    if note:
        item["balanceNote"] = note
    return item


DISCLAIMER = L(
    "Teaching schematic on a Natural Earth base. Regions show relative extent, not precise ancient borders.",
    "以 Natural Earth 底圖繪成的教學示意。色塊顯示相對範圍，並非精確古界。",
    "以 Natural Earth 底图绘成的教学示意。色块显示相对范围，并非精确古界。",
)


def write_sim(data):
    SIM_DIR.mkdir(parents=True, exist_ok=True)
    path = SIM_DIR / f"{data['id']}.json"
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    print("sim", data["id"])


def write_diag(data):
    DIAG_DIR.mkdir(parents=True, exist_ok=True)
    path = DIAG_DIR / f"{data['id']}.json"
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    print("diag", data["id"])


def node(nid, x, y, w, h, label, note, kind="card", tone="jade", sub=None):
    item = {"id": nid, "kind": kind, "tone": tone, "x": x, "y": y, "w": w, "h": h, "label": label, "note": note}
    if sub:
        item["sublabel"] = sub
    return item


def edge(eid, frm, to, fa="bottom", ta="top", route="straight", style="solid", tone="ink"):
    return {"id": eid, "from": frm, "to": to, "route": route, "style": style, "tone": tone, "fromAnchor": fa, "toAnchor": ta}


def step(sid, label, summary, takeaway, vis_n, hot_n, vis_e, hot_e):
    return {
        "id": sid,
        "label": label,
        "summary": summary,
        "takeaway": takeaway,
        "visibleNodes": vis_n,
        "highlightNodes": hot_n,
        "visibleEdges": vis_e,
        "highlightEdges": hot_e,
    }


def diagram(did, topic, section, title, subtitle, nodes, edges, modes, also=None):
    data = {
        "id": did,
        "grade": "s1",
        "topicId": topic,
        "section": section,
        "viewBox": "0 0 960 560",
        "kicker": L("Interactive diagram", "互動示意", "互动示意"),
        "title": title,
        "subtitle": subtitle,
        "disclaimer": L(
            "Teaching diagram aligned with the S1 lesson. Select a card to read a short note.",
            "配合中一課文的教學示意。點選卡片可閱讀簡短說明。",
            "配合中一课文的教学示意。点选卡片可阅读简短说明。",
        ),
        "nodes": nodes,
        "edges": edges,
        "modes": modes,
    }
    if also:
        data["alsoSections"] = also
    return data


def build_sims():
    afro = MAPS["afro-eurasia-rivers"]
    med = MAPS["mediterranean-europe"]
    silk = MAPS["middle-east-silk-road"]
    hk = MAPS["hong-kong-prd"]

    # 1 Out of Africa and farming spread
    write_sim({
        "id": "stone-age-farming-spread",
        "grade": "s1",
        "topicId": "human-needs",
        "section": "stone-age",
        "baseMapId": "afro-eurasia-rivers",
        "title": L("Out of Africa and the spread of farming", "走出非洲與農耕傳播", "走出非洲与农耕传播"),
        "subtitle": L("Follow mobile foragers, then settled farming villages.", "先看流動採集狩獵，再看定居農耕村落。", "先看流动采集狩猎，再看定居农耕村落。"),
        "schematicDisclaimer": DISCLAIMER,
        "balanceMode": "network",
        "openingLabel": L("Foragers", "採集狩獵", "采集狩猎"),
        "factions": [
            faction("foragers", "Mobile foragers", "流動採集者", "流动采集者", 5),
            faction("farmers", "Farming villages", "農耕村落", "农耕村落", 0),
            faction("unlinked", "Not yet settled", "尚未定居", "尚未定居", 4),
        ],
        "territories": [
            territory("africa", "foragers", afro, (8, 0, 42, 28), L("Africa", "非洲", "非洲"), L("Many early human communities lived in Africa before later dispersals.", "許多早期人類社群先在非洲生活，其後才向外擴散。", "许多早期人类社群先在非洲生活，其后才向外扩散。"), capital="rift"),
            territory("levant", "unlinked", afro, (32, 29, 42, 38), L("Levant", "黎凡特", "黎凡特"), L("Southwest Asia later became a core area of early farming.", "西南亞後來成為早期農耕的核心地區。", "西南亚后来成为早期农耕的核心地区。"), capital="jericho"),
            territory("europe", "unlinked", afro, (-8, 38, 28, 52), L("Europe", "歐洲", "欧洲"), L("Farming later spread into Europe from Southwest Asia.", "農耕其後由西南亞傳入歐洲。", "农耕其后由西南亚传入欧洲。")),
            territory("asia", "unlinked", afro, (70, 20, 122, 42), L("East and South Asia", "東亞與南亞", "东亚与南亚"), L("Farming also developed in other river regions of Asia.", "亞洲其他河谷地區也發展出農耕。", "亚洲其他河谷地区也发展出农耕。")),
        ],
        "capitals": [
            capital("rift", "foragers", "africa", 36.0, 8.0, afro, L("East Africa", "東非", "东非"), L("The lesson treats Africa as the starting region of early human dispersal.", "課文把非洲視為早期人類擴散的起始地區。", "课文把非洲视为早期人类扩散的起始地区。"), 12, -12),
            capital("jericho", "farmers", "levant", 35.4, 31.9, afro, L("Jericho area", "耶利哥一帶", "耶利哥一带"), L("Early farming villages appeared in Southwest Asia around 10000 BCE.", "約公元前10000年，西南亞出現早期農耕村落。", "约公元前10000年，西南亚出现早期农耕村落。"), 12, 16),
        ],
        "phases": [
            phase("p0", -100000, L("Deep prehistory", "遠古史前", "远古史前"), L("Foragers", "採集狩獵", "采集狩猎"),
                  L("Mobile Old Stone Age life", "舊石器流動生活", "旧石器流动生活"),
                  L("People made chipped tools, used fire, hunted and gathered, and often moved with the seasons.", "人們製作打製石器、用火、捕獵採集，並常隨季節遷徙。", "人们制作打制石器、用火、捕猎采集，并常随季节迁徙。"),
                  L("Without writing, archaeology is the main evidence for this long period.", "當時沒有文字，考古是認識這段漫長時期的主要證據。", "当时没有文字，考古是认识这段漫长时期的主要证据。"),
                  {"africa": "foragers", "levant": "foragers", "europe": "foragers", "asia": "foragers"},
                  [arrow("a1", (36, 8), (35, 31), afro, L("Dispersal", "向外擴散", "向外扩散"), "migration", 24)],
                  ["rift"], []),
            phase("p1", -10000, L("c. 10000 BCE", "約公元前10000年", "约公元前10000年"), L("Farming", "開始農耕", "开始农耕"),
                  L("Farming begins in Southwest Asia", "西南亞開始農耕", "西南亚开始农耕"),
                  L("Some communities cultivated cereals, herded animals, polished tools and made pottery.", "一些社群種植穀物、畜牧、磨製石器並製作陶器。", "一些社群种植谷物、畜牧、磨制石器并制作陶器。"),
                  L("Settled villages replaced a fully mobile life for these groups.", "對這些群體來說，定居村落取代了完全流動的生活。", "对这些群体来说，定居村落取代了完全流动的生活。"),
                  {"africa": "foragers", "levant": "farmers", "europe": "unlinked", "asia": "unlinked"},
                  [arrow("a2", (35.4, 31.9), (20, 45), afro, L("Into Europe", "傳入歐洲", "传入欧洲"), "migration", 20)],
                  ["jericho"], []),
            phase("p2", -7000, L("Later New Stone Age", "新石器較後階段", "新石器较后阶段"), L("Spread", "農耕傳播", "农耕传播"),
                  L("Farming spreads across Afro-Eurasia", "農耕在亞非歐傳播", "农耕在亚非欧传播"),
                  L("Food production and village life spread, though many groups still foraged.", "食物生產和村落生活向外傳播，但仍有許多群體繼續採集狩獵。", "食物生产和村落生活向外传播，但仍有许多群体继续采集狩猎。"),
                  L("The Hong Kong region also has New Stone Age sites such as Sham Wan, Tai Wan and Ma Wan.", "香港地區也有深灣、大灣和馬灣等新石器遺址。", "香港地区也有深湾、大湾和马湾等新石器遗址。"),
                  {"africa": "farmers", "levant": "farmers", "europe": "farmers", "asia": "farmers"},
                  [arrow("a3", (35, 32), (78, 30), afro, L("Asian farming", "亞洲農耕", "亚洲农耕"), "migration", 28)],
                  ["jericho"], []),
        ],
    })

    # 2 Four river valleys
    write_sim({
        "id": "four-river-valley-civilisations",
        "grade": "s1",
        "topicId": "human-needs",
        "section": "civilisations",
        "alsoSections": ["fertile-crescent", "nile", "indus", "huanghe"],
        "baseMapId": "afro-eurasia-rivers",
        "title": L("Four river-valley civilisations", "四大河谷文明", "四大河谷文明"),
        "subtitle": L("Fertile Crescent, Nile, Indus and Huang He.", "新月沃土、尼羅河、印度河與黃河。", "新月沃土、尼罗河、印度河与黄河。"),
        "schematicDisclaimer": DISCLAIMER,
        "balanceMode": "conflict",
        "openingLabel": L("Four valleys", "四大河谷", "四大河谷"),
        "factions": [
            faction("mesopotamia", "Mesopotamia", "美索不達米亞", "美索不达米亚", 0),
            faction("egypt", "Egypt", "埃及", "埃及", 1),
            faction("indus", "Indus", "印度河", "印度河", 3),
            faction("huanghe", "Huang He", "黃河", "黄河", 2),
        ],
        "territories": [
            territory("crescent", "mesopotamia", afro, (38, 30, 48, 37.5), L("Fertile Crescent", "新月沃土", "新月沃土"), L("Cities, writing and law developed between the Tigris and Euphrates.", "底格里斯河與幼發拉底河之間發展出城市、文字和法律。", "底格里斯河与幼发拉底河之间发展出城市、文字和法律。"), capital="babylon"),
            territory("nile", "egypt", afro, (29, 22, 34, 31.5), L("Nile Valley", "尼羅河谷", "尼罗河谷"), L("The Nile flood supported farming and a united kingdom under pharaohs.", "尼羅河泛濫支持農耕，並形成法老統治的統一王國。", "尼罗河泛滥支持农耕，并形成法老统治的统一王国。"), capital="memphis"),
            territory("indus", "indus", afro, (66, 23, 74, 32), L("Indus Valley", "印度河谷", "印度河谷"), L("Harappa and Mohenjo-daro show planned towns and drainage.", "哈拉帕和摩亨佐-達羅顯示規劃市鎮和排水系統。", "哈拉帕和摩亨佐-达罗显示规划市镇和排水系统。"), capital="harappa"),
            territory("huanghe", "huanghe", afro, (108, 33, 118, 38), L("Huang He Valley", "黃河谷", "黄河谷"), L("Early Chinese states grew along the Huang He with bronze and oracle bones.", "早期中國政權沿黃河發展，並有青銅器和甲骨。", "早期中国政权沿黄河发展，并有青铜器和甲骨。"), capital="anyang"),
        ],
        "capitals": [
            capital("babylon", "mesopotamia", "crescent", 44.4, 32.5, afro, L("Babylon", "巴比倫", "巴比伦"), L("A major Mesopotamian city linked with Hammurabi’s later law collection.", "美索不達米亞大城，與後來漢謨拉比的法典相關。", "美索不达米亚大城，与后来汉谟拉比的法典相关。"), 10, -12),
            capital("memphis", "egypt", "nile", 31.2, 29.8, afro, L("Memphis", "孟斐斯", "孟菲斯"), L("An early capital near the Nile delta.", "尼羅河三角洲附近的早期都城。", "尼罗河三角洲附近的早期都城。"), -12, -10),
            capital("harappa", "indus", "indus", 72.9, 30.6, afro, L("Harappa", "哈拉帕", "哈拉帕"), L("One of the best-known Indus cities.", "最著名的印度河城市之一。", "最著名的印度河城市之一。"), 10, -10),
            capital("anyang", "huanghe", "huanghe", 114.3, 36.1, afro, L("Anyang", "安陽", "安阳"), L("A Shang centre associated with oracle-bone records.", "與甲骨紀錄相關的商代中心。", "与甲骨纪录相关的商代中心。"), 10, 14),
        ],
        "phases": [
            phase("p0", -3500, L("c. 3500–3000 BCE", "約公元前3500–3000年", "约公元前3500–3000年"), L("Cities", "城市興起", "城市兴起"),
                  L("River valleys support cities", "河谷孕育城市", "河谷孕育城市"),
                  L("Irrigation and surplus grain allowed larger settlements in the four valleys.", "灌溉和餘糧讓四大河谷出現較大聚落。", "灌溉和余粮让四大河谷出现较大聚落。"),
                  L("A civilisation in this lesson has cities, writing, government, religion, crafts and trade.", "本課所說的文明具備城市、文字、政府、宗教、工藝和貿易。", "本课所说的文明具备城市、文字、政府、宗教、工艺和贸易。"),
                  {"crescent": "mesopotamia", "nile": "egypt", "indus": "indus", "huanghe": "huanghe"},
                  [], ["babylon", "memphis", "harappa", "anyang"], ["hammurabi", "khufu", "yu-the-great"]),
            phase("p1", -1750, L("c. 1750 BCE", "約公元前1750年", "约公元前1750年"), L("Laws", "法典與王權", "法典与王权"),
                  L("Kings, laws and monuments", "君王、法律與紀念建築", "君王、法律与纪念建筑"),
                  L("Hammurabi’s Babylon, Egyptian pyramids and Shang bronze culture show organised states.", "漢謨拉比的巴比倫、埃及金字塔和商代青銅文化顯示有組織的國家。", "汉谟拉比的巴比伦、埃及金字塔和商代青铜文化显示有组织的国家。"),
                  L("Each valley used writing for rule, ritual or record-keeping.", "各河谷以文字服務統治、祭祀或記事。", "各河谷以文字服务统治、祭祀或记事。"),
                  {"crescent": "mesopotamia", "nile": "egypt", "indus": "indus", "huanghe": "huanghe"},
                  [], ["babylon", "memphis", "anyang"], ["hammurabi", "khufu", "fu-hao"]),
        ],
    })

    # 3 Bronze-age trade
    write_sim({
        "id": "bronze-age-valley-links",
        "grade": "s1",
        "topicId": "human-needs",
        "section": "comparison",
        "baseMapId": "afro-eurasia-rivers",
        "title": L("Bronze Age links among the river valleys", "青銅時代河谷之間的聯繫", "青铜时代河谷之间的联系"),
        "subtitle": L("Trade and cultural contact across Afro-Eurasia.", "亞非歐之間的貿易與文化接觸。", "亚非欧之间的贸易与文化接触。"),
        "schematicDisclaimer": DISCLAIMER,
        "balanceMode": "network",
        "openingLabel": L("Separate valleys", "河谷分立", "河谷分立"),
        "factions": [
            faction("west", "Western valleys", "西部河谷", "西部河谷", 0),
            faction("east", "Eastern valleys", "東部河谷", "东部河谷", 2),
            faction("links", "Exchange routes", "交流路線", "交流路线", 3),
        ],
        "territories": [
            territory("west", "west", afro, (29, 24, 48, 37), L("Nile and Mesopotamia", "尼羅河與兩河", "尼罗河与两河"), L("Egypt and Mesopotamia exchanged goods and ideas across the Near East.", "埃及與美索不達米亞經近東交換物資和觀念。", "埃及与美索不达米亚经近东交换物资和观念。"), capital="babylon"),
            territory("indus", "east", afro, (66, 23, 76, 32), L("Indus", "印度河", "印度河"), L("Indus towns traded with Mesopotamia by land and sea.", "印度河市鎮經陸路和海路與美索不達米亞貿易。", "印度河市镇经陆路和海路与美索不达米亚贸易。"), capital="harappa"),
            territory("huanghe", "east", afro, (108, 33, 118, 38), L("Huang He", "黃河", "黄河"), L("The Huang He valley developed its own bronze civilisation.", "黃河谷發展出自身的青銅文明。", "黄河谷发展出自身的青铜文明。"), capital="anyang"),
        ],
        "capitals": [
            capital("babylon", "west", "west", 44.4, 32.5, afro, L("Babylon", "巴比倫", "巴比伦"), L("A hub of Mesopotamian power and trade.", "美索不達米亞權力與貿易樞紐。", "美索不达米亚权力与贸易枢纽。")),
            capital("harappa", "east", "indus", 72.9, 30.6, afro, L("Harappa", "哈拉帕", "哈拉帕"), L("Indus goods moved west toward the Gulf.", "印度河物產向西運往海灣一帶。", "印度河物产向西运往海湾一带。")),
            capital("anyang", "east", "huanghe", 114.3, 36.1, afro, L("Anyang", "安陽", "安阳"), L("Shang bronzes and oracle bones mark a literate court.", "商代青銅器和甲骨顯示有文字的王廷。", "商代青铜器和甲骨显示有文字的王廷。")),
        ],
        "phases": [
            phase("p0", -2500, L("c. 2500 BCE", "約公元前2500年", "约公元前2500年"), L("Local growth", "各自發展", "各自发展"),
                  L("Four valleys grow in parallel", "四大河谷並行發展", "四大河谷并行发展"),
                  L("Each valley first organised farming, cities and crafts in its own floodplain.", "各河谷先在自身沖積平原組織農耕、城市和工藝。", "各河谷先在自身冲积平原组织农耕、城市和工艺。"),
                  L("Comparison starts from shared needs: water, surplus and order.", "比較先從共同需要開始：水源、餘糧和秩序。", "比较先从共同需要开始：水源、余粮和秩序。"),
                  {"west": "west", "indus": "east", "huanghe": "east"}, [], ["babylon", "harappa", "anyang"], []),
            phase("p1", -2000, L("c. 2000 BCE", "約公元前2000年", "约公元前2000年"), L("Gulf trade", "海灣貿易", "海湾贸易"),
                  L("Indus–Mesopotamia exchange", "印度河與兩河交流", "印度河与两河交流"),
                  L("Seals and goods show contact between Indus towns and Mesopotamia.", "印章和貨物顯示印度河市鎮與美索不達米亞有往來。", "印章和货物显示印度河市镇与美索不达米亚有往来。"),
                  L("Trade carried materials and styles, not a single shared government.", "貿易傳送物資和風格，並非單一共同政府。", "贸易传送物资和风格，并非单一共同政府。"),
                  {"west": "west", "indus": "links", "huanghe": "east"},
                  [arrow("t1", (72.9, 30.6), (48, 30), afro, L("Gulf trade", "海灣貿易", "海湾贸易"), "trade", 22),
                   arrow("t2", (31.2, 29.8), (44.4, 32.5), afro, L("Nile–Near East", "尼羅河與近東", "尼罗河与近东"), "trade", -18)],
                  ["babylon", "harappa"], []),
        ],
    })

    # 4 Greek city-states
    write_sim({
        "id": "greek-city-states-wars",
        "grade": "s1",
        "topicId": "european-civilisation",
        "section": "greece",
        "baseMapId": "mediterranean-europe",
        "title": L("Greek city-states, colonies and wars", "希臘城邦、殖民與戰爭", "希腊城邦、殖民与战争"),
        "subtitle": L("Athens, Sparta, overseas colonies, Persia and the Peloponnesian War.", "雅典、斯巴達、海外殖民、波斯與伯羅奔尼撒戰爭。", "雅典、斯巴达、海外殖民、波斯与伯罗奔尼撒战争。"),
        "schematicDisclaimer": DISCLAIMER,
        "balanceMode": "conflict",
        "openingLabel": L("City-states", "城邦分立", "城邦分立"),
        "factions": [
            faction("athens", "Athens", "雅典", "雅典", 1),
            faction("sparta", "Sparta", "斯巴達", "斯巴达", 2),
            faction("persia", "Persia", "波斯", "波斯", 0),
            faction("colonies", "Greek colonies", "希臘殖民城", "希腊殖民城", 3),
        ],
        "territories": [
            territory("attica", "athens", med, (23.2, 37.6, 24.2, 38.4), L("Attica", "阿提卡", "阿提卡"), L("Athens grew as a polis with a citizen assembly.", "雅典發展為設有公民大會的城邦。", "雅典发展为设有公民大会的城邦。"), capital="athens"),
            territory("laconia", "sparta", med, (22.1, 36.7, 23.0, 37.4), L("Laconia", "拉哥尼亞", "拉哥尼亚"), L("Sparta was an oligarchy with a strong army.", "斯巴達是擁有強大軍隊的寡頭政體。", "斯巴达是拥有强大军队的寡头政体。"), capital="sparta"),
            territory("ionia", "colonies", med, (26.2, 37.4, 28.2, 39.0), L("Ionia", "愛奧尼亞", "爱奥尼亚"), L("Greeks founded colonies around the Aegean and Mediterranean.", "希臘人在愛琴海和地中海沿岸建立殖民城。", "希腊人在爱琴海和地中海沿岸建立殖民城。")),
            territory("persia", "persia", med, (32, 30, 43, 38), L("Persian Empire", "波斯帝國", "波斯帝国"), L("Persia invaded Greece in the early 5th century BCE.", "波斯在公元前5世紀初入侵希臘。", "波斯在公元前5世纪初入侵希腊。")),
        ],
        "capitals": [
            capital("athens", "athens", "attica", 23.73, 37.98, med, L("Athens", "雅典", "雅典"), L("Cleisthenes’ reforms widened citizen participation.", "克里斯提尼的改革擴大了公民參與。", "克里斯提尼的改革扩大了公民参与。"), 10, -12),
            capital("sparta", "sparta", "laconia", 22.43, 37.07, med, L("Sparta", "斯巴達", "斯巴达"), L("Sparta trained citizens for war and kept a narrow ruling group.", "斯巴達訓練公民作戰，統治集團較狹窄。", "斯巴达训练公民作战，统治集团较狭窄。"), -12, 14),
            capital("sardis", "persia", None, 28.04, 38.48, med, L("Sardis", "薩狄斯", "萨狄斯"), L("A western Persian centre facing the Aegean.", "面向愛琴海的波斯西部中心。", "面向爱琴海的波斯西部中心。"), 10, -10),
        ],
        "phases": [
            phase("p0", -750, L("c. 750–500 BCE", "約公元前750–500年", "约公元前750–500年"), L("Colonies", "殖民擴展", "殖民扩展"),
                  L("Poleis and overseas colonies", "城邦與海外殖民", "城邦与海外殖民"),
                  L("Greek city-states founded colonies for land, trade and refuge.", "希臘城邦為土地、貿易和出路建立殖民城。", "希腊城邦为土地、贸易和出路建立殖民城。"),
                  L("A polis joined a city with its surrounding countryside.", "城邦把城市與周圍鄉郊連成一體。", "城邦把城市与周围乡郊连成一体。"),
                  {"attica": "athens", "laconia": "sparta", "ionia": "colonies", "persia": "persia"},
                  [arrow("c1", (23.7, 38.0), (27.2, 38.2), med, L("Aegean colonies", "愛琴殖民", "爱琴殖民"), "sea", 16)],
                  ["athens", "sparta"], ["cleisthenes"]),
            phase("p1", -490, L("490–479 BCE", "公元前490–479年", "公元前490–479年"), L("Persian Wars", "希波戰爭", "希波战争"),
                  L("Greek cities resist Persia", "希臘城邦抵抗波斯", "希腊城邦抵抗波斯"),
                  L("Athens and Sparta joined other poleis against Persian invasions.", "雅典、斯巴達與其他城邦共同抵抗波斯入侵。", "雅典、斯巴达与其他城邦共同抵抗波斯入侵。"),
                  L("Victory did not end rivalry among the Greek cities.", "勝利並未結束希臘城邦之間的競爭。", "胜利并未结束希腊城邦之间的竞争。"),
                  {"attica": "athens", "laconia": "sparta", "ionia": "colonies", "persia": "persia"},
                  [arrow("p1", (28.0, 38.5), (23.7, 38.0), med, L("Persian advance", "波斯進軍", "波斯进军"), "campaign", 20)],
                  ["athens", "sardis"], ["pericles"]),
            phase("p2", -431, L("431–404 BCE", "公元前431–404年", "公元前431–404年"), L("Peloponnesian", "伯羅奔尼撒", "伯罗奔尼撒"),
                  L("Athens and Sparta at war", "雅典與斯巴達交戰", "雅典与斯巴达交战"),
                  L("The Peloponnesian War exhausted the leading poleis.", "伯羅奔尼撒戰爭耗盡了主要城邦的力量。", "伯罗奔尼撒战争耗尽了主要城邦的力量。"),
                  L("Democracy in Athens and oligarchy in Sparta offered two models of rule.", "雅典民主與斯巴達寡頭提供了兩種統治模式。", "雅典民主与斯巴达寡头提供了两种统治模式。"),
                  {"attica": "athens", "laconia": "sparta", "ionia": "colonies", "persia": "persia"},
                  [arrow("w1", (22.4, 37.1), (23.7, 38.0), med, L("Sparta vs Athens", "斯巴達對雅典", "斯巴达对雅典"), "campaign", -16)],
                  ["athens", "sparta"], ["pericles", "socrates"]),
        ],
    })

    # 5 Rome
    write_sim({
        "id": "roman-expansion-split",
        "grade": "s1",
        "topicId": "european-civilisation",
        "section": "rome",
        "baseMapId": "mediterranean-europe",
        "title": L("Rome from Republic to Empire", "羅馬由共和到帝國", "罗马由共和到帝国"),
        "subtitle": L("Mediterranean expansion and the later East–West split.", "地中海擴張與後來的東西分治。", "地中海扩张与后来的东西分治。"),
        "schematicDisclaimer": DISCLAIMER,
        "balanceMode": "conquest",
        "homeFactionId": "rome",
        "openingLabel": L("Republic", "共和起步", "共和起步"),
        "unifiedNote": L("Rome holds the Mediterranean ring shown here.", "羅馬控制圖中的地中海圈。", "罗马控制图中的地中海圈。"),
        "factions": [
            faction("rome", "Rome", "羅馬", "罗马", 2),
            faction("carthage", "Carthage", "迦太基", "迦太基", 0),
            faction("greece", "Greek East", "希臘東方", "希腊东方", 1),
            faction("west", "Western provinces", "西部行省", "西部行省", 3),
        ],
        "territories": [
            territory("italy", "rome", med, (10, 38, 18, 45), L("Italy", "意大利", "意大利"), L("Rome began as a city-state in Italy and became a republic in 509 BCE.", "羅馬起初是意大利城邦，公元前509年成為共和。", "罗马起初是意大利城邦，公元前509年成为共和。"), capital="rome"),
            territory("africa", "carthage", med, (8, 32, 12, 37.2), L("North Africa", "北非", "北非"), L("Carthage was Rome’s rival in the Punic Wars.", "迦太基是羅馬在布匿戰爭中的對手。", "迦太基是罗马在布匿战争中的对手。"), capital="carthage"),
            territory("hellas", "greece", med, (20, 36, 28, 41), L("Greece", "希臘", "希腊"), L("Rome later absorbed the Greek East.", "羅馬後來併入希臘東方。", "罗马后来并入希腊东方。"), capital="athens"),
            territory("gaul", "west", med, (-2, 43, 8, 50), L("Gaul", "高盧", "高卢"), L("Western provinces supplied soldiers, taxes and roads.", "西部行省提供士兵、稅收和道路。", "西部行省提供士兵、税收和道路。")),
            territory("east", "greece", med, (28.2, 39.6, 32.8, 42.4), L("Eastern Mediterranean", "東地中海", "东地中海"), L("The eastern empire later centred on Constantinople.", "東部帝國後來以君士坦丁堡為中心。", "东部帝国后来以君士坦丁堡为中心。"), capital="constantinople"),
        ],
        "capitals": [
            capital("rome", "rome", "italy", 12.5, 41.9, med, L("Rome", "羅馬", "罗马"), L("Seat of the Republic and later the western emperors.", "共和與後來西部皇帝的中心。", "共和与后来西部皇帝的中心。"), 10, -12),
            capital("carthage", "carthage", "africa", 10.3, 36.85, med, L("Carthage", "迦太基", "迦太基"), L("Defeated by Rome in the Punic Wars.", "在布匿戰爭中被羅馬擊敗。", "在布匿战争中被罗马击败。"), 10, 14),
            capital("athens", "greece", "hellas", 23.73, 37.98, med, L("Athens", "雅典", "雅典"), L("Greek learning continued under Roman rule.", "羅馬統治下希臘學術仍延續。", "罗马统治下希腊学术仍延续。"), 10, -10),
            capital("constantinople", "greece", "east", 28.98, 41.01, med, L("Constantinople", "君士坦丁堡", "君士坦丁堡"), L("Constantine made this eastern capital in the 4th century.", "君士坦丁在4世紀以此為東部都城。", "君士坦丁在4世纪以此为东部都城。"), -14, -12),
        ],
        "phases": [
            phase("p0", -509, L("509 BCE", "公元前509年", "公元前509年"), L("Republic", "共和成立", "共和成立"),
                  L("The Roman Republic begins", "羅馬共和開始", "罗马共和开始"),
                  L("Rome expelled its king and developed consuls, Senate and assemblies.", "羅馬驅逐國王，發展執政官、元老院和公民大會。", "罗马驱逐国王，发展执政官、元老院和公民大会。"),
                  L("Checks among offices limited any one man’s power.", "各官職互相制衡，限制一人獨攬大權。", "各官职互相制衡，限制一人独揽大权。"),
                  {"italy": "rome", "africa": "carthage", "hellas": "greece", "gaul": "west", "east": "greece"},
                  [], ["rome"], []),
            phase("p1", -146, L("146 BCE", "公元前146年", "公元前146年"), L("Punic Wars", "布匿戰爭", "布匿战争"),
                  L("Rome defeats Carthage and Greece", "羅馬勝迦太基與希臘", "罗马胜迦太基与希腊"),
                  L("Victory in the Punic Wars and the Greek East made Rome a Mediterranean power.", "布匿戰爭和希臘東方的勝利使羅馬成為地中海強權。", "布匿战争和希腊东方的胜利使罗马成为地中海强权。"),
                  L("Expansion strained republican institutions.", "擴張使共和制度承受壓力。", "扩张使共和制度承受压力。"),
                  {"italy": "rome", "africa": "rome", "hellas": "rome", "gaul": "west", "east": "greece"},
                  [arrow("r1", (12.5, 41.9), (10.3, 36.9), med, L("Punic Wars", "布匿戰爭", "布匿战争"), "campaign", 18)],
                  ["rome", "carthage"], ["julius-caesar"], "carthage"),
            phase("p2", -27, L("27 BCE", "公元前27年", "公元前27年"), L("Empire", "帝國開始", "帝国开始"),
                  L("Augustus and the Empire", "奧古斯都與帝國", "奥古斯都与帝国"),
                  L("Augustus became the first emperor while keeping republican titles.", "奧古斯都成為首位皇帝，仍保留共和職銜。", "奥古斯都成为首位皇帝，仍保留共和职衔。"),
                  L("Roads, law and a standing army held the provinces together.", "道路、法律和常備軍把各行省連在一起。", "道路、法律和常备军把各行省连在一起。"),
                  {"italy": "rome", "africa": "rome", "hellas": "rome", "gaul": "rome", "east": "rome"},
                  [arrow("r2", (12.5, 41.9), (2.3, 48.8), med, L("Western provinces", "西部行省", "西部行省"), "campaign", 22)],
                  ["rome"], ["augustus", "trajan", "hadrian"]),
            phase("p3", 395, L("395 / 476", "395／476年", "395／476年"), L("Split", "東西分治", "东西分治"),
                  L("East–West split and 476", "東西分治與476年", "东西分治与476年"),
                  L("After 395 the empire was ruled in two halves. In 476 Odoacer removed the last western emperor.", "395年後帝國分東西而治。476年奧多亞塞廢黜最後一位西部皇帝。", "395年后帝国分东西而治。476年奥多亚塞废黜最后一位西部皇帝。"),
                  L("The eastern empire continued from Constantinople.", "東部帝國以君士坦丁堡繼續存在。", "东部帝国以君士坦丁堡继续存在。"),
                  {"italy": "west", "africa": "west", "hellas": "greece", "gaul": "west", "east": "greece"},
                  [], ["rome", "constantinople"], ["constantine-i", "justinian"]),
        ],
    })

    # 6 Germanic / feudal
    write_sim({
        "id": "germanic-invasions-feudal",
        "grade": "s1",
        "topicId": "european-civilisation",
        "section": "classical-overview",
        "alsoSections": ["feudal"],
        "baseMapId": "mediterranean-europe",
        "title": L("Germanic kingdoms and feudal Europe", "日耳曼王國與封建歐洲", "日耳曼王国与封建欧洲"),
        "subtitle": L("From western Roman collapse to medieval lordship.", "由西羅馬瓦解到中世紀領主秩序。", "由西罗马瓦解到中世纪领主秩序。"),
        "schematicDisclaimer": DISCLAIMER,
        "balanceMode": "conflict",
        "openingLabel": L("Late Rome", "羅馬晚期", "罗马晚期"),
        "factions": [
            faction("rome", "Western Rome", "西羅馬", "西罗马", 2),
            faction("germans", "Germanic kingdoms", "日耳曼王國", "日耳曼王国", 0),
            faction("franks", "Frankish realm", "法蘭克", "法兰克", 1),
            faction("east", "Byzantine East", "拜占庭東方", "拜占庭东方", 3),
        ],
        "territories": [
            territory("italy", "rome", med, (10, 38, 18, 45), L("Italy", "意大利", "意大利"), L("Germanic leaders took power in Italy in the 5th century.", "日耳曼領袖在5世紀取得意大利權力。", "日耳曼领袖在5世纪取得意大利权力。"), capital="rome"),
            territory("gaul", "germans", med, (-2, 43, 8, 50), L("Gaul", "高盧", "高卢"), L("Franks and other groups formed kingdoms on former Roman land.", "法蘭克人和其他群體在舊羅馬土地上建立王國。", "法兰克人和其他群体在旧罗马土地上建立王国。"), capital="paris"),
            territory("iberia", "germans", med, (-9, 37, -1, 43), L("Iberia", "伊比利亞", "伊比利亚"), L("Visigothic rule replaced Roman administration in Spain.", "西哥德統治取代西班牙的羅馬行政。", "西哥特统治取代西班牙的罗马行政。")),
            territory("east", "east", med, (22, 36, 32, 42), L("Byzantine East", "拜占庭東方", "拜占庭东方"), L("The eastern Roman Empire continued after 476.", "476年後東羅馬帝國仍然延續。", "476年后东罗马帝国仍然延续。"), capital="constantinople"),
        ],
        "capitals": [
            capital("rome", "rome", "italy", 12.5, 41.9, med, L("Rome", "羅馬", "罗马"), L("Western imperial rule ended in 476.", "西部帝國統治在476年結束。", "西部帝国统治在476年结束。")),
            capital("paris", "franks", "gaul", 2.35, 48.86, med, L("Paris", "巴黎", "巴黎"), L("A later Frankish and Capetian centre.", "後來法蘭克和卡佩王朝的中心。", "后来法兰克和卡佩王朝的中心。"), 10, -12),
            capital("constantinople", "east", "east", 28.98, 41.01, med, L("Constantinople", "君士坦丁堡", "君士坦丁堡"), L("Justinian later tried to recover western lands.", "查士丁尼後來曾試圖收復西部土地。", "查士丁尼后来曾试图收复西部土地。"), -16, -10),
        ],
        "phases": [
            phase("p0", 376, L("4th–5th centuries", "4至5世紀", "4至5世纪"), L("Invasions", "日耳曼南下", "日耳曼南下"),
                  L("Germanic groups enter the West", "日耳曼群體進入西部", "日耳曼群体进入西部"),
                  L("Pressure on the frontiers and settlement inside the empire weakened western Roman rule.", "邊疆壓力和帝國境內定居削弱了西羅馬統治。", "边疆压力和帝国境内定居削弱了西罗马统治。"),
                  L("Roman language, Church and roads did not vanish with the western throne.", "西部皇位消失後，羅馬語言、教會和道路並未消失。", "西部皇位消失后，罗马语言、教会和道路并未消失。"),
                  {"italy": "rome", "gaul": "germans", "iberia": "germans", "east": "east"},
                  [arrow("g1", (8, 50), (2.3, 48.8), med, L("Into Gaul", "進入高盧", "进入高卢"), "migration", 16)],
                  ["rome"], ["theodoric"]),
            phase("p1", 800, L("800", "800年", "800年"), L("Charlemagne", "查理曼", "查理曼"),
                  L("Frankish empire and feudal ties", "法蘭克帝國與封建關係", "法兰克帝国与封建关系"),
                  L("Charlemagne was crowned in 800. Lords later granted land for loyalty and military service.", "查理曼在800年加冕。其後領主以土地換取效忠和軍役。", "查理曼在800年加冕。其后领主以土地换取效忠和军役。"),
                  L("Medieval western Europe became largely rural, feudal and manorial.", "中世紀西歐大致是農村、封建和莊園社會。", "中世纪西欧大致是农村、封建和庄园社会。"),
                  {"italy": "franks", "gaul": "franks", "iberia": "germans", "east": "east"},
                  [], ["paris", "rome"], ["charlemagne", "benedict"]),
        ],
    })

    # 7 Islamic expansion
    write_sim({
        "id": "islamic-caliphate-expansion",
        "grade": "s1",
        "topicId": "islamic-civilisation-eurasia",
        "section": "islam-founding",
        "baseMapId": "middle-east-silk-road",
        "title": L("Rise and expansion of the caliphates", "伊斯蘭哈里發國的興起與擴張", "伊斯兰哈里发国的兴起与扩张"),
        "subtitle": L("From Mecca and Medina to Spain and Central Asia.", "由麥加、麥地那到西班牙和中亞。", "由麦加、麦地那到西班牙和中亚。"),
        "schematicDisclaimer": DISCLAIMER,
        "balanceMode": "conquest",
        "homeFactionId": "islam",
        "openingLabel": L("Arabia", "阿拉伯半島", "阿拉伯半岛"),
        "factions": [
            faction("islam", "Islamic caliphate", "伊斯蘭哈里發", "伊斯兰哈里发", 3),
            faction("byzantium", "Byzantium", "拜占庭", "拜占庭", 1),
            faction("persia", "Sasanian Persia", "薩珊波斯", "萨珊波斯", 0),
            faction("west", "Visigothic Spain", "西哥德西班牙", "西哥特西班牙", 4),
        ],
        "territories": [
            territory("arabia", "islam", silk, (36, 16, 52, 30), L("Arabia", "阿拉伯", "阿拉伯"), L("Islam began in Mecca; the Hijra to Medina in 622 starts the Islamic calendar.", "伊斯蘭始於麥加；622年遷徙麥地那是伊斯蘭曆的起點。", "伊斯兰始于麦加；622年迁徙麦地那是伊斯兰历的起点。"), capital="mecca"),
            territory("syria", "byzantium", silk, (34, 31, 40, 37), L("Syria", "敘利亞", "叙利亚"), L("Damascus later became the Umayyad capital.", "大馬士革後來成為倭馬亞朝都城。", "大马士革后来成为倭马亚朝都城。"), capital="damascus"),
            territory("persia", "persia", silk, (52.2, 28, 62, 38), L("Persia", "波斯", "波斯"), L("Muslim armies took Sasanian lands in the 7th century.", "穆斯林軍隊在7世紀取得薩珊土地。", "穆斯林军队在7世纪取得萨珊土地。")),
            territory("egypt", "byzantium", silk, (28, 22, 35, 31), L("Egypt", "埃及", "埃及"), L("Egypt became a major Islamic province; Cairo rose later.", "埃及成為重要伊斯蘭行省；開羅其後興起。", "埃及成为重要伊斯兰行省；开罗其后兴起。")),
            territory("spain", "west", silk, (-8, 36, 2, 43), L("Spain", "西班牙", "西班牙"), L("Muslim rule reached Iberia in 711. Córdoba became a famous centre.", "穆斯林統治在711年到達伊比利亞。科爾多瓦成為著名中心。", "穆斯林统治在711年到达伊比利亚。科尔多瓦成为著名中心。"), capital="cordoba"),
            territory("central", "persia", silk, (62, 34, 74, 44), L("Central Asia", "中亞", "中亚"), L("Islam later spread into Central Asia along trade routes.", "伊斯蘭其後沿商路傳入中亞。", "伊斯兰其后沿商路传入中亚。")),
        ],
        "capitals": [
            capital("mecca", "islam", "arabia", 39.83, 21.42, silk, L("Mecca", "麥加", "麦加"), L("Birthplace of Muhammad and centre of pilgrimage.", "穆罕默德出生地，也是朝覲中心。", "穆罕默德出生地，也是朝觐中心。"), 10, 14),
            capital("medina", "islam", "arabia", 39.61, 24.47, silk, L("Medina", "麥地那", "麦地那"), L("The Hijra community joined worship with public leadership.", "遷徙後的社群把崇拜與公共領導結合。", "迁徙后的社群把崇拜与公共领导结合。"), -12, -12),
            capital("damascus", "islam", "syria", 36.3, 33.5, silk, L("Damascus", "大馬士革", "大马士革"), L("Umayyad capital after the first conquests.", "初期征服後的倭馬亞都城。", "初期征服后的倭马亚都城。"), 10, -10),
            capital("cordoba", "islam", "spain", -4.78, 37.89, silk, L("Córdoba", "科爾多瓦", "科尔多瓦"), L("A western Islamic capital famed for learning.", "以學術聞名的西部伊斯蘭都城。", "以学术闻名的西部伊斯兰都城。"), 10, -12),
        ],
        "phases": [
            phase("p0", 622, L("622", "622年", "622年"), L("Hijra", "遷徙麥地那", "迁徙麦地那"),
                  L("The Hijra and the first community", "遷徙與最初的穆斯林社群", "迁徙与最初的穆斯林社群"),
                  L("Muhammad and his followers moved from Mecca to Medina.", "穆罕默德與追随者由麥加遷往麥地那。", "穆罕默德与追随者由麦加迁往麦地那。"),
                  L("The Quran, the Hijra and the Five Pillars are core to the lesson.", "《古蘭經》、遷徙和五功是本課核心。", "《古兰经》、迁徙和五功是本课核心。"),
                  {"arabia": "islam", "syria": "byzantium", "persia": "persia", "egypt": "byzantium", "spain": "west", "central": "persia"},
                  [arrow("h1", (39.83, 21.42), (39.61, 24.47), silk, L("Hijra", "遷徙", "迁徙"), "migration", 12)],
                  ["mecca", "medina"], ["muhammad"]),
            phase("p1", 661, L("632–750", "632–750年", "632–750年"), L("Conquests", "向外擴張", "向外扩张"),
                  L("Caliphs expand beyond Arabia", "哈里發向阿拉伯以外擴張", "哈里发向阿拉伯以外扩张"),
                  L("After 632 Muslim rule spread into Syria, Egypt, Persia and North Africa.", "632年後穆斯林統治擴至敘利亞、埃及、波斯和北非。", "632年后穆斯林统治扩至叙利亚、埃及、波斯和北非。"),
                  L("Abu Bakr and Umar belong to the early caliphal leadership.", "阿布·伯克爾和歐麥爾屬於早期哈里發領導。", "阿布·伯克尔和欧麦尔属于早期哈里发领导。"),
                  {"arabia": "islam", "syria": "islam", "persia": "islam", "egypt": "islam", "spain": "west", "central": "persia"},
                  [arrow("c1", (39.6, 24.5), (36.3, 33.5), silk, L("To Syria", "北上敘利亞", "北上叙利亚"), "campaign", 16)],
                  ["damascus"], ["abu-bakr", "umar"]),
            phase("p2", 711, L("711–762", "711–762年", "711–762年"), L("Spain Baghdad", "西班牙與巴格達", "西班牙与巴格达"),
                  L("Iberia and the Abbasid capital", "伊比利亞與阿拔斯都城", "伊比利亚与阿拔斯都城"),
                  L("Muslim rule reached Spain in 711. Baghdad was founded in 762 as the Abbasid capital.", "穆斯林統治於711年到達西班牙。巴格達於762年建成，成為阿拔斯都城。", "穆斯林统治于711年到达西班牙。巴格达于762年建成，成为阿拔斯都城。"),
                  L("The caliphate became a wide Afro-Eurasian civilisation.", "哈里發國成為橫跨亞非歐的文明。", "哈里发国成为横跨亚非欧的文明。"),
                  {"arabia": "islam", "syria": "islam", "persia": "islam", "egypt": "islam", "spain": "islam", "central": "islam"},
                  [arrow("c2", (36.3, 33.5), (-4.8, 37.9), silk, L("To Spain", "西至西班牙", "西至西班牙"), "campaign", 28),
                   arrow("c3", (44.4, 33.3), (66, 40), silk, L("To Central Asia", "東至中亞", "东至中亚"), "campaign", -20)],
                  ["cordoba"], ["al-mansur", "harun-al-rashid"]),
        ],
    })

    # 8 Eurasia contact
    write_sim({
        "id": "medieval-eurasia-contact-routes",
        "grade": "s1",
        "topicId": "islamic-civilisation-eurasia",
        "section": "eurasia-contact",
        "baseMapId": "middle-east-silk-road",
        "title": L("Medieval Eurasian contact routes", "中古歐亞交流路線", "中古欧亚交流路线"),
        "subtitle": L("Silk Road, maritime spice routes and the Crusades.", "絲綢之路、海上香料航線與十字軍。", "丝绸之路、海上香料航线与十字军。"),
        "schematicDisclaimer": DISCLAIMER,
        "balanceMode": "network",
        "openingLabel": L("Routes", "交流路線", "交流路线"),
        "factions": [
            faction("islam", "Islamic lands", "伊斯蘭地區", "伊斯兰地区", 3),
            faction("europe", "Latin Europe", "拉丁歐洲", "拉丁欧洲", 1),
            faction("asia", "Asian markets", "亞洲市場", "亚洲市场", 0),
        ],
        "territories": [
            territory("levant", "islam", silk, (34, 31, 38, 36), L("Levant", "黎凡特", "黎凡特"), L("Crusader wars focused on Jerusalem and the eastern Mediterranean.", "十字軍戰爭集中在耶路撒冷和東地中海。", "十字军战争集中在耶路撒冷和东地中海。"), capital="jerusalem"),
            territory("baghdad", "islam", silk, (42, 30, 48, 36), L("Iraq", "伊拉克", "伊拉克"), L("Baghdad linked overland trade and Islamic learning.", "巴格達連接陸路貿易與伊斯蘭學術。", "巴格达连接陆路贸易与伊斯兰学术。"), capital="baghdad"),
            territory("europe", "europe", silk, (0, 42, 14, 50), L("Western Europe", "西歐", "西欧"), L("European merchants and crusaders met Islamic and Byzantine worlds.", "歐洲商人和十字軍接觸伊斯蘭與拜占庭世界。", "欧洲商人和十字军接触伊斯兰与拜占庭世界。")),
            territory("india", "asia", silk, (70, 18, 80, 28), L("Indian Ocean", "印度洋", "印度洋"), L("Maritime routes carried spices between Asia, Arabia and the Mediterranean.", "海上航線把香料運往亞洲、阿拉伯和地中海。", "海上航线把香料运往亚洲、阿拉伯和地中海。")),
            territory("china", "asia", silk, (108, 32, 120, 40), L("China", "中國", "中国"), L("The overland Silk Road reached Chinese markets.", "陸上絲綢之路通往中國市場。", "陆上丝绸之路通往中国市场。"), capital="changan"),
        ],
        "capitals": [
            capital("jerusalem", "islam", "levant", 35.23, 31.78, silk, L("Jerusalem", "耶路撒冷", "耶路撒冷"), L("A holy city for Jews, Christians and Muslims, and a Crusade objective.", "猶太教、基督宗教和伊斯蘭的聖城，也是十字軍目標。", "犹太教、基督宗教和伊斯兰的圣城，也是十字军目标。"), 10, 14),
            capital("baghdad", "islam", "baghdad", 44.4, 33.3, silk, L("Baghdad", "巴格達", "巴格达"), L("Abbasid capital and a hub of translation.", "阿拔斯都城，也是翻譯中心。", "阿拔斯都城，也是翻译中心。"), 10, -12),
            capital("changan", "asia", "china", 108.94, 34.26, silk, L("Chang’an", "長安", "长安"), L("Eastern end of the overland Silk Road in the Tang period.", "唐代陸上絲綢之路的東端。", "唐代陆上丝绸之路的东端。"), -12, -10),
        ],
        "phases": [
            phase("p0", 800, L("Medieval trade", "中古貿易", "中古贸易"), L("Silk Road", "絲綢之路", "丝绸之路"),
                  L("Overland Silk Road", "陸上絲綢之路", "陆上丝绸之路"),
                  L("Caravans carried silk, spices, metals and ideas across Central Asia.", "商隊把絲綢、香料、金屬和觀念運過中亞。", "商队把丝绸、香料、金属和观念运过中亚。"),
                  L("Zhang Qian’s earlier Han journeys belong to the pre-medieval background.", "張騫較早的漢代出使屬於前中古背景。", "张骞较早的汉代出使属于前中古背景。"),
                  {"levant": "islam", "baghdad": "islam", "europe": "europe", "india": "asia", "china": "asia"},
                  [arrow("s1", (108.9, 34.3), (44.4, 33.3), silk, L("Silk Road", "絲綢之路", "丝绸之路"), "trade", 30)],
                  ["baghdad", "changan"], ["zhang-qian", "ibn-battuta"]),
            phase("p1", 1000, L("Medieval sea trade", "中古海貿", "中古海贸"), L("Sea routes", "海上航線", "海上航线"),
                  L("Maritime spice routes", "海上香料航線", "海上香料航线"),
                  L("Ships linked the Indian Ocean, Arabian ports and the Red Sea.", "船舶連接印度洋、阿拉伯港口和紅海。", "船舶连接印度洋、阿拉伯港口和红海。"),
                  L("Sea routes moved bulky goods more cheaply than desert caravans.", "海路運送大量貨物，往往比沙漠商隊更便利。", "海路运送大量货物，往往比沙漠商队更便利。"),
                  {"levant": "islam", "baghdad": "islam", "europe": "europe", "india": "asia", "china": "asia"},
                  [arrow("s2", (75, 20), (44, 14), silk, L("Spice route", "香料航線", "香料航线"), "sea", 24)],
                  ["baghdad"], ["al-idrisi"]),
            phase("p2", 1096, L("1096–1291", "1096–1291年", "1096–1291年"), L("Crusades", "十字軍", "十字军"),
                  L("Crusades and cultural exchange", "十字軍與文化交流", "十字军与文化交流"),
                  L("Urban II preached the First Crusade in 1095. Fighting continued into the 13th century.", "烏爾班二世在1095年號召第一次十字軍。戰事延續至13世紀。", "乌尔班二世在1095年号召第一次十字军。战事延续至13世纪。"),
                  L("War also moved goods, techniques and knowledge between Europe and Asia.", "戰爭也使貨物、技術和知識在歐亞之間流動。", "战争也使货物、技术和知识在欧亚之间流动。"),
                  {"levant": "europe", "baghdad": "islam", "europe": "europe", "india": "asia", "china": "asia"},
                  [arrow("s3", (7, 46), (35.2, 31.8), silk, L("Crusade route", "十字軍路線", "十字军路线"), "campaign", 26)],
                  ["jerusalem"], ["urban-ii", "saladin"], "islam"),
        ],
    })

    # 9 HK clans
    write_sim({
        "id": "early-hk-clans-communities",
        "grade": "s1",
        "topicId": "early-hong-kong",
        "section": "early-groups",
        "baseMapId": "hong-kong-prd",
        "title": L("Clans and coastal communities", "宗族與沿海社群", "宗族与沿海社群"),
        "subtitle": L("Five Great Clans, Hakka, Tanka and Hoklo in early Hong Kong.", "早期香港的五大族、客家、蜑家與鶴佬。", "早期香港的五大族、客家、蜑家与鹤佬。"),
        "schematicDisclaimer": DISCLAIMER,
        "balanceMode": "conflict",
        "openingLabel": L("Punti clans", "本地宗族", "本地宗族"),
        "factions": [
            faction("tang", "Tang clan", "鄧族", "邓族", 2),
            faction("clans", "Other great clans", "其他大族", "其他大族", 0),
            faction("hakka", "Hakka", "客家", "客家", 3),
            faction("boat", "Tanka and Hoklo", "蜑家與鶴佬", "蜑家与鹤佬", 1),
        ],
        "territories": [
            territory("kamtin", "tang", hk, (114.04, 22.42, 114.09, 22.46), L("Kam Tin", "錦田", "锦田"), L("Kam Tin is closely associated with the Tang clan.", "錦田與鄧族關係密切。", "锦田与邓族关系密切。"), capital="kamtin"),
            territory("north", "clans", hk, (114.10, 22.48, 114.20, 22.55), L("Northern plains", "北部平原", "北部平原"), L("Hau, Pang, Liu and Man settled New Territories plains from Song–Yuan times.", "侯、彭、廖、文等族自宋元時期定居新界平原。", "侯、彭、廖、文等族自宋元时期定居新界平原。")),
            territory("hills", "hakka", hk, (114.16, 22.30, 114.28, 22.40), L("Hill villages", "丘陵村落", "丘陵村落"), L("Hakka families later farmed hill land less occupied by the earlier clans.", "客家家庭後來耕種較少被先至宗族佔用的丘陵地。", "客家家庭后来耕种较少被先至宗族占用的丘陵地。")),
            territory("coast", "boat", hk, (113.82, 22.18, 114.05, 22.28), L("Western coast", "西岸水域", "西岸水域"), L("Tanka and Hoklo communities lived by fishing and boats.", "蜑家和鶴佬社群以捕魚和船艇為生。", "蜑家和鹤佬社群以捕鱼和船艇为生。"), capital="taio"),
        ],
        "capitals": [
            capital("kamtin", "tang", "kamtin", 114.063, 22.441, hk, L("Kam Tin", "錦田", "锦田"), L("Tang ancestral halls and villages remain a local landmark.", "鄧氏祠堂和村落至今仍是地方標誌。", "邓氏祠堂和村落至今仍是地方标志。"), 12, -12),
            capital("taio", "boat", "coast", 113.86, 22.25, hk, L("Tai O", "大澳", "大澳"), L("A fishing settlement linked with boat people and the dragon-boat parade.", "與水上人和龍舟遊涌相關的漁村。", "与水上人和龙舟游涌相关的渔村。"), 12, 14),
        ],
        "phases": [
            phase("p0", 1100, L("Song–Yuan", "宋元時期", "宋元时期"), L("Five clans", "五大族定居", "五大族定居"),
                  L("Five Great Clans settle the plains", "五大族定居平原", "五大族定居平原"),
                  L("The Tang, Hau, Pang, Liu and Man are the Five Great Clans of the New Territories.", "新界五大族是鄧、侯、彭、廖、文。", "新界五大族是邓、侯、彭、廖、文。"),
                  L("They are often called Punti because they arrived earlier than later migrants.", "他們常被稱為本地人，因為比後來移民較早到達。", "他们常被称为本地人，因为比后来移民较早到达。"),
                  {"kamtin": "tang", "north": "clans", "hills": "clans", "coast": "boat"},
                  [], ["kamtin"], []),
            phase("p1", 1700, L("Later migrants", "後來移民", "后来移民"), L("Hakka boats", "客家與水上人", "客家与水上人"),
                  L("Hakka, Tanka and Hoklo communities", "客家、蜑家與鶴佬社群", "客家、蜑家与鹤佬社群"),
                  L("Hakka farmers and coastal boat people added new communities to the region.", "客家農戶和沿海水上人為這地區增添新社群。", "客家农户和沿海水上人为这地区增添新社群。"),
                  L("Clan halls, villages and fishing harbours still shape local heritage.", "宗祠、村落和漁港至今仍塑造地方傳承。", "宗祠、村落和渔港至今仍塑造地方传承。"),
                  {"kamtin": "tang", "north": "clans", "hills": "hakka", "coast": "boat"},
                  [arrow("m1", (114.20, 22.50), (114.22, 22.35), hk, L("Hakka hills", "客家上山", "客家上山"), "migration", 10)],
                  ["kamtin", "taio"], []),
        ],
    })

    # 10 HK heritage sites
    write_sim({
        "id": "early-hk-heritage-sites",
        "grade": "s1",
        "topicId": "early-hong-kong",
        "section": "early-groups",
        "baseMapId": "hong-kong-prd",
        "title": L("Archaeological and coastal heritage sites", "考古與海岸古蹟", "考古与海岸古迹"),
        "subtitle": L("Wong Tei Tung, Lei Cheng Uk, Tuen Mun and Tai O.", "黃地峒、李鄭屋、屯門與大澳。", "黄地峒、李郑屋、屯门与大澳。"),
        "schematicDisclaimer": DISCLAIMER,
        "balanceMode": "network",
        "openingLabel": L("Sites", "遺址分布", "遗址分布"),
        "factions": [
            faction("stone", "Stone Age sites", "石器遺址", "石器遗址", 0),
            faction("han", "Han tomb", "漢墓", "汉墓", 2),
            faction("coast", "Coastal towns", "沿海市鎮", "沿海市镇", 1),
        ],
        "territories": [
            territory("saikung", "stone", hk, (114.28, 22.38, 114.36, 22.44), L("Sai Kung", "西貢", "西贡"), L("Wong Tei Tung near Sham Chung has debated stone finds.", "深涌附近黃地峒的石器年代曾有爭議。", "深涌附近黄地峒的石器年代曾有争议。"), capital="wongtei"),
            territory("shamshuipo", "han", hk, (114.15, 22.32, 114.19, 22.35), L("Sham Shui Po", "深水埗", "深水埗"), L("Lei Cheng Uk is an Eastern Han tomb in urban Kowloon.", "李鄭屋是九龍市區的東漢墓。", "李郑屋是九龙市区的东汉墓。"), capital="leicheng"),
            territory("tuenmun", "coast", hk, (113.95, 22.37, 114.02, 22.42), L("Tuen Mun", "屯門", "屯门"), L("Tuen Mun was a coastal and maritime point in the Hong Kong region.", "屯門是香港地區的沿海和海上據點。", "屯门是香港地区的沿海和海上据点。"), capital="tuenmun"),
            territory("taio", "coast", hk, (113.84, 22.23, 113.88, 22.27), L("Tai O", "大澳", "大澳"), L("Tai O keeps a fishing-harbour heritage on Lantau.", "大澳在大嶼山保存漁港傳承。", "大澳在大屿山保存渔港传承。"), capital="taio"),
        ],
        "capitals": [
            capital("wongtei", "stone", "saikung", 114.325, 22.405, hk, L("Wong Tei Tung", "黃地峒", "黄地峒"), L("The 2007 report by Tracey Lu questioned an early Palaeolithic date.", "呂烈丹2007年報告質疑早期舊石器斷代。", "吕烈丹2007年报告质疑早期旧石器断代。"), 10, -12),
            capital("leicheng", "han", "shamshuipo", 114.16, 22.335, hk, L("Lei Cheng Uk", "李鄭屋", "李郑屋"), L("The brick tomb shows Han-period presence in the region.", "磚室墓顯示漢代已有人在這地區活動。", "砖室墓显示汉代已有人在这地区活动。"), 10, 14),
            capital("tuenmun", "coast", "tuenmun", 113.976, 22.391, hk, L("Tuen Mun", "屯門", "屯门"), L("A coastal gateway facing the Pearl River approaches.", "面向珠江口航道的沿海門戶。", "面向珠江口航道的沿海门户。"), -12, -10),
            capital("taio", "coast", "taio", 113.855, 22.254, hk, L("Tai O", "大澳", "大澳"), L("Tai O’s boat parade is one of the four official heritage cases.", "大澳遊涌是四個官方非遺個案之一。", "大澳游涌是四个官方非遗个案之一。"), 10, 12),
        ],
        "phases": [
            phase("p0", -3000, L("Prehistory to Han", "史前至漢代", "史前至汉代"), L("Early sites", "早期遺址", "早期遗址"),
                  L("Stone Age and Han evidence", "石器與漢代證據", "石器与汉代证据"),
                  L("Hong Kong’s human story includes Stone Age sites and the Lei Cheng Uk Han tomb.", "香港的人類歷史包括石器遺址和李鄭屋漢墓。", "香港的人类历史包括石器遗址和李郑屋汉墓。"),
                  L("Chipped tools alone cannot date Wong Tei Tung.", "單憑打製石器不能為黃地峒斷代。", "单凭打制石器不能为黄地峒断代。"),
                  {"saikung": "stone", "shamshuipo": "han", "tuenmun": "coast", "taio": "coast"},
                  [], ["wongtei", "leicheng"], []),
            phase("p1", 1800, L("Coastal heritage", "海岸傳承", "海岸传承"), L("Harbours", "屯門與大澳", "屯门与大澳"),
                  L("Tuen Mun and Tai O", "屯門與大澳", "屯门与大澳"),
                  L("Coastal settlements show how sea routes and fishing shaped local life.", "沿海聚落顯示航道和漁業如何塑造地方生活。", "沿海聚落显示航道和渔业如何塑造地方生活。"),
                  L("Heritage sites connect archaeology with living communities.", "古蹟把考古與仍然生活其中的社群連起來。", "古迹把考古与仍然生活其中的社群连起来。"),
                  {"saikung": "stone", "shamshuipo": "han", "tuenmun": "coast", "taio": "coast"},
                  [arrow("c1", (113.98, 22.39), (113.86, 22.25), hk, L("Coastal link", "海岸連繫", "海岸连系"), "sea", 12)],
                  ["tuenmun", "taio"], []),
        ],
    })


def flow_modes(title_a, title_b, steps_a, steps_b=None):
    modes = [{"id": "main", "label": title_a, "steps": steps_a}]
    if steps_b is not None:
        modes.append({"id": "compare", "label": title_b, "steps": steps_b})
    return modes


def build_diags():
    # 4 Palaeolithic vs Neolithic
    nodes = [
        node("old", 40, 40, 260, 78, L("Old Stone Age", "舊石器時代", "旧石器时代"), L("Chipped tools, fire, hunting and gathering.", "打製石器、用火、捕獵和採集。", "打制石器、用火、捕猎和采集。"), "seal", "cinnabar"),
        node("new", 660, 40, 260, 78, L("New Stone Age", "新石器時代", "新石器时代"), L("Farming, herding, polished tools and pottery.", "農耕、畜牧、磨製石器和陶器。", "农耕、畜牧、磨制石器和陶器。"), "seal", "jade"),
        node("move", 40, 180, 260, 78, L("Mobile groups", "流動群體", "流动群体"), L("Many foragers moved with seasons and game.", "許多採集者隨季節和獵物遷徙。", "许多采集者随季节和猎物迁徙。"), "card", "ochre"),
        node("settle", 660, 180, 260, 78, L("Settled villages", "定居村落", "定居村落"), L("Farming supported more permanent settlements.", "農耕支持較固定的聚落。", "农耕支持较固定的聚落。"), "card", "ochre"),
        node("hk", 350, 320, 260, 86, L("Hong Kong evidence", "香港證據", "香港证据"), L("Wong Tei Tung, Sham Wan, Tai Wan and Ma Wan.", "黃地峒、深灣、大灣和馬灣。", "黄地峒、深湾、大湾和马湾。"), "band", "ink"),
        node("arch", 350, 440, 260, 78, L("Archaeology", "考古證據", "考古证据"), L("No writing survives, so objects and layers matter.", "沒有文字留存，所以器物和地層很重要。", "没有文字留存，所以器物和地层很重要。"), "card", "paper"),
    ]
    edges = [
        edge("e1", "old", "move", "bottom", "top"),
        edge("e2", "new", "settle", "bottom", "top"),
        edge("e3", "move", "hk", "bottom", "top", "orthogonal"),
        edge("e4", "settle", "hk", "bottom", "top", "orthogonal"),
        edge("e5", "hk", "arch"),
    ]
    write_diag(diagram(
        "palaeolithic-neolithic-life", "human-needs", "stone-age",
        L("Palaeolithic and Neolithic life", "舊石器與新石器生活", "旧石器与新石器生活"),
        L("Compare mobile foraging with settled farming.", "比較流動採集與定居農耕。", "比较流动采集与定居农耕。"),
        nodes, edges, flow_modes(
            L("Old Stone Age", "舊石器", "旧石器"),
            L("New Stone Age", "新石器", "新石器"),
            [
                step("s1", L("Tools", "石器", "石器"), L("Old Stone Age people made chipped tools.", "舊石器人製作打製石器。", "旧石器人制作打制石器。"), L("Technology alone cannot date every find.", "單憑技術不能為每件發現斷代。", "单凭技术不能为每件发现断代。"),
                     ["old", "move"], ["old"], ["e1"], ["e1"]),
                step("s2", L("Hong Kong", "香港", "香港"), L("Hong Kong has both Old and New Stone Age evidence.", "香港同時有舊石器和新石器證據。", "香港同时有旧石器和新石器证据。"), L("Read site dates carefully.", "閱讀遺址年代要小心。", "阅读遗址年代要小心。"),
                     ["old", "move", "hk", "arch"], ["hk"], ["e1", "e3", "e5"], ["e3"]),
            ],
            [
                step("s1", L("Farming", "農耕", "农耕"), L("New Stone Age communities farmed and made pottery.", "新石器社群從事農耕並製作陶器。", "新石器社群从事农耕并制作陶器。"), L("Settled life changed daily work.", "定居生活改變了日常勞動。", "定居生活改变了日常劳动。"),
                     ["new", "settle"], ["new"], ["e2"], ["e2"]),
                step("s2", L("Villages", "村落", "村落"), L("Sham Wan, Tai Wan and Ma Wan are local Neolithic sites.", "深灣、大灣和馬灣是本地新石器遺址。", "深湾、大湾和马湾是本地新石器遗址。"), L("Archaeology links Hong Kong to a wider prehistoric world.", "考古把香港連到更廣的史前世界。", "考古把香港连到更广的史前世界。"),
                     ["new", "settle", "hk", "arch"], ["settle", "hk"], ["e2", "e4", "e5"], ["e4"]),
            ],
        ),
    ))

    # 5 sources and dating
    nodes = [
        node("primary", 60, 50, 250, 80, L("Primary sources", "原始資料", "原始资料"), L("Objects, documents or traces from the time studied.", "來自所研究時代的器物、文獻或痕跡。", "来自所研究时代的器物、文献或痕迹。"), "seal", "cinnabar"),
        node("secondary", 650, 50, 250, 80, L("Secondary sources", "二手資料", "二手资料"), L("Later accounts that explain or interpret the past.", "後人解釋或整理過去的記述。", "后人解释或整理过去的记述。"), "seal", "jade"),
        node("bce", 60, 220, 250, 80, L("BCE dates", "公元前", "公元前"), L("Years before the Common Era count backwards.", "公元前年份倒數計算。", "公元前年份倒数计算。"), "card", "ochre"),
        node("ce", 650, 220, 250, 80, L("CE dates", "公元", "公元"), L("Years of the Common Era count forwards.", "公元年份順數計算。", "公元年份顺数计算。"), "card", "ochre"),
        node("ask", 355, 380, 250, 90, L("Ask the source", "追問史料", "追问史料"), L("Who made it, when, and what can it prove?", "誰製作、何時、能證明甚麼？", "谁制作、何时、能证明甚么？"), "band", "ink"),
    ]
    edges = [edge("e1", "primary", "ask", "bottom", "top", "orthogonal"), edge("e2", "secondary", "ask", "bottom", "top", "orthogonal"),
             edge("e3", "bce", "ask", "right", "left", "orthogonal"), edge("e4", "ce", "ask", "left", "right", "orthogonal")]
    write_diag(diagram(
        "historical-sources-dating", "human-needs", "sources",
        L("Historical sources and dating", "史料與斷代", "史料与断代"),
        L("Primary and secondary sources, BCE and CE.", "原始與二手資料，以及公元前和公元。", "原始与二手资料，以及公元前和公元。"),
        nodes, edges, flow_modes(L("Sources", "史料", "史料"), L("Dates", "年代", "年代"),
            [step("s1", L("Primary", "原始", "原始"), L("A pot from Sham Wan is a primary source.", "深灣出土的陶罐是原始資料。", "深湾出土的陶罐是原始资料。"), L("The object comes from the period itself.", "器物本身來自該時期。", "器物本身来自该时期。"),
                  ["primary", "ask"], ["primary"], ["e1"], ["e1"]),
             step("s2", L("Secondary", "二手", "二手"), L("A museum panel explaining the site is secondary.", "解說遺址的博物館說明牌是二手資料。", "解说遗址的博物馆说明牌是二手资料。"), L("Later writers can still be useful if we check them.", "後人記述若經核對，仍然有用。", "后人记述若经核对，仍然有用。"),
                  ["primary", "secondary", "ask"], ["secondary"], ["e1", "e2"], ["e2"])],
            [step("s1", L("BCE", "公元前", "公元前"), L("10000 BCE is earlier than 3000 BCE.", "公元前10000年早於公元前3000年。", "公元前10000年早于公元前3000年。"), L("Larger BCE numbers are earlier.", "公元前數字愈大，年代愈早。", "公元前数字愈大，年代愈早。"),
                  ["bce", "ask"], ["bce"], ["e3"], ["e3"]),
             step("s2", L("CE", "公元", "公元"), L("476 CE is later than 27 BCE.", "公元476年晚於公元前27年。", "公元476年晚于公元前27年。"), L("Name the era before comparing years.", "比較年份前先說明紀元。", "比较年份前先说明纪元。"),
                  ["bce", "ce", "ask"], ["ce"], ["e3", "e4"], ["e4"])],
        ),
    ))

    # 6 six pillars
    labels = [
        ("writing", L("Writing", "文字", "文字"), L("Records laws, rituals and accounts.", "記錄法律、祭祀和帳目。", "记录法律、祭祀和帐目。")),
        ("cities", L("Cities", "城市", "城市"), L("Dense settlements with specialised work.", "人口密集並有分工的聚落。", "人口密集并有分工的聚落。")),
        ("gov", L("Government", "政府", "政府"), L("Rulers, officials and laws keep order.", "統治者、官員和法律維持秩序。", "统治者、官员和法律维持秩序。")),
        ("religion", L("Religion", "宗教", "宗教"), L("Temples and rituals organised belief.", "廟宇和儀式組織信仰。", "庙宇和仪式组织信仰。")),
        ("crafts", L("Crafts", "工藝", "工艺"), L("Metalwork, pottery and building skills.", "金屬、陶器和建築技術。", "金属、陶器和建筑技术。")),
        ("trade", L("Trade", "貿易", "贸易"), L("Exchange of goods within and beyond the valley.", "河谷內外的物資交換。", "河谷内外的物资交换。")),
    ]
    nodes = [node("civ", 350, 30, 260, 70, L("Civilisation", "文明", "文明"), L("The lesson uses six linked features.", "課文用六項互相關連的特徵。", "课文用六项互相关连的特征。"), "seal", "cinnabar")]
    edges = []
    ids = []
    for i, (nid, lab, note) in enumerate(labels):
        x = 40 + (i % 3) * 310
        y = 160 + (i // 3) * 160
        nodes.append(node(nid, x, y, 260, 90, lab, note, "card", "jade" if i % 2 == 0 else "ochre"))
        edges.append(edge(f"e{i}", "civ", nid, "bottom", "top", "orthogonal"))
        ids.append(nid)
    steps = []
    for i, nid in enumerate(ids):
        vis = ["civ"] + ids[: i + 1]
        vis_e = [f"e{j}" for j in range(i + 1)]
        steps.append(step(f"s{i}", labels[i][1], labels[i][2], L("Each feature supports the others.", "各項特徵互相支持。", "各项特征互相支持。"), vis, [nid], vis_e, [f"e{i}"]))
    write_diag(diagram(
        "civilisation-six-pillars", "human-needs", "civilisations",
        L("Features of a civilisation", "文明的特徵", "文明的特征"),
        L("Writing, cities, government, religion, crafts and trade.", "文字、城市、政府、宗教、工藝與貿易。", "文字、城市、政府、宗教、工艺与贸易。"),
        nodes, edges, [{"id": "pillars", "label": L("Six features", "六項特徵", "六项特征"), "steps": steps}],
    ))

    # 7 irrigation surplus hierarchy
    nodes = [
        node("river", 350, 30, 260, 70, L("River flood", "河流泛濫", "河流泛滥"), L("Floodwater and silt made farming possible.", "洪水和淤泥使農耕成為可能。", "洪水和淤泥使农耕成为可能。"), "seal", "jade"),
        node("irrig", 80, 160, 240, 80, L("Irrigation", "灌溉", "灌溉"), L("Canals and basins stored and shared water.", "渠道和水池儲水並分配用水。", "渠道和水池储水并分配用水。"), "card", "ochre"),
        node("surplus", 640, 160, 240, 80, L("Grain surplus", "餘糧", "余粮"), L("Extra food freed some people for other work.", "餘糧讓部分人可以從事其他工作。", "余粮让部分人可以从事其他工作。"), "card", "ochre"),
        node("rank", 350, 300, 260, 80, L("Social ranks", "社會等級", "社会等级"), L("Rulers, priests, scribes, craft workers and farmers.", "統治者、祭司、書吏、工匠和農民。", "统治者、祭司、书吏、工匠和农民。"), "band", "cinnabar"),
        node("fc", 80, 430, 240, 80, L("Fertile Crescent", "新月沃土", "新月沃土"), L("Tigris and Euphrates floods were less regular.", "兩河泛濫較不規律。", "两河泛滥较不规律。"), "card", "paper"),
        node("nile", 640, 430, 240, 80, L("Nile Valley", "尼羅河谷", "尼罗河谷"), L("The Nile flood was more regular and predictable.", "尼羅河泛濫較有規律、較可預測。", "尼罗河泛滥较有规律、较可预测。"), "card", "paper"),
    ]
    edges = [edge("e1", "river", "irrig", "bottom", "top", "orthogonal"), edge("e2", "river", "surplus", "bottom", "top", "orthogonal"),
             edge("e3", "irrig", "rank", "bottom", "top", "orthogonal"), edge("e4", "surplus", "rank", "bottom", "top", "orthogonal"),
             edge("e5", "rank", "fc", "bottom", "top", "orthogonal"), edge("e6", "rank", "nile", "bottom", "top", "orthogonal")]
    write_diag(diagram(
        "irrigation-surplus-hierarchy", "human-needs", "fertile-crescent",
        L("Irrigation, surplus and hierarchy", "灌溉、餘糧與等級", "灌溉、余粮与等级"),
        L("How river farming supported ranked societies.", "河谷農耕如何支持等級社會。", "河谷农耕如何支持等级社会。"),
        nodes, edges, flow_modes(L("Fertile Crescent", "新月沃土", "新月沃土"), L("Nile Valley", "尼羅河谷", "尼罗河谷"),
            [step("s1", L("Water", "治水", "治水"), L("Farmers in the Fertile Crescent managed less predictable floods.", "新月沃土農民要應付較不規律的泛濫。", "新月沃土农民要应付较不规律的泛滥。"), L("Irrigation needed organised labour.", "灌溉需要有組織的勞動。", "灌溉需要有组织的劳动。"),
                  ["river", "irrig", "fc"], ["irrig"], ["e1", "e5"], ["e1"]),
             step("s2", L("Ranks", "等級", "等级"), L("Surplus and writing supported kings, priests and scribes.", "餘糧和文字支持君王、祭司和書吏。", "余粮和文字支持君王、祭司和书吏。"), L("Hierarchy grew with stored grain and cities.", "等級隨儲糧和城市而發展。", "等级随储粮和城市而发展。"),
                  ["river", "irrig", "surplus", "rank", "fc"], ["rank"], ["e1", "e2", "e3", "e4", "e5"], ["e3", "e4"])],
            [step("s1", L("Nile flood", "尼羅泛濫", "尼罗泛滥"), L("The Nile’s regular flood helped Egyptian farming.", "尼羅河定期泛濫有助埃及農耕。", "尼罗河定期泛滥有助埃及农耕。"), L("A predictable flood favoured a united river kingdom.", "可預測的泛濫有利統一的河谷王國。", "可预测的泛滥有利统一的河谷王国。"),
                  ["river", "irrig", "nile"], ["nile"], ["e1", "e6"], ["e6"]),
             step("s2", L("Pharaoh", "法老", "法老"), L("Pharaohs stood at the top of a ranked Nile society.", "法老位居尼羅河等級社會的頂端。", "法老位居尼罗河等级社会的顶端。"), L("Compare flood patterns before comparing kings.", "比較君王之前，先比較泛濫形態。", "比较君王之前，先比较泛滥形态。"),
                  ["river", "irrig", "surplus", "rank", "nile"], ["rank", "nile"], ["e1", "e2", "e3", "e4", "e6"], ["e4"])],
        ),
        also=["nile"],
    ))

    # 8 four valley compare
    nodes = [
        node("fc", 40, 40, 200, 80, L("Fertile Crescent", "新月沃土", "新月沃土"), L("Cuneiform, city-states and later empires.", "楔形文字、城邦和後來的帝國。", "楔形文字、城邦和后来的帝国。"), "card", "cinnabar"),
        node("nile", 270, 40, 200, 80, L("Nile", "尼羅河", "尼罗河"), L("Hieroglyphs, pharaohs and pyramids.", "象形文字、法老和金字塔。", "象形文字、法老和金字塔。"), "card", "jade"),
        node("indus", 500, 40, 200, 80, L("Indus", "印度河", "印度河"), L("Planned towns; script not yet fully read.", "規劃市鎮；文字尚未完全解讀。", "规划市镇；文字尚未完全解读。"), "card", "ochre"),
        node("hh", 730, 40, 190, 80, L("Huang He", "黃河", "黄河"), L("Oracle bones, bronze and early dynasties.", "甲骨、青銅和早期王朝。", "甲骨、青铜和早期王朝。"), "card", "ink"),
        node("water", 200, 200, 250, 80, L("River water", "河水", "河水"), L("Each valley depended on a major river.", "每個河谷都依賴大河。", "每个河谷都依赖大河。"), "band", "paper"),
        node("write", 510, 200, 250, 80, L("Writing", "文字", "文字"), L("Scripts differed, but all kept records.", "文字不同，但都用以記事。", "文字不同，但都用以记事。"), "band", "paper"),
        node("city", 200, 360, 250, 80, L("Cities", "城市", "城市"), L("Ur, Memphis, Harappa and Shang centres.", "烏爾、孟斐斯、哈拉帕和商代中心。", "乌尔、孟菲斯、哈拉帕和商代中心。"), "card", "jade"),
        node("rule", 510, 360, 250, 80, L("Rule", "統治", "统治"), L("Kings or elites organised labour and defence.", "君王或精英組織勞動和防衛。", "君王或精英组织劳动和防卫。"), "card", "cinnabar"),
    ]
    edges = [edge("e1", "fc", "water", "bottom", "top", "orthogonal"), edge("e2", "nile", "water", "bottom", "top", "orthogonal"),
             edge("e3", "indus", "write", "bottom", "top", "orthogonal"), edge("e4", "hh", "write", "bottom", "top", "orthogonal"),
             edge("e5", "water", "city"), edge("e6", "write", "rule")]
    alln = ["fc", "nile", "indus", "hh", "water", "write", "city", "rule"]
    alle = ["e1", "e2", "e3", "e4", "e5", "e6"]
    write_diag(diagram(
        "four-river-valley-compare", "human-needs", "comparison",
        L("Comparing the four river valleys", "比較四大河谷", "比较四大河谷"),
        L("Shared needs and different scripts, cities and rulers.", "共同需要，以及不同的文字、城市和統治者。", "共同需要，以及不同的文字、城市和统治者。"),
        nodes, edges, [
            {"id": "rivers", "label": L("Rivers", "河流", "河流"), "steps": [
                step("s1", L("Water", "水源", "水源"), L("All four civilisations grew beside great rivers.", "四大文明都在大河旁興起。", "四大文明都在大河旁兴起。"), L("Start a comparison with the shared setting.", "比較先從共同環境開始。", "比较先从共同环境开始。"),
                     ["fc", "nile", "indus", "hh", "water"], ["water"], ["e1", "e2"], ["e1", "e2"]),
                step("s2", L("Cities", "城市", "城市"), L("Surplus grain supported urban centres.", "餘糧支持城市中心。", "余粮支持城市中心。"), L("City plans differed, but specialised work appeared.", "城市規劃不同，但都出現分工。", "城市规划不同，但都出现分工。"),
                     alln, ["city"], alle, ["e5"]),
            ]},
            {"id": "culture", "label": L("Writing and rule", "文字與統治", "文字与统治"), "steps": [
                step("s1", L("Scripts", "文字", "文字"), L("Cuneiform, hieroglyphs, Indus signs and oracle bones.", "楔形文字、象形文字、印度河符號和甲骨。", "楔形文字、象形文字、印度河符号和甲骨。"), L("Writing served temples, palaces and memory.", "文字服務廟宇、王宮和記憶。", "文字服务庙宇、王宫和记忆。"),
                     ["fc", "nile", "indus", "hh", "write"], ["write"], ["e3", "e4"], ["e3", "e4"]),
                step("s2", L("Power", "權力", "权力"), L("Each valley developed organised rule.", "每個河谷都發展出有組織的統治。", "每个河谷都发展出有组织的统治。"), L("Compare evidence, not only famous names.", "比較證據，而不只比較名人。", "比较证据，而不只比较名人。"),
                     alln, ["rule"], alle, ["e6"]),
            ]},
        ],
        also=["indus", "huanghe"],
    ))

    # Topic 2 diagrams
    nodes = [
        node("ath", 60, 40, 280, 80, L("Athens", "雅典", "雅典"), L("A polis that developed citizen democracy.", "發展出公民民主的城邦。", "发展出公民民主的城邦。"), "seal", "jade"),
        node("spa", 620, 40, 280, 80, L("Sparta", "斯巴達", "斯巴达"), L("An oligarchy ruled by a narrow citizen elite.", "由少數公民精英統治的寡頭政體。", "由少数公民精英统治的寡头政体。"), "seal", "cinnabar"),
        node("assy", 60, 180, 280, 80, L("Assembly", "公民大會", "公民大会"), L("Male citizens debated and voted.", "男性公民辯論和投票。", "男性公民辩论和投票。"), "card", "ochre"),
        node("agoge", 620, 180, 280, 80, L("Military training", "軍事訓練", "军事训练"), L("Spartan life centred on war and discipline.", "斯巴達生活以戰爭和紀律為中心。", "斯巴达生活以战争和纪律为中心。"), "card", "ochre"),
        node("limit", 340, 340, 280, 90, L("Shared limits", "共同限制", "共同限制"), L("Women, foreigners and enslaved people were excluded from rule.", "婦女、外邦人和奴隸被排除在統治之外。", "妇女、外邦人和奴隶被排除在统治之外。"), "band", "ink"),
    ]
    edges = [edge("e1", "ath", "assy"), edge("e2", "spa", "agoge"), edge("e3", "assy", "limit", "bottom", "top", "orthogonal"), edge("e4", "agoge", "limit", "bottom", "top", "orthogonal")]
    write_diag(diagram(
        "athens-sparta-compare", "european-civilisation", "greece",
        L("Athens democracy and Sparta oligarchy", "雅典民主與斯巴達寡頭", "雅典民主与斯巴达寡头"),
        L("Two Greek models of citizenship and rule.", "兩種希臘公民與統治模式。", "两种希腊公民与统治模式。"),
        nodes, edges, flow_modes(L("Athens", "雅典", "雅典"), L("Sparta", "斯巴達", "斯巴达"),
            [step("s1", L("Citizens", "公民", "公民"), L("Athens widened participation after Cleisthenes.", "克里斯提尼之後，雅典擴大公民參與。", "克里斯提尼之后，雅典扩大公民参与。"), L("Democracy here meant citizen rule, not modern universal suffrage.", "這裏的民主指公民統治，並非現代普選。", "这里的民主指公民统治，并非现代普选。"),
                  ["ath", "assy"], ["ath"], ["e1"], ["e1"]),
             step("s2", L("Limits", "限制", "限制"), L("Athenian democracy still excluded many residents.", "雅典民主仍排除許多居民。", "雅典民主仍排除许多居民。"), L("Ask who could speak in the assembly.", "要問誰能在公民大會發言。", "要问谁能在公民大会发言。"),
                  ["ath", "assy", "limit"], ["limit"], ["e1", "e3"], ["e3"])],
            [step("s1", L("Oligarchy", "寡頭", "寡头"), L("Sparta kept power with a small citizen body and two kings.", "斯巴達把權力留在少數公民和兩位國王手中。", "斯巴达把权力留在少数公民和两位国王手中。"), L("Military training shaped Spartan citizenship.", "軍事訓練塑造斯巴達公民身分。", "军事训练塑造斯巴达公民身份。"),
                  ["spa", "agoge"], ["spa"], ["e2"], ["e2"]),
             step("s2", L("Compare", "比較", "比较"), L("Both poleis excluded large groups from power.", "兩個城邦都把大批人口排除在權力之外。", "两个城邦都把大批人口排除在权力之外。"), L("Compare institutions, not only battles.", "比較制度，而不只比較戰役。", "比较制度，而不只比较战役。"),
                  ["spa", "agoge", "limit", "ath"], ["limit"], ["e2", "e4"], ["e4"])],
        ),
    ))

    nodes = [
        node("consul", 60, 40, 240, 76, L("Consuls", "執政官", "执政官"), L("Two consuls held executive power for one year.", "兩名執政官掌行政權，任期一年。", "两名执政官掌行政权，任期一年。"), "card", "cinnabar"),
        node("senate", 360, 40, 240, 76, L("Senate", "元老院", "元老院"), L("Senior magistrates advised and guided policy.", "資深官員提供意見並引導政策。", "资深官员提供意见并引导政策。"), "card", "jade"),
        node("assembly", 660, 40, 240, 76, L("Assemblies", "公民大會", "公民大会"), L("Citizens voted on laws and magistrates.", "公民投票決定法律和官員。", "公民投票决定法律和官员。"), "card", "ochre"),
        node("check", 360, 180, 240, 76, L("Checks", "制衡", "制衡"), L("Colleagues and vetoes limited ambition.", "同僚和否決權限制野心。", "同僚和否决权限制野心。"), "band", "ink"),
        node("aug", 200, 330, 250, 80, L("Augustus", "奧古斯都", "奥古斯都"), L("The first emperor kept republican forms.", "首位皇帝保留共和形式。", "首位皇帝保留共和形式。"), "seal", "cinnabar"),
        node("army", 510, 330, 250, 80, L("Army and provinces", "軍隊與行省", "军队与行省"), L("Imperial power rested on soldiers and governors.", "帝國權力依靠士兵和總督。", "帝国权力依靠士兵和总督。"), "card", "jade"),
        node("law", 355, 450, 250, 70, L("Roman law", "羅馬法", "罗马法"), L("Law continued from Republic to Empire.", "法律由共和延續到帝國。", "法律由共和延续到帝国。"), "band", "paper"),
    ]
    edges = [edge("e1", "consul", "check", "bottom", "top", "orthogonal"), edge("e2", "senate", "check"), edge("e3", "assembly", "check", "bottom", "top", "orthogonal"),
             edge("e4", "check", "aug", "bottom", "top", "orthogonal"), edge("e5", "aug", "army", "right", "left"), edge("e6", "army", "law", "bottom", "top", "orthogonal")]
    write_diag(diagram(
        "roman-republic-empire", "european-civilisation", "rome",
        L("Roman Republic and Empire", "羅馬共和與帝國", "罗马共和与帝国"),
        L("Checks and balances, then imperial rule.", "先看制衡，再看帝國統治。", "先看制衡，再看帝国统治。"),
        nodes, edges, flow_modes(L("Republic", "共和", "共和"), L("Empire", "帝國", "帝国"),
            [step("s1", L("Offices", "官職", "官职"), L("Consuls, Senate and assemblies shared power.", "執政官、元老院和公民大會分享權力。", "执政官、元老院和公民大会分享权力。"), L("Annual office reduced the chance of kingship.", "一年任期減低再出現王政的機會。", "一年任期减低再出现王政的机会。"),
                  ["consul", "senate", "assembly", "check"], ["check"], ["e1", "e2", "e3"], ["e2"]),
             step("s2", L("Strain", "壓力", "压力"), L("Expansion and rival generals strained the Republic.", "擴張和將領相爭使共和承受壓力。", "扩张和将领相争使共和承受压力。"), L("Julius Caesar’s rise showed the crisis.", "凱撒崛起顯示這場危機。", "凯撒崛起显示这场危机。"),
                  ["consul", "senate", "assembly", "check"], ["senate"], ["e1", "e2", "e3"], ["e1"])],
            [step("s1", L("Augustus", "奧古斯都", "奥古斯都"), L("After 27 BCE Augustus held supreme power.", "公元前27年後奧古斯都掌握最高權力。", "公元前27年后奥古斯都掌握最高权力。"), L("The Empire kept some republican titles.", "帝國保留部分共和職銜。", "帝国保留部分共和职衔。"),
                  ["aug", "army", "law"], ["aug"], ["e5", "e6"], ["e5"]),
             step("s2", L("Provinces", "行省", "行省"), L("Governors, roads and law bound the empire.", "總督、道路和法律把帝國連起來。", "总督、道路和法律把帝国连起来。"), L("Compare who held power in 509 BCE and 27 BCE.", "比較公元前509年與公元前27年誰掌權。", "比较公元前509年与公元前27年谁掌权。"),
                  ["check", "aug", "army", "law"], ["law"], ["e4", "e5", "e6"], ["e6"])],
        ),
    ))

    nodes = [
        node("tables", 60, 40, 250, 80, L("Twelve Tables", "十二銅表法", "十二铜表法"), L("Early written Roman law, c. 450 BCE.", "早期成文羅馬法，約公元前450年。", "早期成文罗马法，约公元前450年。"), "seal", "cinnabar"),
        node("roads", 355, 40, 250, 80, L("Roads and aqueducts", "道路與水道", "道路与水道"), L("Engineering moved armies, goods and water.", "工程運送軍隊、貨物和水。", "工程运送军队、货物和水。"), "card", "jade"),
        node("latin", 650, 40, 250, 80, L("Latin and cities", "拉丁語與城市", "拉丁语与城市"), L("Language, forums and citizenship spread.", "語言、廣場和公民權向外傳播。", "语言、广场和公民权向外传播。"), "card", "ochre"),
        node("church", 200, 220, 250, 80, L("Christian Empire", "基督宗教帝國", "基督宗教帝国"), L("Later emperors supported the Church.", "後來的皇帝支持教會。", "后来的皇帝支持教会。"), "card", "ink"),
        node("east", 510, 220, 250, 80, L("Byzantine East", "拜占庭東方", "拜占庭东方"), L("Justinian collected Roman law.", "查士丁尼彙編羅馬法。", "查士丁尼汇编罗马法。"), "card", "jade"),
        node("legacy", 355, 390, 250, 90, L("Later Europe", "後世歐洲", "后世欧洲"), L("Law, roads and Latin shaped medieval and modern Europe.", "法律、道路和拉丁語影響中世紀和近代歐洲。", "法律、道路和拉丁语影响中世纪和近代欧洲。"), "band", "cinnabar"),
    ]
    edges = [edge("e1", "tables", "legacy", "bottom", "top", "orthogonal"), edge("e2", "roads", "legacy"), edge("e3", "latin", "legacy", "bottom", "top", "orthogonal"),
             edge("e4", "church", "legacy", "bottom", "top", "orthogonal"), edge("e5", "east", "legacy", "bottom", "top", "orthogonal")]
    write_diag(diagram(
        "roman-legacy-flow", "european-civilisation", "rome",
        L("Roman law, engineering and legacy", "羅馬法、工程與遺產", "罗马法、工程与遗产"),
        L("How Roman institutions outlasted the western throne.", "羅馬制度如何在西部皇位結束後延續。", "罗马制度如何在西部皇位结束后延续。"),
        nodes, edges, [{"id": "legacy", "label": L("Legacy", "遺產", "遗产"), "steps": [
            step("s1", L("Law", "法律", "法律"), L("The Twelve Tables made law public.", "十二銅表法使法律公開。", "十二铜表法使法律公开。"), L("Written law limited arbitrary judgement.", "成文法限制任意判決。", "成文法限制任意判决。"),
                 ["tables", "legacy"], ["tables"], ["e1"], ["e1"]),
            step("s2", L("Works", "工程", "工程"), L("Roads and aqueducts served the empire.", "道路和水道服務帝國。", "道路和水道服务帝国。"), L("Engineering was a tool of rule.", "工程是統治工具。", "工程是统治工具。"),
                 ["tables", "roads", "latin", "legacy"], ["roads"], ["e1", "e2", "e3"], ["e2"]),
            step("s3", L("After Rome", "羅馬之後", "罗马之后"), L("The Church and Byzantium carried Roman traditions forward.", "教會和拜占庭把羅馬傳統延續下去。", "教会和拜占庭把罗马传统延续下去。"), L("476 ended a western throne, not every Roman habit.", "476年結束西部皇位，並非結束所有羅馬習慣。", "476年结束西部皇位，并非结束所有罗马习惯。"),
                 ["tables", "roads", "latin", "church", "east", "legacy"], ["legacy"], ["e1", "e2", "e3", "e4", "e5"], ["e4", "e5"]),
        ]}],
    ))

    nodes = [
        node("king", 355, 28, 250, 68, L("King", "國王", "国王"), L("The king stood at the top of the feudal order.", "國王位居封建秩序頂端。", "国王位居封建秩序顶端。"), "seal", "cinnabar"),
        node("lords", 355, 140, 250, 68, L("Great lords", "大領主", "大领主"), L("Nobles held land from the king.", "貴族從國王取得土地。", "贵族从国王取得土地。"), "card", "jade"),
        node("knights", 355, 252, 250, 68, L("Knights", "騎士", "骑士"), L("Vassals owed military service.", "封臣須服軍役。", "封臣须服军役。"), "card", "ochre"),
        node("peasants", 355, 364, 250, 68, L("Peasants", "農民", "农民"), L("Most people farmed and owed dues.", "大多數人耕田並繳納義務。", "大多数人耕田并缴纳义务。"), "card", "ink"),
        node("duty", 40, 200, 230, 90, L("Mutual duties", "相互義務", "相互义务"), L("Land and protection in return for loyalty and service.", "以土地和保護換取效忠與服務。", "以土地和保护换取效忠与服务。"), "band", "paper"),
        node("church", 690, 200, 230, 90, L("Church lords", "教會領主", "教会领主"), L("Bishops and abbots could also hold land.", "主教和修道院院長也可擁有土地。", "主教和修道院院长也可拥有土地。"), "card", "jade"),
    ]
    edges = [edge("e1", "king", "lords"), edge("e2", "lords", "knights"), edge("e3", "knights", "peasants"),
             edge("e4", "lords", "duty", "left", "right", "orthogonal"), edge("e5", "lords", "church", "right", "left", "orthogonal")]
    write_diag(diagram(
        "feudal-pyramid-obligations", "european-civilisation", "feudal",
        L("Feudal pyramid and mutual duties", "封建金字塔與相互義務", "封建金字塔与相互义务"),
        L("Land, loyalty and service in medieval Europe.", "中世紀歐洲的土地、效忠與服務。", "中世纪欧洲的土地、效忠与服务。"),
        nodes, edges, [{"id": "pyramid", "label": L("Pyramid", "金字塔", "金字塔"), "steps": [
            step("s1", L("King", "國王", "国王"), L("The king granted land to great lords.", "國王把土地授予大領主。", "国王把土地授予大领主。"), L("Land was the basis of power.", "土地是權力的基礎。", "土地是权力的基础。"),
                 ["king", "lords"], ["king"], ["e1"], ["e1"]),
            step("s2", L("Vassals", "封臣", "封臣"), L("Lords granted land to knights for military service.", "領主把土地授予騎士，換取軍役。", "领主把土地授予骑士，换取军役。"), L("A vassal owed loyalty to his lord.", "封臣須向領主效忠。", "封臣须向领主效忠。"),
                 ["king", "lords", "knights", "duty"], ["knights", "duty"], ["e1", "e2", "e4"], ["e2", "e4"]),
            step("s3", L("Peasants", "農民", "农民"), L("Peasants farmed the land and owed labour or dues.", "農民耕種土地，並須提供勞役或繳納義務。", "农民耕种土地，并须提供劳役或缴纳义务。"), L("The pyramid rested on peasant work.", "金字塔建基於農民的勞動。", "金字塔建基于农民的劳动。"),
                 ["king", "lords", "knights", "peasants", "duty", "church"], ["peasants"], ["e1", "e2", "e3", "e4", "e5"], ["e3"]),
        ]}],
    ))

    nodes = [
        node("lord", 355, 30, 250, 70, L("Lord’s manor", "領主莊園", "领主庄园"), L("The manor was a rural unit of land and power.", "莊園是土地與權力的農村單位。", "庄园是土地与权力的农村单位。"), "seal", "cinnabar"),
        node("strips", 60, 160, 240, 80, L("Open strips", "敞田條地", "敞田条地"), L("Peasants farmed scattered strips.", "農民耕種分散的條地。", "农民耕种分散的条地。"), "card", "ochre"),
        node("mill", 660, 160, 240, 80, L("Mill and oven", "磨坊與烤爐", "磨坊与烤炉"), L("Peasants paid to use the lord’s mill.", "農民使用領主磨坊須付費用。", "农民使用领主磨坊须付费用。"), "card", "jade"),
        node("court", 60, 310, 240, 80, L("Manor court", "莊園法庭", "庄园法庭"), L("Local disputes and labour fines were heard here.", "地方糾紛和勞役罰款在此審理。", "地方纠纷和劳役罚款在此审理。"), "card", "ink"),
        node("work", 660, 310, 240, 80, L("Labour dues", "勞役義務", "劳役义务"), L("Families worked the lord’s land at busy seasons.", "農忙時家庭要為領主土地工作。", "农忙时家庭要为领主土地工作。"), "card", "cinnabar"),
        node("self", 355, 440, 250, 80, L("Self-sufficient", "自給自足", "自给自足"), L("Most food and goods were produced locally.", "大部分糧食和物品在本地生產。", "大部分粮食和物品在本地生产。"), "band", "paper"),
    ]
    edges = [edge("e1", "lord", "strips", "bottom", "top", "orthogonal"), edge("e2", "lord", "mill", "bottom", "top", "orthogonal"),
             edge("e3", "strips", "court"), edge("e4", "mill", "work"), edge("e5", "court", "self", "bottom", "top", "orthogonal"),
             edge("e6", "work", "self", "bottom", "top", "orthogonal")]
    write_diag(diagram(
        "medieval-manor-system", "european-civilisation", "feudal",
        L("The medieval manor", "中世紀莊園", "中世纪庄园"),
        L("Strips, mill, court and labour dues.", "條地、磨坊、法庭與勞役。", "条地、磨坊、法庭与劳役。"),
        nodes, edges, [{"id": "manor", "label": L("Manor", "莊園", "庄园"), "steps": [
            step("s1", L("Land", "土地", "土地"), L("The lord held the manor; peasants farmed strips.", "領主擁有莊園，農民耕種條地。", "领主拥有庄园，农民耕种条地。"), L("A manor was both a farm and a lordship.", "莊園既是農場，也是領主權力單位。", "庄园既是农场，也是领主权力单位。"),
                 ["lord", "strips"], ["strips"], ["e1"], ["e1"]),
            step("s2", L("Dues", "義務", "义务"), L("Mill fees, labour and the manor court bound villagers.", "磨坊費、勞役和莊園法庭約束村民。", "磨坊费、劳役和庄园法庭约束村民。"), L("Read court rolls for daily obligations.", "閱讀法庭紀錄可看到日常義務。", "阅读法庭纪录可看到日常义务。"),
                 ["lord", "strips", "mill", "court", "work"], ["work", "mill"], ["e1", "e2", "e3", "e4"], ["e2", "e4"]),
            step("s3", L("Local life", "地方生活", "地方生活"), L("The manor aimed to supply most daily needs.", "莊園力求供應大部分日常所需。", "庄园力求供应大部分日常所需。"), L("Self-sufficiency did not mean equality.", "自給自足並不代表平等。", "自给自足并不代表平等。"),
                 ["lord", "strips", "mill", "court", "work", "self"], ["self"], ["e1", "e2", "e3", "e4", "e5", "e6"], ["e5", "e6"]),
        ]}],
    ))

    nodes = [
        node("pope", 355, 28, 250, 70, L("Church", "教會", "教会"), L("The Christian Church guided belief and learning.", "基督宗教教會引導信仰和學術。", "基督宗教教会引导信仰和学术。"), "seal", "cinnabar"),
        node("monk", 60, 160, 250, 80, L("Monasteries", "修道院", "修道院"), L("Monks prayed, copied books and farmed.", "修士祈禱、抄書和耕作。", "修士祈祷、抄书和耕作。"), "card", "jade"),
        node("gothic", 650, 160, 250, 80, L("Gothic churches", "哥德式教堂", "哥特式教堂"), L("Cathedrals showed faith, skill and civic pride.", "主教座堂展現信仰、技藝和城市自豪。", "主教座堂展现信仰、技艺和城市自豪。"), "card", "ochre"),
        node("noble", 60, 320, 200, 80, L("Nobles", "貴族", "贵族"), L("Castles, hunting and war training.", "城堡、狩獵和軍事訓練。", "城堡、狩猎和军事训练。"), "card", "cinnabar"),
        node("town", 280, 320, 200, 80, L("Townspeople", "市民", "市民"), L("Merchants and guild craft workers.", "商人和行會工匠。", "商人和行会工匠。"), "card", "jade"),
        node("peasant", 500, 320, 200, 80, L("Peasants", "農民", "农民"), L("The majority who carried heavy labour.", "佔多數並承擔繁重勞動的人。", "占多数并承担繁重劳动的人。"), "card", "ochre"),
        node("clergy", 720, 320, 200, 80, L("Clergy", "神職人員", "神职人员"), L("Prayer, teaching and Church lands.", "祈禱、教學和教會土地。", "祈祷、教学和教会土地。"), "card", "ink"),
        node("uni", 355, 450, 250, 70, L("Universities", "大學", "大学"), L("Medieval schools grew from Church learning.", "中世紀學校由教會學術發展而來。", "中世纪学校由教会学术发展而来。"), "band", "paper"),
    ]
    edges = [edge("e1", "pope", "monk", "bottom", "top", "orthogonal"), edge("e2", "pope", "gothic", "bottom", "top", "orthogonal"),
             edge("e3", "monk", "uni", "bottom", "top", "orthogonal"), edge("e4", "gothic", "clergy", "bottom", "top"),
             edge("e5", "noble", "peasant", "right", "left", "orthogonal")]
    write_diag(diagram(
        "medieval-church-lifestyles", "european-civilisation", "church",
        L("Church, monasteries and medieval lives", "教會、修道院與中世紀生活", "教会、修道院与中世纪生活"),
        L("Faith, learning and the lives of social classes.", "信仰、學術與各階層生活。", "信仰、学术与各阶层生活。"),
        nodes, edges, flow_modes(L("Church", "教會", "教会"), L("Lifestyles", "生活方式", "生活方式"),
            [step("s1", L("Monks", "修士", "修士"), L("Benedictine houses organised prayer and work.", "本篤會院舍組織祈禱與勞動。", "本笃会院舍组织祈祷与劳动。"), L("Monasteries preserved books.", "修道院保存書籍。", "修道院保存书籍。"),
                  ["pope", "monk"], ["monk"], ["e1"], ["e1"]),
             step("s2", L("Learning", "學術", "学术"), L("Gothic cathedrals and universities grew with the Church.", "哥德式主教座堂和大學隨教會發展。", "哥特式主教座堂和大学随教会发展。"), L("Faith and learning were linked.", "信仰與學術互相連繫。", "信仰与学术互相连系。"),
                  ["pope", "monk", "gothic", "uni"], ["gothic", "uni"], ["e1", "e2", "e3"], ["e2", "e3"])],
            [step("s1", L("Classes", "階層", "阶层"), L("Nobles, clergy, townspeople and peasants lived differently.", "貴族、神職、市民和農民生活不同。", "贵族、神职、市民和农民生活不同。"), L("Daily life followed rank and work.", "日常生活隨身分和職業而異。", "日常生活随身份和职业而异。"),
                  ["noble", "town", "peasant", "clergy"], ["peasant"], ["e5"], ["e5"]),
             step("s2", L("Church role", "教會角色", "教会角色"), L("Clergy served parishes and held land.", "神職人員服務堂區並擁有土地。", "神职人员服务堂区并拥有土地。"), L("Compare a castle, a workshop and a village.", "比較城堡、作坊和村落。", "比较城堡、作坊和村落。"),
                  ["pope", "noble", "town", "peasant", "clergy", "gothic"], ["clergy"], ["e2", "e4", "e5"], ["e4"])],
        ),
        also=["medieval-life"],
    ))

    # Topic 3
    nodes = [
        node("faith", 355, 28, 250, 70, L("Shahada", "清真言", "清真言"), L("Declaration of faith in one God.", "宣示信仰獨一的真主。", "宣示信仰独一的真主。"), "seal", "cinnabar"),
        node("pray", 40, 150, 200, 76, L("Prayer", "禮拜", "礼拜"), L("Five daily prayers.", "每日五次禮拜。", "每日五次礼拜。"), "card", "jade"),
        node("zakat", 270, 150, 200, 76, L("Almsgiving", "天課", "天课"), L("Giving to those in need.", "賙濟有需要的人。", "周济有需要的人。"), "card", "ochre"),
        node("fast", 500, 150, 200, 76, L("Fasting", "齋戒", "斋戒"), L("Fasting in Ramadan.", "在齋月齋戒。", "在斋月斋戒。"), "card", "jade"),
        node("hajj", 730, 150, 190, 76, L("Hajj", "朝覲", "朝觐"), L("Pilgrimage to Mecca.", "前往麥加朝覲。", "前往麦加朝觐。"), "card", "ochre"),
        node("umma", 200, 300, 250, 80, L("Umma", "穆斯林社群", "穆斯林社群"), L("The community joined worship and public life.", "社群把崇拜與公共生活結合。", "社群把崇拜与公共生活结合。"), "band", "ink"),
        node("quran", 510, 300, 250, 80, L("Quran", "古蘭經", "古兰经"), L("Muslims believe the Quran was revealed to Muhammad.", "穆斯林相信《古蘭經》啟示給穆罕默德。", "穆斯林相信《古兰经》启示给穆罕默德。"), "card", "cinnabar"),
        node("hijra", 355, 440, 250, 76, L("Hijra 622", "622年遷徙", "622年迁徙"), L("The move to Medina starts the Islamic calendar.", "遷往麥地那是伊斯蘭曆的起點。", "迁往麦地那是伊斯兰历的起点。"), "card", "paper"),
    ]
    edges = [edge("e1", "faith", "pray", "bottom", "top", "orthogonal"), edge("e2", "faith", "zakat"), edge("e3", "faith", "fast", "bottom", "top", "orthogonal"),
             edge("e4", "faith", "hajj", "bottom", "top", "orthogonal"), edge("e5", "zakat", "umma", "bottom", "top", "orthogonal"),
             edge("e6", "fast", "quran", "bottom", "top", "orthogonal"), edge("e7", "umma", "hijra", "bottom", "top", "orthogonal"),
             edge("e8", "quran", "hijra", "bottom", "top", "orthogonal")]
    write_diag(diagram(
        "five-pillars-community", "islamic-civilisation-eurasia", "islam-founding",
        L("Five Pillars and the Islamic community", "五功與穆斯林社群", "五功与穆斯林社群"),
        L("Belief, practice and the Hijra community.", "信仰、實踐與遷徙後的社群。", "信仰、实践与迁徙后的社群。"),
        nodes, edges, [{"id": "pillars", "label": L("Five Pillars", "五功", "五功"), "steps": [
            step("s1", L("Faith", "信仰", "信仰"), L("The first pillar is the declaration of faith.", "第一功是信仰宣言。", "第一功是信仰宣言。"), L("The pillars organise Muslim practice.", "五功組織穆斯林的宗教實踐。", "五功组织穆斯林的宗教实践。"),
                 ["faith"], ["faith"], [], []),
            step("s2", L("Practices", "實踐", "实践"), L("Prayer, alms, fasting and Hajj follow from faith.", "禮拜、天課、齋戒和朝覲由信仰而來。", "礼拜、天课、斋戒和朝觐由信仰而来。"), L("Hajj links believers to Mecca.", "朝覲把信徒與麥加連在一起。", "朝觐把信徒与麦加连在一起。"),
                 ["faith", "pray", "zakat", "fast", "hajj"], ["hajj"], ["e1", "e2", "e3", "e4"], ["e4"]),
            step("s3", L("Community", "社群", "社群"), L("In Medina the community joined worship with leadership.", "在麥地那，社群把崇拜與領導結合。", "在麦地那，社群把崇拜与领导结合。"), L("The Hijra is dated 622.", "遷徙的年份是622年。", "迁徙的年份是622年。"),
                 ["faith", "pray", "zakat", "fast", "hajj", "umma", "quran", "hijra"], ["umma", "hijra"], ["e1", "e2", "e3", "e4", "e5", "e6", "e7", "e8"], ["e7", "e8"]),
        ]}],
    ))

    nodes = [
        node("alex", 60, 40, 250, 80, L("Hellenistic links", "希臘化聯繫", "希腊化联系"), L("Alexander’s empire spread Greek culture east.", "亞歷山大帝國把希臘文化傳到東方。", "亚历山大帝国把希腊文化传到东方。"), "card", "ochre"),
        node("han", 650, 40, 250, 80, L("Han Silk Road", "漢代絲路", "汉代丝路"), L("Zhang Qian’s journeys opened western contacts.", "張騫出使打開西域往來。", "张骞出使西域打开西域往来。"), "card", "jade"),
        node("rome", 355, 170, 250, 76, L("Roman trade", "羅馬貿易", "罗马贸易"), L("Rome imported eastern goods through intermediaries.", "羅馬經中間商輸入東方貨物。", "罗马经中间商输入东方货物。"), "band", "ink"),
        node("silk", 60, 320, 250, 80, L("Medieval Silk Road", "中古絲路", "中古丝路"), L("Islamic and Asian merchants kept overland routes alive.", "伊斯蘭和亞洲商人維持陸路。", "伊斯兰和亚洲商人维持陆路。"), "card", "cinnabar"),
        node("sea", 650, 320, 250, 80, L("Sea spice routes", "海上香料路", "海上香料路"), L("Indian Ocean ships linked Asia and the Mediterranean.", "印度洋船舶連接亞洲與地中海。", "印度洋船舶连接亚洲与地中海。"), "card", "jade"),
        node("crus", 355, 450, 250, 70, L("Crusades", "十字軍", "十字军"), L("War also became a channel of contact.", "戰爭也成為接觸的渠道。", "战争也成为接触的渠道。"), "card", "ochre"),
    ]
    edges = [edge("e1", "alex", "rome", "bottom", "top", "orthogonal"), edge("e2", "han", "rome", "bottom", "top", "orthogonal"),
             edge("e3", "rome", "silk", "bottom", "top", "orthogonal"), edge("e4", "rome", "sea", "bottom", "top", "orthogonal"),
             edge("e5", "silk", "crus", "bottom", "top", "orthogonal"), edge("e6", "sea", "crus", "bottom", "top", "orthogonal")]
    write_diag(diagram(
        "pre-medieval-medieval-contacts", "islamic-civilisation-eurasia", "pre-medieval",
        L("Pre-medieval and medieval contacts", "前中古與中古交流", "前中古与中古交流"),
        L("Compare earlier Eurasian links with medieval routes.", "比較較早的歐亞聯繫與中古路線。", "比较较早的欧亚联系与中古路线。"),
        nodes, edges, flow_modes(L("Before Medieval", "前中古", "前中古"), L("Medieval", "中古", "中古"),
            [step("s1", L("Hellenistic", "希臘化", "希腊化"), L("Alexander’s campaigns linked Greece with western Asia.", "亞歷山大的征戰把希臘與西亞連起來。", "亚历山大的征战把希腊与西亚连起来。"), L("Cultural mixing began long before the Crusades.", "文化交流早在十字軍之前已經開始。", "文化交流早在十字军之前已经开始。"),
                  ["alex", "rome"], ["alex"], ["e1"], ["e1"]),
             step("s2", L("Han routes", "漢代路線", "汉代路线"), L("Han China contacted the western regions.", "漢朝與西域往來。", "汉朝与西域往来。"), L("Pre-medieval contacts used both land and sea.", "前中古交流兼用陸路和海路。", "前中古交流兼用陆路和海路。"),
                  ["alex", "han", "rome"], ["han"], ["e1", "e2"], ["e2"])],
            [step("s1", L("Trade", "貿易", "贸易"), L("Medieval merchants used the Silk Road and spice routes.", "中古商人使用絲綢之路和香料航線。", "中古商人使用丝绸之路和香料航线。"), L("Islamic lands sat between Europe and East Asia.", "伊斯蘭地區位於歐洲與東亞之間。", "伊斯兰地区位于欧洲与东亚之间。"),
                  ["silk", "sea", "rome"], ["silk", "sea"], ["e3", "e4"], ["e3", "e4"]),
             step("s2", L("Crusades", "十字軍", "十字军"), L("Crusading wars added a violent form of contact.", "十字軍戰爭增加了暴力形式的接觸。", "十字军战争增加了暴力形式的接触。"), L("Compare motives: trade, faith and power.", "比較動機：貿易、信仰與權力。", "比较动机：贸易、信仰与权力。"),
                  ["silk", "sea", "crus"], ["crus"], ["e5", "e6"], ["e5"])],
        ),
    ))

    nodes = [
        node("call", 355, 28, 250, 70, L("1095 call", "1095年號召", "1095年号召"), L("Urban II preached the First Crusade.", "烏爾班二世號召第一次十字軍。", "乌尔班二世号召第一次十字军。"), "seal", "cinnabar"),
        node("faith", 60, 150, 240, 76, L("Religious aim", "宗教目標", "宗教目标"), L("Crusaders sought Jerusalem and holy places.", "十字軍 seeking 耶路撒冷和聖地。", "十字军寻求耶路撒冷和圣地。"), "card", "ochre"),
        node("power", 660, 150, 240, 76, L("Power and land", "權力與土地", "权力与土地"), L("Lords also sought land and status.", "領主也 seeking 土地和地位。", "领主也寻求土地和地位。"), "card", "jade"),
        node("war", 355, 270, 250, 76, L("Wars 1096–1291", "1096–1291戰事", "1096–1291战事"), L("Several crusades fought in the Levant.", "多次十字軍在黎凡特作戰。", "多次十字军在黎凡特作战。"), "band", "ink"),
        node("saladin", 60, 390, 240, 80, L("Saladin", "薩拉丁", "萨拉丁"), L("Saladin recovered Jerusalem in 1187.", "薩拉丁在1187年收復耶路撒冷。", "萨拉丁在1187年收复耶路撒冷。"), "card", "cinnabar"),
        node("exch", 660, 390, 240, 80, L("Unintended exchange", "意外交流", "意外交流"), L("Goods, techniques and learning moved with the wars.", "貨物、技術和學問隨戰事流動。", "货物、技术和学问随战事流动。"), "card", "jade"),
    ]
    # fix English notes that accidentally contain seeking
    nodes[1]["note"] = L("Crusaders sought Jerusalem and holy places.", "十字軍尋求耶路撒冷和聖地。", "十字军寻求耶路撒冷和圣地。")
    nodes[2]["note"] = L("Lords also sought land and status.", "領主也尋求土地和地位。", "领主也寻求土地和地位。")
    edges = [edge("e1", "call", "faith", "bottom", "top", "orthogonal"), edge("e2", "call", "power", "bottom", "top", "orthogonal"),
             edge("e3", "faith", "war", "bottom", "top", "orthogonal"), edge("e4", "power", "war", "bottom", "top", "orthogonal"),
             edge("e5", "war", "saladin", "bottom", "top", "orthogonal"), edge("e6", "war", "exch", "bottom", "top", "orthogonal")]
    write_diag(diagram(
        "crusades-causes-exchange", "islamic-civilisation-eurasia", "eurasia-contact",
        L("Crusades: causes, wars and exchange", "十字軍：起因、戰事與交流", "十字军：起因、战事与交流"),
        L("Religious aims, political motives and later contact.", "宗教目標、政治動機與後來的接觸。", "宗教目标、政治动机与后来的接触。"),
        nodes, edges, [{"id": "crusades", "label": L("Crusades", "十字軍", "十字军"), "steps": [
            step("s1", L("Causes", "起因", "起因"), L("The 1095 call mixed faith with politics.", "1095年的號召混合了信仰與政治。", "1095年的号召混合了信仰与政治。"), L("Separate stated aims from other motives.", "把公開目標與其他動機分開。", "把公开目标与其他动机分开。"),
                 ["call", "faith", "power"], ["call"], ["e1", "e2"], ["e1", "e2"]),
            step("s2", L("Wars", "戰事", "战事"), L("Crusades continued from 1096 to 1291.", "十字軍由1096年延續至1291年。", "十字军由1096年延续至1291年。"), L("Saladin’s 1187 victory was a turning point.", "薩拉丁1187年的勝利是轉折。", "萨拉丁1187年的胜利是转折。"),
                 ["call", "faith", "power", "war", "saladin"], ["war", "saladin"], ["e1", "e2", "e3", "e4", "e5"], ["e5"]),
            step("s3", L("Exchange", "交流", "交流"), L("War also carried goods and knowledge.", "戰爭也傳送貨物和知識。", "战争也传送货物和知识。"), L("Unintended contact can outlast a campaign.", "意外的接觸可以比戰役更持久。", "意外的接触可以比战役更持久。"),
                 ["call", "faith", "power", "war", "saladin", "exch"], ["exch"], ["e1", "e2", "e3", "e4", "e5", "e6"], ["e6"]),
        ]}],
    ))

    nodes = [
        node("greek", 40, 40, 200, 76, L("Greek works", "希臘著作", "希腊著作"), L("Philosophy, medicine and science.", "哲學、醫學和科學。", "哲学、医学和科学。"), "card", "ochre"),
        node("pers", 270, 40, 200, 76, L("Persian works", "波斯著作", "波斯著作"), L("Administration and learning.", "行政與學問。", "行政与学问。"), "card", "jade"),
        node("india", 500, 40, 200, 76, L("Indian works", "印度著作", "印度著作"), L("Numerals and astronomy.", "數字和天文。", "数字和天文。"), "card", "cinnabar"),
        node("house", 355, 180, 250, 80, L("House of Wisdom", "智慧宮", "智慧宫"), L("Baghdad scholars translated and commented.", "巴格達學者翻譯並評註。", "巴格达学者翻译并评注。"), "seal", "ink"),
        node("arabic", 355, 310, 250, 76, L("Arabic versions", "阿拉伯文本", "阿拉伯文本"), L("Translation also corrected and taught.", "翻譯同時訂正和教學。", "翻译同时订正和教学。"), "band", "paper"),
        node("europe", 355, 430, 250, 80, L("Later Europe", "後來的歐洲", "后来的欧洲"), L("European translators used Arabic versions.", "歐洲譯者使用阿拉伯文本。", "欧洲译者使用阿拉伯文本。"), "card", "jade"),
    ]
    edges = [edge("e1", "greek", "house", "bottom", "top", "orthogonal"), edge("e2", "pers", "house"), edge("e3", "india", "house", "bottom", "top", "orthogonal"),
             edge("e4", "house", "arabic"), edge("e5", "arabic", "europe")]
    write_diag(diagram(
        "house-of-wisdom-translation", "islamic-civilisation-eurasia", "achievements",
        L("House of Wisdom and translation", "智慧宮與翻譯運動", "智慧宫与翻译运动"),
        L("From Baghdad’s translations to later Europe.", "由巴格達翻譯到後來的歐洲。", "由巴格达翻译到后来的欧洲。"),
        nodes, edges, [{"id": "translate", "label": L("Translation", "翻譯", "翻译"), "steps": [
            step("s1", L("Sources", "來源", "来源"), L("Scholars gathered Greek, Persian and Indian works.", "學者收集希臘、波斯和印度著作。", "学者收集希腊、波斯和印度著作。"), L("Baghdad sat on major trade routes.", "巴格達位於主要商路。", "巴格达位于主要商路。"),
                 ["greek", "pers", "india", "house"], ["house"], ["e1", "e2", "e3"], ["e2"]),
            step("s2", L("Arabic", "阿拉伯文", "阿拉伯文"), L("The House of Wisdom did not merely copy.", "智慧宮並非只是抄寫。", "智慧宫并非只是抄写。"), L("Scholars corrected, commented and taught.", "學者訂正、評註並教學。", "学者订正、评注并教学。"),
                 ["greek", "pers", "india", "house", "arabic"], ["arabic"], ["e1", "e2", "e3", "e4"], ["e4"]),
            step("s3", L("Europe", "歐洲", "欧洲"), L("Later European translators recovered Greek learning through Arabic.", "後來歐洲譯者經阿拉伯文本重拾希臘學問。", "后来欧洲译者经阿拉伯文本重拾希腊学问。"), L("Transmission is part of the achievement.", "傳播本身也是成就的一部分。", "传播本身也是成就的一部分。"),
                 ["greek", "pers", "india", "house", "arabic", "europe"], ["europe"], ["e1", "e2", "e3", "e4", "e5"], ["e5"]),
        ]}],
    ))

    nodes = [
        node("math", 40, 40, 200, 80, L("Algebra", "代數", "代数"), L("Al-Khwarizmi’s algebra later reached Europe.", "花拉子米的代數後來傳到歐洲。", "花拉子米的代数后来传到欧洲。"), "card", "cinnabar"),
        node("num", 270, 40, 200, 80, L("Numerals", "數字", "数字"), L("Hindu-Arabic numerals spread widely.", "印度-阿拉伯數字廣泛流傳。", "印度-阿拉伯数字广泛流传。"), "card", "jade"),
        node("med", 500, 40, 200, 80, L("Medicine", "醫學", "医学"), L("Ibn Sina’s Canon was studied for centuries.", "伊本·西那的《醫典》被研讀數百年。", "伊本·西那的《医典》被研读数百年。"), "card", "ochre"),
        node("opt", 730, 40, 190, 80, L("Optics", "光學", "光学"), L("Ibn al-Haytham studied light and vision.", "伊本·海什木研究光與視覺。", "伊本·海什木研究光与视觉。"), "card", "ink"),
        node("map", 200, 200, 250, 80, L("Geography", "地理", "地理"), L("Al-Idrisi made world maps for a Norman king.", "伊德里西為諾曼國王繪製世界地圖。", "伊德里西为诺曼国王绘制世界地图。"), "card", "jade"),
        node("arch", 510, 200, 250, 80, L("Architecture", "建築", "建筑"), L("Mosques, courtyards and geometric design.", "清真寺、庭院和幾何設計。", "清真寺、庭院和几何设计。"), "card", "cinnabar"),
        node("impact", 355, 360, 250, 90, L("Impact on Europe", "對歐洲的影響", "对欧洲的影响"), L("Islamic learning entered European schools and crafts.", "伊斯蘭學問進入歐洲學校和工藝。", "伊斯兰学问进入欧洲学校和工艺。"), "band", "paper"),
        node("travel", 355, 470, 250, 60, L("Travellers", "旅行者", "旅行者"), L("Ibn Battuta recorded a wide Islamic world.", "伊本·白圖泰記錄廣闊的伊斯蘭世界。", "伊本·白图泰记录广阔的伊斯兰世界。"), "card", "ochre"),
    ]
    edges = [edge("e1", "math", "impact", "bottom", "top", "orthogonal"), edge("e2", "num", "impact", "bottom", "top", "orthogonal"),
             edge("e3", "med", "impact", "bottom", "top", "orthogonal"), edge("e4", "map", "impact"), edge("e5", "arch", "impact"),
             edge("e6", "impact", "travel")]
    write_diag(diagram(
        "islamic-science-contributions", "islamic-civilisation-eurasia", "achievements",
        L("Islamic science, medicine and architecture", "伊斯蘭科學、醫學與建築", "伊斯兰科学、医学与建筑"),
        L("Achievements that later reached Europe.", "後來傳到歐洲的成就。", "后来传到欧洲的成就。"),
        nodes, edges, [{"id": "fields", "label": L("Fields", "範疇", "范畴"), "steps": [
            step("s1", L("Maths", "數學", "数学"), L("Algebra and numerals transformed calculation.", "代數和數字改變了計算。", "代数和数字改变了计算。"), L("The word algebra comes from Arabic.", "algebra一詞來自阿拉伯語。", "algebra一词来自阿拉伯语。"),
                 ["math", "num", "impact"], ["math"], ["e1", "e2"], ["e1"]),
            step("s2", L("Medicine", "醫學", "医学"), L("Ibn Sina and other physicians organised medical knowledge.", "伊本·西那等醫生整理醫學知識。", "伊本·西那等医生整理医学知识。"), L("Optics and geography widened observation.", "光學和地理擴闊了觀察。", "光学和地理扩阔了观察。"),
                 ["math", "num", "med", "opt", "map", "impact"], ["med"], ["e1", "e2", "e3", "e4"], ["e3"]),
            step("s3", L("Buildings", "建築", "建筑"), L("Islamic architecture used courtyards and geometry.", "伊斯蘭建築運用庭院和幾何。", "伊斯兰建筑运用庭院和几何。"), L("Travel writing recorded the civilisation’s range.", "遊記記錄這個文明的範圍。", "游记记录这个文明的范围。"),
                 ["math", "num", "med", "opt", "map", "arch", "impact", "travel"], ["arch", "impact"], ["e1", "e2", "e3", "e4", "e5", "e6"], ["e5"]),
        ]}],
    ))

    # Topic 4
    nodes = [
        node("hall", 355, 28, 250, 70, L("Ancestral hall", "祠堂", "祠堂"), L("The hall honoured ancestors and gathered the lineage.", "祠堂祭祀祖先並聚集宗族。", "祠堂祭祀祖先并聚集宗族。"), "seal", "cinnabar"),
        node("line", 60, 160, 240, 80, L("Lineage", "宗族", "宗族"), L("Shared surname and descent organised village life.", "共同姓氏和世系組織村落生活。", "共同姓氏和世系组织村落生活。"), "card", "jade"),
        node("land", 660, 160, 240, 80, L("Clan land", "族田", "族田"), L("Shared land could support rites and schooling.", "族田可支持祭祀和教學。", "族田可支持祭祀和教学。"), "card", "ochre"),
        node("elder", 200, 310, 250, 80, L("Elders", "父老", "父老"), L("Village elders settled disputes and rites.", "村中父老處理糾紛和儀式。", "村中父老处理纠纷和仪式。"), "card", "ink"),
        node("gov", 510, 310, 250, 80, L("Village order", "村落秩序", "村落秩序"), L("Custom and clan rules guided daily affairs.", "習俗和族規引導日常事務。", "习俗和族规引导日常事务。"), "card", "paper"),
        node("punti", 355, 440, 250, 76, L("Punti clans", "本地宗族", "本地宗族"), L("The Five Great Clans are Tang, Hau, Pang, Liu and Man.", "五大族是鄧、侯、彭、廖、文。", "五大族是邓、侯、彭、廖、文。"), "band", "cinnabar"),
    ]
    edges = [edge("e1", "hall", "line", "bottom", "top", "orthogonal"), edge("e2", "hall", "land", "bottom", "top", "orthogonal"),
             edge("e3", "line", "elder"), edge("e4", "land", "gov"), edge("e5", "elder", "punti", "bottom", "top", "orthogonal"),
             edge("e6", "gov", "punti", "bottom", "top", "orthogonal")]
    write_diag(diagram(
        "clan-hall-lineage", "early-hong-kong", "early-groups",
        L("Ancestral hall, lineage and village order", "祠堂、宗族與村落秩序", "祠堂、宗族与村落秩序"),
        L("How clan institutions organised early Hong Kong villages.", "宗族制度如何組織早期香港村落。", "宗族制度如何组织早期香港村落。"),
        nodes, edges, [{"id": "clan", "label": L("Clan", "宗族", "宗族"), "steps": [
            step("s1", L("Hall", "祠堂", "祠堂"), L("The ancestral hall was a ritual and social centre.", "祠堂是祭祀和社交中心。", "祠堂是祭祀和社交中心。"), L("Kam Tin remains linked with the Tang clan.", "錦田至今仍與鄧族相關。", "锦田至今仍与邓族相关。"),
                 ["hall", "line"], ["hall"], ["e1"], ["e1"]),
            step("s2", L("Land", "族田", "族田"), L("Clan land supported worship and mutual help.", "族田支持祭祀和互助。", "族田支持祭祀和互助。"), L("Lineage was also an economic network.", "宗族也是經濟網絡。", "宗族也是经济网络。"),
                 ["hall", "line", "land", "elder", "gov"], ["land"], ["e1", "e2", "e3", "e4"], ["e2"]),
            step("s3", L("Five clans", "五大族", "五大族"), L("Punti clans settled the plains from Song–Yuan times.", "本地宗族自宋元時期定居平原。", "本地宗族自宋元时期定居平原。"), L("Village governance mixed custom, elders and clan rules.", "村落管治混合習俗、父老和族規。", "村落管治混合习俗、父老和族规。"),
                 ["hall", "line", "land", "elder", "gov", "punti"], ["punti"], ["e1", "e2", "e3", "e4", "e5", "e6"], ["e5", "e6"]),
        ]}],
    ))

    nodes = [
        node("wall", 355, 28, 250, 70, L("Walled village", "圍村", "围村"), L("Walls and a gate protected the settlement.", "圍牆和閘門保護聚落。", "围墙和闸门保护聚落。"), "seal", "cinnabar"),
        node("gate", 60, 160, 240, 80, L("Gate and lane", "閘門與巷", "闸门与巷"), L("A controlled entrance organised defence.", "受控制的入口組織防衛。", "受控制的入口组织防卫。"), "card", "ochre"),
        node("watch", 660, 160, 240, 80, L("Watch and arms", "瞭望與防衛", "瞭望与防卫"), L("Villagers watched for raids and pirates.", "村民防範劫掠和海盜。", "村民防范劫掠和海盗。"), "card", "jade"),
        node("hill", 60, 320, 240, 80, L("Hill behind", "背山", "背山"), L("A hill at the back was a common feng shui setting.", "背山是常見的風水格局。", "背山是常见的风水格局。"), "card", "ink"),
        node("water", 660, 320, 240, 80, L("Water in front", "面水", "面水"), L("Water in front was valued for livelihood and feng shui.", "面水有利生活，也符合風水觀念。", "面水有利生活，也符合风水观念。"), "card", "paper"),
        node("layout", 355, 450, 250, 70, L("Village layout", "村落布局", "村落布局"), L("Defence and feng shui shaped the plan.", "防衛和風水塑造村落格局。", "防卫和风水塑造村落格局。"), "band", "cinnabar"),
    ]
    edges = [edge("e1", "wall", "gate", "bottom", "top", "orthogonal"), edge("e2", "wall", "watch", "bottom", "top", "orthogonal"),
             edge("e3", "gate", "hill"), edge("e4", "watch", "water"), edge("e5", "hill", "layout", "bottom", "top", "orthogonal"),
             edge("e6", "water", "layout", "bottom", "top", "orthogonal")]
    write_diag(diagram(
        "walled-village-feng-shui", "early-hong-kong", "early-groups",
        L("Walled village defence and feng shui", "圍村防衛與風水布局", "围村防卫与风水布局"),
        L("Walls, gates, hills and water in village planning.", "村落規劃中的牆、門、山與水。", "村落规划中的墙、门、山与水。"),
        nodes, edges, [{"id": "village", "label": L("Village", "村落", "村落"), "steps": [
            step("s1", L("Walls", "圍牆", "围墙"), L("Walls answered insecurity in the countryside.", "圍牆回應鄉郊的不安。", "围墙回应乡郊的不安。"), L("A gate controlled who entered.", "閘門控制誰可進入。", "闸门控制谁可进入。"),
                 ["wall", "gate", "watch"], ["wall"], ["e1", "e2"], ["e1"]),
            step("s2", L("Feng shui", "風水", "风水"), L("Many villages sat with a hill behind and water in front.", "許多村落背山面水。", "许多村落背山面水。"), L("Feng shui linked landscape with wellbeing.", "風水把地貌與安穩連在一起。", "风水把地貌与安稳连在一起。"),
                 ["wall", "gate", "watch", "hill", "water"], ["hill", "water"], ["e1", "e2", "e3", "e4"], ["e3", "e4"]),
            step("s3", L("Plan", "格局", "格局"), L("Defence and feng shui together shaped the village plan.", "防衛與風水共同塑造村落格局。", "防卫与风水共同塑造村落格局。"), L("Read a village as both a home and a stronghold.", "把村落同時看作家園和防衛據點。", "把村落同时看作家园和防卫据点。"),
                 ["wall", "gate", "watch", "hill", "water", "layout"], ["layout"], ["e1", "e2", "e3", "e4", "e5", "e6"], ["e5", "e6"]),
        ]}],
    ))

    nodes = [
        node("jiao", 40, 40, 200, 80, L("Cheung Chau Jiao", "長洲太平清醮", "长洲太平清醮"), L("Pak Tai Temple, bun mountains and Piu Sik.", "北帝廟、包山與飄色。", "北帝庙、包山与飘色。"), "card", "cinnabar"),
        node("fire", 270, 40, 200, 80, L("Tai Hang fire dragon", "大坑火龍", "大坑火龙"), L("A fire-dragon dance linked with an 1880 plague story.", "與1880年瘟疫故事相關的火龍舞。", "与1880年瘟疫故事相关的火龙舞。"), "card", "ochre"),
        node("taio", 500, 40, 200, 80, L("Tai O parade", "大澳遊涌", "大澳游涌"), L("Dragon boats parade through the fishing harbour.", "龍舟在漁港遊涌。", "龙舟在渔港游涌。"), "card", "jade"),
        node("yulan", 730, 40, 190, 80, L("Yu Lan", "盂蘭", "盂兰"), L("Chiu Chow Hungry Ghost Festival in the seventh month.", "潮籍社群在七月舉行的盂蘭勝會。", "潮籍社群在七月举行的盂兰胜会。"), "card", "ink"),
        node("prep", 200, 200, 250, 80, L("Preparation", "籌備", "筹备"), L("Communities raise funds, rehearse and set altars.", "社群籌款、綵排和設壇。", "社群筹款、彩排和设坛。"), "band", "paper"),
        node("rite", 510, 200, 250, 80, L("Main rites", "主要儀式", "主要仪式"), L("Processions, offerings, opera or dragon dance.", "巡遊、祭祀、神功戲或舞龍。", "巡游、祭祀、神功戏或舞龙。"), "band", "paper"),
        node("share", 355, 360, 250, 80, L("Communal meal", "社群聚餐", "社群聚餐"), L("Shared food renews belonging.", "共享食物重申歸屬。", "共享食物重申归属。"), "card", "jade"),
        node("live", 355, 470, 250, 60, L("Living heritage", "活態傳承", "活态传承"), L("The festivals continue because communities keep them.", "節慶延續，因為社群仍然舉行。", "节庆延续，因为社群仍然举行。"), "card", "cinnabar"),
    ]
    edges = [edge("e1", "jiao", "prep", "bottom", "top", "orthogonal"), edge("e2", "fire", "prep", "bottom", "top", "orthogonal"),
             edge("e3", "taio", "rite", "bottom", "top", "orthogonal"), edge("e4", "yulan", "rite", "bottom", "top", "orthogonal"),
             edge("e5", "prep", "share", "bottom", "top", "orthogonal"), edge("e6", "rite", "share", "bottom", "top", "orthogonal"),
             edge("e7", "share", "live")]
    write_diag(diagram(
        "four-heritage-festivals", "early-hong-kong", "heritage",
        L("Four living heritage festivals", "四項活態非遺節慶", "四项活态非遗节庆"),
        L("Jiao, fire dragon, Tai O parade and Yu Lan, step by step.", "逐步認識太平清醮、火龍、大澳遊涌和盂蘭。", "逐步认识太平清醮、火龙、大澳游涌和盂兰。"),
        nodes, edges, [{"id": "festivals", "label": L("Festivals", "節慶", "节庆"), "steps": [
            step("s1", L("Four cases", "四個個案", "四个个案"), L("The lesson introduces all four official cases.", "課文介紹全部四個官方個案。", "课文介绍全部四个官方个案。"), L("Each festival belongs to a community.", "每項節慶都屬於一個社群。", "每项节庆都属于一个社群。"),
                 ["jiao", "fire", "taio", "yulan"], ["jiao"], [], []),
            step("s2", L("Prepare", "籌備", "筹备"), L("Preparation includes funds, rehearsal and altars.", "籌備包括籌款、綵排和設壇。", "筹备包括筹款、彩排和设坛。"), L("A festival is organised work, not only a parade.", "節慶是有組織的工作，不只是巡遊。", "节庆是有组织的工作，不只是巡游。"),
                 ["jiao", "fire", "taio", "yulan", "prep", "rite"], ["prep", "rite"], ["e1", "e2", "e3", "e4"], ["e1", "e3"]),
            step("s3", L("Living", "活態", "活态"), L("Shared meals and repeated rites keep heritage alive.", "聚餐和重複的儀式使傳承保持活力。", "聚餐和重复的仪式使传承保持活力。"), L("Intangible heritage lives in practice.", "非物質文化遺產存在於實踐之中。", "非物质文化遗产存在于实践之中。"),
                 ["jiao", "fire", "taio", "yulan", "prep", "rite", "share", "live"], ["live"], ["e1", "e2", "e3", "e4", "e5", "e6", "e7"], ["e7"]),
        ]}],
    ))

    nodes = [
        node("jiao", 40, 36, 200, 76, L("Jiao", "太平清醮", "太平清醮"), L("Island community and Pak Tai.", "島上社群與北帝。", "岛上社群与北帝。"), "card", "cinnabar"),
        node("fire", 270, 36, 200, 76, L("Fire dragon", "火龍", "火龙"), L("Hakka village memory in Tai Hang.", "大坑客家村落記憶。", "大坑客家村落记忆。"), "card", "ochre"),
        node("taio", 500, 36, 200, 76, L("Tai O", "大澳", "大澳"), L("Fishing associations and boats.", "漁民團體與船艇。", "渔民团体与船艇。"), "card", "jade"),
        node("yulan", 730, 36, 190, 76, L("Yu Lan", "盂蘭", "盂兰"), L("Chiu Chow migrant networks.", "潮籍移民網絡。", "潮籍移民网络。"), "card", "ink"),
        node("place", 200, 180, 250, 76, L("Place", "地方", "地方"), L("Each rite is tied to a harbour, island or street.", "每項儀式都連着港口、島嶼或街道。", "每项仪式都连着港口、岛屿或街道。"), "band", "paper"),
        node("people", 510, 180, 250, 76, L("Community", "社群", "社群"), L("Organisers keep skills and stories.", "主辦者保存技藝和故事。", "主办者保存技艺和故事。"), "band", "paper"),
        node("risk", 200, 320, 250, 76, L("Change", "變遷", "变迁"), L("Urban life can weaken transmission.", "城市生活可能削弱傳承。", "城市生活可能削弱传承。"), "card", "ochre"),
        node("keep", 510, 320, 250, 76, L("Conservation", "保育", "保育"), L("Listing, education and community practice.", "名錄、教育和社群實踐。", "名录、教育和社群实践。"), "card", "jade"),
        node("judge", 355, 450, 250, 70, L("Compare and judge", "比較與判斷", "比较与判断"), L("Ask who benefits and who keeps the rite alive.", "要問誰受益、誰使儀式延續。", "要问谁受益、谁使仪式延续。"), "seal", "cinnabar"),
    ]
    edges = [edge("e1", "jiao", "place", "bottom", "top", "orthogonal"), edge("e2", "fire", "place", "bottom", "top", "orthogonal"),
             edge("e3", "taio", "people", "bottom", "top", "orthogonal"), edge("e4", "yulan", "people", "bottom", "top", "orthogonal"),
             edge("e5", "place", "risk"), edge("e6", "people", "keep"), edge("e7", "risk", "judge", "bottom", "top", "orthogonal"),
             edge("e8", "keep", "judge", "bottom", "top", "orthogonal")]
    write_diag(diagram(
        "festivals-heritage-compare", "early-hong-kong", "heritage-compare",
        L("Comparing festivals and conservation", "比較節慶與非遺保育", "比较节庆与非遗保育"),
        L("Place, community, change and how heritage is kept.", "地方、社群、變遷，以及傳承如何保存。", "地方、社群、变迁，以及传承如何保存。"),
        nodes, edges, [
            {"id": "compare", "label": L("Compare", "比較", "比较"), "steps": [
                step("s1", L("Four rites", "四項儀式", "四项仪式"), L("The four festivals belong to different communities.", "四項節慶屬於不同社群。", "四项节庆属于不同社群。"), L("Name the community before comparing the show.", "比較場面之前，先指出社群。", "比较场面之前，先指出社群。"),
                     ["jiao", "fire", "taio", "yulan"], ["jiao", "fire", "taio", "yulan"], [], []),
                step("s2", L("Place", "地方", "地方"), L("Place and community explain why each rite looks different.", "地方和社群解釋各項儀式為何不同。", "地方和社群解释各项仪式为何不同。"), L("A fishing harbour is not the same as an island jiao.", "漁港與島上太平清醮並不相同。", "渔港与岛上太平清醮并不相同。"),
                     ["jiao", "fire", "taio", "yulan", "place", "people"], ["place", "people"], ["e1", "e2", "e3", "e4"], ["e1", "e3"]),
            ]},
            {"id": "keep", "label": L("Conservation", "保育", "保育"), "steps": [
                step("s1", L("Change", "變遷", "变迁"), L("Migration and urban growth change how rites are held.", "移民和城市發展改變儀式的舉行方式。", "移民和城市发展改变仪式的举行方式。"), L("Heritage can survive in new settings.", "傳承可以在新環境中延續。", "传承可以在新环境中延续。"),
                     ["place", "people", "risk"], ["risk"], ["e5"], ["e5"]),
                step("s2", L("Keep alive", "保存", "保存"), L("Conservation needs community practice, not only a list.", "保育需要社群實踐，而不只是名錄。", "保育需要社群实践，而不只是名录。"), L("Judge heritage by who still performs it.", "判斷傳承，要看誰仍在實踐。", "判断传承，要看谁仍在实践。"),
                     ["place", "people", "risk", "keep", "judge"], ["keep", "judge"], ["e5", "e6", "e7", "e8"], ["e6", "e8"]),
            ]},
        ],
    ))


if __name__ == "__main__":
    build_sims()
    build_diags()
    # Territory boxes are only a temporary scaffold; replace them with land-clipped outlines.
    import runpy
    runpy.run_path(str(ROOT / "scripts" / "shape-s1-territories.py"), run_name="__main__")
    print("done")
