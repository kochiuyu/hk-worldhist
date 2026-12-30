#!/usr/bin/env python3
"""Generate S2 interactive map simulations and SVG diagrams."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAP_DIR = ROOT / "src" / "data" / "simulations"
SIM_DIR = ROOT / "src" / "data" / "s2" / "simulations"
DIAG_DIR = ROOT / "src" / "data" / "s2" / "interactive-diagrams"

MAPS = {
    name: json.loads((MAP_DIR / f"{name}-base-map.json").read_text())
    for name in [
        "europe-modern",
        "atlantic-colonial",
        "afro-asia-colonial",
        "united-states",
        "hong-kong-prd",
    ]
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


def faction(fid, en, hk, cn, i):
    color, ink = COLORS[i % len(COLORS)]
    return {"id": fid, "name": L(en, hk, cn), "color": color, "ink": ink}


def territory(tid, faction_id, name, note, annexed=None, capital=None, show=True):
    return {
        "id": tid,
        "faction": faction_id,
        "name": name,
        "capitalId": capital,
        "annexedYear": annexed,
        "d": "M10 10L20 12L18 22L8 20Z",
        "label": {"x": 20, "y": 20},
        "labelEn": {"x": 20, "y": 20},
        "showLabel": False,
        "note": note,
    }


def capital(cid, faction_id, tid, lon, lat, boxmap, name, note, dx=12, dy=-12):
    x, y = project(lon, lat, boxmap)
    return {
        "id": cid,
        "faction": faction_id,
        "territoryId": tid,
        "name": name,
        "x": x,
        "y": y,
        "label": {"dx": dx, "dy": dy},
        "labelEn": {"dx": dx, "dy": dy},
        "note": note,
    }


def arrow(aid, a, b, boxmap, label, kind="campaign", bend=18, label_offset=None):
    x1, y1 = project(*a, boxmap)
    x2, y2 = project(*b, boxmap)
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2 - bend
    offset = label_offset or {"x": 0, "y": -16}
    return {
        "id": aid,
        "from": [x1, y1],
        "to": [x2, y2],
        "controlPoint": [round(mx, 1), round(my, 1)],
        "label": label,
        "labelOffset": dict(offset),
        "labelOffsetEn": dict(offset),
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
    "Teaching schematic on a Natural Earth base. Regions show relative extent, not precise historical borders.",
    "以 Natural Earth 底圖繪成的教學示意。色塊顯示相對範圍，並非精確歷史界線。",
    "以 Natural Earth 底图绘成的教学示意。色块显示相对范围，并非精确历史界线。",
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


def edge(eid, frm, to, fa="bottom", ta="top", route="straight", style="solid", tone="ink", label=None):
    item = {
        "id": eid,
        "from": frm,
        "to": to,
        "route": route,
        "style": style,
        "tone": tone,
        "fromAnchor": fa,
        "toAnchor": ta,
    }
    if label:
        item["label"] = label
    return item


def step(sid, label, summary, takeaway, nodes, hot, edges=None, hot_edges=None):
    return {
        "id": sid,
        "label": label,
        "summary": summary,
        "takeaway": takeaway,
        "visibleNodes": nodes,
        "highlightNodes": hot,
        "visibleEdges": edges or [],
        "highlightEdges": hot_edges or [],
    }


DIAG_DISCLAIMER = L(
    "Teaching diagram aligned with the S2 lesson. Select a card to read a short note.",
    "配合中二課文的教學示意。點選卡片可閱讀簡短說明。",
    "配合中二课文的教学示意。点选卡片可阅读简短说明。",
)


def diag_base(did, topic, section, title, subtitle):
    return {
        "id": did,
        "grade": "s2",
        "topicId": topic,
        "section": section,
        "viewBox": "0 0 960 560",
        "kicker": L("Interactive diagram", "互動示意", "互动示意"),
        "title": title,
        "subtitle": subtitle,
        "disclaimer": DIAG_DISCLAIMER,
    }


def own(ids, mapping):
    return {tid: mapping[tid] for tid in ids}


# ---------------------------------------------------------------------------
# Map simulations
# ---------------------------------------------------------------------------

def sim_renaissance():
    m = MAPS["europe-modern"]
    tids = ["italy", "france", "lowlands", "germany", "england"]
    return {
        "id": "renaissance-printing-spread",
        "grade": "s2",
        "topicId": "rise-of-modern-europe",
        "section": "renaissance",
        "baseMapId": "europe-modern",
        "title": L("Renaissance and the printing press", "文藝復興與印刷術", "文艺复兴与印刷术"),
        "subtitle": L(
            "From Italian cities to northern Europe.",
            "由意大利城市傳到北歐。",
            "由意大利城市传到北欧。",
        ),
        "schematicDisclaimer": DISCLAIMER,
        "balanceMode": "network",
        "homeFactionId": "italy",
        "openingLabel": L("Italy", "意大利", "意大利"),
        "factions": [
            faction("italy", "Italian cities", "意大利城市", "意大利城市", 2),
            faction("spread", "Spreading revival", "向外傳播", "向外传播", 0),
            faction("later", "Northern centres", "北方中心", "北方中心", 1),
        ],
        "territories": [
            territory("italy", "italy", L("Italy", "意大利", "意大利"), L("Florence and other cities grew rich through banking and trade.", "佛羅倫斯等城市因銀行業和貿易而富裕。", "佛罗伦萨等城市因银行业和贸易而富裕。"), capital="florence"),
            territory("france", "spread", L("France", "法國", "法国"), L("French courts and cities received Italian artists and books.", "法國宮廷和城市接收意大利藝術家和書籍。", "法国宫廷和城市接收意大利艺术家和书籍。"), capital="paris"),
            territory("lowlands", "spread", L("Low Countries", "低地國家", "低地国家"), L("Northern humanists applied classical methods to Christian texts.", "北方人文主義者把古典方法用於基督宗教文獻。", "北方人文主义者把古典方法用于基督宗教文献。"), capital="antwerp"),
            territory("germany", "later", L("German lands", "德意志地區", "德意志地区"), L("Printing workshops in German cities multiplied books.", "德意志城市的印刷工場使書籍大量增加。", "德意志城市的印刷工场使书籍大量增加。"), capital="mainz"),
            territory("england", "later", L("England", "英格蘭", "英格兰"), L("Printed books later reached English readers beyond monasteries.", "印刷書籍後來傳到修道院以外的英格蘭讀者。", "印刷书籍后来传到修道院以外的英格兰读者。"), capital="london"),
        ],
        "capitals": [
            capital("florence", "italy", "italy", 11.25, 43.77, m, L("Florence", "佛羅倫斯", "佛罗伦萨"), L("A leading Renaissance city of banking, art and classical study.", "銀行、藝術和古典研究的文藝復興重鎮。", "银行、艺术和古典研究的文艺复兴重镇。"), 10, -14),
            capital("paris", "spread", "france", 2.35, 48.86, m, L("Paris", "巴黎", "巴黎"), L("A royal and university centre that received Italian influence.", "接收意大利影響的王室與大學中心。", "接收意大利影响的王室与大学中心。"), -12, -12),
            capital("antwerp", "spread", "lowlands", 4.40, 51.22, m, L("Antwerp", "安特衛普", "安特卫普"), L("A trading city linked with northern humanism and print.", "與北方人文主義和印刷相關的貿易城市。", "与北方人文主义和印刷相关的贸易城市。"), 12, 16),
            capital("mainz", "later", "germany", 8.27, 50.00, m, L("Mainz", "美因茨", "美因茨"), L("Associated with Gutenberg’s movable-type printing in Europe.", "與古騰堡在歐洲的活字印刷相關。", "与古腾堡在欧洲的活字印刷相关。"), 12, -12),
            capital("london", "later", "england", -0.13, 51.51, m, L("London", "倫敦", "伦敦"), L("A later northern centre for printed books.", "後來的北方印刷書籍中心。", "后来的北方印刷书籍中心。"), -14, 16),
        ],
        "phases": [
            phase("p1", 1400, L("c. 1400", "約1400年", "约1400年"), L("Italy", "意大利", "意大利"),
                  L("Italian revival", "意大利復興", "意大利复兴"),
                  L("From the 14th century, Italian cities recovered Greek and Roman texts.", "14 世紀起，意大利城市重新發現希臘羅馬文獻。", "14 世纪起，意大利城市重新发现希腊罗马文献。"),
                  L("Humanism valued human talent without simply rejecting Christianity.", "人文主義重視人的才能，並非簡單否定基督宗教。", "人文主义重视人的才能，并非简单否定基督宗教。"),
                  own(tids, {"italy": "italy", "france": "spread", "lowlands": "spread", "germany": "later", "england": "later"}),
                  [], ["florence"], ["leonardo-da-vinci"]),
            phase("p2", 1436, L("1436", "1436年", "1436年"), L("Dome", "圓頂", "圆顶"),
                  L("Florence Cathedral dome", "主教座堂圓頂", "主教座堂圆顶"),
                  L("Brunelleschi’s dome, completed in 1436, showed new engineering skill.", "1436 年完成的布魯內萊斯基圓頂展示新的工程技術。", "1436 年完成的布鲁内莱斯基圆顶展示新的工程技术。"),
                  L("Artists studied anatomy and perspective.", "藝術家研究人體和透視。", "艺术家研究人体和透视。"),
                  own(tids, {"italy": "italy", "france": "spread", "lowlands": "spread", "germany": "later", "england": "later"}),
                  [], ["florence"], ["leonardo-da-vinci"]),
            phase("p3", 1450, L("15th century", "15 世紀", "15 世纪"), L("Print", "印刷", "印刷"),
                  L("Movable type in Europe", "歐洲活字印刷", "欧洲活字印刷"),
                  L("Printing with movable type helped spread books beyond monasteries.", "活字印刷使書籍傳播超出修道院。", "活字印刷使书籍传播超出修道院。"),
                  L("Cheaper books carried Renaissance learning northward.", "較便宜的書籍把文藝復興學問傳到北方。", "较便宜的书籍把文艺复兴学问传到北方。"),
                  own(tids, {"italy": "italy", "france": "spread", "lowlands": "spread", "germany": "later", "england": "later"}),
                  [arrow("a1", (8.27, 50.00), (4.40, 51.22), m, L("Print", "印刷", "印刷"), "trade", 12),
                   arrow("a2", (11.25, 43.77), (2.35, 48.86), m, L("Ideas", "思想", "思想"), "migration", 20)],
                  ["mainz", "florence"], ["gutenberg"]),
            phase("p4", 1500, L("c. 1500", "約1500年", "约1500年"), L("North", "北方", "北方"),
                  L("Northern humanism", "北方人文主義", "北方人文主义"),
                  L("Northern humanists used classical methods on Christian texts.", "北方人文主義者把古典方法用於基督宗教文獻。", "北方人文主义者把古典方法用于基督宗教文献。"),
                  L("The Renaissance became a European, not only Italian, movement.", "文藝復興成為歐洲運動，而不只是意大利現象。", "文艺复兴成为欧洲运动，而不只是意大利现象。"),
                  own(tids, {"italy": "italy", "france": "later", "lowlands": "later", "germany": "later", "england": "later"}),
                  [arrow("a3", (4.40, 51.22), (-0.13, 51.51), m, L("Books", "書籍", "书籍"), "trade", 10)],
                  ["antwerp", "london"], ["gutenberg", "leonardo-da-vinci"]),
        ],
    }


def sim_reformation():
    m = MAPS["europe-modern"]
    tids = ["italy", "germany", "swiss", "north", "iberia", "england"]
    return {
        "id": "reformation-religious-map",
        "grade": "s2",
        "topicId": "rise-of-modern-europe",
        "section": "reformation",
        "baseMapId": "europe-modern",
        "title": L("Reformation and Counter-Reformation", "宗教改革與反宗教改革", "宗教改革与反宗教改革"),
        "subtitle": L("A divided Christian Europe after 1517.", "1517 年後分裂的基督教歐洲。", "1517 年后分裂的基督教欧洲。"),
        "schematicDisclaimer": DISCLAIMER,
        "balanceMode": "conflict",
        "homeFactionId": "catholic",
        "openingLabel": L("Catholic", "天主教", "天主教"),
        "factions": [
            faction("catholic", "Catholic", "天主教", "天主教", 2),
            faction("lutheran", "Lutheran", "路德宗", "路德宗", 0),
            faction("reformed", "Reformed", "改革宗", "改革宗", 1),
            faction("mixed", "Mixed / later", "混合／後來", "混合／后来", 4),
        ],
        "territories": [
            territory("italy", "catholic", L("Italy", "意大利", "意大利"), L("Rome remained the centre of the Catholic Church.", "羅馬仍是天主教會中心。", "罗马仍是天主教会中心。"), capital="rome"),
            territory("germany", "lutheran", L("German lands", "德意志地區", "德意志地区"), L("Luther’s protest in Wittenberg in 1517 began the Reformation.", "1517 年路德在威登堡的抗議開始宗教改革。", "1517 年路德在维滕贝格的抗议开始宗教改革。"), capital="wittenberg"),
            territory("swiss", "reformed", L("Swiss lands", "瑞士地區", "瑞士地区"), L("Calvin’s teaching in Geneva shaped another Protestant tradition.", "卡爾文在日內瓦的教導形成另一基督新教傳統。", "加尔文在日内瓦的教导形成另一基督新教传统。"), capital="geneva"),
            territory("north", "lutheran", L("Scandinavia", "北歐", "北欧"), L("The Reformation spread through northern Europe.", "宗教改革傳到北歐。", "宗教改革传到北欧。"), capital="stockholm"),
            territory("iberia", "catholic", L("Iberia", "伊比利亞", "伊比利亚"), L("Spain and Portugal remained Catholic strongholds.", "西班牙和葡萄牙仍是天主教重鎮。", "西班牙和葡萄牙仍是天主教重镇。"), capital="madrid"),
            territory("england", "mixed", L("England", "英格蘭", "英格兰"), L("Rulers often chose a church for their territories.", "統治者往往為領地選擇教會。", "统治者往往为领地选择教会。"), capital="london"),
        ],
        "capitals": [
            capital("rome", "catholic", "italy", 12.50, 41.90, m, L("Rome", "羅馬", "罗马"), L("Seat of the papacy and of Catholic reform.", "教廷與天主教改革的中心。", "教廷与天主教改革的中心。"), 12, 14),
            capital("wittenberg", "lutheran", "germany", 12.65, 51.87, m, L("Wittenberg", "威登堡", "维滕贝格"), L("Linked with Luther’s 1517 protest against indulgences.", "與路德 1517 年抗議贖罪券相關。", "与路德 1517 年抗议赎罪券相关。"), 12, -12),
            capital("geneva", "reformed", "swiss", 6.14, 46.20, m, L("Geneva", "日內瓦", "日内瓦"), L("Calvin taught here and shaped Reformed churches.", "卡爾文在此教導，塑造改革宗教會。", "加尔文在此教导，塑造改革宗教会。"), -14, 14),
            capital("stockholm", "lutheran", "north", 18.07, 59.33, m, L("Stockholm", "斯德哥爾摩", "斯德哥尔摩"), L("A northern kingdom that adopted Lutheran reform.", "採納路德改革的北方王國。", "采纳路德改革的北方王国。"), -16, 14),
            capital("madrid", "catholic", "iberia", -3.70, 40.42, m, L("Madrid", "馬德里", "马德里"), L("A Catholic monarchy in Iberia.", "伊比利亞的天主教君主國。", "伊比利亚的天主教君主国。"), 12, -12),
            capital("london", "mixed", "england", -0.13, 51.51, m, L("London", "倫敦", "伦敦"), L("English religious settlement changed with rulers.", "英格蘭宗教安排隨統治者改變。", "英格兰宗教安排随统治者改变。"), -14, 16),
        ],
        "phases": [
            phase("p1", 1517, L("1517", "1517年", "1517年"), L("Luther", "路德", "路德"),
                  L("Protest at Wittenberg", "威登堡抗議", "维滕贝格抗议"),
                  L("Luther argued that salvation came through faith and Scripture, not payments.", "路德主張得救依靠信心和聖經，而不是付款。", "路德主张得救依靠信心和圣经，而不是付款。"),
                  L("A local church dispute became a European turning point.", "地方教會爭議成為歐洲轉折。", "地方教会争议成为欧洲转折。"),
                  own(tids, {"italy": "catholic", "germany": "lutheran", "swiss": "catholic", "north": "catholic", "iberia": "catholic", "england": "catholic"}),
                  [], ["wittenberg"], ["martin-luther"]),
            phase("p2", 1536, L("1530s", "1530 年代", "1530 年代"), L("Calvin", "卡爾文", "加尔文"),
                  L("Geneva and Reformed teaching", "日內瓦與改革宗教導", "日内瓦与改革宗教导"),
                  L("Calvin’s Geneva shaped another Protestant tradition.", "卡爾文的日內瓦形成另一基督新教傳統。", "加尔文的日内瓦形成另一基督新教传统。"),
                  L("Protestant reform was not a single church.", "基督新教改革並非單一教會。", "基督新教改革并非单一教会。"),
                  own(tids, {"italy": "catholic", "germany": "lutheran", "swiss": "reformed", "north": "lutheran", "iberia": "catholic", "england": "mixed"}),
                  [arrow("a1", (12.65, 51.87), (18.07, 59.33), m, L("North", "北傳", "北传"), "migration", 16)],
                  ["geneva", "stockholm"], ["calvin", "martin-luther"]),
            phase("p3", 1545, L("1545–1563", "1545–1563年", "1545–1563年"), L("Trent", "特倫托", "特伦托"),
                  L("Council of Trent", "特倫托會議", "特伦托会议"),
                  L("The Catholic Church answered with its own reform, including Trent.", "天主教會以自身改革回應，包括特倫托會議。", "天主教会以自身改革回应，包括特伦托会议。"),
                  L("Trent reaffirmed disputed teachings and called for better priest training.", "特倫托重申受爭議的教義，並要求改善神父訓練。", "特伦托重申受争议的教义，并要求改善神父训练。"),
                  own(tids, {"italy": "catholic", "germany": "lutheran", "swiss": "reformed", "north": "lutheran", "iberia": "catholic", "england": "mixed"}),
                  [], ["rome"], []),
            phase("p4", 1600, L("later 16th c.", "16 世紀後期", "16 世纪后期"), L("Wars", "宗教戰爭", "宗教战争"),
                  L("Faith and politics tied", "信仰與政治相連", "信仰与政治相连"),
                  L("Wars of religion followed in parts of Europe.", "歐洲部分地區其後出現宗教戰爭。", "欧洲部分地区其后出现宗教战争。"),
                  L("Rulers’ church choices made faith a political question.", "統治者選擇教會，使信仰成為政治問題。", "统治者选择教会，使信仰成为政治问题。"),
                  own(tids, {"italy": "catholic", "germany": "lutheran", "swiss": "reformed", "north": "lutheran", "iberia": "catholic", "england": "mixed"}),
                  [], ["rome", "wittenberg"], ["martin-luther", "calvin"]),
        ],
    }


def sim_industrial():
    m = MAPS["europe-modern"]
    tids = ["britain", "france", "lowlands", "germany", "italy", "iberia"]
    return {
        "id": "industrial-napoleonic-europe",
        "grade": "s2",
        "topicId": "rise-of-modern-europe",
        "section": "industrial",
        "alsoSections": ["french-revolution"],
        "baseMapId": "europe-modern",
        "title": L("Industry, Napoleon and 1848", "工業、拿破崙與 1848 年", "工业、拿破仑与 1848 年"),
        "subtitle": L("Factories, French wars and later revolutions.", "工廠、法國戰爭與後來的革命。", "工厂、法国战争与后来的革命。"),
        "schematicDisclaimer": DISCLAIMER,
        "balanceMode": "conflict",
        "homeFactionId": "britain",
        "openingLabel": L("Britain", "英國", "英国"),
        "factions": [
            faction("britain", "Britain", "英國", "英国", 1),
            faction("france", "France", "法國", "法国", 2),
            faction("empire", "Napoleonic reach", "拿破崙勢力", "拿破仑势力", 0),
            faction("revolt", "1848 unrest", "1848 年動盪", "1848 年动荡", 4),
        ],
        "territories": [
            territory("britain", "britain", L("Britain", "英國", "英国"), L("The Industrial Revolution began in Britain in the later 18th century.", "工業革命於 18 世紀後期在英國開始。", "工业革命于 18 世纪后期在英国开始。"), capital="manchester"),
            territory("france", "france", L("France", "法國", "法国"), L("The French Revolution began in 1789; Napoleon later seized power.", "法國大革命在 1789 年開始；拿破崙後來奪權。", "法国大革命在 1789 年开始；拿破仑后来夺权。"), capital="paris"),
            territory("lowlands", "empire", L("Low Countries", "低地國家", "低地国家"), L("Napoleonic wars spread French power into neighbouring lands.", "拿破崙戰爭把法國勢力擴到鄰近地區。", "拿破仑战争把法国势力扩到邻近地区。"), capital="brussels"),
            territory("germany", "revolt", L("German lands", "德意志地區", "德意志地区"), L("1848 unrest reached German states after the Napoleonic age.", "拿破崙時代之後，1848 年動盪傳到德意志邦國。", "拿破仑时代之后，1848 年动荡传到德意志邦国。"), capital="berlin"),
            territory("italy", "revolt", L("Italy", "意大利", "意大利"), L("Italian lands also felt revolutionary and national movements.", "意大利地區也受到革命和民族運動影響。", "意大利地区也受到革命和民族运动影响。"), capital="milan"),
            territory("iberia", "empire", L("Iberia", "伊比利亞", "伊比利亚"), L("Napoleonic campaigns reached the Iberian Peninsula.", "拿破崙戰役到達伊比利亞半島。", "拿破仑战役到达伊比利亚半岛。"), capital="madrid"),
        ],
        "capitals": [
            capital("manchester", "britain", "britain", -2.24, 53.48, m, L("Manchester", "曼徹斯特", "曼彻斯特"), L("A fast-growing industrial town as workers left the countryside.", "工人離開農村後迅速擴張的工業城鎮。", "工人离开农村后迅速扩张的工业城镇。"), 12, -12),
            capital("paris", "france", "france", 2.35, 48.86, m, L("Paris", "巴黎", "巴黎"), L("Centre of the 1789 Revolution and later Napoleonic rule.", "1789 年革命與後來拿破崙統治的中心。", "1789 年革命与后来拿破仑统治的中心。"), 12, 16),
            capital("brussels", "empire", "lowlands", 4.35, 50.85, m, L("Brussels", "布魯塞爾", "布鲁塞尔"), L("A Low Countries city on Napoleonic campaign routes.", "拿破崙戰役路線上的低地城市。", "拿破仑战役路线上的低地城市。"), -16, -16),
            capital("berlin", "revolt", "germany", 13.40, 52.52, m, L("Berlin", "柏林", "柏林"), L("A German centre touched by 1848 unrest.", "受 1848 年動盪影響的德意志中心。", "受 1848 年动荡影响的德意志中心。"), 12, -12),
            capital("milan", "revolt", "italy", 9.19, 45.46, m, L("Milan", "米蘭", "米兰"), L("A northern Italian city in the revolutionary age.", "革命時代的意大利北部城市。", "革命时代的意大利北部城市。"), 12, 14),
            capital("madrid", "empire", "iberia", -3.70, 40.42, m, L("Madrid", "馬德里", "马德里"), L("Iberian capital during the Napoleonic wars.", "拿破崙戰爭期間的伊比利亞都城。", "拿破仑战争期间的伊比利亚都城。"), 12, -12),
        ],
        "phases": [
            phase("p1", 1780, L("later 18th c.", "18 世紀後期", "18 世纪后期"), L("Steam", "蒸汽", "蒸汽"),
                  L("British industry", "英國工業", "英国工业"),
                  L("Coal, iron, steam engines and textile machines moved work into factories.", "煤、鐵、蒸汽機和紡織機器把工作移到工廠。", "煤、铁、蒸汽机和纺织机器把工作移到工厂。"),
                  L("Canals and then railways carried goods faster.", "運河其後是鐵路，使貨物運送更快。", "运河其后是铁路，使货物运送更快。"),
                  own(tids, {"britain": "britain", "france": "france", "lowlands": "france", "germany": "france", "italy": "france", "iberia": "france"}),
                  [], ["manchester"], ["james-watt"]),
            phase("p2", 1804, L("1804", "1804年", "1804年"), L("Emperor", "稱帝", "称帝"),
                  L("Napoleon emperor", "拿破崙稱帝", "拿破仑称帝"),
                  L("Napoleon became emperor in 1804 and spread war across Europe.", "拿破崙 1804 年稱帝，並把戰爭擴及歐洲。", "拿破仑 1804 年称帝，并把战争扩及欧洲。"),
                  L("Revolutionary ideas of rights and nation outlasted the fighting.", "關於權利和民族的革命思想在戰事之後仍然存在。", "关于权利和民族的革命思想在战事之后仍然存在。"),
                  own(tids, {"britain": "britain", "france": "france", "lowlands": "empire", "germany": "empire", "italy": "empire", "iberia": "empire"}),
                  [arrow("a1", (2.35, 48.86), (8.20, 49.10), m, L("Wars", "戰爭", "战争"), "campaign", -22),
                   arrow("a2", (2.35, 48.86), (-3.70, 40.42), m, L("Iberia", "伊比利亞", "伊比利亚"), "campaign", 18)],
                  ["paris"], ["napoleon-bonaparte"]),
            phase("p3", 1815, L("1815", "1815年", "1815年"), L("Waterloo", "滑鐵盧", "滑铁卢"),
                  L("Defeat at Waterloo", "滑鐵盧戰敗", "滑铁卢战败"),
                  L("Napoleon was defeated at Waterloo in 1815.", "拿破崙在 1815 年敗於滑鐵盧。", "拿破仑在 1815 年败于滑铁卢。"),
                  L("The Congress settlement did not erase demands for rights.", "和會安排並未消除對權利的要求。", "和会安排并未消除对权利的要求。"),
                  own(tids, {"britain": "britain", "france": "france", "lowlands": "france", "germany": "france", "italy": "france", "iberia": "france"}),
                  [], ["paris"], ["napoleon-bonaparte"]),
            phase("p4", 1848, L("1848", "1848年", "1848年"), L("1848", "1848年", "1848年"),
                  L("Revolutions of 1848", "1848 年革命", "1848 年革命"),
                  L("A new wave of unrest crossed European cities in 1848.", "1848 年新一波動盪越過歐洲城市。", "1848 年新一波动荡越过欧洲城市。"),
                  L("Industrial towns and political demands met in the same century.", "工業城鎮與政治訴求在同一世紀相遇。", "工业城镇与政治诉求在同一世纪相遇。"),
                  own(tids, {"britain": "britain", "france": "revolt", "lowlands": "revolt", "germany": "revolt", "italy": "revolt", "iberia": "france"}),
                  [arrow("a3", (2.35, 48.86), (13.40, 52.52), m, L("1848", "1848年", "1848年"), "migration", 14, {"x": 28, "y": -30})],
                  ["paris", "berlin", "milan"], []),
        ],
    }


def sim_voyages():
    m = MAPS["atlantic-colonial"]
    tids = ["iberia", "africa", "caribbean", "brazil", "mexico"]
    tordesillas_x, _ = project(-46.5, 0, m)
    return {
        "id": "voyages-tordesillas",
        "grade": "s2",
        "topicId": "european-colonial-expansion",
        "section": "reasons",
        "baseMapId": "atlantic-colonial",
        "title": L("Voyages and Tordesillas", "地理大發現與托德西利亞斯", "地理大发现与托德西利亚斯"),
        "subtitle": L("Portugal, Spain and a divided Atlantic claim.", "葡萄牙、西班牙與大西洋分界。", "葡萄牙、西班牙与大西洋分界。"),
        "schematicDisclaimer": DISCLAIMER,
        "balanceMode": "conflict",
        "homeFactionId": "portugal",
        "openingLabel": L("Iberia", "伊比利亞", "伊比利亚"),
        "overlays": [{
            "id": "tordesillas",
            "type": "wall",
            "style": "divider",
            "d": f"M{tordesillas_x:.1f} 40L{tordesillas_x:.1f} 600",
            "label": L("Tordesillas line", "托德西利亞斯線", "托德西利亚斯线"),
            "labelPos": {"x": round(tordesillas_x + 78, 1), "y": 86},
            "labelPosEn": {"x": round(tordesillas_x + 92, 1), "y": 86},
            "phases": [1, 2, 3],
        }],
        "factions": [
            faction("portugal", "Portugal", "葡萄牙", "葡萄牙", 1),
            faction("spain", "Spain", "西班牙", "西班牙", 2),
            faction("local", "Local societies", "當地社會", "当地社会", 3),
        ],
        "territories": [
            territory("iberia", "portugal", L("Iberia", "伊比利亞", "伊比利亚"), L("Portugal and Spain led the Age of Exploration.", "葡萄牙和西班牙帶動地理大發現。", "葡萄牙和西班牙带动地理大发现。"), capital="lisbon"),
            territory("africa", "portugal", L("West Africa", "西非", "西非"), L("Portuguese ships worked the African coast toward the Cape.", "葡萄牙船沿非洲海岸航向好望角。", "葡萄牙船沿非洲海岸航向好望角。"), capital="elmina"),
            territory("caribbean", "spain", L("Caribbean", "加勒比海", "加勒比海"), L("Columbus reached the Caribbean in 1492.", "1492 年哥倫布到達加勒比海。", "1492 年哥伦布到达加勒比海。"), capital="hispaniola"),
            territory("brazil", "portugal", L("Brazil coast", "巴西海岸", "巴西海岸"), L("The 1494 line left Brazil on the Portuguese side.", "1494 年分界線把巴西劃在葡萄牙一方。", "1494 年分界线把巴西划在葡萄牙一方。"), capital="salvador"),
            territory("mexico", "spain", L("Mexico", "墨西哥", "墨西哥"), L("Spanish conquest later subordinated Aztec society.", "西班牙征服後來壓制阿茲特克社會。", "西班牙征服后来压制阿兹特克社会。"), capital="tenochtitlan"),
        ],
        "capitals": [
            capital("lisbon", "portugal", "iberia", -9.14, 38.72, m, L("Lisbon", "里斯本", "里斯本"), L("Portuguese Atlantic port for African and later Asian voyages.", "葡萄牙大西洋港口，出發前往非洲及後來亞洲。", "葡萄牙大西洋港口，出发前往非洲及后来亚洲。"), 12, -12),
            capital("elmina", "portugal", "africa", -1.35, 5.08, m, L("Elmina", "埃爾米納", "埃尔米纳"), L("A Portuguese coastal fort on the Gulf of Guinea.", "幾內亞灣的葡萄牙海岸堡壘。", "几内亚湾的葡萄牙海岸堡垒。"), 12, 14),
            capital("hispaniola", "spain", "caribbean", -69.9, 18.5, m, L("Hispaniola", "伊斯帕尼奧拉", "伊斯帕尼奥拉"), L("An early Spanish Caribbean landfall.", "西班牙早期加勒比海登陸地。", "西班牙早期加勒比海登陆地。"), 12, -12),
            capital("salvador", "portugal", "brazil", -38.51, -12.97, m, L("Salvador", "薩爾瓦多", "萨尔瓦多"), L("A Portuguese colonial port on the Brazilian coast.", "巴西海岸的葡萄牙殖民港口。", "巴西海岸的葡萄牙殖民港口。"), 12, 14),
            capital("tenochtitlan", "spain", "mexico", -99.13, 19.43, m, L("Tenochtitlan", "特諾奇蒂特蘭", "特诺奇蒂特兰"), L("Aztec capital later taken in the Spanish conquest.", "後來被西班牙征服的阿茲特克都城。", "后来被西班牙征服的阿兹特克都城。"), 12, -12),
        ],
        "phases": [
            phase("p1", 1488, L("1488", "1488年", "1488年"), L("Cape", "好望角", "好望角"),
                  L("Portuguese African route", "葡萄牙非洲航路", "葡萄牙非洲航路"),
                  L("Portuguese mariners pushed down the African coast seeking a sea route.", "葡萄牙航海者沿非洲海岸尋找海路。", "葡萄牙航海者沿非洲海岸寻找海路。"),
                  L("Better ships, compasses and maps made longer voyages possible.", "較好的船隻、指南針和地圖使更長航程成為可能。", "较好的船只、指南针和地图使更长航程成为可能。"),
                  own(tids, {"iberia": "portugal", "africa": "portugal", "caribbean": "local", "brazil": "local", "mexico": "local"}),
                  [arrow("a1", (-9.14, 38.72), (-1.35, 5.08), m, L("Coast", "沿岸", "沿岸"), "sea", 22)],
                  ["lisbon", "elmina"], ["bartolomeu-dias"]),
            phase("p2", 1492, L("1492", "1492年", "1492年"), L("Columbus", "哥倫布", "哥伦布"),
                  L("Caribbean landfall", "加勒比海登陸", "加勒比海登陆"),
                  L("In 1492 Columbus reached the Caribbean for Spain.", "1492 年哥倫布為西班牙到達加勒比海。", "1492 年哥伦布为西班牙到达加勒比海。"),
                  L("Exploration for Europeans was invasion for many Indigenous peoples.", "對歐洲人是探索，對許多原住民卻是入侵。", "对欧洲人是探索，对许多原住民却是入侵。"),
                  own(tids, {"iberia": "spain", "africa": "portugal", "caribbean": "spain", "brazil": "local", "mexico": "local"}),
                  [arrow("a2", (-9.14, 38.72), (-69.9, 18.5), m, L("1492", "1492年", "1492年"), "sea", 28)],
                  ["hispaniola"], ["columbus"]),
            phase("p3", 1494, L("1494", "1494年", "1494年"), L("Treaty", "條約", "条约"),
                  L("Treaty of Tordesillas", "托德西利亞斯條約", "托德西利亚斯条约"),
                  L("Portugal and Spain agreed a line dividing new claims in 1494.", "1494 年葡萄牙和西班牙協議劃分新宣稱的界線。", "1494 年葡萄牙和西班牙协议划分新宣称的界线。"),
                  L("A line on a map did not consult the societies already living there.", "地圖上的界線並未諮詢當地原有社會。", "地图上的界线并未咨询当地原有社会。"),
                  own(tids, {"iberia": "spain", "africa": "portugal", "caribbean": "spain", "brazil": "portugal", "mexico": "local"}),
                  [], ["lisbon", "salvador"], ["columbus"]),
            phase("p4", 1498, L("1498", "1498年", "1498年"), L("India", "印度", "印度"),
                  L("Da Gama and later conquest", "達伽馬與後來征服", "达伽马与后来征服"),
                  L("In 1498 Vasco da Gama reached India by sea; Spanish conquest followed in the Americas.", "1498 年達伽馬由海路到達印度；西班牙其後在美洲征服。", "1498 年达伽马由海路到达印度；西班牙其后在美洲征服。"),
                  L("Gold, spices, sea routes and Christian aims drove Iberian expansion.", "黃金、香料、航路和基督宗教目標推動伊比利亞擴張。", "黄金、香料、航路和基督宗教目标推动伊比利亚扩张。"),
                  own(tids, {"iberia": "spain", "africa": "portugal", "caribbean": "spain", "brazil": "portugal", "mexico": "spain"}),
                  [arrow("a3", (-1.35, 5.08), (18.0, -34.0), m, L("Cape route", "好望角航路", "好望角航路"), "sea", 18)],
                  ["lisbon", "tenochtitlan"], ["vasco-da-gama", "cortes"]),
        ],
    }


def sim_triangle():
    m = MAPS["atlantic-colonial"]
    tids = ["europe", "africa", "caribbean", "brazil", "northam"]
    return {
        "id": "atlantic-triangular-trade",
        "grade": "s2",
        "topicId": "european-colonial-expansion",
        "section": "policy-impact",
        "baseMapId": "atlantic-colonial",
        "title": L("Atlantic triangular trade", "大西洋三角貿易", "大西洋三角贸易"),
        "subtitle": L("Goods, enslaved people and plantation wealth.", "貨物、被奴役者和種植園財富。", "货物、被奴役者和种植园财富。"),
        "schematicDisclaimer": DISCLAIMER,
        "balanceMode": "network",
        "homeFactionId": "europe",
        "openingLabel": L("Europe", "歐洲", "欧洲"),
        "factions": [
            faction("europe", "European ports", "歐洲港口", "欧洲港口", 1),
            faction("africa", "African coasts", "非洲海岸", "非洲海岸", 0),
            faction("americas", "American colonies", "美洲殖民地", "美洲殖民地", 2),
        ],
        "territories": [
            territory("europe", "europe", L("Western Europe", "西歐", "西欧"), L("European ports sent manufactured goods into the Atlantic system.", "歐洲港口把製成品送入大西洋體系。", "欧洲港口把制成品送入大西洋体系。"), capital="liverpool"),
            territory("africa", "africa", L("West Africa", "西非", "西非"), L("Coastal forts served the slave trade for centuries.", "海岸堡壘數百年服務奴隸貿易。", "海岸堡垒数百年服务奴隶贸易。"), capital="elmina"),
            territory("caribbean", "americas", L("Caribbean", "加勒比海", "加勒比海"), L("Plantation colonies depended on enslaved African labour.", "種植園殖民地依賴被奴役的非洲勞動力。", "种植园殖民地依赖被奴役的非洲劳动力。"), capital="jamaica"),
            territory("brazil", "americas", L("Brazil", "巴西", "巴西"), L("Portuguese Brazil used plantation labour on a large scale.", "葡屬巴西大規模使用種植園勞動。", "葡属巴西大规模使用种植园劳动。"), capital="salvador"),
            territory("northam", "americas", L("North America", "北美洲", "北美洲"), L("Mainland colonies also joined Atlantic exchange.", "北美大陸殖民地也加入大西洋交換。", "北美大陆殖民地也加入大西洋交换。"), capital="charleston"),
        ],
        "capitals": [
            capital("liverpool", "europe", "europe", -2.98, 53.41, m, L("Liverpool", "利物浦", "利物浦"), L("A British port tied to Atlantic trade.", "與大西洋貿易相連的英國港口。", "与大西洋贸易相连的英国港口。"), 12, 16),
            capital("elmina", "africa", "africa", -1.35, 5.08, m, L("Elmina", "埃爾米納", "埃尔米纳"), L("A coastal fort in the slave-trade network.", "奴隸貿易網絡中的海岸堡壘。", "奴隶贸易网络中的海岸堡垒。"), 12, 14),
            capital("jamaica", "americas", "caribbean", -77.3, 18.1, m, L("Jamaica", "牙買加", "牙买加"), L("A Caribbean plantation colony.", "加勒比海種植園殖民地。", "加勒比海种植园殖民地。"), 12, -12),
            capital("salvador", "americas", "brazil", -38.51, -12.97, m, L("Salvador", "薩爾瓦多", "萨尔瓦多"), L("A Brazilian port in the Atlantic plantation system.", "大西洋種植園體系中的巴西港口。", "大西洋种植园体系中的巴西港口。"), 12, 14),
            capital("charleston", "americas", "northam", -80.25, 32.90, m, L("Charleston", "查爾斯頓", "查尔斯顿"), L("A mainland port linked to plantation slavery.", "與種植園奴隸制相連的大陸港口。", "与种植园奴隶制相连的大陆港口。"), 12, -12),
        ],
        "phases": [
            phase("p1", 1600, L("17th century", "17 世紀", "17 世纪"), L("Goods out", "貨物出航", "货物出航"),
                  L("Europe to Africa", "歐洲到非洲", "欧洲到非洲"),
                  L("Ships carried manufactured goods from European ports toward West Africa.", "船隻把製成品從歐洲港口運往西非。", "船只把制成品从欧洲港口运往西非。"),
                  L("Ask who paid, who claimed land, and whose labour produced wealth.", "要問誰出資、誰宣稱土地，以及誰的勞動生產財富。", "要问谁出资、谁宣称土地，以及谁的劳动生产财富。"),
                  own(tids, {"europe": "europe", "africa": "africa", "caribbean": "americas", "brazil": "americas", "northam": "americas"}),
                  [arrow("a1", (-2.98, 53.41), (-1.35, 5.08), m, L("Goods", "貨物", "货物"), "trade", 24)],
                  ["liverpool"], []),
            phase("p2", 1700, L("18th century", "18 世紀", "18 世纪"), L("Middle Passage", "中段航程", "中段航程"),
                  L("The Middle Passage", "中段航程", "中段航程"),
                  L("The slave trade carried enslaved Africans across the Atlantic.", "奴隸貿易把被奴役的非洲人運過大西洋。", "奴隶贸易把被奴役的非洲人运过大西洋。"),
                  L("This was forced migration, not voluntary trade in people as goods only.", "這是強迫遷移，不是把人只當作貨物的自願買賣。", "这是强迫迁移，不是把人只当作货物的自愿买卖。"),
                  own(tids, {"europe": "europe", "africa": "africa", "caribbean": "americas", "brazil": "americas", "northam": "americas"}),
                  [arrow("a2", (-1.35, 5.08), (-77.3, 18.1), m, L("Middle Passage", "中段航程", "中段航程"), "sea", 26),
                   arrow("a3", (-1.35, 5.08), (-38.51, -12.97), m, L("Brazil", "巴西", "巴西"), "sea", 20)],
                  ["elmina", "jamaica"], ["equiano"]),
            phase("p3", 1750, L("plantation age", "種植園時代", "种植园时代"), L("Return", "回航", "回航"),
                  L("Plantation goods to Europe", "種植園貨物運歐", "种植园货物运欧"),
                  L("Sugar, tobacco and other plantation goods returned to European markets.", "糖、煙草等種植園貨物運回歐洲市場。", "糖、烟草等种植园货物运回欧洲市场。"),
                  L("Colonial wealth rested on coerced labour.", "殖民地財富建立在強迫勞動之上。", "殖民地财富建立在强迫劳动之上。"),
                  own(tids, {"europe": "europe", "africa": "africa", "caribbean": "americas", "brazil": "americas", "northam": "americas"}),
                  [arrow("a4", (-77.3, 18.1), (-2.98, 53.41), m, L("Sugar", "糖", "糖"), "trade", 22)],
                  ["jamaica", "liverpool"], ["equiano"]),
            phase("p4", 1807, L("1807", "1807年", "1807年"), L("Abolition", "廢奴貿易", "废奴贸易"),
                  L("Britain ends the trade", "英國結束奴隸貿易", "英国结束奴隶贸易"),
                  L("Britain abolished the slave trade in 1807; slavery itself lasted longer.", "英國在 1807 年廢除奴隸貿易；奴隸制度本身維持更久。", "英国在 1807 年废除奴隶贸易；奴隶制度本身维持更久。"),
                  L("Ending the trade did not immediately end plantation slavery.", "結束貿易並未立刻結束種植園奴隸制。", "结束贸易并未立刻结束种植园奴隶制。"),
                  own(tids, {"europe": "europe", "africa": "africa", "caribbean": "americas", "brazil": "americas", "northam": "americas"}),
                  [], ["liverpool"], ["equiano"]),
        ],
    }


def sim_colonial():
    m = MAPS["afro-asia-colonial"]
    tids = ["india", "africa", "sea", "china", "europe"]
    return {
        "id": "colonial-africa-asia",
        "grade": "s2",
        "topicId": "european-colonial-expansion",
        "section": "policy-impact",
        "alsoSections": ["east-asia"],
        "baseMapId": "afro-asia-colonial",
        "title": L("Colonial expansion in Africa and Asia", "非洲與亞洲的殖民擴張", "非洲与亚洲的殖民扩张"),
        "subtitle": L("Trading posts, partitions and treaty ports.", "貿易站、瓜分與通商口岸。", "贸易站、瓜分与通商口岸。"),
        "schematicDisclaimer": DISCLAIMER,
        "balanceMode": "conflict",
        "homeFactionId": "europe",
        "openingLabel": L("Posts", "據點", "据点"),
        "factions": [
            faction("europe", "European empires", "歐洲帝國", "欧洲帝国", 2),
            faction("local", "Local states", "本地國家", "本地国家", 3),
            faction("company", "Trading companies", "貿易公司", "贸易公司", 1),
        ],
        "territories": [
            territory("india", "company", L("India", "印度", "印度"), L("Trading posts grew into territorial empire, as in British India.", "貿易站發展成領土帝國，例如英屬印度。", "贸易站发展成领土帝国，例如英属印度。"), capital="calcutta"),
            territory("africa", "local", L("Africa", "非洲", "非洲"), L("In the later 19th century European states partitioned much of Africa.", "19 世紀後期歐洲國家瓜分非洲大部分地區。", "19 世纪后期欧洲国家瓜分非洲大部分地区。"), capital="cape"),
            territory("sea", "company", L("Southeast Asia", "東南亞", "东南亚"), L("Island and mainland ports served imperial trade.", "島嶼和大陸港口服務帝國貿易。", "岛屿和大陆港口服务帝国贸易。"), capital="batavia"),
            territory("china", "local", L("China coast", "中國沿海", "中国沿海"), L("After the Opium Wars, unequal treaties opened treaty ports.", "鴉片戰爭後，不平等條約開放通商口岸。", "鸦片战争后，不平等条约开放通商口岸。"), capital="canton"),
            territory("europe", "europe", L("Western Europe", "西歐", "西欧"), L("European governments treated colonies as proof of national strength.", "歐洲政府把殖民地視為國力的證明。", "欧洲政府把殖民地视为国力的证明。"), capital="london"),
        ],
        "capitals": [
            capital("calcutta", "company", "india", 88.36, 22.57, m, L("Calcutta", "加爾各答", "加尔各答"), L("A British Indian centre of company and later imperial rule.", "英國東印度公司及後來帝國統治的印度中心。", "英国东印度公司及后来帝国统治的印度中心。"), 12, -12),
            capital("cape", "local", "africa", 18.42, -33.93, m, L("Cape Town", "開普敦", "开普敦"), L("A southern African port on European sea routes.", "歐洲航路上的南部非洲港口。", "欧洲航路上的南部非洲港口。"), 14, -14),
            capital("batavia", "company", "sea", 106.85, -6.21, m, L("Batavia", "巴達維亞", "巴达维亚"), L("A Dutch company port in Java.", "爪哇的荷蘭公司港口。", "爪哇的荷兰公司港口。"), 12, 14),
            capital("canton", "local", "china", 113.26, 23.13, m, L("Canton", "廣州", "广州"), L("The Qing port that long managed Western maritime trade.", "長期管理西方海上貿易的清代港口。", "长期管理西方海上贸易的清代港口。"), -16, -12),
            capital("london", "europe", "europe", -0.13, 51.51, m, L("London", "倫敦", "伦敦"), L("An imperial capital directing overseas claims.", "指揮海外宣稱的帝國都城。", "指挥海外宣称的帝国都城。"), 92, 28),
        ],
        "phases": [
            phase("p1", 1600, L("17th century", "17 世紀", "17 世纪"), L("Posts", "貿易站", "贸易站"),
                  L("Coastal trading posts", "沿海貿易站", "沿海贸易站"),
                  L("European companies first held forts and factories on Asian and African coasts.", "歐洲公司起初在亞非海岸佔有堡壘和商館。", "欧洲公司起初在亚非海岸占有堡垒和商馆。"),
                  L("A trading post is not yet a territorial empire.", "貿易站還不是領土帝國。", "贸易站还不是领土帝国。"),
                  own(tids, {"india": "company", "africa": "local", "sea": "company", "china": "local", "europe": "europe"}),
                  [arrow("a1", (-0.13, 51.51), (18.42, -33.93), m, L("Sea route", "海路", "海路"), "sea", 20)],
                  ["london", "batavia"], []),
            phase("p2", 1757, L("later 18th c.", "18 世紀後期", "18 世纪后期"), L("India", "印度", "印度"),
                  L("Company power in India", "印度的公司權力", "印度的公司权力"),
                  L("In Asia, trading posts grew into territorial empires, as in British India.", "在亞洲，貿易站發展成領土帝國，例如英屬印度。", "在亚洲，贸易站发展成领土帝国，例如英属印度。"),
                  L("Colonial rule extracted resources and ranked peoples unequally.", "殖民統治抽取資源，並把人民分成不平等等級。", "殖民统治抽取资源，并把人民分成不平等等级。"),
                  own(tids, {"india": "europe", "africa": "local", "sea": "company", "china": "local", "europe": "europe"}),
                  [], ["calcutta"], ["lakshmibai"]),
            phase("p3", 1842, L("1842", "1842年", "1842年"), L("Treaties", "條約", "条约"),
                  L("Treaty ports in China", "中國通商口岸", "中国通商口岸"),
                  L("After the Opium Wars, unequal treaties opened treaty ports.", "鴉片戰爭後，不平等條約開放通商口岸。", "鸦片战争后，不平等条约开放通商口岸。"),
                  L("China first treated European traders as distant visitors.", "中國起初把歐洲商人視為遠方訪客。", "中国起初把欧洲商人视为远方访客。"),
                  own(tids, {"india": "europe", "africa": "local", "sea": "company", "china": "europe", "europe": "europe"}),
                  [], ["canton"], ["lin-zexu"]),
            phase("p4", 1885, L("later 19th c.", "19 世紀後期", "19 世纪后期"), L("Partition", "瓜分", "瓜分"),
                  L("Partition of Africa", "瓜分非洲", "瓜分非洲"),
                  L("European states partitioned much of Africa in the later 19th century.", "19 世紀後期歐洲國家瓜分非洲大部分地區。", "19 世纪后期欧洲国家瓜分非洲大部分地区。"),
                  L("Competition produced wars and rival claims, not empty land.", "競爭造成戰爭和互相對立的主權要求，而不是空白土地。", "竞争造成战争和互相对立的主权要求，而不是空白土地。"),
                  own(tids, {"india": "europe", "africa": "europe", "sea": "europe", "china": "europe", "europe": "europe"}),
                  [arrow("a2", (-0.13, 51.51), (18.42, -33.93), m, L("Empire", "帝國", "帝国"), "campaign", 18)],
                  ["london", "cape"], []),
        ],
    }


def sim_thirteen():
    m = MAPS["united-states"]
    tids = ["neweng", "midatl", "south", "canada", "west"]
    return {
        "id": "thirteen-colonies-revolution",
        "grade": "s2",
        "topicId": "united-states",
        "section": "american-revolution",
        "baseMapId": "united-states",
        "title": L("Thirteen Colonies and the Revolution", "十三殖民地與美國革命", "十三殖民地与美国革命"),
        "subtitle": L("From British colonies to independence in 1783.", "由英國殖民地到 1783 年獨立。", "由英国殖民地到 1783 年独立。"),
        "schematicDisclaimer": DISCLAIMER,
        "balanceMode": "conflict",
        "homeFactionId": "britain",
        "openingLabel": L("Colonies", "殖民地", "殖民地"),
        "factions": [
            faction("britain", "British rule", "英國統治", "英国统治", 2),
            faction("patriot", "Patriot colonies", "愛國者殖民地", "爱国者殖民地", 1),
            faction("france", "French help", "法國援助", "法国援助", 0),
            faction("native", "Native nations", "原住民族", "原住民族", 3),
        ],
        "territories": [
            territory("neweng", "britain", L("New England", "新英格蘭", "新英格兰"), L("Northern colonies with assemblies and a habit of self-government.", "有議會和自治習慣的北方殖民地。", "有议会和自治习惯的北方殖民地。"), capital="boston"),
            territory("midatl", "britain", L("Middle colonies", "中部殖民地", "中部殖民地"), L("Philadelphia hosted Congress and later the Constitutional Convention.", "費城是大陸會議及後來制憲會議的所在。", "费城是大陆会议及后来制宪会议的所在。"), capital="philadelphia"),
            territory("south", "britain", L("Southern colonies", "南方殖民地", "南方殖民地"), L("Plantation colonies where slavery remained legal.", "奴隸制度仍然合法的種植園殖民地。", "奴隶制度仍然合法的种植园殖民地。"), capital="yorktown"),
            territory("canada", "britain", L("Canada", "加拿大", "加拿大"), L("British North America outside the thirteen colonies.", "十三殖民地以外的英屬北美。", "十三殖民地以外的英属北美。"), capital="quebec"),
            territory("west", "native", L("Interior", "內陸", "内陆"), L("Native nations lived beyond the colonial coastal strip.", "原住民族居住在殖民地海岸帶以外。", "原住民族居住在殖民地海岸带以外。"), capital="ohio"),
        ],
        "capitals": [
            capital("boston", "patriot", "neweng", -71.06, 42.36, m, L("Boston", "波士頓", "波士顿"), L("A centre of protest against British taxes.", "抗議英國稅項的中心。", "抗议英国税项的中心。"), 12, -12),
            capital("philadelphia", "patriot", "midatl", -75.17, 39.95, m, L("Philadelphia", "費城", "费城"), L("Congress adopted the Declaration here on 4 July 1776.", "1776 年 7 月 4 日大陸會議在此通過《獨立宣言》。", "1776 年 7 月 4 日大陆会议在此通过《独立宣言》。"), 12, 14),
            capital("yorktown", "patriot", "south", -76.51, 37.24, m, L("Yorktown", "約克鎮", "约克镇"), L("British surrender in 1781.", "1781 年英軍投降地。", "1781 年英军投降地。"), 12, 14),
            capital("quebec", "britain", "canada", -71.21, 46.81, m, L("Quebec", "魁北克", "魁北克"), L("A British North American stronghold.", "英屬北美重鎮。", "英属北美重镇。"), 12, -12),
            capital("ohio", "native", "west", -83.0, 40.0, m, L("Ohio Country", "俄亥俄地區", "俄亥俄地区"), L("Native nations held lands west of the colonies.", "原住民族控制殖民地以西的土地。", "原住民族控制殖民地以西的土地。"), 12, -12),
        ],
        "phases": [
            phase("p1", 1763, L("after 1763", "1763 年後", "1763 年后"), L("Taxes", "徵稅", "征税"),
                  L("After the Seven Years’ War", "七年戰爭之後", "七年战争之后"),
                  L("Britain tried to tax the colonies; colonists protested no taxation without representation.", "英國試圖向殖民地徵稅；殖民者抗議無代表，不納稅。", "英国试图向殖民地征税；殖民者抗议无代表，不纳税。"),
                  L("Assemblies had already given colonists a habit of self-government.", "議會已使殖民者養成自治習慣。", "议会已使殖民者养成自治习惯。"),
                  own(tids, {"neweng": "britain", "midatl": "britain", "south": "britain", "canada": "britain", "west": "native"}),
                  [], ["boston"], ["samuel-adams"]),
            phase("p2", 1775, L("1775", "1775年", "1775年"), L("War", "開戰", "开战"),
                  L("War begins", "戰爭開始", "战争开始"),
                  L("The American Revolution began in 1775.", "美國革命在 1775 年開始。", "美国革命在 1775 年开始。"),
                  L("The thirteen colonies fought as a Patriot cause, not yet a finished nation.", "十三殖民地以愛國者事業作戰，尚未成為完成的國家。", "十三殖民地以爱国者事业作战，尚未成为完成的国家。"),
                  own(tids, {"neweng": "patriot", "midatl": "patriot", "south": "patriot", "canada": "britain", "west": "native"}),
                  [], ["boston", "philadelphia"], ["george-washington"]),
            phase("p3", 1776, L("1776", "1776年", "1776年"), L("Declaration", "宣言", "宣言"),
                  L("Declaration of Independence", "《獨立宣言》", "《独立宣言》"),
                  L("On 4 July 1776 Congress adopted the Declaration of Independence.", "1776 年 7 月 4 日，大陸會議通過《獨立宣言》。", "1776 年 7 月 4 日，大陆会议通过《独立宣言》。"),
                  L("The text claimed consent of the governed; many people still could not consent.", "文本主張被治者同意；許多人當時仍不能給予同意。", "文本主张被治者同意；许多人当时仍不能给予同意。"),
                  own(tids, {"neweng": "patriot", "midatl": "patriot", "south": "patriot", "canada": "britain", "west": "native"}),
                  [], ["philadelphia"], ["thomas-jefferson"]),
            phase("p4", 1781, L("1781–1783", "1781–1783年", "1781–1783年"), L("Yorktown", "約克鎮", "约克镇"),
                  L("Yorktown and peace", "約克鎮與議和", "约克镇与议和"),
                  L("French help and colonial endurance led to surrender at Yorktown in 1781 and peace in 1783.", "法國援助和殖民地的堅持，使 1781 年約克鎮投降，並在 1783 年議和。", "法国援助和殖民地的坚持，使 1781 年约克镇投降，并在 1783 年议和。"),
                  L("Independence did not end slavery or include Native Americans in the founding.", "獨立沒有結束奴隸制度，也沒有把原住民納入建國安排。", "独立没有结束奴隶制度，也没有把原住民纳入建国安排。"),
                  own(tids, {"neweng": "patriot", "midatl": "patriot", "south": "patriot", "canada": "britain", "west": "native"}),
                  [arrow("a1", (-73.20, 39.00), (-76.51, 37.24), m, L("1781", "1781年", "1781年"), "campaign", -20)],
                  ["yorktown"], ["george-washington"]),
        ],
    }


def sim_westward():
    m = MAPS["united-states"]
    tids = ["east", "louisiana", "texas", "oregon", "california", "native"]
    return {
        "id": "us-westward-monroe",
        "grade": "s2",
        "topicId": "united-states",
        "section": "expansion-monroe",
        "baseMapId": "united-states",
        "title": L("Westward expansion and Monroe", "西進擴張與門羅主義", "西进扩张与门罗主义"),
        "subtitle": L("1783 to 1853, and a warning to Europe.", "1783 至 1853 年，以及對歐洲的警告。", "1783 至 1853 年，以及对欧洲的警告。"),
        "schematicDisclaimer": DISCLAIMER,
        "balanceMode": "conquest",
        "homeFactionId": "usa",
        "openingLabel": L("1783", "1783年", "1783年"),
        "unifiedNote": L("The teaching map shows the continental United States by 1853.", "教學地圖顯示 1853 年的美國大陸領土。", "教学地图显示 1853 年的美国大陆领土。"),
        "factions": [
            faction("usa", "United States", "美國", "美国", 1),
            faction("france", "France / Spain", "法國／西班牙", "法国／西班牙", 2),
            faction("mexico", "Mexico", "墨西哥", "墨西哥", 0),
            faction("native", "Native nations", "原住民族", "原住民族", 3),
            faction("britain", "Britain", "英國", "英国", 4),
        ],
        "territories": [
            territory("east", "usa", L("Original states", "原有各州", "原有各州"), L("The 1783 peace left the United States east of the Mississippi.", "1783 年議和後，美國位於密西西比河以東。", "1783 年议和后，美国位于密西西比河以东。"), capital="washington"),
            territory("louisiana", "france", L("Louisiana", "路易斯安那", "路易斯安那"), L("The Louisiana Purchase of 1803 doubled the national territory.", "1803 年路易斯安那購地使國土增加一倍。", "1803 年路易斯安那购地使国土增加一倍。"), capital="orleans", annexed=1803),
            territory("texas", "mexico", L("Texas", "德克薩斯", "德克萨斯"), L("Texas was annexed in 1845 after independence from Mexico.", "德克薩斯脫離墨西哥後於 1845 年被兼併。", "德克萨斯脱离墨西哥后于 1845 年被兼并。"), capital="austin", annexed=1845),
            territory("oregon", "britain", L("Oregon", "俄勒岡", "俄勒冈"), L("The Oregon settlement extended US claims to the Pacific Northwest.", "俄勒岡安排把美國宣稱擴到太平洋西北。", "俄勒冈安排把美国宣称扩到太平洋西北。"), capital="portland", annexed=1846),
            territory("california", "mexico", L("California", "加利福尼亞", "加利福尼亚"), L("The Mexican Cession of 1848 carried US territory to the Pacific.", "1848 年墨西哥割讓把美國領土帶到太平洋。", "1848 年墨西哥割让把美国领土带到太平洋。"), capital="sanfrancisco", annexed=1848),
            territory("native", "native", L("Plains", "大平原", "大平原"), L("Native nations were removed or confined as the frontier advanced.", "隨著邊疆推進，原住民族被遷移或限制。", "随着边疆推进，原住民族被迁移或限制。"), capital="plains"),
        ],
        "capitals": [
            capital("washington", "usa", "east", -77.04, 38.91, m, L("Washington", "華盛頓", "华盛顿"), L("Federal capital after the founding.", "建國後的聯邦首都。", "建国后的联邦首都。"), 12, -12),
            capital("orleans", "france", "louisiana", -90.07, 29.95, m, L("New Orleans", "新奧爾良", "新奥尔良"), L("Mississippi port gained with Louisiana in 1803.", "1803 年隨路易斯安那取得的密西西比河口港。", "1803 年随路易斯安那取得的密西西比河口港。"), 12, 14),
            capital("austin", "mexico", "texas", -97.74, 30.27, m, L("Texas", "德克薩斯", "德克萨斯"), L("Annexed by the United States in 1845.", "1845 年被美國兼併。", "1845 年被美国兼并。"), 12, -12),
            capital("portland", "britain", "oregon", -122.68, 45.52, m, L("Oregon", "俄勒岡", "俄勒冈"), L("Pacific Northwest claims settled in 1846.", "1846 年解決的太平洋西北宣稱。", "1846 年解决的太平洋西北宣称。"), 12, 14),
            capital("sanfrancisco", "mexico", "california", -122.42, 37.77, m, L("San Francisco", "三藩市", "旧金山"), L("Pacific port after the Mexican Cession and gold rush.", "墨西哥割讓和淘金熱後的太平洋港口。", "墨西哥割让和淘金热后的太平洋港口。"), 12, -12),
            capital("plains", "native", "native", -108.6, 41.2, m, L("Plains nations", "平原民族", "平原民族"), L("Native nations on lands crossed by settlers and railways.", "移民和鐵路穿越的原住民族土地。", "移民和铁路穿越的原住民族土地。"), 12, -12),
        ],
        "phases": [
            phase("p1", 1783, L("1783", "1783年", "1783年"), L("1783", "1783年", "1783年"),
                  L("Independence borders", "獨立後邊界", "独立后边界"),
                  L("Peace in 1783 recognised the United States, mainly east of the Mississippi.", "1783 年議和承認美國，領土主要在密西西比河以東。", "1783 年议和承认美国，领土主要在密西西比河以东。"),
                  L("The Westward Movement had not yet crossed the continent.", "西進運動尚未橫越大陸。", "西进运动尚未横越大陆。"),
                  own(tids, {"east": "usa", "louisiana": "france", "texas": "mexico", "oregon": "britain", "california": "mexico", "native": "native"}),
                  [], ["washington"], []),
            phase("p2", 1803, L("1803", "1803年", "1803年"), L("Louisiana", "路易斯安那", "路易斯安那"),
                  L("Louisiana Purchase", "路易斯安那購地", "路易斯安那购地"),
                  L("The Louisiana Purchase of 1803 doubled the national territory.", "1803 年路易斯安那購地使國土增加一倍。", "1803 年路易斯安那购地使国土增加一倍。"),
                  L("Purchase was one method of expansion, beside annexation and conquest.", "購買是擴張方法之一，此外還有兼併和征服。", "购买是扩张方法之一，此外还有兼并和征服。"),
                  own(tids, {"east": "usa", "louisiana": "usa", "texas": "mexico", "oregon": "britain", "california": "mexico", "native": "native"}),
                  [arrow("a1", (-77.04, 38.91), (-90.07, 29.95), m, L("1803", "1803年", "1803年"), "campaign", 14)],
                  ["orleans"], []),
            phase("p3", 1823, L("1823", "1823年", "1823年"), L("Monroe", "門羅", "门罗"),
                  L("Monroe Doctrine", "門羅主義", "门罗主义"),
                  L("In 1823 Monroe warned European powers against new colonisation in the Americas.", "1823 年門羅警告歐洲國家不要再在美洲殖民。", "1823 年门罗警告欧洲国家不要再在美洲殖民。"),
                  L("The Doctrine also said the United States would not join European wars.", "門羅主義也表明美國不參加歐洲戰爭。", "门罗主义也表明美国不参加欧洲战争。"),
                  own(tids, {"east": "usa", "louisiana": "usa", "texas": "mexico", "oregon": "britain", "california": "mexico", "native": "native"}),
                  [], ["washington"], ["james-monroe"]),
            phase("p4", 1848, L("1845–1848", "1845–1848年", "1845–1848年"), L("Pacific", "太平洋", "太平洋"),
                  L("To the Pacific", "到達太平洋", "到达太平洋"),
                  L("Texas, Oregon and the Mexican Cession carried the frontier west.", "德克薩斯、俄勒岡和墨西哥割讓把邊疆推向西方。", "德克萨斯、俄勒冈和墨西哥割让把边疆推向西方。"),
                  L("Settlers, farms and later railways moved with the frontier.", "移民、農場和後來的鐵路隨邊疆移動。", "移民、农场和后来的铁路随边疆移动。"),
                  own(tids, {"east": "usa", "louisiana": "usa", "texas": "usa", "oregon": "usa", "california": "usa", "native": "native"}),
                  [arrow("a2", (-90.07, 29.95), (-122.42, 37.77), m, L("Westward", "西進", "西进"), "migration", 18)],
                  ["sanfrancisco"], []),
            phase("p5", 1853, L("1853", "1853年", "1853年"), L("1853", "1853年", "1853年"),
                  L("Gadsden and continental span", "加茲登與大陸跨度", "加兹登与大陆跨度"),
                  L("By 1853 the United States held a continental span used in this lesson.", "到 1853 年，美國已擁有本課所述的大陸跨度。", "到 1853 年，美国已拥有本课所述的大陆跨度。"),
                  L("Ask whose land was taken as the frontier advanced.", "要問邊疆推進時誰的土地被奪取。", "要问边疆推进时谁的土地被夺取。"),
                  own(tids, {"east": "usa", "louisiana": "usa", "texas": "usa", "oregon": "usa", "california": "usa", "native": "usa"}),
                  [], ["washington", "sanfrancisco"], []),
        ],
    }


def sim_civilwar():
    m = MAPS["united-states"]
    tids = ["north", "south", "border", "west"]
    return {
        "id": "american-civil-war",
        "grade": "s2",
        "topicId": "united-states",
        "section": "civil-war",
        "baseMapId": "united-states",
        "title": L("Union, Confederacy and turning points", "聯邦、邦聯與轉折", "联邦、邦联与转折"),
        "subtitle": L("Civil War, 1861–1865.", "南北戰爭，1861–1865 年。", "南北战争，1861–1865 年。"),
        "schematicDisclaimer": DISCLAIMER,
        "balanceMode": "conflict",
        "homeFactionId": "union",
        "openingLabel": L("Union", "聯邦", "联邦"),
        "factions": [
            faction("union", "Union", "聯邦", "联邦", 1),
            faction("confederacy", "Confederacy", "邦聯", "邦联", 2),
            faction("border", "Border states", "邊界州", "边界州", 4),
            faction("west", "Far West", "遠西", "远西", 3),
        ],
        "territories": [
            territory("north", "union", L("North", "北方", "北方"), L("The industrial North opposed the spread of slavery.", "工業北方反對奴隸制度擴張。", "工业北方反对奴隶制度扩张。"), capital="washington"),
            territory("south", "confederacy", L("South", "南方", "南方"), L("Southern states seceded after Lincoln’s election in 1860.", "1860 年林肯當選後，南方各州脫離聯邦。", "1860 年林肯当选后，南方各州脱离联邦。"), capital="richmond"),
            territory("border", "border", L("Border", "邊界", "边界"), L("Border slave states were contested in loyalty.", "邊界蓄奴州的效忠備受爭奪。", "边界蓄奴州的效忠备受争夺。"), capital="stlouis"),
            territory("west", "west", L("Far West", "遠西", "远西"), L("Western territories were part of the dispute over slavery’s future.", "西部領地是奴隸制度前途爭議的一部分。", "西部领地是奴隶制度前途争议的一部分。"), capital="denver"),
        ],
        "capitals": [
            capital("washington", "union", "north", -77.04, 38.91, m, L("Washington", "華盛頓", "华盛顿"), L("Union capital.", "聯邦首都。", "联邦首都。"), 12, -12),
            capital("richmond", "confederacy", "south", -77.44, 37.54, m, L("Richmond", "里士滿", "里士满"), L("Confederate capital.", "邦聯首都。", "邦联首都。"), 12, 14),
            capital("stlouis", "border", "border", -90.20, 38.63, m, L("St Louis", "聖路易斯", "圣路易斯"), L("A border-state city on the Mississippi.", "密西西比河上的邊界州城市。", "密西西比河上的边界州城市。"), 12, -12),
            capital("denver", "west", "west", -104.99, 39.74, m, L("Denver", "丹佛", "丹佛"), L("A western town in the wartime territories.", "戰時西部領地的城鎮。", "战时西部领地的城镇。"), 12, -12),
        ],
        "phases": [
            phase("p1", 1860, L("1860", "1860年", "1860年"), L("Election", "選舉", "选举"),
                  L("Lincoln elected", "林肯當選", "林肯当选"),
                  L("After Lincoln’s election in 1860, Southern states seceded.", "1860 年林肯當選後，南方各州脫離聯邦。", "1860 年林肯当选后，南方各州脱离联邦。"),
                  L("North and South disagreed over slavery and western territories.", "南北在奴隸制度和西部領地前途上意見分歧。", "南北在奴隶制度和西部领地前途上意见分歧。"),
                  own(tids, {"north": "union", "south": "confederacy", "border": "border", "west": "west"}),
                  [], ["washington"], ["abraham-lincoln"]),
            phase("p2", 1861, L("1861", "1861年", "1861年"), L("War", "開戰", "开战"),
                  L("War begins", "戰爭開始", "战争开始"),
                  L("The American Civil War lasted from 1861 to 1865.", "南北戰爭由 1861 年打到 1865 年。", "南北战争由 1861 年打到 1865 年。"),
                  L("Secession turned a political crisis into war.", "脫離聯邦使政治危機變成戰爭。", "脱离联邦使政治危机变成战争。"),
                  own(tids, {"north": "union", "south": "confederacy", "border": "border", "west": "union"}),
                  [arrow("a1", (-77.44, 37.54), (-77.04, 38.91), m, L("Front", "前線", "前线"), "campaign", 10, {"x": -46, "y": -24})],
                  ["washington", "richmond"], ["abraham-lincoln"]),
            phase("p3", 1863, L("1863", "1863年", "1863年"), L("Gettysburg", "吉提斯堡", "葛底斯堡"),
                  L("Gettysburg and emancipation", "吉提斯堡與解放", "葛底斯堡与解放"),
                  L("Gettysburg in 1863 was a turning-point Union victory. The Emancipation Proclamation declared enslaved people in rebel states free.", "1863 年吉提斯堡是聯邦的轉折勝利。《解放宣言》宣布叛亂州的奴隸自由。", "1863 年葛底斯堡是联邦的转折胜利。《解放宣言》宣布叛乱州的奴隶自由。"),
                  L("The war’s purpose widened from union to emancipation.", "戰爭目標由保住聯邦擴展到解放。", "战争目标由保住联邦扩展到解放。"),
                  own(tids, {"north": "union", "south": "confederacy", "border": "union", "west": "union"}),
                  [], ["washington"], ["abraham-lincoln", "douglass"]),
            phase("p4", 1865, L("1865", "1865年", "1865年"), L("Union win", "聯邦勝利", "联邦胜利"),
                  L("Union victory", "聯邦勝利", "联邦胜利"),
                  L("Union victory preserved the nation. The Thirteenth Amendment abolished slavery.", "聯邦勝利保住國家。第十三條修正案廢除奴隸制度。", "联邦胜利保住国家。第十三修正案废除奴隶制度。"),
                  L("Reconstruction left African Americans facing violence and segregation.", "重建時期非裔美國人仍面對暴力和種族隔離。", "重建时期非裔美国人仍面对暴力和种族隔离。"),
                  own(tids, {"north": "union", "south": "union", "border": "union", "west": "union"}),
                  [], ["washington"], ["abraham-lincoln"]),
        ],
    }


def sim_hk_expand():
    m = MAPS["hong-kong-prd"]
    tids = ["island", "kowloon", "nt", "mainland"]
    return {
        "id": "hk-territorial-expansion",
        "grade": "s2",
        "topicId": "hong-kong-late-19th",
        "section": "colonial-rule",
        "baseMapId": "hong-kong-prd",
        "title": L("Hong Kong territory, 1842–1898", "香港領土，1842–1898 年", "香港领土，1842–1898 年"),
        "subtitle": L("Island, Kowloon and the New Territories.", "香港島、九龍與新界。", "香港岛、九龙与新界。"),
        "schematicDisclaimer": DISCLAIMER,
        "balanceMode": "conquest",
        "homeFactionId": "britain",
        "openingLabel": L("1842", "1842年", "1842年"),
        "factions": [
            faction("qing", "Qing China", "清朝", "清朝", 3),
            faction("britain", "British Hong Kong", "英屬香港", "英属香港", 2),
        ],
        "territories": [
            territory("island", "qing", L("Hong Kong Island", "香港島", "香港岛"), L("Ceded to Britain by the Treaty of Nanking in 1842.", "1842 年《南京條約》割讓給英國。", "1842 年《南京条约》割让给英国。"), capital="victoria", annexed=1842),
            territory("kowloon", "qing", L("Kowloon", "九龍", "九龙"), L("The 1860 convention added Kowloon south of Boundary Street and Stonecutters Island.", "1860 年條約加上界限街以南的九龍和昂船洲。", "1860 年条约加上界限街以南的九龙和昂船洲。"), capital="tsimshatsui", annexed=1860),
            territory("nt", "qing", L("New Territories", "新界", "新界"), L("In 1898 Britain leased the New Territories for 99 years.", "1898 年英國租借新界 99 年。", "1898 年英国租借新界 99 年。"), capital="taipo", annexed=1898),
            territory("mainland", "qing", L("Xin’an shore", "新安沿岸", "新安沿岸"), L("The mainland shore remained Qing territory beyond the leased area.", "租借地以外的大陸沿岸仍屬清朝。", "租借地以外的大陆沿岸仍属清朝。"), capital="nanto"),
        ],
        "capitals": [
            capital("victoria", "britain", "island", 114.155, 22.272, m, L("Victoria", "維多利亞城", "维多利亚城"), L("Colonial city on the northern shore of Hong Kong Island.", "香港島北岸的殖民地城市。", "香港岛北岸的殖民地城市。"), 14, 16),
            capital("tsimshatsui", "britain", "kowloon", 114.172, 22.318, m, L("Kowloon", "九龍", "九龙"), L("Peninsula facing the harbour after 1860.", "1860 年後面向海港的半島。", "1860 年后面向海港的半岛。"), 14, -16),
            capital("taipo", "britain", "nt", 114.12, 22.42, m, L("New Territories", "新界", "新界"), L("Leased hinterland after 1898.", "1898 年後租借的腹地。", "1898 年后租借的腹地。"), 14, -12),
            capital("nanto", "qing", "mainland", 113.63, 22.42, m, L("Mainland", "大陸", "大陆"), L("Qing shore beyond the colony.", "殖民地以外的清朝沿岸。", "殖民地以外的清朝沿岸。"), 14, -12),
        ],
        "phases": [
            phase("p1", 1841, L("before 1842", "1842 年前", "1842 年前"), L("Qing", "清朝", "清朝"),
                  L("Qing coastal islands", "清朝沿岸島嶼", "清朝沿岸岛屿"),
                  L("Before the treaty, Hong Kong Island was part of Qing Xin’an County.", "條約之前，香港島屬清朝新安縣。", "条约之前，香港岛属清朝新安县。"),
                  L("A harbour anchorage later became a colonial claim.", "海港錨地後來成為殖民宣稱。", "海港锚地后来成为殖民宣称。"),
                  own(tids, {"island": "qing", "kowloon": "qing", "nt": "qing", "mainland": "qing"}),
                  [], ["nanto"], ["lin-zexu"]),
            phase("p2", 1842, L("1842", "1842年", "1842年"), L("Island", "香港島", "香港岛"),
                  L("Treaty of Nanking", "《南京條約》", "《南京条约》"),
                  L("After the First Opium War the Treaty of Nanking ceded Hong Kong Island to Britain in 1842.", "第一次鴉片戰爭後，1842 年《南京條約》把香港島割讓給英國。", "第一次鸦片战争后，1842 年《南京条约》把香港岛割让给英国。"),
                  L("The island gave British ships a place to take on supplies.", "島嶼讓英艦有補給之地。", "岛屿让英舰有补给之地。"),
                  own(tids, {"island": "britain", "kowloon": "qing", "nt": "qing", "mainland": "qing"}),
                  [], ["victoria"], ["henry-pottinger"]),
            phase("p3", 1860, L("1860", "1860年", "1860年"), L("Kowloon", "九龍", "九龙"),
                  L("Convention of Peking", "《北京條約》", "《北京条约》"),
                  L("The Convention of Peking added Kowloon south of Boundary Street and Stonecutters Island in 1860.", "1860 年《北京條約》加上界限街以南的九龍和昂船洲。", "1860 年《北京条约》加上界限街以南的九龙和昂船洲。"),
                  L("The opposite shore could still threaten the shipping lanes.", "對岸仍可威脅航道。", "对岸仍可威胁航道。"),
                  own(tids, {"island": "britain", "kowloon": "britain", "nt": "qing", "mainland": "qing"}),
                  [], ["tsimshatsui"], []),
            phase("p4", 1898, L("1898", "1898年", "1898年"), L("Lease", "租借", "租借"),
                  L("New Territories lease", "租借新界", "租借新界"),
                  L("In 1898 Britain leased the New Territories for 99 years.", "1898 年英國租借新界 99 年。", "1898 年英国租借新界 99 年。"),
                  L("The lease sought defensive depth, including hills overlooking the harbour.", "租借是為了防衞縱深，包括俯瞰海港的山地。", "租借是为了防卫纵深，包括俯瞰海港的山地。"),
                  own(tids, {"island": "britain", "kowloon": "britain", "nt": "britain", "mainland": "qing"}),
                  [], ["taipo", "victoria"], []),
        ],
    }


def sim_hk_harbour():
    m = MAPS["hong-kong-prd"]
    tids = ["victoria", "kowloon", "west", "delta"]
    return {
        "id": "hk-victoria-entrepot",
        "grade": "s2",
        "topicId": "hong-kong-late-19th",
        "section": "economy-livelihood",
        "baseMapId": "hong-kong-prd",
        "title": L("Victoria, the harbour and Pearl River trade", "維多利亞城、海港與珠江貿易", "维多利亚城、海港与珠江贸易"),
        "subtitle": L("A free-port entrepôt facing the delta.", "面向三角洲的自由轉口港。", "面向三角洲的自由转口港。"),
        "schematicDisclaimer": DISCLAIMER,
        "balanceMode": "network",
        "homeFactionId": "port",
        "openingLabel": L("Harbour", "海港", "海港"),
        "factions": [
            faction("port", "Hong Kong port", "香港港口", "香港港口", 2),
            faction("delta", "Pearl River", "珠江", "珠江", 1),
            faction("qing", "Qing shore", "清朝沿岸", "清朝沿岸", 3),
        ],
        "territories": [
            territory("victoria", "port", L("Victoria City", "維多利亞城", "维多利亚城"), L("Victoria City grew along the northern shore of Hong Kong Island.", "維多利亞城沿香港島北岸擴展。", "维多利亚城沿香港岛北岸扩展。"), capital="victoria"),
            territory("kowloon", "port", L("Kowloon shore", "九龍海岸", "九龙海岸"), L("Kowloon faced Victoria across the harbour.", "九龍隔海與維多利亞城相望。", "九龙隔海与维多利亚城相望。"), capital="kowloon"),
            territory("west", "delta", L("Western approaches", "西面水道", "西面水道"), L("Small boats used shallow Pearl River channels.", "小船使用珠江淺水河道。", "小船使用珠江浅水河道。"), capital="lantau"),
            territory("delta", "qing", L("Delta shore", "三角洲沿岸", "三角洲沿岸"), L("Goods moved from the Pearl River toward the entrepôt.", "貨物由珠江運向轉口港。", "货物由珠江运向转口港。"), capital="nanto"),
        ],
        "capitals": [
            capital("victoria", "port", "victoria", 114.155, 22.272, m, L("Victoria", "維多利亞城", "维多利亚城"), L("Core of the harbour city and godowns.", "海港城市和貨倉的核心。", "海港城市和货仓的核心。"), 14, 16),
            capital("kowloon", "port", "kowloon", 114.172, 22.318, m, L("Kowloon", "九龍", "九龙"), L("Opposite shore of the entrepôt harbour.", "轉口港的對岸。", "转口港的对岸。"), 14, -16),
            capital("lantau", "delta", "west", 113.92, 22.255, m, L("Western waters", "西面水域", "西面水域"), L("Approaches used by coastal craft.", "沿岸船隻使用的水道。", "沿岸船只使用的水道。"), -18, 14),
            capital("nanto", "qing", "delta", 113.63, 22.42, m, L("Delta", "三角洲", "三角洲"), L("Pearl River hinterland feeding the port.", "供應港口的珠江腹地。", "供应港口的珠江腹地。"), 14, -12),
        ],
        "phases": [
            phase("p1", 1842, L("1840s", "1840 年代", "1840 年代"), L("Free port", "自由港", "自由港"),
                  L("A free-port harbour", "自由港海港", "自由港海港"),
                  L("Hong Kong developed as a free port and an entrepôt.", "香港發展為自由港和轉口港。", "香港发展为自由港和转口港。"),
                  L("Most goods could enter and leave without customs duties.", "大部分貨物進出無須繳交關稅。", "大部分货物进出无须缴交关税。"),
                  own(tids, {"victoria": "port", "kowloon": "qing", "west": "delta", "delta": "qing"}),
                  [], ["victoria"], []),
            phase("p2", 1860, L("1860s", "1860 年代", "1860 年代"), L("Kowloon", "九龍", "九龙"),
                  L("Harbour on both shores", "兩岸海港", "两岸海港"),
                  L("After 1860 Kowloon faced Victoria across the harbour.", "1860 年後九龍隔海與維多利亞城相望。", "1860 年后九龙隔海与维多利亚城相望。"),
                  L("A deep harbour mattered for ocean steamers.", "水深港闊對遠洋輪船很重要。", "水深港阔对远洋轮船很重要。"),
                  own(tids, {"victoria": "port", "kowloon": "port", "west": "delta", "delta": "qing"}),
                  [], ["victoria", "kowloon"], []),
            phase("p3", 1865, L("1860s", "1860 年代", "1860 年代"), L("Delta", "珠江", "珠江"),
                  L("Pearl River feeders", "珠江支線", "珠江支线"),
                  L("Ships carried tea, silk, opium, rice and manufactured goods.", "船隻運送茶葉、絲綢、鴉片、稻米和製成品。", "船只运送茶叶、丝绸、鸦片、稻米和制成品。"),
                  L("Small boats used shallow channels where large steamers risked grounding.", "小船走淺水河道，大型輪船可能擱淺。", "小船走浅水河道，大型轮船可能搁浅。"),
                  own(tids, {"victoria": "port", "kowloon": "port", "west": "delta", "delta": "delta"}),
                  [arrow("a1", (113.63, 22.42), (114.155, 22.272), m, L("Tea, silk", "茶絲", "茶丝"), "trade", 10),
                   arrow("a2", (113.92, 22.255), (114.155, 22.272), m, L("Feeders", "支線", "支线"), "sea", 12)],
                  ["victoria", "nanto"], ["thomas-sutherland"]),
            phase("p4", 1890, L("late 19th c.", "19 世紀末", "19 世纪末"), L("Entrepôt", "轉口", "转口"),
                  L("Regional entrepôt", "區域轉口港", "区域转口港"),
                  L("Godowns stored cargo until a vessel was full or goods were resold.", "貨倉存放貨物，直至滿船或再次出售。", "货仓存放货物，直至满船或再次出售。"),
                  L("Chinese workers, boat people and shopkeepers formed the majority.", "華人工人、艇戶和店主構成人口大多數。", "华人工人、艇户和店主构成人口大多数。"),
                  own(tids, {"victoria": "port", "kowloon": "port", "west": "delta", "delta": "delta"}),
                  [arrow("a3", (114.155, 22.272), (114.40, 22.20), m, L("Ocean", "遠洋", "远洋"), "sea", 14)],
                  ["victoria"], ["paul-chater"]),
        ],
    }


# ---------------------------------------------------------------------------
# Diagrams
# ---------------------------------------------------------------------------

def flow4(did, topic, section, title, subtitle, cards, mode_label=None):
    nodes = []
    edges = []
    ids = []
    for i, card in enumerate(cards):
        nid = card[0]
        ids.append(nid)
        x = 40 + (i % 4) * 230
        y = 70 if i < 4 else 280
        if len(cards) <= 4:
            x = 50 + i * 225
            y = 180
        nodes.append(node(nid, x, y, 200, 96, card[1], card[2], tone=card[3] if len(card) > 3 else "jade"))
        if i:
            edges.append(edge(f"e{i}", ids[i - 1], nid, "right", "left"))
    steps = []
    for i, nid in enumerate(ids):
        vis = ids[: i + 1]
        vis_e = [f"e{j}" for j in range(1, i + 1)]
        steps.append(step(
            f"s{i+1}",
            cards[i][1],
            cards[i][4] if len(cards[i]) > 4 else cards[i][2],
            cards[i][5] if len(cards[i]) > 5 else cards[i][2],
            vis, [nid], vis_e, vis_e[-1:] if vis_e else [],
        ))
    data = diag_base(did, topic, section, title, subtitle)
    data["nodes"] = nodes
    data["edges"] = edges
    data["modes"] = [{"id": "flow", "label": mode_label or L("Steps", "步驟", "步骤"), "steps": steps}]
    return data


def compare2(did, topic, section, title, subtitle, left_title, right_title, left_cards, right_cards):
    nodes = [
        node("lt", 50, 36, 400, 72, left_title, left_title, "seal", "jade"),
        node("rt", 510, 36, 400, 72, right_title, right_title, "seal", "cinnabar"),
    ]
    edges = []
    left_ids = ["lt"]
    right_ids = ["rt"]
    for i, card in enumerate(left_cards):
        nid = card[0]
        left_ids.append(nid)
        nodes.append(node(nid, 70, 140 + i * 120, 360, 96, card[1], card[2], tone="ochre"))
        edges.append(edge(f"el{i}", left_ids[-2], nid))
    for i, card in enumerate(right_cards):
        nid = card[0]
        right_ids.append(nid)
        nodes.append(node(nid, 530, 140 + i * 120, 360, 96, card[1], card[2], tone="cinnabar"))
        edges.append(edge(f"er{i}", right_ids[-2], nid))
    left_edges = [f"el{i}" for i in range(len(left_cards))]
    right_edges = [f"er{i}" for i in range(len(right_cards))]
    data = diag_base(did, topic, section, title, subtitle)
    data["nodes"] = nodes
    data["edges"] = edges
    data["modes"] = [
        {
            "id": "left",
            "label": left_title,
            "steps": [
                step("l1", left_title, left_cards[0][2], left_cards[0][2], left_ids[:2], [left_ids[1]], left_edges[:1], left_edges[:1]),
                step("l2", left_cards[-1][1], left_cards[-1][2], left_cards[-1][2], left_ids, [left_ids[-1]], left_edges, left_edges[-1:]),
            ],
        },
        {
            "id": "right",
            "label": right_title,
            "steps": [
                step("r1", right_title, right_cards[0][2], right_cards[0][2], right_ids[:2], [right_ids[1]], right_edges[:1], right_edges[:1]),
                step("r2", right_cards[-1][1], right_cards[-1][2], right_cards[-1][2], right_ids, [right_ids[-1]], right_edges, right_edges[-1:]),
            ],
        },
        {
            "id": "compare",
            "label": L("Compare", "比較", "比较"),
            "steps": [
                step("c1", L("Both sides", "兩邊", "两边"), L("Read both columns before judging.", "判斷之前先讀兩邊。", "判断之前先读两边。"), L("Comparison needs both cases.", "比較需要兩個個案。", "比较需要两个个案。"),
                     left_ids + right_ids, ["lt", "rt"], left_edges + right_edges, []),
            ],
        },
    ]
    return data


def separation_diagram():
    data = diag_base(
        "us-separation-of-powers",
        "united-states",
        "american-revolution",
        L("US separation of powers", "美國權力分立", "美国权力分立"),
        L("Three branches, then the checks between them.", "先看三個部門，再看部門之間的制衡。", "先看三个部门，再看部门之间的制衡。"),
    )
    data["nodes"] = [
        node("c0", 330, 36, 300, 78, L("Constitution", "憲法", "宪法"), L("The Constitution of 1787 created a federal republic.", "1787 年憲法建立聯邦共和。", "1787 年宪法建立联邦共和。"), "seal", "ink"),
        node("leg", 40, 200, 260, 110, L("Congress", "國會", "国会"), L("Congress makes federal law.", "國會制定聯邦法律。", "国会制定联邦法律。"), tone="jade"),
        node("exe", 350, 200, 260, 110, L("President", "總統", "总统"), L("The president executes the law.", "總統執行法律。", "总统执行法律。"), tone="ochre"),
        node("jud", 660, 200, 260, 110, L("Courts", "法院", "法院"), L("Courts judge disputes under the Constitution.", "法院按憲法裁決爭議。", "法院按宪法裁决争议。"), tone="cinnabar"),
        node("veto", 40, 390, 280, 110, L("Veto", "否決", "否决"), L("The president may veto a bill passed by Congress.", "總統可以否決國會通過的法案。", "总统可以否决国会通过的法案。"), tone="ochre"),
        node("over", 340, 390, 280, 110, L("Override", "推翻否決", "推翻否决"), L("Each chamber can override a veto by a two-thirds vote.", "兩院各以三分之二票可推翻否決。", "两院各以三分之二票可推翻否决。"), tone="jade"),
        node("review", 640, 390, 280, 110, L("Court review", "法院審查", "法院审查"), L("A court hearing a suitable case may find a law unconstitutional.", "法院審理合適案件時可判法例違憲。", "法院审理合适案件时可判法例违宪。"), tone="cinnabar"),
    ]
    data["edges"] = [
        edge("b1", "c0", "leg"),
        edge("b2", "c0", "exe"),
        edge("b3", "c0", "jud"),
        edge("k1", "leg", "veto"),
        edge("k2", "veto", "over"),
        edge("k3", "over", "review"),
    ]
    data["modes"] = [
        {
            "id": "branches",
            "label": L("Branches", "部門", "部门"),
            "steps": [
                step("b1", L("Frame", "框架", "框架"), L("The 1787 Constitution organised a federal republic.", "1787 年憲法組織了聯邦共和。", "1787 年宪法组织了联邦共和。"), L("Power is divided, not held by one office.", "權力分開，不由一個職位獨掌。", "权力分开，不由一个职位独掌。"), ["c0"], ["c0"]),
                step("b2", L("Congress", "國會", "国会"), L("Congress makes federal law.", "國會制定聯邦法律。", "国会制定联邦法律。"), L("Law-making is the legislative branch.", "立法屬於立法部門。", "立法属于立法部门。"), ["c0", "leg"], ["leg"], ["b1"], ["b1"]),
                step("b3", L("President", "總統", "总统"), L("The president executes the law.", "總統執行法律。", "总统执行法律。"), L("Execution is separate from making law.", "執法與立法分開。", "执法与立法分开。"), ["c0", "leg", "exe"], ["exe"], ["b1", "b2"], ["b2"]),
                step("b4", L("Courts", "法院", "法院"), L("Courts judge disputes; Montesquieu’s idea appeared in this frame.", "法院裁決爭議；孟德斯鳩的思想出現在這個框架中。", "法院裁决争议；孟德斯鸠的思想出现在这个框架中。"), L("Three branches share the federal government.", "三個部門共同構成聯邦政府。", "三个部门共同构成联邦政府。"), ["c0", "leg", "exe", "jud"], ["jud"], ["b1", "b2", "b3"], ["b3"]),
            ],
        },
        {
            "id": "checks",
            "label": L("Checks", "制衡", "制衡"),
            "steps": [
                step("k1", L("Veto", "否決", "否决"), L("A president may veto a bill, so Congress does not rule alone.", "總統可以否決法案，國會不能獨斷。", "总统可以否决法案，国会不能独断。"), L("The veto limits the legislature.", "否決權限制立法部門。", "否决权限制立法部门。"), ["leg", "exe", "veto"], ["veto"], ["k1"], ["k1"]),
                step("k2", L("Override", "推翻否決", "推翻否决"), L("A two-thirds vote in each chamber can override the veto.", "兩院各以三分之二票可以推翻否決。", "两院各以三分之二票可以推翻否决。"), L("Congress can still check the president.", "國會仍可制衡總統。", "国会仍可制衡总统。"), ["leg", "exe", "veto", "over"], ["over"], ["k1", "k2"], ["k2"]),
                step("k3", L("Review", "審查", "审查"), L("A court hearing a suitable case may find the law unconstitutional.", "法院審理合適案件時可判法例違憲。", "法院审理合适案件时可判法例违宪。"), L("Separation without checks is incomplete.", "只有分立而沒有制衡並不完整。", "只有分立而没有制衡并不完整。"), ["leg", "exe", "jud", "veto", "over", "review"], ["review"], ["k1", "k2", "k3"], ["k3"]),
            ],
        },
    ]
    return data


def build_diagrams():
    write_diag(compare2(
        "medieval-renaissance-worldview", "rise-of-modern-europe", "renaissance",
        L("Medieval and Renaissance worldviews", "中古與文藝復興世界觀", "中古与文艺复兴世界观"),
        L("God-centred habits and a new human-centred study.", "神本習慣與新的人本研究。", "神本习惯与新的人本研究。"),
        L("Medieval", "中古", "中古"), L("Renaissance", "文藝復興", "文艺复兴"),
        [
            ("m1", L("Church authority", "教會權威", "教会权威"), L("Learning often served heaven and the Church.", "學問往往服務天堂和教會。", "学问往往服务天堂和教会。")),
            ("m2", L("Manuscripts", "抄本", "抄本"), L("Books were copied slowly in monasteries.", "書籍在修道院慢慢抄寫。", "书籍在修道院慢慢抄写。")),
            ("m3", L("Ranked society", "等級社會", "等级社会"), L("Birth and estate shaped a person’s place.", "出身和等級決定人的位置。", "出身和等级决定人的位置。")),
        ],
        [
            ("r1", L("Humanism", "人文主義", "人文主义"), L("Scholars recovered Greek and Roman texts.", "學者重新發現希臘羅馬文獻。", "学者重新发现希腊罗马文献。")),
            ("r2", L("Print", "印刷", "印刷"), L("Movable type spread books beyond monasteries.", "活字印刷使書籍傳播超出修道院。", "活字印刷使书籍传播超出修道院。")),
            ("r3", L("This world", "現世", "现世"), L("Human talent, education and earthly life gained new value.", "人的才能、教育和現世生活得到新重視。", "人的才能、教育和现世生活得到新重视。")),
        ],
    ))
    write_diag(flow4(
        "catholic-protestant-split", "rise-of-modern-europe", "reformation",
        L("Catholic Church and Protestant split", "天主教會與基督新教分裂", "天主教会与基督新教分裂"),
        L("From indulgence protest to Trent.", "由贖罪券抗議到特倫托。", "由赎罪券抗议到特伦托。"),
        [
            ("c1", L("One Church", "單一教會", "单一教会"), L("Western Christians belonged to the Roman Catholic Church.", "西方基督徒屬於羅馬天主教會。", "西方基督徒属于罗马天主教会。"), "jade",
             L("Unity under the pope was the starting point.", "起點是教宗之下的合一。", "起点是教宗之下的合一。"),
             L("Name the shared Church before the split.", "分裂之前先指出共同的教會。", "分裂之前先指出共同的教会。")),
            ("c2", L("Luther 1517", "路德 1517", "路德 1517"), L("Luther protested indulgences at Wittenberg.", "路德在威登堡抗議贖罪券。", "路德在维滕贝格抗议赎罪券。"), "cinnabar",
             L("He taught faith and Scripture, not payments.", "他教導信心和聖經，而不是付款。", "他教导信心和圣经，而不是付款。"),
             L("A local protest opened a European split.", "地方抗議打開歐洲分裂。", "地方抗议打开欧洲分裂。")),
            ("c3", L("Protestants", "基督新教", "基督新教"), L("Reform spread to German, Swiss and northern churches.", "改革傳到德意志、瑞士和北方教會。", "改革传到德意志、瑞士和北方教会。"), "ochre",
             L("Calvin’s Geneva was another Protestant tradition.", "卡爾文的日內瓦是另一基督新教傳統。", "加尔文的日内瓦是另一基督新教传统。"),
             L("Protestant is not one single church.", "基督新教不是單一教會。", "基督新教不是单一教会。")),
            ("c4", L("Trent", "特倫托", "特伦托"), L("The Council of Trent answered with Catholic reform.", "特倫托會議以天主教改革回應。", "特伦托会议以天主教改革回应。"), "ink",
             L("Trent reaffirmed teachings and priest training.", "特倫托重申教義和神父訓練。", "特伦托重申教义和神父训练。"),
             L("Counter-Reformation was reform, not only repression.", "反宗教改革是改革，不只是鎮壓。", "反宗教改革是改革，不只是镇压。")),
        ],
    ))
    write_diag(flow4(
        "scientific-revolution-method", "rise-of-modern-europe", "science-enlightenment",
        L("Scientific method and heliocentrism", "科學方法與日心說", "科学方法与日心说"),
        L("Observation, mathematics and a sun-centred system.", "觀察、數學與以太陽為中心的體系。", "观察、数学与以太阳为中心的体系。"),
        [
            ("s1", L("Old books", "古代典籍", "古代典籍"), L("Ancient books long held authority in explaining nature.", "古代典籍長期在解釋自然上擁有權威。", "古代典籍长期在解释自然上拥有权威。"), "ink",
             L("Start from inherited authority.", "從承襲的權威開始。", "从承袭的权威开始。"),
             L("Science later placed experiment beside books.", "科學後來把實驗放在典籍旁邊。", "科学后来把实验放在典籍旁边。")),
            ("s2", L("Copernicus", "哥白尼", "哥白尼"), L("Copernicus proposed a sun-centred system.", "哥白尼提出以太陽為中心的體系。", "哥白尼提出以太阳为中心的体系。"), "ochre",
             L("A model is a claim that needs evidence.", "模型是需要證據的主張。", "模型是需要证据的主张。"),
             L("Heliocentrism challenged Earth-centred teaching.", "日心說挑戰地心教導。", "日心说挑战地心教导。")),
            ("s3", L("Galileo", "伽利略", "伽利略"), L("Galileo used observation and a telescope.", "伽利略運用觀察和望遠鏡。", "伽利略运用观察和望远镜。"), "jade",
             L("Jupiter’s moons showed not every body circled Earth.", "木星的衞星顯示並非所有天體都繞地球。", "木星的卫星显示并非所有天体都绕地球。"),
             L("Observation can eliminate one explanation.", "觀察可以排除一種解釋。", "观察可以排除一种解释。")),
            ("s4", L("Newton", "牛頓", "牛顿"), L("Newton described motion and gravity in mathematical laws.", "牛頓以數學定律描述運動和引力。", "牛顿以数学定律描述运动和引力。"), "cinnabar",
             L("Measurement gained authority beside ancient books.", "測量在古代典籍之外取得權威。", "测量在古代典籍之外取得权威。"),
             L("The Scientific Revolution changed how nature was explained.", "科學革命改變解釋自然的方法。", "科学革命改变解释自然的方法。")),
        ],
    ))
    write_diag(flow4(
        "enlightenment-thinkers", "rise-of-modern-europe", "science-enlightenment",
        L("Locke, Montesquieu, Rousseau, Voltaire", "洛克、孟德斯鳩、盧騷、伏爾泰", "洛克、孟德斯鸠、卢梭、伏尔泰"),
        L("Enlightenment ideas about government and society.", "啟蒙運動關於政府和社會的思想。", "启蒙运动关于政府和社会的思想。"),
        [
            ("e1", L("Locke", "洛克", "洛克"), L("Locke argued that government needs consent and should protect property.", "洛克主張政府需要同意，並應保障財產。", "洛克主张政府需要同意，并应保障财产。"), "jade",
             L("Ask who authorised a tax.", "追問誰授權徵稅。", "追问谁授权征税。"),
             L("Consent became a language of reform.", "同意成為改革的語言。", "同意成为改革的语言。")),
            ("e2", L("Montesquieu", "孟德斯鳩", "孟德斯鸠"), L("Montesquieu discussed separation of powers.", "孟德斯鳩討論權力分立。", "孟德斯鸠讨论权力分立。"), "ochre",
             L("Law, enforcement and judgment should not sit in one hand.", "立法、執法和裁判不應集中於一手。", "立法、执法和裁判不应集中于一手。"),
             L("Checks limit abuse of office.", "制衡限制濫用職權。", "制衡限制滥用职权。")),
            ("e3", L("Rousseau", "盧騷", "卢梭"), L("Rousseau wrote about the general will.", "盧騷論述公意。", "卢梭论述公意。"), "cinnabar",
             L("The general will is not the same as one ruler’s wish.", "公意不同於一位統治者的意願。", "公意不同于一位统治者的意愿。"),
             L("Political community needs a shared public claim.", "政治共同體需要共同的公共主張。", "政治共同体需要共同的公共主张。")),
            ("e4", L("Voltaire", "伏爾泰", "伏尔泰"), L("Voltaire criticised intolerance.", "伏爾泰批評不寬容。", "伏尔泰批评不宽容。"), "ink",
             L("Criticism of church and state spread in print.", "對教會和國家的批評經印刷傳播。", "对教会和国家的批评经印刷传播。"),
             L("These ideas did not immediately create democracy.", "這些思想沒有立刻造成民主。", "这些思想没有立刻造成民主。")),
        ],
    ))
    write_diag(flow4(
        "industrial-revolution-shift", "rise-of-modern-europe", "industrial",
        L("Industrial Revolution: causes and impacts", "工業革命：原因與影響", "工业革命：原因与影响"),
        L("From cottage work to factories and towns.", "由家庭作坊到工廠和城鎮。", "由家庭作坊到工厂和城镇。"),
        [
            ("i1", L("Causes", "原因", "原因"), L("Coal, iron and capital in Britain supported new machines.", "英國的煤、鐵和資本支持新機器。", "英国的煤、铁和资本支持新机器。"), "ochre",
             L("Start with resources and demand.", "從資源和需求開始。", "从资源和需求开始。"),
             L("Industry needed fuel, metal and markets.", "工業需要燃料、金屬和市場。", "工业需要燃料、金属和市场。")),
            ("i2", L("Steam", "蒸汽", "蒸汽"), L("Steam engines and textile machines raised output.", "蒸汽機和紡織機器提高產量。", "蒸汽机和纺织机器提高产量。"), "jade",
             L("Watt improved steam power for factories.", "瓦特改良工廠用的蒸汽動力。", "瓦特改良工厂用的蒸汽动力。"),
             L("Machines changed the place of work.", "機器改變工作地點。", "机器改变工作地点。")),
            ("i3", L("Factory", "工廠", "工厂"), L("Production moved from cottages into factories.", "生產從家庭作坊移到工廠。", "生产从家庭作坊移到工厂。"), "cinnabar",
             L("Towns such as Manchester grew quickly.", "曼徹斯特等城鎮迅速擴張。", "曼彻斯特等城镇迅速扩张。"),
             L("Workers left the countryside.", "工人離開農村。", "工人离开农村。")),
            ("i4", L("Impacts", "影響", "影响"), L("Canals and railways carried goods; social costs followed.", "運河和鐵路運送貨物；社會代價隨之而來。", "运河和铁路运送货物；社会代价随之而来。"), "ink",
             L("Wealth and hardship grew together.", "財富與困苦同時增加。", "财富与困苦同时增加。"),
             L("Judge industry by output and by workers’ lives.", "要以產量和工人生活判斷工業。", "要以产量和工人生活判断工业。")),
        ],
    ))
    write_diag(flow4(
        "french-revolution-estates", "rise-of-modern-europe", "french-revolution",
        L("French Revolution to Napoleonic Code", "法國大革命到拿破崙法典", "法国大革命到拿破仑法典"),
        L("Three estates, republic and later empire.", "三個等級、共和與後來的帝國。", "三个等级、共和与后来的帝国。"),
        [
            ("f1", L("Three Estates", "三個等級", "三个等级"), L("Clergy and nobles held privileges; the Third Estate paid most taxes.", "教士和貴族享有特權；第三等級負擔大部分稅項。", "教士和贵族享有特权；第三等级负担大部分税项。"), "ink",
             L("1789 France faced debt and food shortage.", "1789 年法國面對債務和糧食短缺。", "1789 年法国面对债务和粮食短缺。"),
             L("Inequality was a political fact, not only a social one.", "不平等是政治事實，不只是社會現象。", "不平等是政治事实，不只是社会现象。")),
            ("f2", L("1789", "1789年", "1789年"), L("Estates-General, Tennis Court Oath and the Bastille.", "三級會議、網球場宣誓和巴士底監獄。", "三级会议、网球场宣誓和巴士底狱。"), "cinnabar",
             L("The Declaration of the Rights of Man proclaimed liberty.", "《人權宣言》宣布自由。", "《人权宣言》宣布自由。"),
             L("Revolution began as a crisis of the old order.", "革命始於舊制度危機。", "革命始于旧制度危机。")),
            ("f3", L("Republic", "共和", "共和"), L("The monarchy fell; Louis XVI was executed in 1793.", "君主制倒台；路易十六在 1793 年被處死。", "君主制倒台；路易十六在 1793 年被处死。"), "ochre",
             L("The Terror followed the fall of the king.", "國王倒台後出現恐怖統治。", "国王倒台后出现恐怖统治。"),
             L("Rights language and violence arrived together.", "權利語言與暴力同時出現。", "权利语言与暴力同时出现。")),
            ("f4", L("Napoleon", "拿破崙", "拿破仑"), L("Napoleon became emperor in 1804; the Code spread legal reform.", "拿破崙 1804 年稱帝；法典傳播法律改革。", "拿破仑 1804 年称帝；法典传播法律改革。"), "jade",
             L("Defeat came at Waterloo in 1815.", "1815 年敗於滑鐵盧。", "1815 年败于滑铁卢。"),
             L("Ideas of rights and nation outlasted the wars.", "權利和民族思想在戰爭之後仍然存在。", "权利和民族思想在战争之后仍然存在。")),
        ],
    ))
    write_diag(compare2(
        "mughal-ottoman-governance", "rise-of-modern-europe", "asian-empires",
        L("Mughal and Ottoman governance", "蒙兀兒與鄂圖曼管治", "莫卧儿与奥斯曼管治"),
        L("Two Asian empires while Europe rose.", "歐洲興起之際的兩個亞洲帝國。", "欧洲兴起之际的两个亚洲帝国。"),
        L("Mughal India", "蒙兀兒印度", "莫卧儿印度"), L("Ottoman Empire", "鄂圖曼帝國", "奥斯曼帝国"),
        [
            ("g1", L("Akbar", "阿克巴", "阿克巴"), L("Akbar expanded the state and used religious accommodation.", "阿克巴擴張國家，並採取宗教包容政策。", "阿克巴扩张国家，并采取宗教包容政策。")),
            ("g2", L("North India", "北印度", "北印度"), L("The Mughal Empire ruled much of northern India.", "蒙兀兒帝國統治印度北部大部分地區。", "莫卧儿帝国统治印度北部大部分地区。")),
            ("g3", L("Taj Mahal", "泰姬陵", "泰姬陵"), L("Later emperors built monuments such as the Taj Mahal at Agra.", "後來的皇帝興建阿格拉泰姬陵等建築。", "后来的皇帝兴建阿格拉泰姬陵等建筑。")),
        ],
        [
            ("o1", L("1453", "1453年", "1453年"), L("The Ottomans took Constantinople in 1453.", "鄂圖曼在 1453 年攻取君士坦丁堡。", "奥斯曼在 1453 年攻取君士坦丁堡。")),
            ("o2", L("Many lands", "廣闊土地", "广阔土地"), L("They controlled Anatolia, the Balkans, the Middle East and North Africa.", "他們控制安納托利亞、巴爾幹、中東和北非。", "他们控制安纳托利亚、巴尔干、中东和北非。")),
            ("o3", L("Suleiman", "蘇萊曼", "苏莱曼"), L("Suleiman I ruled a multi-religious empire at its 16th-century height.", "蘇萊曼一世在 16 世紀鼎盛時期統治宗教多元的帝國。", "苏莱曼一世在 16 世纪鼎盛时期统治宗教多元的帝国。")),
        ],
    ))
    write_diag(flow4(
        "expansion-motives-enablers", "european-colonial-expansion", "reasons",
        L("Motives and enablers of expansion", "擴張的動機與條件", "扩张的动机与条件"),
        L("Gold, God, glory and navigation.", "黃金、宗教、榮譽與航海。", "黄金、宗教、荣誉与航海。"),
        [
            ("x1", L("Gold", "黃金", "黄金"), L("Portugal and Spain wanted gold, spices and new routes.", "葡萄牙和西班牙尋求黃金、香料和新航路。", "葡萄牙和西班牙寻求黄金、香料和新航路。"), "ochre",
             L("Profit was a stated motive.", "利潤是公開的動機。", "利润是公开的动机。"),
             L("Ask who expected to gain.", "要問誰預期得益。", "要问谁预期得益。")),
            ("x2", L("God", "宗教", "宗教"), L("They also sought Christian allies against Muslim powers.", "他們也尋求對抗穆斯林勢力的基督徒盟友。", "他们也寻求对抗穆斯林势力的基督徒盟友。"), "jade",
             L("Faith and strategy mixed.", "信仰與戰略混合。", "信仰与战略混合。"),
             L("Mission language travelled with ships.", "傳教語言隨船同行。", "传教语言随船同行。")),
            ("x3", L("Glory", "榮譽", "荣誉"), L("Crowns treated distant claims as royal honour.", "王室把遠方宣稱視為王室榮譽。", "王室把远方宣称视为王室荣誉。"), "cinnabar",
             L("Glory justified risk and conquest.", "榮譽為冒險和征服辯護。", "荣誉为冒险和征服辩护。"),
             L("National pride later joined this motive.", "民族自豪後來加入這個動機。", "民族自豪后来加入这个动机。")),
            ("x4", L("Navigation", "航海", "航海"), L("Better ships, compasses and maps made longer voyages possible.", "較好的船隻、指南針和地圖使更長航程成為可能。", "较好的船只、指南针和地图使更长航程成为可能。"), "ink",
             L("Motives needed tools.", "動機需要工具。", "动机需要工具。"),
             L("Technology enabled expansion; it did not excuse invasion.", "技術使擴張成為可能，但不能為入侵開脫。", "技术使扩张成为可能，但不能为入侵开脱。")),
        ],
    ))
    write_diag(flow4(
        "mercantilism-extraction-cycle", "european-colonial-expansion", "policy-impact",
        L("Mercantilism and extraction", "重商主義與資源抽取", "重商主义与资源抽取"),
        L("Colonies as sources of goods and markets.", "殖民地作為貨物來源和市場。", "殖民地作为货物来源和市场。"),
        [
            ("k1", L("Claim", "宣稱", "宣称"), L("European states claimed colonies as national assets.", "歐洲國家把殖民地宣稱爲國家資產。", "欧洲国家把殖民地宣称为国家资产。"), "cinnabar",
             L("A claim on a map served the home state.", "地圖上的宣稱服務宗主國。", "地图上的宣称服务宗主国。"),
             L("Start with who claimed the land.", "先問誰宣稱擁有土地。", "先问谁宣称拥有土地。")),
            ("k2", L("Extract", "抽取", "抽取"), L("Colonies supplied raw materials and plantation goods.", "殖民地供應原料和種植園貨物。", "殖民地供应原料和种植园货物。"), "ochre",
             L("Labour was often forced.", "勞動往往是強迫的。", "劳动往往是强迫的。"),
             L("Ask whose labour produced the goods.", "要問誰的勞動生產貨物。", "要问谁的劳动生产货物。")),
            ("k3", L("Ship", "運送", "运送"), L("Goods moved to European markets under imperial rules.", "貨物在帝國規則下運往歐洲市場。", "货物在帝国规则下运往欧洲市场。"), "jade",
             L("Mercantilism sought a favourable balance for the home country.", "重商主義追求宗主國的有利差額。", "重商主义追求宗主国的有利差额。"),
             L("Trade rules favoured the empire.", "貿易規則偏袒帝國。", "贸易规则偏袒帝国。")),
            ("k4", L("Return", "回流", "回流"), L("Manufactures and control flowed back to the colony.", "製成品和控制權回流殖民地。", "制成品和控制权回流殖民地。"), "ink",
             L("The cycle ranked peoples unequally.", "這個循環把人民分成不平等等級。", "这个循环把人民分成不平等等级。"),
             L("Ports and railways served imperial needs.", "港口和鐵路服務帝國需要。", "港口和铁路服务帝国需要。")),
        ],
    ))
    write_diag(compare2(
        "qing-tokugawa-meiji-responses", "european-colonial-expansion", "east-asia",
        L("China and Japan face expansion", "中國與日本面對擴張", "中国与日本面对扩张"),
        L("Qing limits and Japanese seclusion then Meiji change.", "清朝限制，以及日本鎖國再到明治轉變。", "清朝限制，以及日本锁国再到明治转变。"),
        L("Qing China", "清朝中國", "清朝中国"), L("Japan", "日本", "日本"),
        [
            ("q1", L("Canton trade", "廣州貿易", "广州贸易"), L("Western maritime trade was long concentrated at Canton.", "西方海上貿易長期集中於廣州。", "西方海上贸易长期集中于广州。")),
            ("q2", L("Macau", "澳門", "澳门"), L("Portuguese Macau became a trading and missionary base.", "葡萄牙人的澳門成為貿易和傳教基地。", "葡萄牙人的澳门成为贸易和传教基地。")),
            ("q3", L("Treaties", "條約", "条约"), L("After the Opium Wars, unequal treaties opened treaty ports.", "鴉片戰爭後，不平等條約開放通商口岸。", "鸦片战争后，不平等条约开放通商口岸。")),
        ],
        [
            ("j1", L("Sakoku", "鎖國", "锁国"), L("Tokugawa Japan limited most foreign contact.", "德川日本限制大部分對外接觸。", "德川日本限制大部分对外接触。")),
            ("j2", L("Dejima", "出島", "出岛"), L("Dutch trade was confined to Dejima at Nagasaki.", "荷蘭貿易限於長崎出島。", "荷兰贸易限于长崎出岛。")),
            ("j3", L("Meiji", "明治", "明治"), L("After 1850s treaties, Meiji Japan modernised rapidly.", "1850 年代條約之後，明治日本迅速現代化。", "1850 年代条约之后，明治日本迅速现代化。")),
        ],
    ))
    write_diag(flow4(
        "road-to-independence", "united-states", "american-revolution",
        L("Road to independence, 1776", "通往 1776 年獨立之路", "通往 1776 年独立之路"),
        L("Taxes, representation and the Declaration.", "稅項、代表權與《獨立宣言》。", "税项、代表权与《独立宣言》。"),
        [
            ("a1", L("Assemblies", "議會", "议会"), L("Thirteen colonies developed assemblies and self-government.", "十三殖民地發展出議會和自治。", "十三殖民地发展出议会和自治。"), "jade",
             L("Self-government was already a habit.", "自治已是習慣。", "自治已是习惯。"),
             L("Start before the new taxes.", "從新稅之前開始。", "从新税之前开始。")),
            ("a2", L("Taxes", "徵稅", "征税"), L("After the Seven Years’ War, Britain tried to tax the colonies.", "七年戰爭後，英國試圖向殖民地徵稅。", "七年战争后，英国试图向殖民地征税。"), "ochre",
             L("War costs drove imperial taxation.", "戰爭費用推動帝國徵稅。", "战争费用推动帝国征税。"),
             L("Tax without a colonial vote caused protest.", "沒有殖民地投票的稅項引起抗議。", "没有殖民地投票的税项引起抗议。")),
            ("a3", L("No taxation", "不納稅", "不纳税"), L("Colonists protested no taxation without representation.", "殖民者抗議無代表，不納稅。", "殖民者抗议无代表，不纳税。"), "cinnabar",
             L("The slogan joined money and political rights.", "口號把金錢與政治權利連在一起。", "口号把金钱与政治权利连在一起。"),
             L("Representation was the core claim.", "代表權是核心主張。", "代表权是核心主张。")),
            ("a4", L("1776", "1776年", "1776年"), L("On 4 July 1776 Congress adopted the Declaration of Independence.", "1776 年 7 月 4 日大陸會議通過《獨立宣言》。", "1776 年 7 月 4 日大陆会议通过《独立宣言》。"), "ink",
             L("War had begun in 1775.", "戰爭已在 1775 年開始。", "战争已在 1775 年开始。"),
             L("The Declaration stated a case; victory came later.", "宣言提出理由；勝利在後來。", "宣言提出理由；胜利在后来。")),
        ],
    ))
    write_diag(separation_diagram())
    write_diag(flow4(
        "sectionalism-emancipation", "united-states", "civil-war",
        L("Sectionalism and emancipation", "地方分裂與解放", "地方分裂与解放"),
        L("North, South, war and the limits of freedom.", "北方、南方、戰爭與自由的限度。", "北方、南方、战争与自由的限度。"),
        [
            ("n1", L("North", "北方", "北方"), L("The industrial North disagreed with the plantation South.", "工業北方與種植園南方意見分歧。", "工业北方与种植园南方意见分歧。"), "jade",
             L("Economy and slavery divided the sections.", "經濟和奴隸制度分裂南北。", "经济和奴隶制度分裂南北。"),
             L("Name the two economies first.", "先指出兩種經濟。", "先指出两种经济。")),
            ("n2", L("Slavery", "奴隸制", "奴隶制"), L("Western territories raised the future of slavery.", "西部領地引出奴隸制度的前途。", "西部领地引出奴隶制度的前途。"), "ochre",
             L("The quarrel was national, not only Southern.", "爭執是全國性的，不只是南方事務。", "争执是全国性的，不只是南方事务。"),
             L("Territory carried the slavery question west.", "領地問題把奴隸制爭議帶向西方。", "领地问题把奴隶制争议带向西方。")),
            ("n3", L("1863", "1863年", "1863年"), L("The Emancipation Proclamation declared enslaved people in rebel states free.", "《解放宣言》宣布叛亂州的奴隸自由。", "《解放宣言》宣布叛乱州的奴隶自由。"), "cinnabar",
             L("Gettysburg was a turning-point Union victory.", "吉提斯堡是聯邦的轉折勝利。", "葛底斯堡是联邦的转折胜利。"),
             L("War aims widened to emancipation.", "戰爭目標擴展到解放。", "战争目标扩展到解放。")),
            ("n4", L("Amendment", "修正案", "修正案"), L("The Thirteenth Amendment abolished slavery.", "第十三條修正案廢除奴隸制度。", "第十三修正案废除奴隶制度。"), "ink",
             L("Reconstruction still left violence and segregation.", "重建時期仍有暴力和種族隔離。", "重建时期仍有暴力和种族隔离。"),
             L("Abolition did not complete equal citizenship.", "廢奴沒有完成平等公民身分。", "废奴没有完成平等公民身份。")),
        ],
    ))
    write_diag(flow4(
        "chinese-labourers-railroad", "united-states", "chinese-labourers",
        L("Chinese labourers and the railroad", "華工與鐵路", "华工与铁路"),
        L("Gold rush, Sierra work, Chinatowns and exclusion.", "淘金熱、內華達工程、唐人街與排華。", "淘金热、内华达工程、唐人街与排华。"),
        [
            ("l1", L("1849", "1849年", "1849年"), L("From the California gold rush, Chinese migrants crossed the Pacific.", "加州淘金熱起，華人移民橫渡太平洋。", "加州淘金热起，华人移民横渡太平洋。"), "ochre",
             L("Migration began with gold, not only railways.", "移民始於黃金，不只是鐵路。", "移民始于黄金，不只是铁路。"),
             L("Start with 1849.", "從 1849 年開始。", "从 1849 年开始。")),
            ("l2", L("Railroad", "鐵路", "铁路"), L("Many Chinese labourers built the Central Pacific through the Sierra Nevada.", "許多華工修建穿越內華達山脈的中央太平洋鐵路。", "许多华工修建穿越内华达山脉的中央太平洋铁路。"), "jade",
             L("The work was dangerous mountain construction.", "那是危險的山地工程。", "那是危险的山地工程。"),
             L("Official ceremony pictures often left them out.", "官方典禮照片常常省略他們。", "官方典礼照片常常省略他们。")),
            ("l3", L("Chinatowns", "唐人街", "唐人街"), L("They formed Chinatowns, clan associations and shops, and sent money home.", "他們形成唐人街、宗親組織和店舖，並寄錢回家。", "他们形成唐人街、宗亲组织和店铺，并寄钱回家。"), "cinnabar",
             L("Community grew beside labour.", "社群在勞動旁邊成長。", "社群在劳动旁边成长。"),
             L("Migrants built institutions, not only tracks.", "移民建立機構，不只是路軌。", "移民建立机构，不只是路轨。")),
            ("l4", L("1882", "1882年", "1882年"), L("The Chinese Exclusion Act of 1882 banned most Chinese labour immigration.", "1882 年《排華法案》禁止大部分華工入境。", "1882 年《排华法案》禁止大部分华工入境。"), "ink",
             L("Racist violence and legal discrimination followed.", "種族暴力和法律歧視隨之而來。", "种族暴力和法律歧视随之而来。"),
             L("Liberty for some arrived with exclusion for others.", "一些人的自由與另一些人的被排斥同時出現。", "一些人的自由与另一些人的被排斥同时出现。")),
        ],
    ))
    write_diag(flow4(
        "hk-colonial-governance", "hong-kong-late-19th", "colonial-rule",
        L("Governor, ExecCo and LegCo", "總督、議政局與定例局", "总督、议政局与定例局"),
        L("Early British colonial government in Hong Kong.", "香港早期英國殖民政府。", "香港早期英国殖民政府。"),
        [
            ("h1", L("Governor", "總督", "总督"), L("The governor headed colonial government.", "總督領導殖民政府。", "总督领导殖民政府。"), "cinnabar",
             L("Start with the governor’s office.", "從總督職位開始。", "从总督职位开始。"),
             L("Executive power sat with the governor.", "行政權在總督。", "行政权在总督。")),
            ("h2", L("ExecCo", "議政局", "议政局"), L("The Executive Council advised the governor.", "議政局向總督提供意見。", "议政局向总督提供意见。"), "jade",
             L("Advice was not the same as elected control.", "提供意見不同於民選控制。", "提供意见不同于民选控制。"),
             L("Name the advisory council.", "指出諮詢機構。", "指出咨询机构。")),
            ("h3", L("LegCo", "定例局", "定例局"), L("The Legislative Council made laws.", "定例局立法。", "定例局立法。"), "ochre",
             L("In the 19th century officials and appointed unofficials dominated.", "19 世紀由官員和委任非官守議員主導。", "19 世纪由官员和委任非官守议员主导。"),
             L("Law-making was not popular election.", "立法並非普選。", "立法并非普选。")),
            ("h4", L("Chinese majority", "華人多數", "华人多数"), L("The Chinese majority had little formal political power.", "華人佔大多數，卻缺少正式政治權力。", "华人占大多数，却缺少正式政治权力。"), "ink",
             L("Chinese merchants still mattered to the economy.", "華商對經濟仍然重要。", "华商对经济仍然重要。"),
             L("Economic weight was not the same as political power.", "經濟分量不同於政治權力。", "经济分量不同于政治权力。")),
        ],
    ))
    write_diag(flow4(
        "hk-entrepot-mechanics", "hong-kong-late-19th", "economy-livelihood",
        L("Free port and entrepôt mechanics", "自由港與轉口運作", "自由港与转口运作"),
        L("Compradors, godowns and shipping.", "買辦、貨倉與航運。", "买办、货仓与航运。"),
        [
            ("t1", L("Free port", "自由港", "自由港"), L("Most goods entered and left without customs duties.", "大部分貨物進出無須繳交關稅。", "大部分货物进出无须缴交关税。"), "jade",
             L("Duty-free rules attracted merchants.", "免稅規則吸引商人。", "免税规则吸引商人。"),
             L("Free port is a customs rule.", "自由港是關稅規則。", "自由港是关税规则。")),
            ("t2", L("Comprador", "買辦", "买办"), L("A comprador introduced merchants and helped settle accounts.", "買辦介紹商人並協助結帳。", "买办介绍商人并协助结帐。"), "ochre",
             L("Language and credit needed intermediaries.", "語言和信用需要中介。", "语言和信用需要中介。"),
             L("Trade needed local knowledge.", "貿易需要本地知識。", "贸易需要本地知识。")),
            ("t3", L("Godown", "貨倉", "货仓"), L("Cargo waited in warehouses to fill a ship or be resold.", "貨物在貨倉等候滿船或再次出售。", "货物在货仓等候满船或再次出售。"), "cinnabar",
             L("Storage made indirect routes cheaper.", "倉存使間接路線更便宜。", "仓存使间接路线更便宜。"),
             L("An entrepôt stores as well as ships.", "轉口港既儲存也轉運。", "转口港既储存也转运。")),
            ("t4", L("Shipping", "航運", "航运"), L("Steam, docks and banks such as HSBC in 1865 served the port.", "蒸汽、船塢和 1865 年滙豐等銀行服務港口。", "蒸汽、船坞和 1865 年汇丰等银行服务港口。"), "ink",
             L("Hongkong and Whampoa Dock dated from 1863.", "香港黃埔船塢始於 1863 年。", "香港黄埔船坞始于 1863 年。"),
             L("A trading port also built its own services.", "貿易港也建立本身的服務。", "贸易港也建立本身的服务。")),
        ],
    ))
    write_diag(flow4(
        "hk-segregation-plague", "hong-kong-late-19th", "economy-livelihood",
        L("Segregation, plague and sanitary reform", "分隔、鼠疫與衞生改革", "分隔、鼠疫与卫生改革"),
        L("Crowded districts, 1894 plague and later clearance.", "擠迫地區、1894 年鼠疫與後來清拆。", "挤迫地区、1894 年鼠疫与后来清拆。"),
        [
            ("u1", L("Crowding", "擠迫", "挤迫"), L("Many Chinese residents lived in crowded districts with poor sanitation.", "許多華人居民住在擠迫、衛生惡劣的地區。", "许多华人居民住在挤迫、卫生恶劣的地区。"), "ochre",
             L("Tai Ping Shan had steep, dense streets.", "太平山區街道陡斜而密集。", "太平山区街道陡斜而密集。"),
             L("Waterfront photos hide uphill conditions.", "海旁照片掩蓋山上居住環境。", "海旁照片掩盖山上居住环境。")),
            ("u2", L("1894 plague", "1894 鼠疫", "1894 鼠疫"), L("Plague in 1894 exposed those conditions.", "1894 年鼠疫暴露這些狀況。", "1894 年鼠疫暴露这些状况。"), "cinnabar",
             L("Disease made inequality visible.", "疾病使不平等變得可見。", "疾病使不平等变得可见。"),
             L("Public health is a historical question.", "公共衞生是歷史問題。", "公共衞生是历史问题。")),
            ("u3", L("Searches", "搜查", "搜查"), L("Officials ordered searches, removal of patients and disinfection.", "官員下令搜查、移走病人及消毒。", "官员下令搜查、移走病人及消毒。"), "ink",
             L("Residents feared separation and loss of belongings.", "居民害怕骨肉分離和失去財物。", "居民害怕骨肉分离和失去财物。"),
             L("Trust mattered as well as enforcement.", "信任與執法同樣重要。", "信任与执法同样重要。")),
            ("u4", L("Clearance", "清拆", "清拆"), L("The government later cleared a badly affected area; part became Blake Garden.", "政府後來清拆重災區，部分成為卜公花園。", "政府后来清拆重灾区，部分成为卜公花园。"), "jade",
             L("Sanitary reform followed crisis.", "衞生改革在危機之後出現。", "卫生改革在危机之后出现。"),
             L("Ask who was moved and who decided.", "要問誰被遷走、誰作決定。", "要问谁被迁走、谁作决定。")),
        ],
    ))
    write_diag(flow4(
        "tung-wah-po-leung-kuk", "hong-kong-late-19th", "local-organisations",
        L("Tung Wah and Po Leung Kuk", "東華與保良局", "东华与保良局"),
        L("Chinese organisations filling welfare gaps.", "填補福利空缺的華人組織。", "填补福利空缺的华人组织。"),
        [
            ("w1", L("Limited welfare", "福利有限", "福利有限"), L("Colonial government provided limited welfare.", "殖民地政府提供的福利有限。", "殖民地政府提供的福利有限。"), "ink",
             L("Gaps created room for local bodies.", "空缺為本地組織留下空間。", "空缺为本地组织留下空间。"),
             L("Start with unmet needs.", "從未滿足的需要開始。", "从未满足的需要开始。")),
            ("w2", L("Tung Wah", "東華", "东华"), L("Tung Wah Hospital opened in 1872 for care and relief.", "東華醫院 1872 年開辦，提供醫療和救濟。", "东华医院 1872 年开办，提供医疗和救济。"), "jade",
             L("An 1870 ordinance gave it a legal foundation.", "1870 年條例奠定法律基礎。", "1870 年条例奠定法律基础。"),
             L("Directors also became intermediaries with government.", "董事也成為與政府之間的中介。", "董事也成为与政府之间的中介。")),
            ("w3", L("Po Leung Kuk", "保良局", "保良局"), L("Po Leung Kuk was founded in 1878 to protect women and children.", "保良局 1878 年成立，保護婦孺。", "保良局 1878 年成立，保护妇孺。"), "ochre",
             L("Shelter was needed beside police investigation.", "除了警方調查，還需要庇護。", "除了警方调查，还需要庇护。"),
             L("Care and policing could develop together.", "照顧與治安可以同時發展。", "照顾与治安可以同时发展。")),
            ("w4", L("Missions", "傳教", "传教"), L("Missionaries founded churches, schools and clinics.", "傳教士開辦教堂、學校和診所。", "传教士开办教堂、学校和诊所。"), "cinnabar",
             L("Alice Memorial Hospital opened in 1887.", "雅麗氏利濟醫院 1887 年開辦。", "雅丽氏利济医院 1887 年开办。"),
             L("Chinese charity and missions could overlap.", "華人慈善與傳教可以重疊。", "华人慈善与传教可以重叠。")),
        ],
    ))
    write_diag(flow4(
        "hk-minorities-contributions", "hong-kong-late-19th", "minorities",
        L("Minorities in 19th-century Hong Kong", "19 世紀香港的少數族裔", "19 世纪香港的少数族裔"),
        L("Europeans, Americans, Eurasians, South Asians and Jewish families.", "歐美人士、歐亞裔、南亞裔與猶太家庭。", "欧美人士、欧亚裔、南亚裔与犹太家庭。"),
        [
            ("m1", L("Firms", "洋行", "洋行"), L("Europeans and Americans ran trading firms, banks and shipping.", "歐美人士經營洋行、銀行和航運。", "欧美人士经营洋行、银行和航运。"), "jade",
             L("Start with commercial elites, then look beyond them.", "先看商業精英，再看他們以外的人。", "先看商业精英，再看他们以外的人。"),
             L("A port connected distant markets.", "港口連繫遠方市場。", "港口连系远方市场。")),
            ("m2", L("Chater", "遮打", "遮打"), L("Catchick Paul Chater, an Armenian businessman, helped develop land and public works.", "亞美尼亞商人遮打協助發展土地和公共工程。", "亚美尼亚商人遮打协助发展土地和公共工程。"), "ochre",
             L("The Praya reclamation created new harbour frontage.", "海旁填海造出新的海港臨街地。", "海旁填海造出新的海港临街地。"),
             L("Ask whose property gained value.", "要問誰的物業升值。", "要问谁的物业升值。")),
            ("m3", L("Star Ferry", "天星小輪", "天星小轮"), L("The Star Ferry, linked with Dorabjee, connected the Island and Kowloon.", "與米泰華拉相關的天星小輪連接港島和九龍。", "与米泰华拉相关的天星小轮连接港岛和九龙。"), "cinnabar",
             L("A timetable changed how people crossed the harbour.", "時間表改變人們過海的方式。", "时间表改变人们过海的方式。"),
             L("Transport and Kowloon growth reinforced each other.", "交通與九龍發展互相促進。", "交通与九龙发展互相促进。")),
            ("m4", L("Ho Tung", "何東", "何东"), L("Sir Robert Ho Tung, of mixed parentage, became a leading businessman.", "有混血背景的何東成為重要商人。", "有混血背景的何东成为重要商人。"), "ink",
             L("Indian police, Portuguese clerks and Jewish families such as the Kadoories also lived here.", "印度警員、葡裔文員和嘉道理等猶太家庭也住在這裏。", "印度警员、葡裔文员和嘉道理等犹太家庭也住在这里。"),
             L("Hong Kong was a multi-ethnic port under British rule.", "香港在英國統治下仍是多元族群港口。", "香港在英国统治下仍是多元族群港口。")),
        ],
    ))


def main():
    for builder in [
        sim_renaissance, sim_reformation, sim_industrial, sim_voyages, sim_triangle,
        sim_colonial, sim_thirteen, sim_westward, sim_civilwar, sim_hk_expand, sim_hk_harbour,
    ]:
        write_sim(builder())
    build_diagrams()


if __name__ == "__main__":
    main()
