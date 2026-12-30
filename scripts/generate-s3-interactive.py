#!/usr/bin/env python3
"""Generate S3 interactive map simulations and SVG diagrams."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAP_DIR = ROOT / "src" / "data" / "simulations"
SIM_DIR = ROOT / "src" / "data" / "s3" / "simulations"
DIAG_DIR = ROOT / "src" / "data" / "s3" / "interactive-diagrams"

MAPS = {
    name: json.loads((MAP_DIR / f"{name}-base-map.json").read_text())
    for name in ["europe-wars", "world-conflicts", "asia-pacific", "hong-kong-prd"]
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


def territory(tid, faction_id, name, note, capital=None):
    return {
        "id": tid,
        "faction": faction_id,
        "name": name,
        "capitalId": capital,
        "annexedYear": None,
        "d": "M10 10L20 12L18 22L8 20Z",
        "label": {"x": 20, "y": 20},
        "labelEn": {"x": 20, "y": 20},
        "showLabel": False,
        "note": note,
    }


def capital(cid, faction_id, tid, lon, lat, boxmap, name, note, dx=12, dy=-14, phases=None):
    x, y = project(lon, lat, boxmap)
    data = {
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
    if phases is not None:
        data["phases"] = phases
    return data


def edge_arrow(aid, start, end, label, kind="campaign", label_offset=None, trim_start=True, trim_end=True):
    offset = label_offset or {"x": 0, "y": -16}
    mx = (start[0] + end[0]) / 2
    my = (start[1] + end[1]) / 2 - 8
    return {
        "id": aid,
        "from": [round(start[0], 1), round(start[1], 1)],
        "to": [round(end[0], 1), round(end[1], 1)],
        "controlPoint": [round(mx, 1), round(my, 1)],
        "label": label,
        "labelOffset": dict(offset),
        "labelOffsetEn": dict(offset),
        "trimStart": trim_start,
        "trimEnd": trim_end,
        "kind": kind,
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


def phase(pid, year, year_label, step, label, summary, takeaway, ownership, arrows, highlights, figures):
    return {
        "id": pid,
        "year": year,
        "yearLabel": year_label,
        "stepLabel": step,
        "fallen": None,
        "label": label,
        "summary": summary,
        "keyTakeaway": takeaway,
        "ownership": ownership,
        "arrows": arrows,
        "highlightCapitals": highlights,
        "relatedFigures": figures,
    }


def own(ids, mapping):
    return {tid: mapping[tid] for tid in ids}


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
    "Teaching diagram aligned with the S3 lesson. Select a card to read a short note.",
    "配合中三課文的教學示意。點選卡片可閱讀簡短說明。",
    "配合中三课文的教学示意。点选卡片可阅读简短说明。",
)


def diag_base(did, topic, section, title, subtitle, also=None):
    data = {
        "id": did,
        "grade": "s3",
        "topicId": topic,
        "section": section,
        "viewBox": "0 0 960 560",
        "kicker": L("Interactive diagram", "互動示意", "互动示意"),
        "title": title,
        "subtitle": subtitle,
        "disclaimer": DIAG_DISCLAIMER,
    }
    if also:
        data["alsoSections"] = also
    return data


def flow4(did, topic, section, title, subtitle, cards, also=None):
    nodes, edges, ids = [], [], []
    for i, card in enumerate(cards):
        nid = card[0]
        ids.append(nid)
        nodes.append(node(nid, 50 + i * 225, 180, 200, 96, card[1], card[2], tone=card[3]))
        if i:
            edges.append(edge(f"e{i}", ids[i - 1], nid, "right", "left"))
    steps = []
    for i, nid in enumerate(ids):
        vis = ids[: i + 1]
        vis_e = [f"e{j}" for j in range(1, i + 1)]
        steps.append(step(f"s{i+1}", cards[i][1], cards[i][4], cards[i][5], vis, [nid], vis_e, vis_e[-1:] if vis_e else []))
    data = diag_base(did, topic, section, title, subtitle, also)
    data["nodes"] = nodes
    data["edges"] = edges
    data["modes"] = [{"id": "flow", "label": L("Steps", "步驟", "步骤"), "steps": steps}]
    return data


def sim_pack(sid, topic, section, also, base, title, subtitle, factions, territories, capitals, phases, home, opening, mode="conflict"):
    data = {
        "id": sid,
        "grade": "s3",
        "topicId": topic,
        "section": section,
        "baseMapId": base,
        "title": title,
        "subtitle": subtitle,
        "schematicDisclaimer": DISCLAIMER,
        "balanceMode": mode,
        "homeFactionId": home,
        "openingLabel": opening,
        "factions": factions,
        "territories": territories,
        "capitals": capitals,
        "phases": phases,
    }
    if also:
        data["alsoSections"] = also
    return data


def sim_wwi():
    m = MAPS["europe-wars"]
    tids = ["britain", "france", "germany", "austria", "russia", "balkans"]
    return sim_pack(
        "wwi-alliances-fronts", "two-world-wars", "pre-wwi-relations", ["wwi-outbreak"],
        "europe-wars",
        L("Alliances and 1914 fronts", "同盟與 1914 年戰線", "同盟与 1914 年战线"),
        L("Triple Alliance, Triple Entente and the Balkan flashpoint.", "三國同盟、三個協約與巴爾幹火藥庫。", "三国同盟、三个协约与巴尔干火药库。"),
        [
            faction("entente", "Triple Entente", "三個協約", "三个协约", 1),
            faction("alliance", "Central Powers", "同盟國", "同盟国", 2),
            faction("balkan", "Balkan flashpoint", "巴爾幹火藥庫", "巴尔干火药库", 0),
        ],
        [
            territory("britain", "entente", L("Britain", "英國", "英国"), L("Britain joined the Triple Entente by 1907.", "英國在 1907 年前加入三個協約。", "英国在 1907 年前加入三个协约。"), "london"),
            territory("france", "entente", L("France", "法國", "法国"), L("France feared a two-front war with Germany.", "法國擔心與德國兩線作戰。", "法国担心与德国两线作战。"), "paris"),
            territory("germany", "alliance", L("Germany", "德國", "德国"), L("Germany stood with Austria-Hungary in 1914.", "德國在 1914 年支持奧匈帝國。", "德国在 1914 年支持奥匈帝国。"), "berlin"),
            territory("austria", "alliance", L("Austria-Hungary", "奧匈帝國", "奥匈帝国"), L("The Dual Monarchy blamed Serbia after Sarajevo.", "薩拉熱窩事件後，二元君主國指責塞爾維亞。", "萨拉热窝事件后，二元君主国指责塞尔维亚。"), "vienna"),
            territory("russia", "entente", L("Russia", "俄國", "俄国"), L("Russia backed Serbia and mobilised in 1914.", "俄國支持塞爾維亞，並在 1914 年動員。", "俄国支持塞尔维亚，并在 1914 年动员。"), "moscow"),
            territory("balkans", "balkan", L("Serbia", "塞爾維亞", "塞尔维亚"), L("Balkan nationalism made a local crisis harder to contain.", "巴爾幹民族主義使局部危機更難收拾。", "巴尔干民族主义使局部危机更难收拾。"), "sarajevo"),
        ],
        [
            capital("london", "entente", "britain", -0.13, 51.51, m, L("London", "倫敦", "伦敦"), L("Britain entered after Germany invaded Belgium.", "德國入侵比利時後英國參戰。", "德国入侵比利时后英国参战。"), 10, -16),
            capital("paris", "entente", "france", 2.35, 48.86, m, L("Paris", "巴黎", "巴黎"), L("The Western Front ran from the North Sea to Switzerland.", "西線由北海延伸至瑞士。", "西线由北海延伸至瑞士。"), 10, 16),
            capital("berlin", "alliance", "germany", 13.40, 52.52, m, L("Berlin", "柏林", "柏林"), L("German leaders feared fighting France and Russia at once.", "德國領袖擔心同時與法俄作戰。", "德国领袖担心同时与法俄作战。"), 12, -16),
            capital("vienna", "alliance", "austria", 16.37, 48.21, m, L("Vienna", "維也納", "维也纳"), L("Austria-Hungary declared war on Serbia on 28 July 1914.", "奧匈帝國在 1914 年 7 月 28 日向塞爾維亞宣戰。", "奥匈帝国在 1914 年 7 月 28 日向塞尔维亚宣战。"), -36, -18),
            capital("moscow", "entente", "russia", 37.62, 55.76, m, L("Moscow", "莫斯科", "莫斯科"), L("The Eastern Front opened as Russia mobilised.", "俄國動員後東線展開。", "俄国动员后东线展开。"), -18, -16),
            capital("sarajevo", "balkan", "balkans", 18.41, 43.86, m, L("Sarajevo", "薩拉熱窩", "萨拉热窝"), L("Archduke Franz Ferdinand was assassinated here on 28 June 1914.", "1914 年 6 月 28 日弗朗茨．斐迪南在此遇刺。", "1914 年 6 月 28 日弗朗茨·斐迪南在此遇刺。"), 12, 16),
        ],
        [
            phase("p1", 1907, L("1907", "1907年", "1907年"), L("Camps", "陣營", "阵营"),
                  L("Alliance camps", "同盟陣營", "同盟阵营"),
                  L("By 1907 Europe was split between the Triple Alliance and the Triple Entente.", "到 1907 年，歐洲分成三國同盟與三個協約。", "到 1907 年，欧洲分成三国同盟与三个协约。"),
                  L("Alliances made a local crisis harder to contain.", "同盟使局部危機更難收拾。", "同盟使局部危机更难收拾。"),
                  own(tids, {"britain": "entente", "france": "entente", "germany": "alliance", "austria": "alliance", "russia": "entente", "balkans": "balkan"}),
                  [], ["berlin", "paris"], ["wilhelm-ii"]),
            phase("p2", 1914, L("June 1914", "1914年6月", "1914年6月"), L("Sarajevo", "薩拉熱窩", "萨拉热窝"),
                  L("Sarajevo trigger", "薩拉熱窩導火線", "萨拉热窝导火线"),
                  L("The assassination opened the July Crisis.", "遇刺事件揭開七月危機。", "遇刺事件揭开七月危机。"),
                  L("A Balkan crisis drew in the great powers.", "巴爾幹危機把列強捲入。", "巴尔干危机把列强卷入。"),
                  own(tids, {"britain": "entente", "france": "entente", "germany": "alliance", "austria": "alliance", "russia": "entente", "balkans": "balkan"}),
                  [arrow("a1", (16.37, 48.21), (18.41, 43.86), m, L("Ultimatum", "最後通牒", "最后通牒"), bend=10, label_offset={"x": 36, "y": 6})],
                  ["sarajevo", "vienna"], ["franz-ferdinand", "princip"]),
            phase("p3", 1914, L("August 1914", "1914年8月", "1914年8月"), L("Fronts", "戰線", "战线"),
                  L("Western and Eastern fronts", "西線與東線", "西线与东线"),
                  L("Germany declared war on Russia and France; Britain entered after the invasion of Belgium.", "德國向俄法宣戰；入侵比利時後英國參戰。", "德国向俄法宣战；入侵比利时后英国参战。"),
                  L("Italy stayed neutral in 1914 despite the Triple Alliance.", "意大利雖屬三國同盟，1914 年仍保持中立。", "意大利虽属三国同盟，1914 年仍保持中立。"),
                  own(tids, {"britain": "entente", "france": "entente", "germany": "alliance", "austria": "alliance", "russia": "entente", "balkans": "balkan"}),
                  [arrow("a2", (13.40, 52.52), (2.35, 48.86), m, L("West", "西線", "西线"), bend=22),
                   arrow("a3", (13.40, 52.52), (37.62, 55.76), m, L("East", "東線", "东线"), bend=-18)],
                  ["paris", "moscow", "london"], ["nicholas-ii"]),
            phase("p4", 1918, L("1918", "1918年", "1918年"), L("Armistice", "停戰", "停战"),
                  L("Armistice", "停戰", "停战"),
                  L("Germany asked for an armistice in November 1918.", "德國在 1918 年 11 月要求停戰。", "德国在 1918 年 11 月要求停战。"),
                  L("The war became a total war of factories, food and civilians.", "戰爭變成動員工廠、糧食和平民的總體戰。", "战争变成动员工厂、粮食和平民的总体战。"),
                  own(tids, {"britain": "entente", "france": "entente", "germany": "alliance", "austria": "alliance", "russia": "entente", "balkans": "entente"}),
                  [], ["paris", "london"], ["woodrow-wilson"]),
        ],
        "entente", L("Entente", "協約國", "协约国"),
    )


def sim_1930s():
    m = MAPS["world-conflicts"]
    tids = ["germany", "italy", "japan", "china", "ethiopia", "poland"]
    return sim_pack(
        "interwar-aggression-1930s", "two-world-wars", "versailles-interwar", ["totalitarianism-wwii"],
        "world-conflicts",
        L("Versailles and 1930s aggression", "凡爾賽與 1930 年代侵略", "凡尔赛与 1930 年代侵略"),
        L("Manchuria, Ethiopia, and the road through Central Europe.", "東北、埃塞俄比亞，以及中歐的侵略路線。", "东北、埃塞俄比亚，以及中欧的侵略路线。"),
        [
            faction("axis", "Aggressors", "侵略者", "侵略者", 2),
            faction("victim", "Targets", "被侵地區", "被侵地区", 0),
            faction("watch", "Uneasy powers", "觀望列強", "观望列强", 1),
        ],
        [
            territory("germany", "watch", L("Germany", "德國", "德国"), L("Versailles blamed Germany, took land and demanded reparations.", "《凡爾賽條約》歸咎德國，奪取土地並要求賠款。", "《凡尔赛条约》归咎德国，夺取土地并要求赔款。"), "berlin"),
            territory("italy", "watch", L("Italy", "意大利", "意大利"), L("Italy invaded Ethiopia in 1935.", "意大利在 1935 年入侵埃塞俄比亞。", "意大利在 1935 年入侵埃塞俄比亚。"), "rome"),
            territory("japan", "watch", L("Japan", "日本", "日本"), L("Japanese militarists seized Manchuria in 1931.", "日本軍國主義者在 1931 年侵佔東北。", "日本军国主义者在 1931 年侵占东北。"), "tokyo"),
            territory("china", "victim", L("China", "中國", "中国"), L("Full-scale war between Japan and China spread from 1937.", "1937 年起中日全面戰爭擴大。", "1937 年起中日全面战争扩大。"), "nanjing"),
            territory("ethiopia", "victim", L("Ethiopia", "埃塞俄比亞", "埃塞俄比亚"), L("Ethiopia appealed to the League after the Italian invasion.", "意大利入侵後，埃塞俄比亞向國聯求助。", "意大利入侵后，埃塞俄比亚向国联求助。"), "addis"),
            territory("poland", "victim", L("Poland", "波蘭", "波兰"), L("Germany invaded Poland on 1 September 1939.", "德國在 1939 年 9 月 1 日入侵波蘭。", "德国在 1939 年 9 月 1 日入侵波兰。"), "warsaw"),
        ],
        [
            capital("berlin", "watch", "germany", 13.40, 52.52, m, L("Berlin", "柏林", "柏林"), L("Hitler became chancellor in 1933.", "希特拉在 1933 年成為總理。", "希特勒在 1933 年成为总理。"), -34, -16),
            capital("rome", "watch", "italy", 12.50, 41.90, m, L("Rome", "羅馬", "罗马"), L("Mussolini’s Fascists took power in Italy.", "墨索里尼的法西斯黨在意大利掌權。", "墨索里尼的法西斯党在意大利掌权。"), 10, 16),
            capital("tokyo", "watch", "japan", 139.69, 35.68, m, L("Tokyo", "東京", "东京"), L("Japan left a path of expansion in East Asia.", "日本在東亞走上擴張之路。", "日本在东亚走上扩张之路。"), 10, -14),
            capital("nanjing", "victim", "china", 118.80, 32.06, m, L("Nanjing", "南京", "南京"), L("War spread to Shanghai and Nanjing after 1937.", "1937 年後戰火蔓延至上海和南京。", "1937 年后战火蔓延至上海和南京。"), 10, 16),
            capital("addis", "victim", "ethiopia", 38.75, 9.03, m, L("Addis Ababa", "亞的斯亞貝巴", "亚的斯亚贝巴"), L("Addis Ababa fell in 1936.", "亞的斯亞貝巴在 1936 年陷落。", "亚的斯亚贝巴在 1936 年陷落。"), 10, 16),
            capital("warsaw", "victim", "poland", 21.01, 52.23, m, L("Warsaw", "華沙", "华沙"), L("The invasion of Poland began the European war.", "入侵波蘭揭開歐洲戰事。", "入侵波兰揭开欧洲战事。"), 16, 22),
        ],
        [
            phase("p1", 1919, L("1919", "1919年", "1919年"), L("Versailles", "凡爾賽", "凡尔赛"),
                  L("Versailles settlement", "凡爾賽和約", "凡尔赛和约"),
                  L("The 1919 treaty blamed Germany and created the League of Nations.", "1919 年和約歸咎德國，並成立國際聯盟。", "1919 年和约归咎德国，并成立国际联盟。"),
                  L("Many Germans saw the settlement as unjust.", "許多德國人認為和約不公。", "许多德国人认为和约不公。"),
                  own(tids, {t: "watch" if t in {"germany", "italy", "japan"} else "victim" for t in tids}),
                  [], ["berlin"], ["lloyd-george", "clemenceau"]),
            phase("p2", 1931, L("1931", "1931年", "1931年"), L("Manchuria", "東北", "东北"),
                  L("Manchuria seized", "侵佔東北", "侵占东北"),
                  L("Japan seized Manchuria in 1931. The League could not reverse the occupation.", "日本在 1931 年侵佔東北。國聯未能扭轉佔領。", "日本在 1931 年侵占东北。国联未能扭转占领。"),
                  L("Collective security failed its first major Asian test.", "集體安全未能通過第一次重大亞洲考驗。", "集体安全未能通过第一次重大亚洲考验。"),
                  own(tids, {"germany": "watch", "italy": "watch", "japan": "axis", "china": "victim", "ethiopia": "victim", "poland": "victim"}),
                  [arrow("b1", (139.69, 35.68), (123.4, 41.8), m, L("1931", "1931年", "1931年"), bend=20)],
                  ["tokyo", "nanjing"], ["chiang-kai-shek"]),
            phase("p3", 1935, L("1935–38", "1935–38年", "1935–38年"), L("Europe", "歐洲", "欧洲"),
                  L("Ethiopia and Munich", "埃塞俄比亞與慕尼黑", "埃塞俄比亚与慕尼黑"),
                  L("Italy invaded Ethiopia in 1935. The Munich Agreement of 1938 accepted German demands on Czechoslovakia.", "意大利 1935 年入侵埃塞俄比亞。1938 年《慕尼黑協定》接受德國對捷克斯洛伐克的要求。", "意大利 1935 年入侵埃塞俄比亚。1938 年《慕尼黑协定》接受德国对捷克斯洛伐克的要求。"),
                  L("Appeasement hoped to avoid another war.", "綏靖政策希望避免再戰。", "绥靖政策希望避免再战。"),
                  own(tids, {"germany": "axis", "italy": "axis", "japan": "axis", "china": "victim", "ethiopia": "axis", "poland": "victim"}),
                  [arrow("b2", (12.50, 41.90), (38.75, 9.03), m, L("1935", "1935年", "1935年"), bend=24)],
                  ["rome", "addis", "berlin"], ["haile-selassie", "chamberlain", "benes"]),
            phase("p4", 1939, L("1939", "1939年", "1939年"), L("Poland", "波蘭", "波兰"),
                  L("Poland invaded", "入侵波蘭", "入侵波兰"),
                  L("Germany invaded Poland on 1 September 1939.", "德國在 1939 年 9 月 1 日入侵波蘭。", "德国在 1939 年 9 月 1 日入侵波兰。"),
                  L("The Second World War began in Europe.", "第二次世界大戰在歐洲爆發。", "第二次世界大战在欧洲爆发。"),
                  own(tids, {"germany": "axis", "italy": "axis", "japan": "axis", "china": "victim", "ethiopia": "axis", "poland": "axis"}),
                  [arrow("b3", (13.40, 52.52), (21.01, 52.23), m, L("1939", "1939年", "1939年"), bend=12, label_offset={"x": 0, "y": -32})],
                  ["warsaw", "berlin"], ["adolf-hitler"]),
        ],
        "axis", L("Aggression", "侵略", "侵略"),
    )


def sim_wwii():
    m = MAPS["world-conflicts"]
    tids = ["germany", "ussr", "britain", "usa", "japan", "china"]
    return sim_pack(
        "wwii-europe-pacific", "two-world-wars", "totalitarianism-wwii", ["wars-inventions"],
        "world-conflicts",
        L("WWII European and Pacific theatres", "二戰歐洲與太平洋戰場", "二战欧洲与太平洋战场"),
        L("Axis expansion, Stalingrad, Normandy and Midway.", "軸心擴張、斯大林格勒、諾曼第與中途島。", "轴心扩张、斯大林格勒、诺曼底与中途岛。"),
        [
            faction("axis", "Axis", "軸心國", "轴心国", 2),
            faction("allies", "Allies", "同盟國", "同盟国", 1),
            faction("ussr", "Soviet Union", "蘇聯", "苏联", 3),
        ],
        [
            territory("germany", "axis", L("Germany", "德國", "德国"), L("Nazi Germany led Axis expansion in Europe.", "納粹德國領導軸心國在歐洲擴張。", "纳粹德国领导轴心国在欧洲扩张。"), "berlin"),
            territory("ussr", "ussr", L("Soviet Union", "蘇聯", "苏联"), L("Germany invaded the Soviet Union in 1941.", "德國在 1941 年入侵蘇聯。", "德国在 1941 年入侵苏联。"), "moscow"),
            territory("britain", "allies", L("Britain", "英國", "英国"), L("Britain fought on after the fall of France in 1940.", "1940 年法國淪陷後英國繼續作戰。", "1940 年法国沦陷后英国继续作战。"), "london"),
            territory("usa", "allies", L("United States", "美國", "美国"), L("Pearl Harbor in December 1941 brought the United States fully into the war.", "1941 年 12 月珍珠港事件使美國全面參戰。", "1941 年 12 月珍珠港事件使美国全面参战。"), "washington"),
            territory("japan", "axis", L("Japan", "日本", "日本"), L("Japan expanded across China, Southeast Asia and the Pacific.", "日本擴張至中國、東南亞和太平洋。", "日本扩张至中国、东南亚和太平洋。"), "tokyo"),
            territory("china", "allies", L("China", "中國", "中国"), L("China continued resistance after 1937.", "1937 年後中國繼續抗戰。", "1937 年后中国继续抗战。"), "chongqing"),
        ],
        [
            capital("berlin", "axis", "germany", 13.40, 52.52, m, L("Berlin", "柏林", "柏林"), L("Allied armies converged in Germany in 1945.", "盟軍於 1945 年在德國會合。", "盟军于 1945 年在德国会合。"), 14, 18),
            capital("moscow", "ussr", "ussr", 37.62, 55.76, m, L("Moscow", "莫斯科", "莫斯科"), L("The Eastern Front became decisive after 1941.", "1941 年後東線成為關鍵戰場。", "1941 年后东线成为关键战场。"), 12, -16),
            capital("london", "allies", "britain", -0.13, 51.51, m, L("London", "倫敦", "伦敦"), L("The Battle of Britain followed the fall of France.", "法國淪陷後出現不列顛戰役。", "法国沦陷后出现不列颠战役。"), -40, -16),
            capital("washington", "allies", "usa", -77.04, 38.91, m, L("Washington", "華盛頓", "华盛顿"), L("US industry and forces joined the Allied war.", "美國工業和軍隊加入盟國作戰。", "美国工业和军队加入盟国作战。"), 10, 16),
            capital("tokyo", "axis", "japan", 139.69, 35.68, m, L("Tokyo", "東京", "东京"), L("Japan surrendered in August 1945.", "日本在 1945 年 8 月投降。", "日本在 1945 年 8 月投降。"), 10, -14),
            capital("chongqing", "allies", "china", 106.55, 29.56, m, L("Chongqing", "重慶", "重庆"), L("The Chinese government continued resistance from inland bases.", "中國政府轉往內地繼續抗戰。", "中国政府转往内地继续抗战。"), 10, 16),
        ],
        [
            phase("p1", 1939, L("1939–41", "1939–41年", "1939–41年"), L("Axis", "軸心", "轴心"),
                  L("Axis expansion", "軸心擴張", "轴心扩张"),
                  L("Germany invaded Poland in 1939; France fell in 1940; Japan attacked Pearl Harbor in 1941.", "德國 1939 年入侵波蘭；法國 1940 年淪陷；日本 1941 年偷襲珍珠港。", "德国 1939 年入侵波兰；法国 1940 年沦陷；日本 1941 年偷袭珍珠港。"),
                  L("The war joined European and Asian theatres.", "戰爭把歐洲與亞洲戰場連在一起。", "战争把欧洲与亚洲战场连在一起。"),
                  own(tids, {"germany": "axis", "ussr": "ussr", "britain": "allies", "usa": "allies", "japan": "axis", "china": "allies"}),
                  [
                      edge_arrow("c1", project(139.69, 35.68, m), (946, 198), L("1941", "1941年", "1941年"), label_offset={"x": -8, "y": -22}, trim_end=False),
                      edge_arrow("c1b", (16, 286), project(-157.9, 21.3, m), L("Pacific", "太平洋", "太平洋"), label_offset={"x": 28, "y": 18}, trim_start=False),
                  ],
                  ["berlin", "tokyo"], ["tojo", "winston-churchill"]),
            phase("p2", 1942, L("1942–43", "1942–43年", "1942–43年"), L("Turns", "轉折", "转折"),
                  L("Midway and Stalingrad", "中途島與斯大林格勒", "中途岛与斯大林格勒"),
                  L("Midway in 1942 and Stalingrad in 1943 were turning points in different theatres.", "1942 年中途島和 1943 年斯大林格勒是不同戰場的轉捩點。", "1942 年中途岛和 1943 年斯大林格勒是不同战场的转折点。"),
                  L("After these battles the Axis lost the initiative.", "這些戰役後軸心國失去主動。", "这些战役后轴心国失去主动。"),
                  own(tids, {"germany": "axis", "ussr": "ussr", "britain": "allies", "usa": "allies", "japan": "axis", "china": "allies"}),
                  [
                      edge_arrow("c2", project(-157.9, 28.2, m), (14, 236), L("Pacific", "太平洋", "太平洋"), label_offset={"x": 26, "y": -18}, trim_end=False),
                      edge_arrow("c2b", (946, 196), project(139.69, 35.68, m), L("Midway", "中途島", "中途岛"), label_offset={"x": -18, "y": -24}, trim_start=False),
                  ],
                  ["moscow", "washington"], ["joseph-stalin"]),
            phase("p3", 1944, L("1944", "1944年", "1944年"), L("Normandy", "諾曼第", "诺曼底"),
                  L("Normandy landings", "諾曼第登陸", "诺曼底登陆"),
                  L("On 6 June 1944 the Western Allies landed in northern France.", "1944 年 6 月 6 日西方盟軍在法國北部登陸。", "1944 年 6 月 6 日西方盟军在法国北部登陆。"),
                  L("Germany had to defend several fronts at once.", "德國須同時防守多條戰線。", "德国须同时防守多条战线。"),
                  own(tids, {"germany": "axis", "ussr": "ussr", "britain": "allies", "usa": "allies", "japan": "axis", "china": "allies"}),
                  [arrow("c3", (-0.13, 51.51), (13.40, 52.52), m, L("West", "西線", "西线"), bend=16),
                   arrow("c4", (37.62, 55.76), (13.40, 52.52), m, L("East", "東線", "东线"), bend=-16, label_offset={"x": -20, "y": -36})],
                  ["london", "berlin"], ["franklin-roosevelt"]),
            phase("p4", 1945, L("1945", "1945年", "1945年"), L("Surrender", "投降", "投降"),
                  L("1945 surrenders", "1945 年投降", "1945 年投降"),
                  L("Germany surrendered in May 1945. Atomic bombs fell in August, and Japan surrendered.", "德國在 1945 年 5 月投降。8 月原子彈投下，日本投降。", "德国在 1945 年 5 月投降。8 月原子弹投下，日本投降。"),
                  L("Victory in Europe left the Pacific war unresolved until August.", "歐戰勝利時，太平洋戰爭仍未結束，直至 8 月。", "欧战胜利时，太平洋战争仍未结束，直至 8 月。"),
                  own(tids, {"germany": "allies", "ussr": "ussr", "britain": "allies", "usa": "allies", "japan": "allies", "china": "allies"}),
                  [], ["tokyo", "berlin"], ["harry-truman"]),
        ],
        "allies", L("Allies", "同盟國", "同盟国"),
    )


def sim_post1945():
    m = MAPS["world-conflicts"]
    tids = ["germany", "ussr", "usa", "china", "india", "indonesia"]
    return sim_pack(
        "post-1945-settlement", "two-world-wars", "decolonisation", ["holocaust"],
        "world-conflicts",
        L("Post-1945 settlement and decolonisation", "1945 年後的安排與非殖民地化", "1945 年后的安排与非殖民地化"),
        L("Divided Germany, liberated Asia and independence waves.", "分裂的德國、解放後的亞洲與獨立浪潮。", "分裂的德国、解放后的亚洲与独立浪潮。"),
        [
            faction("west", "Western camp", "西方陣營", "西方阵营", 1),
            faction("east", "Soviet camp", "蘇聯陣營", "苏联阵营", 2),
            faction("new", "New states", "新獨立國家", "新独立国家", 3),
        ],
        [
            territory("germany", "west", L("Germany", "德國", "德国"), L("Germany was divided into occupation zones after 1945.", "1945 年後德國分成佔領區。", "1945 年后德国分成占领区。"), "berlin"),
            territory("ussr", "east", L("Soviet Union", "蘇聯", "苏联"), L("The Soviet Union emerged as a superpower.", "蘇聯崛起為超級大國。", "苏联崛起为超级大国。"), "moscow"),
            territory("usa", "west", L("United States", "美國", "美国"), L("The United States emerged as a superpower.", "美國崛起為超級大國。", "美国崛起为超级大国。"), "washington"),
            territory("china", "east", L("China", "中國", "中国"), L("Japan’s surrender in 1945 ended the occupation of Chinese cities.", "1945 年日本投降，結束對中國城市的佔領。", "1945 年日本投降，结束对中国城市的占领。"), "nanjing"),
            territory("india", "new", L("India", "印度", "印度"), L("India became independent in 1947.", "印度在 1947 年獨立。", "印度在 1947 年独立。"), "delhi"),
            territory("indonesia", "new", L("Indonesia", "印尼", "印尼"), L("Indonesia gained independence in 1949 after conflict with the Netherlands.", "印尼在與荷蘭衝突後於 1949 年獨立。", "印尼在与荷兰冲突后于 1949 年独立。"), "jakarta"),
        ],
        [
            capital("berlin", "west", "germany", 13.40, 52.52, m, L("Berlin", "柏林", "柏林"), L("Berlin itself was divided among occupying powers.", "柏林本身也被佔領國分割。", "柏林本身也被占领国分割。"), 10, -14),
            capital("moscow", "east", "ussr", 37.62, 55.76, m, L("Moscow", "莫斯科", "莫斯科"), L("Soviet control tightened in Eastern Europe.", "蘇聯加強對東歐的控制。", "苏联加强对东欧的控制。"), 10, -14),
            capital("washington", "west", "usa", -77.04, 38.91, m, L("Washington", "華盛頓", "华盛顿"), L("US power shaped the post-war settlement.", "美國力量塑造戰後安排。", "美国力量塑造战后安排。"), 10, 16),
            capital("nanjing", "east", "china", 118.80, 32.06, m, L("Nanjing", "南京", "南京"), L("China recovered occupied cities after Japan’s surrender.", "日本投降後中國收復被佔城市。", "日本投降后中国收复被占城市。"), 10, 16),
            capital("delhi", "new", "india", 77.21, 28.61, m, L("Delhi", "德里", "德里"), L("Indian independence came with partition.", "印度獨立伴隨分治。", "印度独立伴随分治。"), 10, -14),
            capital("jakarta", "new", "indonesia", 106.85, -6.21, m, L("Jakarta", "雅加達", "雅加达"), L("Sovereignty transferred in 1949.", "主權在 1949 年移交。", "主权在 1949 年移交。"), 10, 16),
        ],
        [
            phase("p1", 1945, L("1945", "1945年", "1945年"), L("End", "結束", "结束"),
                  L("War ends", "戰爭結束", "战争结束"),
                  L("Germany and Japan surrendered in 1945. The United Nations began work that October.", "德日在 1945 年投降。聯合國在同年 10 月開始工作。", "德日在 1945 年投降。联合国在同年 10 月开始工作。"),
                  L("1945 did not instantly end empire.", "1945 年並沒有使帝國瞬間結束。", "1945 年并没有使帝国瞬间结束。"),
                  own(tids, {"germany": "west", "ussr": "east", "usa": "west", "china": "east", "india": "west", "indonesia": "west"}),
                  [], ["berlin", "washington"], ["franklin-roosevelt"]),
            phase("p2", 1947, L("1947", "1947年", "1947年"), L("India", "印度", "印度"),
                  L("Indian independence", "印度獨立", "印度独立"),
                  L("Britain transferred power in India in 1947.", "英國在 1947 年於印度移交權力。", "英国在 1947 年于印度移交权力。"),
                  L("Self-determination became a post-war claim.", "民族自決成為戰後訴求。", "民族自决成为战后诉求。"),
                  own(tids, {"germany": "west", "ussr": "east", "usa": "west", "china": "east", "india": "new", "indonesia": "west"}),
                  [], ["delhi"], ["nehru"]),
            phase("p3", 1949, L("1949", "1949年", "1949年"), L("Asia", "亞洲", "亚洲"),
                  L("Asian independence", "亞洲獨立", "亚洲独立"),
                  L("Indonesia’s transfer of sovereignty followed in 1949. The People’s Republic of China was founded the same year.", "印尼在 1949 年移交主權。同年中華人民共和國成立。", "印尼在 1949 年移交主权。同年中华人民共和国成立。"),
                  L("Asian paths to independence differed.", "亞洲各地獨立途徑並不相同。", "亚洲各地独立途径并不相同。"),
                  own(tids, {"germany": "west", "ussr": "east", "usa": "west", "china": "east", "india": "new", "indonesia": "new"}),
                  [], ["jakarta", "nanjing"], ["mao-zedong"]),
            phase("p4", 1955, L("1955–60s", "1955–60年代", "1955–60年代"), L("Third World", "第三世界", "第三世界"),
                  L("Bandung and Africa", "萬隆與非洲", "万隆与非洲"),
                  L("The Bandung Conference of 1955 and African independence in the 1960s marked the rise of the Third World.", "1955 年萬隆會議和 1960 年代非洲獨立標誌第三世界冒起。", "1955 年万隆会议和 1960 年代非洲独立标志第三世界冒起。"),
                  L("New states did not all join the US or Soviet camps.", "新國家並非全部加入美國或蘇聯陣營。", "新国家并非全部加入美国或苏联阵营。"),
                  own(tids, {"germany": "west", "ussr": "east", "usa": "west", "china": "east", "india": "new", "indonesia": "new"}),
                  [], ["delhi", "jakarta"], ["nasser", "tito"]),
        ],
        "new", L("New states", "新國家", "新国家"),
    )


def sim_cold_europe():
    m = MAPS["europe-wars"]
    tids = ["uk", "france", "germany", "poland", "ussr", "italy"]
    return sim_pack(
        "iron-curtain-nato", "cold-war", "cold-war-causes", ["cold-war-developments"],
        "europe-wars",
        L("Iron Curtain, Marshall Plan and alliances", "鐵幕、馬歇爾計劃與同盟", "铁幕、马歇尔计划与同盟"),
        L("Containment in Europe from 1946 to 1955.", "1946 至 1955 年歐洲的圍堵。", "1946 至 1955 年欧洲的围堵。"),
        [
            faction("west", "Western camp", "西方陣營", "西方阵营", 1),
            faction("east", "Eastern camp", "東方陣營", "东方阵营", 2),
            faction("aid", "Marshall aid", "馬歇爾援助", "马歇尔援助", 0),
        ],
        [
            territory("uk", "west", L("Britain", "英國", "英国"), L("Churchill spoke of an Iron Curtain in 1946.", "邱吉爾在 1946 年提到鐵幕。", "丘吉尔在 1946 年提到铁幕。"), "london"),
            territory("france", "aid", L("France", "法國", "法国"), L("Marshall Plan aid helped rebuild Western Europe.", "馬歇爾計劃援助協助重建西歐。", "马歇尔计划援助协助重建西欧。"), "paris"),
            territory("germany", "west", L("Germany", "德國", "德国"), L("Germany was divided into West and East.", "德國分裂為西德和東德。", "德国分裂为西德和东德。"), "berlin"),
            territory("poland", "east", L("Poland", "波蘭", "波兰"), L("Soviet pressure shaped Eastern European governments.", "蘇聯壓力塑造東歐政府。", "苏联压力塑造东欧政府。"), "warsaw"),
            territory("ussr", "east", L("Soviet Union", "蘇聯", "苏联"), L("Moscow answered containment with tighter Eastern control.", "莫斯科以加強東方控制回應圍堵。", "莫斯科以加强东方控制回应围堵。"), "moscow"),
            territory("italy", "aid", L("Italy", "意大利", "意大利"), L("Western European states joined NATO in 1949.", "西歐國家在 1949 年加入北約。", "西欧国家在 1949 年加入北约。"), "rome"),
        ],
        [
            capital("london", "west", "uk", -0.13, 51.51, m, L("London", "倫敦", "伦敦"), L("Churchill’s 1946 speech named the Iron Curtain.", "邱吉爾 1946 年演說提到鐵幕。", "丘吉尔 1946 年演说提到铁幕。"), -42, -18),
            capital("paris", "aid", "france", 2.35, 48.86, m, L("Paris", "巴黎", "巴黎"), L("Marshall aid required European governments to discuss needs together.", "馬歇爾援助要求歐洲各國共同商討需要。", "马歇尔援助要求欧洲各国共同商讨需要。"), 10, 16),
            capital("berlin", "west", "germany", 13.40, 52.52, m, L("Berlin", "柏林", "柏林"), L("Berlin lay inside the Soviet zone yet was itself divided.", "柏林位於蘇聯佔領區內，但城市本身也被分割。", "柏林位于苏联占领区内，但城市本身也被分割。"), 12, -16),
            capital("warsaw", "east", "poland", 21.01, 52.23, m, L("Warsaw", "華沙", "华沙"), L("The Warsaw Treaty Organisation followed in 1955.", "華沙條約組織在 1955 年成立。", "华沙条约组织在 1955 年成立。"), 12, 16),
            capital("moscow", "east", "ussr", 37.62, 55.76, m, L("Moscow", "莫斯科", "莫斯科"), L("Stalin saw control of neighbours as a safeguard.", "斯大林視控制鄰國為保障。", "斯大林视控制邻国为保障。"), -20, -16),
            capital("rome", "aid", "italy", 12.50, 41.90, m, L("Rome", "羅馬", "罗马"), L("NATO linked North American and Western European defence.", "北約連結北美與西歐防務。", "北约连结北美与西欧防务。"), 10, 16),
        ],
        [
            phase("p1", 1946, L("1946", "1946年", "1946年"), L("Curtain", "鐵幕", "铁幕"),
                  L("Iron Curtain", "鐵幕", "铁幕"),
                  L("Churchill spoke of an Iron Curtain dividing Europe.", "邱吉爾提到鐵幕分割歐洲。", "丘吉尔提到铁幕分割欧洲。"),
                  L("Wartime allies now disagreed about liberated states.", "戰時盟友此時在解放國家問題上意見分歧。", "战时盟友此时在解放国家问题上意见分歧。"),
                  own(tids, {"uk": "west", "france": "west", "germany": "west", "poland": "east", "ussr": "east", "italy": "west"}),
                  [], ["london"], ["winston-churchill"]),
            phase("p2", 1947, L("1947", "1947年", "1947年"), L("Aid", "援助", "援助"),
                  L("Truman Doctrine and Marshall Plan", "杜魯門主義與馬歇爾計劃", "杜鲁门主义与马歇尔计划"),
                  L("The Truman Doctrine and Marshall Plan formed part of containment.", "杜魯門主義與馬歇爾計劃構成圍堵的一部分。", "杜鲁门主义与马歇尔计划构成围堵的一部分。"),
                  L("Aid and security fears both shaped the split.", "援助與安全恐懼都塑造了分裂。", "援助与安全恐惧都塑造了分裂。"),
                  own(tids, {"uk": "aid", "france": "aid", "germany": "aid", "poland": "east", "ussr": "east", "italy": "aid"}),
                  [arrow("d1", (-0.13, 51.51), (2.35, 48.86), m, L("Aid", "援助", "援助"), "trade", 12, label_offset={"x": 28, "y": 8})],
                  ["paris", "rome"], ["harry-truman"]),
            phase("p3", 1949, L("1949", "1949年", "1949年"), L("NATO", "北約", "北约"),
                  L("NATO founded", "北約成立", "北约成立"),
                  L("NATO was formed in 1949. Germany remained divided.", "北約在 1949 年成立。德國仍然分裂。", "北约在 1949 年成立。德国仍然分裂。"),
                  L("Collective defence organised the Western camp.", "集體防衛組織了西方陣營。", "集体防卫组织了西方阵营。"),
                  own(tids, {"uk": "west", "france": "west", "germany": "west", "poland": "east", "ussr": "east", "italy": "west"}),
                  [], ["london", "paris", "rome"], []),
            phase("p4", 1955, L("1955", "1955年", "1955年"), L("Warsaw", "華沙", "华沙"),
                  L("Warsaw Pact", "華沙條約", "华沙条约"),
                  L("The Warsaw Treaty Organisation followed in 1955.", "華沙條約組織在 1955 年成立。", "华沙条约组织在 1955 年成立。"),
                  L("Two alliance systems faced each other in Europe.", "歐洲出現兩個對峙的同盟體系。", "欧洲出现两个对峙的同盟体系。"),
                  own(tids, {"uk": "west", "france": "west", "germany": "west", "poland": "east", "ussr": "east", "italy": "west"}),
                  [], ["warsaw", "moscow", "berlin"], ["joseph-stalin"]),
        ],
        "west", L("West", "西方", "西方"),
    )


def sim_flashpoints():
    m = MAPS["world-conflicts"]
    tids = ["germany", "korea", "cuba", "vietnam", "usa", "ussr"]
    return sim_pack(
        "cold-war-flashpoints", "cold-war", "cold-war-developments", ["cold-war-leaders"],
        "world-conflicts",
        L("Cold War flashpoints", "冷戰熱點", "冷战热点"),
        L("Berlin, Korea, Cuba and Vietnam.", "柏林、韓戰、古巴與越南。", "柏林、韩战、古巴与越南。"),
        [
            faction("west", "US camp", "美國陣營", "美国阵营", 1),
            faction("east", "Communist camp", "共產陣營", "共产阵营", 2),
            faction("hot", "Hot wars", "熱戰", "热战", 0),
        ],
        [
            territory("germany", "west", L("Germany", "德國", "德国"), L("Berlin was a divided Cold War city.", "柏林是分裂的冷戰城市。", "柏林是分裂的冷战城市。"), "berlin"),
            territory("korea", "hot", L("Korea", "朝鮮半島", "朝鲜半岛"), L("The Korean War of 1950–53 ended in an armistice.", "1950–53 年韓戰以停戰結束。", "1950–53 年韩战以停战结束。"), "seoul"),
            territory("cuba", "east", L("Cuba", "古巴", "古巴"), L("Soviet missiles in Cuba brought the superpowers close to nuclear war in 1962.", "1962 年蘇聯在古巴部署導彈，使超級大國瀕臨核戰。", "1962 年苏联在古巴部署导弹，使超级大国濒临核战。"), "havana"),
            territory("vietnam", "hot", L("Vietnam", "越南", "越南"), L("US combat involvement grew from 1965; the war ended in 1975.", "美國作戰介入從 1965 年擴大；戰爭在 1975 年結束。", "美国作战介入从 1965 年扩大；战争在 1975 年结束。"), "hanoi"),
            territory("usa", "west", L("United States", "美國", "美国"), L("The United States led the Western camp.", "美國領導西方陣營。", "美国领导西方阵营。"), "washington"),
            territory("ussr", "east", L("Soviet Union", "蘇聯", "苏联"), L("The Soviet Union led the Eastern camp.", "蘇聯領導東方陣營。", "苏联领导东方阵营。"), "moscow"),
        ],
        [
            capital("berlin", "west", "germany", 13.40, 52.52, m, L("Berlin", "柏林", "柏林"), L("The Berlin Blockade of 1948–49 led to a Western airlift. The Wall was built in 1961.", "1948–49 年柏林封鎖導致西方空運。圍牆在 1961 年築起。", "1948–49 年柏林封锁导致西方空运。围墙在 1961 年筑起。"), 10, -14),
            capital("seoul", "hot", "korea", 126.98, 37.57, m, L("Seoul", "漢城", "汉城"), L("Korea was a hot war on a divided peninsula.", "韓戰是分裂半島上的熱戰。", "韩战是分裂半岛上的热战。"), 10, 16),
            capital("havana", "east", "cuba", -82.37, 23.11, m, L("Havana", "夏灣拿", "夏湾拿"), L("The Cuban Missile Crisis peaked in 1962.", "古巴導彈危機在 1962 年達到高峰。", "古巴导弹危机在 1962 年达到高峰。"), 10, 16),
            capital("hanoi", "hot", "vietnam", 105.85, 21.03, m, L("Hanoi", "河內", "河内"), L("Ho Chi Minh led Vietnamese independence and communist struggle.", "胡志明領導越南獨立與共產鬥爭。", "胡志明领导越南独立与共产斗争。"), 10, -14),
            capital("washington", "west", "usa", -77.04, 38.91, m, L("Washington", "華盛頓", "华盛顿"), L("Kennedy faced the Cuban Missile Crisis.", "甘迺迪面對古巴導彈危機。", "肯尼迪面对古巴导弹危机。"), 10, 16),
            capital("moscow", "east", "ussr", 37.62, 55.76, m, L("Moscow", "莫斯科", "莫斯科"), L("Khrushchev led the Soviet Union during the Cuban crisis.", "赫魯曉夫在古巴危機期間領導蘇聯。", "赫鲁晓夫在古巴危机期间领导苏联。"), 10, -14),
        ],
        [
            phase("p1", 1948, L("1948–49", "1948–49年", "1948–49年"), L("Berlin", "柏林", "柏林"),
                  L("Berlin Blockade", "柏林封鎖", "柏林封锁"),
                  L("The Berlin Blockade led to a Western airlift.", "柏林封鎖導致西方空運。", "柏林封锁导致西方空运。"),
                  L("A city became a test of resolve.", "一座城市成為意志的考驗。", "一座城市成为意志的考验。"),
                  own(tids, {"germany": "west", "korea": "west", "cuba": "west", "vietnam": "west", "usa": "west", "ussr": "east"}),
                  [arrow("e1", (13.40, 52.52), (8.0, 50.1), m, L("Airlift", "空運", "空运"), "trade", 10)],
                  ["berlin"], ["harry-truman"]),
            phase("p2", 1950, L("1950–53", "1950–53年", "1950–53年"), L("Korea", "韓戰", "韩战"),
                  L("Korean War", "韓戰", "韩战"),
                  L("The Korean War ended in an armistice, not a peace treaty.", "韓戰以停戰而非和平條約結束。", "韩战以停战而非和平条约结束。"),
                  L("Cold War rivalry became regional war.", "冷戰對峙變成地區戰爭。", "冷战对峙变成地区战争。"),
                  own(tids, {"germany": "west", "korea": "hot", "cuba": "west", "vietnam": "west", "usa": "west", "ussr": "east"}),
                  [], ["seoul"], ["kim-il-sung", "syngman-rhee"]),
            phase("p3", 1962, L("1961–62", "1961–62年", "1961–62年"), L("Cuba", "古巴", "古巴"),
                  L("Wall and missiles", "圍牆與導彈", "围墙与导弹"),
                  L("The Berlin Wall was built in 1961. The Cuban Missile Crisis followed in 1962.", "柏林圍牆在 1961 年築起。古巴導彈危機在 1962 年發生。", "柏林墙在 1961 年筑起。古巴导弹危机在 1962 年发生。"),
                  L("Nuclear risk made crisis management urgent.", "核風險使危機管理變得迫切。", "核风险使危机管理变得迫切。"),
                  own(tids, {"germany": "west", "korea": "hot", "cuba": "east", "vietnam": "west", "usa": "west", "ussr": "east"}),
                  [arrow("e2", (37.62, 55.76), (-82.37, 23.11), m, L("Missiles", "導彈", "导弹"), bend=28)],
                  ["havana", "berlin"], ["john-f-kennedy", "nikita-khrushchev", "fidel-castro"]),
            phase("p4", 1975, L("1965–75", "1965–75年", "1965–75年"), L("Vietnam", "越南", "越南"),
                  L("Vietnam War", "越南戰爭", "越南战争"),
                  L("US combat involvement grew from 1965. The war ended in 1975 with communist victory.", "美國作戰介入從 1965 年擴大。戰爭在 1975 年以共產黨勝利結束。", "美国作战介入从 1965 年扩大。战争在 1975 年以共产党胜利结束。"),
                  L("Regional wars showed the limits of superpower control.", "地區戰爭顯示超級大國控制的限度。", "地区战争显示超级大国控制的限度。"),
                  own(tids, {"germany": "west", "korea": "hot", "cuba": "east", "vietnam": "east", "usa": "west", "ussr": "east"}),
                  [], ["hanoi"], ["ho-chi-minh", "ngo-dinh-diem"]),
        ],
        "west", L("Flashpoints", "熱點", "热点"),
    )


def sim_sino_soviet():
    m = MAPS["world-conflicts"]
    tids = ["usa", "ussr", "china", "japan", "germany"]
    return sim_pack(
        "sino-soviet-detente", "cold-war", "cold-war-developments", ["cold-war-leaders"],
        "world-conflicts",
        L("Sino-Soviet split and 1970s detente", "中蘇分裂與 1970 年代緩和", "中苏分裂与 1970 年代缓和"),
        L("Alliance, split and triangular diplomacy.", "同盟、分裂與三角外交。", "同盟、分裂与三角外交。"),
        [
            faction("usa", "United States", "美國", "美国", 1),
            faction("ussr", "Soviet Union", "蘇聯", "苏联", 2),
            faction("prc", "People’s Republic", "中華人民共和國", "中华人民共和国", 0),
        ],
        [
            territory("usa", "usa", L("United States", "美國", "美国"), L("Washington later negotiated with both Beijing and Moscow.", "華府後來分別與北京和莫斯科談判。", "华盛顿后来分别与北京和莫斯科谈判。"), "washington"),
            territory("ussr", "ussr", L("Soviet Union", "蘇聯", "苏联"), L("The Sino-Soviet alliance of 1950 later broke down.", "1950 年中蘇同盟後來破裂。", "1950 年中苏同盟后来破裂。"), "moscow"),
            territory("china", "prc", L("China", "中國", "中国"), L("Mao shaped China’s Cold War position, including the later split.", "毛澤東塑造中國的冷戰位置，包括後來的分裂。", "毛泽东塑造中国的冷战位置，包括后来的分裂。"), "beijing"),
            territory("japan", "usa", L("Japan", "日本", "日本"), L("Japan remained a US ally in East Asia.", "日本仍是美國在東亞的盟友。", "日本仍是美国在东亚的盟友。"), "tokyo"),
            territory("germany", "usa", L("West Germany", "西德", "西德"), L("Divided Germany remained a European front of the Cold War.", "分裂的德國仍是冷戰的歐洲前線。", "分裂的德国仍是冷战的欧洲前线。"), "bonn"),
        ],
        [
            capital("washington", "usa", "usa", -77.04, 38.91, m, L("Washington", "華盛頓", "华盛顿"), L("Nixon visited Beijing and Moscow in 1972.", "尼克遜在 1972 年到訪北京和莫斯科。", "尼克松在 1972 年到访北京和莫斯科。"), 10, 16),
            capital("moscow", "ussr", "ussr", 37.62, 55.76, m, L("Moscow", "莫斯科", "莫斯科"), L("Soviet leaders treated China as a rival after the split.", "分裂後蘇聯領袖視中國為對手。", "分裂后苏联领袖视中国为对手。"), 10, -14),
            capital("beijing", "prc", "china", 116.41, 39.90, m, L("Beijing", "北京", "北京"), L("The 1950 treaty formalised the Sino-Soviet alliance.", "1950 年條約確立中蘇同盟。", "1950 年条约确立中苏同盟。"), 10, -14),
            capital("tokyo", "usa", "japan", 139.69, 35.68, m, L("Tokyo", "東京", "东京"), L("East Asian alliances framed US policy.", "東亞同盟框定美國政策。", "东亚同盟框定美国政策。"), 10, 16),
            capital("bonn", "usa", "germany", 7.10, 50.73, m, L("Bonn", "波恩", "波恩"), L("West Germany stood in the Western camp.", "西德站在西方陣營。", "西德站在西方阵营。"), -28, 18),
        ],
        [
            phase("p1", 1950, L("1950", "1950年", "1950年"), L("Alliance", "同盟", "同盟"),
                  L("Sino-Soviet alliance", "中蘇同盟", "中苏同盟"),
                  L("A treaty in February 1950 formalised Sino-Soviet partnership.", "1950 年 2 月的條約確立中蘇合作。", "1950 年 2 月的条约确立中苏合作。"),
                  L("The early Cold War in Asia had a Chinese-Soviet axis.", "亞洲冷戰初期有中蘇聯軸。", "亚洲冷战初期有中苏联轴。"),
                  own(tids, {"usa": "usa", "ussr": "ussr", "china": "prc", "japan": "usa", "germany": "usa"}),
                  [arrow("f1", (37.62, 55.76), (116.41, 39.90), m, L("1950", "1950年", "1950年"), "trade", 18)],
                  ["beijing", "moscow"], ["mao-zedong", "joseph-stalin"]),
            phase("p2", 1960, L("1960s", "1960年代", "1960年代"), L("Split", "分裂", "分裂"),
                  L("Sino-Soviet split", "中蘇分裂", "中苏分裂"),
                  L("Rivalry between China and the USSR later opened diplomatic room for Washington.", "中蘇競爭後來為華府打開外交空間。", "中苏竞争后来为华盛顿打开外交空间。"),
                  L("The communist camp was not a single bloc.", "共產陣營並非單一集團。", "共产阵营并非单一集团。"),
                  own(tids, {"usa": "usa", "ussr": "ussr", "china": "prc", "japan": "usa", "germany": "usa"}),
                  [], ["beijing", "moscow"], ["mao-zedong"]),
            phase("p3", 1972, L("1972", "1972年", "1972年"), L("Visits", "訪問", "访问"),
                  L("Nixon visits", "尼克遜訪問", "尼克松访问"),
                  L("Nixon visited Beijing and Moscow in 1972.", "尼克遜在 1972 年到訪北京和莫斯科。", "尼克松在 1972 年到访北京和莫斯科。"),
                  L("Triangular diplomacy used the split.", "三角外交利用了這場分裂。", "三角外交利用了这场分裂。"),
                  own(tids, {"usa": "usa", "ussr": "ussr", "china": "prc", "japan": "usa", "germany": "usa"}),
                  [arrow("f2", (-77.04, 38.91), (116.41, 39.90), m, L("Beijing", "北京", "北京"), "trade", 24, label_offset={"x": 36, "y": -28}),
                   arrow("f3", (-77.04, 38.91), (37.62, 55.76), m, L("Moscow", "莫斯科", "莫斯科"), "trade", -20, label_offset={"x": -48, "y": -22})],
                  ["washington", "beijing", "moscow"], ["richard-nixon"]),
            phase("p4", 1979, L("1979", "1979年", "1979年"), L("Afghan", "阿富汗", "阿富汗"),
                  L("Detente under strain", "緩和受壓", "缓和受压"),
                  L("The Soviet invasion of Afghanistan in 1979 opened another costly conflict.", "蘇聯在 1979 年入侵阿富汗，開啟另一場代價高昂的衝突。", "苏联在 1979 年入侵阿富汗，开启另一场代价高昂的冲突。"),
                  L("Detente did not end superpower rivalry.", "緩和並沒有結束超級大國對峙。", "缓和并没有结束超级大国对峙。"),
                  own(tids, {"usa": "usa", "ussr": "ussr", "china": "prc", "japan": "usa", "germany": "usa"}),
                  [], ["moscow", "washington"], []),
        ],
        "prc", L("Triangle", "三角", "三角"), "network",
    )


def sim_1989():
    m = MAPS["europe-wars"]
    tids = ["poland", "hungary", "germany", "ussr", "romania", "czechia"]
    return sim_pack(
        "eastern-bloc-collapse", "cold-war", "end-and-post", ["cold-war-leaders"],
        "europe-wars",
        L("1989–1991 fall of the Eastern bloc", "1989–1991 年東方陣營瓦解", "1989–1991 年东方阵营瓦解"),
        L("Wall opening, German unity and the end of the USSR.", "圍牆開放、德國統一與蘇聯終結。", "围墙开放、德国统一与苏联终结。"),
        [
            faction("reform", "Reform and opening", "改革與開放", "改革与开放", 0),
            faction("soviet", "Soviet centre", "蘇聯中央", "苏联中央", 2),
            faction("west", "Western Europe", "西歐", "西欧", 1),
        ],
        [
            territory("poland", "soviet", L("Poland", "波蘭", "波兰"), L("Solidarity built networks that survived martial law.", "團結工聯建立的網絡在戒嚴後仍然存在。", "团结工会建立的网络在戒严后仍然存在。"), "warsaw"),
            territory("hungary", "soviet", L("Hungary", "匈牙利", "匈牙利"), L("Eastern European communist governments fell in 1989.", "東歐共產黨政府在 1989 年倒台。", "东欧共产党政府在 1989 年倒台。"), "budapest"),
            territory("germany", "west", L("Germany", "德國", "德国"), L("The Berlin Wall opened in November 1989; Germany reunified in 1990.", "柏林圍牆在 1989 年 11 月開放；德國在 1990 年統一。", "柏林墙在 1989 年 11 月开放；德国在 1990 年统一。"), "berlin"),
            territory("ussr", "soviet", L("Soviet Union", "蘇聯", "苏联"), L("The Soviet Union collapsed in 1991.", "蘇聯在 1991 年解體。", "苏联在 1991 年解体。"), "moscow"),
            territory("romania", "soviet", L("Romania", "羅馬尼亞", "罗马尼亚"), L("Communist rule fell across Eastern Europe in 1989.", "1989 年東歐共產黨統治相繼倒台。", "1989 年东欧共产党统治相继倒台。"), "bucharest"),
            territory("czechia", "soviet", L("Czechoslovakia", "捷克斯洛伐克", "捷克斯洛伐克"), L("Civic protest helped end communist rule.", "公民抗議協助結束共產黨統治。", "公民抗议协助结束共产党统治。"), "prague"),
        ],
        [
            capital("warsaw", "soviet", "poland", 21.01, 52.23, m, L("Warsaw", "華沙", "华沙"), L("Poland’s opposition helped open 1989.", "波蘭反對派協助揭開 1989 年。", "波兰反对派协助揭开 1989 年。"), 12, -16),
            capital("budapest", "soviet", "hungary", 19.04, 47.50, m, L("Budapest", "布達佩斯", "布达佩斯"), L("Hungary opened a path out of the bloc.", "匈牙利打開離開陣營的通道。", "匈牙利打开离开阵营的通道。"), 12, 16),
            capital("berlin", "west", "germany", 13.40, 52.52, m, L("Berlin", "柏林", "柏林"), L("Crowds crossed the Wall in November 1989.", "1989 年 11 月人群跨越圍牆。", "1989 年 11 月人群跨越围墙。"), 12, -16),
            capital("moscow", "soviet", "ussr", 37.62, 55.76, m, L("Moscow", "莫斯科", "莫斯科"), L("Gorbachev resigned in December 1991.", "戈巴卓夫在 1991 年 12 月辭職。", "戈尔巴乔夫在 1991 年 12 月辞职。"), -20, -16),
            capital("bucharest", "soviet", "romania", 26.10, 44.43, m, L("Bucharest", "布加勒斯特", "布加勒斯特"), L("Change reached southeastern Europe in 1989.", "轉變在 1989 年傳到東南歐。", "转变在 1989 年传到东南欧。"), 12, 16),
            capital("prague", "soviet", "czechia", 14.44, 50.08, m, L("Prague", "布拉格", "布拉格"), L("Czechoslovakia joined the 1989 revolutions.", "捷克斯洛伐克加入 1989 年的革命。", "捷克斯洛伐克加入 1989 年的革命。"), -16, 16),
        ],
        [
            phase("p1", 1985, L("late 1980s", "1980年代後期", "1980年代后期"), L("Reform", "改革", "改革"),
                  L("Gorbachev’s reforms", "戈巴卓夫的改革", "戈尔巴乔夫的改革"),
                  L("Greater openness weakened Soviet control.", "較大的開放削弱蘇聯控制。", "较大的开放削弱苏联控制。"),
                  L("Reform loosened the system Gorbachev led.", "改革鬆動了戈巴卓夫領導的體制。", "改革松动了戈尔巴乔夫领导的体制。"),
                  own(tids, {"poland": "soviet", "hungary": "soviet", "germany": "west", "ussr": "soviet", "romania": "soviet", "czechia": "soviet"}),
                  [], ["moscow"], ["mikhail-gorbachev"]),
            phase("p2", 1989, L("1989", "1989年", "1989年"), L("1989", "1989年", "1989年"),
                  L("Eastern Europe changes", "東歐轉變", "东欧转变"),
                  L("Eastern European communist governments fell in 1989.", "東歐共產黨政府在 1989 年倒台。", "东欧共产党政府在 1989 年倒台。"),
                  L("1989 was a turning point with several endings.", "1989 年是有多個終點的轉捩點。", "1989 年是有多个终点的转折点。"),
                  own(tids, {"poland": "reform", "hungary": "reform", "germany": "west", "ussr": "soviet", "romania": "reform", "czechia": "reform"}),
                  [], ["warsaw", "budapest", "prague"], ["lech-walesa"]),
            phase("p3", 1989, L("Nov 1989", "1989年11月", "1989年11月"), L("Wall", "圍牆", "围墙"),
                  L("Wall opened", "圍牆開放", "围墙开放"),
                  L("The Berlin Wall was opened in November 1989.", "柏林圍牆在 1989 年 11 月開放。", "柏林墙在 1989 年 11 月开放。"),
                  L("Two German governments still existed after the opening.", "開放後兩個德國政府仍然存在。", "开放后两个德国政府仍然存在。"),
                  own(tids, {"poland": "reform", "hungary": "reform", "germany": "reform", "ussr": "soviet", "romania": "reform", "czechia": "reform"}),
                  [], ["berlin"], []),
            phase("p4", 1991, L("1990–91", "1990–91年", "1990–91年"), L("USSR", "蘇聯", "苏联"),
                  L("Unity and collapse", "統一與解體", "统一与解体"),
                  L("Germany reunified in 1990. The Soviet Union collapsed in 1991.", "德國在 1990 年統一。蘇聯在 1991 年解體。", "德国在 1990 年统一。苏联在 1991 年解体。"),
                  L("Choose a date for the end of the Cold War and state the criterion.", "為冷戰結束選擇日期，並交代準則。", "为冷战结束选择日期，并交代准则。"),
                  own(tids, {"poland": "reform", "hungary": "reform", "germany": "reform", "ussr": "reform", "romania": "reform", "czechia": "reform"}),
                  [], ["berlin", "moscow"], ["mikhail-gorbachev"]),
        ],
        "reform", L("1989", "1989年", "1989年"),
    )


def sim_un():
    m = MAPS["world-conflicts"]
    tids = ["usa", "switzerland", "netherlands", "kenya", "france"]
    return sim_pack(
        "un-cooperation-network", "international-cooperation", "united-nations", ["cooperation-background"],
        "world-conflicts",
        L("UN headquarters and cooperation network", "聯合國總部與合作網絡", "联合国总部与合作网络"),
        L("New York, Geneva, The Hague and peace work.", "紐約、日內瓦、海牙與和平工作。", "纽约、日内瓦、海牙与和平工作。"),
        [
            faction("un", "UN centres", "聯合國據點", "联合国据点", 1),
            faction("agency", "Specialised work", "專門工作", "专门工作", 3),
            faction("host", "Host states", "東道國", "东道国", 0),
        ],
        [
            territory("usa", "un", L("United States", "美國", "美国"), L("UN headquarters are in New York.", "聯合國總部位於紐約。", "联合国总部位于纽约。"), "newyork"),
            territory("switzerland", "agency", L("Switzerland", "瑞士", "瑞士"), L("Many specialised agencies work from Geneva.", "許多專門機構在日內瓦工作。", "许多专门机构在日内瓦工作。"), "geneva"),
            territory("netherlands", "agency", L("Netherlands", "荷蘭", "荷兰"), L("The International Court of Justice sits at The Hague.", "國際法院設於海牙。", "国际法院设于海牙。"), "hague"),
            territory("kenya", "host", L("Kenya", "肯尼亞", "肯尼亚"), L("UN offices also work beyond Europe and North America.", "聯合國辦事處也在歐美以外工作。", "联合国办事处也在欧美以外工作。"), "nairobi"),
            territory("france", "host", L("France", "法國", "法国"), L("UNESCO is based in Paris.", "教科文組織設於巴黎。", "教科文组织设于巴黎。"), "paris"),
        ],
        [
            capital("newyork", "un", "usa", -74.01, 40.71, m, L("New York", "紐約", "纽约"), L("The General Assembly and Security Council meet in New York.", "大會和安全理事會在紐約開會。", "大会和安全理事会在纽约开会。"), 10, 16),
            capital("geneva", "agency", "switzerland", 6.14, 46.20, m, L("Geneva", "日內瓦", "日内瓦"), L("WHO and other agencies work from Geneva.", "世界衞生組織等機構在日內瓦工作。", "世界卫生组织等机构在日内瓦工作。"), 10, 16),
            capital("hague", "agency", "netherlands", 4.30, 52.08, m, L("The Hague", "海牙", "海牙"), L("The International Court of Justice is a principal UN organ.", "國際法院是聯合國主要機關。", "国际法院是联合国主要机关。"), 16, -18),
            capital("nairobi", "host", "kenya", 36.82, -1.29, m, L("Nairobi", "內羅畢", "内罗毕"), L("UN work reaches African member states.", "聯合國工作延伸至非洲會員國。", "联合国工作延伸至非洲会员国。"), 10, 16),
            capital("paris", "host", "france", 2.35, 48.86, m, L("Paris", "巴黎", "巴黎"), L("Cultural cooperation is part of the UN system.", "文化合作是聯合國體系的一部分。", "文化合作是联合国体系的一部分。"), -36, 18),
        ],
        [
            phase("p1", 1945, L("1945", "1945年", "1945年"), L("Charter", "憲章", "宪章"),
                  L("UN begins", "聯合國開始", "联合国开始"),
                  L("The Charter was signed at San Francisco in 1945. The UN began work that October.", "1945 年在三藩市簽署憲章。聯合國在同年 10 月開始工作。", "1945 年在旧金山签署宪章。联合国在同年 10 月开始工作。"),
                  L("The UN aims to keep peace and promote cooperation.", "聯合國旨在維持和平並促進合作。", "联合国旨在维持和平并促进合作。"),
                  own(tids, {"usa": "un", "switzerland": "agency", "netherlands": "agency", "kenya": "host", "france": "host"}),
                  [], ["newyork"], ["franklin-roosevelt", "eleanor-roosevelt"]),
            phase("p2", 1948, L("agencies", "專門機構", "专门机构"), L("Agencies", "機構", "机构"),
                  L("Specialised agencies", "專門機構", "专门机构"),
                  L("WHO, UNICEF and other bodies work on health, children and relief.", "世界衞生組織、兒童基金會等機構處理衞生、兒童和救援。", "世界卫生组织、儿童基金会等机构处理卫生、儿童和救援。"),
                  L("Specialised agencies do not replace states.", "專門機構不能取代國家。", "专门机构不能取代国家。"),
                  own(tids, {"usa": "un", "switzerland": "agency", "netherlands": "agency", "kenya": "host", "france": "agency"}),
                  [arrow("g1", (-74.01, 40.71), (6.14, 46.20), m, L("Agencies", "機構", "机构"), "trade", 20)],
                  ["geneva", "paris"], ["peng-chun-chang"]),
            phase("p3", 1956, L("peacekeeping", "維持和平", "维持和平"), L("Keep", "維和", "维和"),
                  L("Peacekeeping", "維持和平", "维持和平"),
                  L("UN peacekeeping tries to hold a buffer while politics continue.", "聯合國維持和平試圖在政治談判期間維持緩衝。", "联合国维持和平试图在政治谈判期间维持缓冲。"),
                  L("Great-power disagreement can limit action.", "大國分歧可以限制行動。", "大国分歧可以限制行动。"),
                  own(tids, {"usa": "un", "switzerland": "agency", "netherlands": "agency", "kenya": "host", "france": "host"}),
                  [], ["newyork", "nairobi"], ["dag-hammarskjold"]),
            phase("p4", 2001, L("later work", "後期工作", "后期工作"), L("Today", "今日", "今日"),
                  L("Wider cooperation", "更廣合作", "更广合作"),
                  L("The UN still depends on member states for soldiers, funds and consent.", "聯合國仍依靠會員國提供士兵、資金和同意。", "联合国仍依靠会员国提供士兵、资金和同意。"),
                  L("Compare the UN with the League: wider membership, still dependent on states.", "把聯合國與國聯比較：成員更廣，但仍依靠各國。", "把联合国与国联比较：成员更广，但仍依靠各国。"),
                  own(tids, {"usa": "un", "switzerland": "agency", "netherlands": "agency", "kenya": "host", "france": "agency"}),
                  [], ["newyork", "geneva", "hague"], ["kofi-annan"]),
        ],
        "un", L("UN", "聯合國", "联合国"), "network",
    )


def sim_hk_urban():
    m = MAPS["hong-kong-prd"]
    tids = ["island", "kowloon", "tsuennwan", "shatin", "tuenmun", "lantau"]
    return sim_pack(
        "hk-urban-growth-20c", "hong-kong-20th-century", "postwar-return", ["interwar-hk"],
        "hong-kong-prd",
        L("20th-century Hong Kong urban growth", "20 世紀香港城市發展", "20 世纪香港城市发展"),
        L("Harbour city, new towns, MTR and Chek Lap Kok.", "海港城市、新市鎮、地鐵與赤鱲角。", "海港城市、新市镇、地铁与赤鱲角。"),
        [
            faction("harbour", "Harbour core", "海港核心", "海港核心", 1),
            faction("towns", "New towns", "新市鎮", "新市镇", 0),
            faction("links", "New links", "新連繫", "新连系", 3),
            faction("later", "Later growth", "其後發展", "其后发展", 4),
        ],
        [
            territory("island", "harbour", L("Hong Kong Island", "香港島", "香港岛"), L("The Island remained the colonial and later financial core.", "港島一直是殖民時期及後來的金融核心。", "港岛一直是殖民时期及后来的金融核心。"), "central"),
            territory("kowloon", "harbour", L("Kowloon", "九龍", "九龙"), L("Kowloon grew as housing and industry spread north of the harbour.", "房屋和工業向海港以北擴展，九龍因而發展。", "房屋和工业向海港以北扩展，九龙因而发展。"), "tst"),
            territory("tsuennwan", "towns", L("Tsuen Wan", "荃灣", "荃湾"), L("Tsuen Wan was an early new town for a growing population.", "荃灣是安置增長人口的早期新市鎮。", "荃湾是安置增长人口的早期新市镇。"), "tsuennwan"),
            territory("shatin", "towns", L("Sha Tin", "沙田", "沙田"), L("Sha Tin’s towers show planned housing and transport.", "沙田的高樓顯示規劃房屋和交通。", "沙田的高楼显示规划房屋和交通。"), "shatin"),
            territory("tuenmun", "towns", L("Tuen Mun", "屯門", "屯门"), L("Tuen Mun was another new town of the later 20th century.", "屯門是 20 世紀後期的另一新市鎮。", "屯门是 20 世纪后期的另一新市镇。"), "tuenmun"),
            territory("lantau", "links", L("Lantau", "大嶼山", "大屿山"), L("Chek Lap Kok, west of Lantau, became the airport site.", "大嶼山以西的赤鱲角成為機場選址。", "大屿山以西的赤鱲角成为机场选址。"), "clk"),
        ],
        [
            capital("central", "harbour", "island", 114.158, 22.282, m, L("Central", "中環", "中环"), L("The harbour skyline later showed the financial city.", "維港天際線後來顯示金融城市。", "维港天际线后来显示金融城市。"), 12, 16),
            capital("tst", "harbour", "kowloon", 114.172, 22.298, m, L("Tsim Sha Tsui", "尖沙咀", "尖沙咀"), L("Kowloon faced the Island across Victoria Harbour.", "九龍隔維多利亞港與港島相對。", "九龙隔维多利亚港与港岛相对。"), 12, -16),
            capital("tsuennwan", "towns", "tsuennwan", 114.114, 22.371, m, L("Tsuen Wan", "荃灣", "荃湾"), L("The Tsuen Wan line connected new housing to urban jobs.", "荃灣綫把新房屋連接市區職位。", "荃湾线把新房屋连接市区职位。"), 12, -16, [1, 2, 3]),
            capital("shatin", "towns", "shatin", 114.188, 22.382, m, L("Sha Tin", "沙田", "沙田"), L("Sha Tin grew as a planned new town.", "沙田作為規劃新市鎮發展。", "沙田作为规划新市镇发展。"), 12, -16, [2, 3]),
            capital("tuenmun", "towns", "tuenmun", 113.977, 22.391, m, L("Tuen Mun", "屯門", "屯门"), L("Tuen Mun housed part of the growing population.", "屯門安置部分增長人口。", "屯门安置部分增长人口。"), 12, 16, [2, 3]),
            capital("clk", "links", "lantau", 113.915, 22.309, m, L("Chek Lap Kok", "赤鱲角", "赤鱲角"), L("Flights moved from Kai Tak to Chek Lap Kok in 1998.", "航班在 1998 年由啟德遷往赤鱲角。", "航班在 1998 年由启德迁往赤鱲角。"), 12, 16, [3]),
        ],
        [
            phase("p1", 1945, L("1945–53", "1945–53年", "1945–53年"), L("Recover", "恢復", "恢复"),
                  L("Harbour recovery", "海港恢復", "海港恢复"),
                  L("After 1945 Hong Kong recovered as a trading port. Refugees crowded hillside huts.", "1945 年後香港恢復為貿易港。難民擠在山邊寮屋。", "1945 年后香港恢复为贸易港。难民挤在山边寮屋。"),
                  L("Urban growth began from a crowded harbour city.", "城市發展從擠迫的海港城市開始。", "城市发展从挤迫的海港城市开始。"),
                  own(tids, {"island": "harbour", "kowloon": "harbour", "tsuennwan": "later", "shatin": "later", "tuenmun": "later", "lantau": "later"}),
                  [], ["central", "tst"], []),
            phase("p2", 1953, L("1953–70s", "1953–70年代", "1953–70年代"), L("Housing", "房屋", "房屋"),
                  L("Public housing", "公營房屋", "公营房屋"),
                  L("The public housing programme began after the 1953 Shek Kip Mei fire.", "1953 年石硤尾大火後開始發展公營房屋。", "1953 年石硖尾大火后开始发展公营房屋。"),
                  L("Housing policy answered fire, refugees and crowding.", "房屋政策回應火災、難民和擠迫。", "房屋政策回应火灾、难民和挤迫。"),
                  own(tids, {"island": "harbour", "kowloon": "harbour", "tsuennwan": "towns", "shatin": "later", "tuenmun": "later", "lantau": "later"}),
                  [], ["tst", "tsuennwan"], ["murray-maclehose"]),
            phase("p3", 1973, L("1970s–80s", "1970–80年代", "1970–80年代"), L("Towns", "新市鎮", "新市镇"),
                  L("New towns and MTR", "新市鎮與地鐵", "新市镇与地铁"),
                  L("Sha Tin and Tuen Mun followed Tsuen Wan. Mass transit linked new towns to jobs.", "沙田和屯門繼荃灣之後發展。集體運輸把新市鎮連到職位。", "沙田和屯门继荃湾之后发展。集体运输把新市镇连到职位。"),
                  L("A single network of housing and transport linked the territory.", "房屋和交通網絡把全港連成一體。", "房屋和交通网络把全港连成一体。"),
                  own(tids, {"island": "harbour", "kowloon": "harbour", "tsuennwan": "towns", "shatin": "towns", "tuenmun": "towns", "lantau": "later"}),
                  [arrow("h1", (114.158, 22.282), (114.188, 22.382), m, L("MTR", "地鐵", "地铁"), "trade", 8)],
                  ["shatin", "tuenmun", "tsuennwan"], []),
            phase("p4", 1998, L("1990s", "1990年代", "1990年代"), L("Airport", "機場", "机场"),
                  L("Chek Lap Kok", "赤鱲角", "赤鱲角"),
                  L("Kai Tak’s harbour runway faced limits. Flights moved to Chek Lap Kok in 1998.", "啟德海港跑道受到限制。航班在 1998 年遷往赤鱲角。", "启德海港跑道受到限制。航班在 1998 年迁往赤鱲角。"),
                  L("Air links supported Hong Kong as a regional hub.", "航空連繫支持香港作為區域樞紐。", "航空连系支持香港作为区域枢纽。"),
                  own(tids, {"island": "harbour", "kowloon": "harbour", "tsuennwan": "towns", "shatin": "towns", "tuenmun": "towns", "lantau": "links"}),
                  [arrow("h2", (114.172, 22.298), (113.915, 22.309), m, L("Airport", "機場", "机场"), "trade", -10)],
                  ["clk", "central"], []),
        ],
        "harbour", L("Harbour", "海港", "海港"), "network",
    )


def sim_hk_role():
    m = MAPS["asia-pacific"]
    tids = ["hongkong", "china", "japan", "sea", "korea"]
    return sim_pack(
        "hk-regional-global-role", "hong-kong-20th-century", "postwar-return", ["interwar-hk", "japanese-occupation"],
        "asia-pacific",
        L("Hong Kong’s regional and global role", "香港的區域與全球角色", "香港的区域与全球角色"),
        L("Entrepôt, factories, reform gateway and finance.", "轉口港、工廠、改革門戶與金融。", "转口港、工厂、改革门户与金融。"),
        [
            faction("hk", "Hong Kong", "香港", "香港", 0),
            faction("mainland", "Mainland China", "中國內地", "中国内地", 2),
            faction("region", "Regional partners", "區域伙伴", "区域伙伴", 1),
        ],
        [
            territory("hongkong", "hk", L("Hong Kong", "香港", "香港"), L("Hong Kong moved from entrepôt to industry, then finance and services.", "香港由轉口港走向工業，再轉向金融和服務業。", "香港由转口港走向工业，再转向金融和服务业。"), "hongkong"),
            territory("china", "mainland", L("China", "中國", "中国"), L("Mainland labour, capital and later reform shaped Hong Kong’s economy.", "內地勞動力、資金和後來的改革塑造香港經濟。", "内地劳动力、资金和后来的改革塑造香港经济。"), "guangzhou"),
            territory("japan", "region", L("Japan", "日本", "日本"), L("Japanese occupation interrupted Hong Kong from 1941 to 1945.", "日佔時期在 1941 至 1945 年打斷香港發展。", "日占时期在 1941 至 1945 年打断香港发展。"), "tokyo"),
            territory("sea", "region", L("Southeast Asia", "東南亞", "东南亚"), L("Hong Kong’s harbour linked regional and world markets.", "香港港口連繫區域與世界市場。", "香港港口连系区域与世界市场。"), "singapore"),
            territory("korea", "region", L("Korea", "朝鮮半島", "朝鲜半岛"), L("East Asian trade routes passed through the South China Sea.", "東亞貿易航線經過南海。", "东亚贸易航线经过南海。"), "seoul"),
        ],
        [
            capital("guangzhou", "mainland", "china", 113.26, 23.13, m, L("Guangzhou", "廣州", "广州"), L("The Pearl River Delta later received relocated factories.", "珠江三角洲後來接收外移工廠。", "珠江三角洲后来接收外移工厂。"), -52, -18),
            capital("hongkong", "hk", "hongkong", 114.17, 22.30, m, L("Hong Kong", "香港", "香港"), L("Harbour, law and trade networks supported the city’s roles.", "港口、法制和貿易網絡支持城市的不同角色。", "港口、法制和贸易网络支持城市的不同角色。"), 18, -18),
            capital("tokyo", "region", "japan", 139.69, 35.68, m, L("Tokyo", "東京", "东京"), L("Japan attacked Hong Kong on 8 December 1941.", "日本在 1941 年 12 月 8 日進攻香港。", "日本在 1941 年 12 月 8 日进攻香港。"), 10, -14),
            capital("singapore", "region", "sea", 103.82, 1.35, m, L("Singapore", "新加坡", "新加坡"), L("Southeast Asian ports were part of Hong Kong’s trading world.", "東南亞港口是香港貿易世界的一部分。", "东南亚港口是香港贸易世界的一部分。"), 10, 16),
            capital("seoul", "region", "korea", 126.98, 37.57, m, L("Seoul", "漢城", "汉城"), L("Northeast Asian markets connected to the same sea lanes.", "東北亞市場連到同一海上航線。", "东北亚市场连到同一海上航线。"), 10, -14),
        ],
        [
            phase("p1", 1930, L("inter-war", "兩戰之間", "两战之间"), L("Port", "轉口", "转口"),
                  L("Entrepôt years", "轉口港時期", "转口港时期"),
                  L("Between the wars Hong Kong remained an entrepôt, while local industry also grew.", "兩次大戰之間香港仍是轉口港，本地工業也有發展。", "两次大战之间香港仍是转口港，本地工业也有发展。"),
                  L("A port connected distant markets.", "港口連繫遠方市場。", "港口连系远方市场。"),
                  own(tids, {"hongkong": "hk", "china": "mainland", "japan": "region", "sea": "region", "korea": "region"}),
                  [arrow("i1", (114.17, 22.30), (103.82, 1.35), m, L("Trade", "貿易", "贸易"), "trade", 16)],
                  ["hongkong"], ["chow-shou-son"]),
            phase("p2", 1941, L("1941–45", "1941–45年", "1941–45年"), L("Occupy", "日佔", "日占"),
                  L("Japanese occupation", "日佔時期", "日占时期"),
                  L("Hong Kong surrendered on 25 December 1941 and was liberated in August 1945.", "香港在 1941 年 12 月 25 日投降，1945 年 8 月重光。", "香港在 1941 年 12 月 25 日投降，1945 年 8 月重光。"),
                  L("Occupation broke the trading city.", "佔領打斷這座貿易城市。", "占领打断这座贸易城市。"),
                  own(tids, {"hongkong": "region", "china": "mainland", "japan": "region", "sea": "region", "korea": "region"}),
                  [arrow("i2", (139.69, 35.68), (114.17, 22.30), m, L("1941", "1941年", "1941年"), bend=20)],
                  ["hongkong", "tokyo"], ["isogai-rensuke"]),
            phase("p3", 1960, L("1950s–70s", "1950–70年代", "1950–70年代"), L("Factory", "工廠", "工厂"),
                  L("Industrial centre", "工業中心", "工业中心"),
                  L("From the 1950s to the 1970s Hong Kong became an industrial centre.", "1950 至 1970 年代香港成為工業中心。", "1950 至 1970 年代香港成为工业中心。"),
                  L("Labour and capital from the mainland mattered.", "來自內地的勞動力和資金很重要。", "来自内地的劳动力和资金很重要。"),
                  own(tids, {"hongkong": "hk", "china": "mainland", "japan": "region", "sea": "region", "korea": "region"}),
                  [arrow("i3", (113.26, 23.13), (114.17, 22.30), m, L("Labour", "勞動力", "劳动力"), "trade", 10)],
                  ["hongkong", "guangzhou"], []),
            phase("p4", 1978, L("1978–97", "1978–97年", "1978–97年"), L("Finance", "金融", "金融"),
                  L("Gateway and finance", "門戶與金融", "门户与金融"),
                  L("After mainland reform began in 1978, Hong Kong shifted further towards finance and services.", "內地 1978 年開始改革後，香港進一步轉向金融和服務業。", "内地 1978 年开始改革后，香港进一步转向金融和服务业。"),
                  L("The city became a gateway and an international financial centre.", "這座城市成為門戶和國際金融中心。", "这座城市成为门户和国际金融中心。"),
                  own(tids, {"hongkong": "hk", "china": "mainland", "japan": "region", "sea": "region", "korea": "region"}),
                  [arrow("i4", (114.17, 22.30), (113.26, 23.13), m, L("Gateway", "門戶", "门户"), "trade", -12, label_offset={"x": -36, "y": 28})],
                  ["hongkong", "guangzhou"], ["deng-xiaoping"]),
        ],
        "hk", L("Hong Kong", "香港", "香港"), "network",
    )


def build_diagrams():
    write_diag(flow4(
        "main-causes-wwi", "two-world-wars", "pre-wwi-relations",
        L("MAIN causes of the First World War", "第一次世界大戰的 MAIN 起因", "第一次世界大战的 MAIN 起因"),
        L("Militarism, alliances, imperialism, nationalism and Sarajevo.", "軍國主義、同盟、帝國主義、民族主義與薩拉熱窩。", "军国主义、同盟、帝国主义、民族主义与萨拉热窝。"),
        [
            ("m1", L("Militarism", "軍國主義", "军国主义"), L("Arms races, including the Anglo-German naval race, made leaders more willing to trust force.", "軍備競賽，包括英德海軍競賽，使領袖更願意依靠武力。", "军备竞赛，包括英德海军竞赛，使领袖更愿意依靠武力。"), "cinnabar",
             L("Militarism made war plans easier to use.", "軍國主義使戰爭計劃更容易被採用。", "军国主义使战争计划更容易被采用。"),
             L("Ask how far weapons caused the war.", "要問武器在多大程度上導致戰爭。", "要问武器在多大程度上导致战争。")),
            ("m2", L("Alliances", "同盟", "同盟"), L("The Triple Alliance and Triple Entente linked crises across Europe.", "三國同盟與三個協約把歐洲危機連在一起。", "三国同盟与三个协约把欧洲危机连在一起。"), "ink",
             L("A local quarrel could draw in partners.", "地方爭執可以把伙伴捲入。", "地方争执可以把伙伴卷入。"),
             L("Italy’s 1914 neutrality shows treaties were not automatic.", "意大利 1914 年中立，說明條約並非自動生效。", "意大利 1914 年中立，说明条约并非自动生效。")),
            ("m3", L("Empire", "帝國", "帝国"), L("Great powers competed for colonies, markets and prestige.", "列強爭奪殖民地、市場和威望。", "列强争夺殖民地、市场和威望。"), "ochre",
             L("Imperial rivalry fed fear and pride.", "帝國競爭助長恐懼與自豪。", "帝国竞争助长恐惧与自豪。"),
             L("Overseas conflict was one strand, not the whole cause.", "海外衝突是其中一條線索，不是全部起因。", "海外冲突是其中一条线索，不是全部起因。")),
            ("m4", L("Sarajevo", "薩拉熱窩", "萨拉热窝"), L("Nationalism in the Balkans met the assassination of 28 June 1914.", "巴爾幹民族主義遇上 1914 年 6 月 28 日的遇刺事件。", "巴尔干民族主义遇上 1914 年 6 月 28 日的遇刺事件。"), "jade",
             L("The July Crisis followed the assassination.", "遇刺之後出現七月危機。", "遇刺之后出现七月危机。"),
             L("Separate long-term causes from the trigger.", "把長期起因與導火線分開。", "把长期起因与导火线分开。")),
        ],
    ))
    write_diag(flow4(
        "trench-total-war", "two-world-wars", "wwi-outbreak",
        L("Trench warfare and the home front", "戰壕戰與後方", "堑壕战与后方"),
        L("Western Front stalemate and total war, 1914–1918.", "1914–1918 年西線僵持與總體戰。", "1914–1918 年西线僵持与总体战。"),
        [
            ("t1", L("Trenches", "戰壕", "堑壕"), L("The Western Front became a line of trenches from the North Sea to Switzerland.", "西線成為由北海延伸至瑞士的戰壕戰線。", "西线成为由北海延伸至瑞士的堑壕战线。"), "ink",
             L("Movement stalled after 1914.", "1914 年後戰線難以推進。", "1914 年后战线难以推进。"),
             L("A trench photograph shows conditions, not the whole war.", "戰壕照片顯示環境，不是整場戰爭。", "堑壕照片显示环境，不是整场战争。")),
            ("t2", L("Attrition", "消耗", "消耗"), L("Verdun and the Somme caused huge casualties for little ground.", "凡爾登和索姆河傷亡巨大，進展卻很少。", "凡尔登和索姆河伤亡巨大，进展却很少。"), "cinnabar",
             L("Tanks first appeared on the Somme in 1916.", "坦克在 1916 年首次用於索姆河。", "坦克在 1916 年首次用于索姆河。"),
             L("New weapons did not quickly end the stalemate.", "新武器並沒有迅速結束僵持。", "新武器并没有迅速结束僵持。")),
            ("t3", L("Home front", "後方", "后方"), L("Factories, food and civilians were mobilised.", "工廠、糧食和平民都被動員。", "工厂、粮食和平民都被动员。"), "ochre",
             L("Total war reached beyond the battlefield.", "總體戰延伸到戰場以外。", "总体战延伸到战场以外。"),
             L("Ask who worked, ate less or lost rights.", "要問誰在工作、誰吃得更少、誰失去權利。", "要问谁在工作、谁吃得更少、谁失去权利。")),
            ("t4", L("1918", "1918年", "1918年"), L("The United States entered in 1917. Germany asked for an armistice in November 1918.", "美國在 1917 年參戰。德國在 1918 年 11 月要求停戰。", "美国在 1917 年参战。德国在 1918 年 11 月要求停战。"), "jade",
             L("The war ended, but the peace was still to be made.", "戰爭結束，但和約仍待訂立。", "战争结束，但和约仍待订立。"),
             L("Military defeat and home-front strain both mattered.", "軍事失敗與後方壓力都重要。", "军事失败与后方压力都重要。")),
        ],
    ))
    write_diag(flow4(
        "versailles-league-weakness", "two-world-wars", "versailles-interwar",
        L("Versailles and the League of Nations", "凡爾賽與國際聯盟", "凡尔赛与国际联盟"),
        L("Blame, reparations and weak collective security.", "罪責、賠款與軟弱的集體安全。", "罪责、赔款与软弱的集体安全。"),
        [
            ("v1", L("1919 treaty", "1919年和約", "1919年和约"), L("The Treaty of Versailles blamed Germany, took territory and colonies, and limited its army.", "《凡爾賽條約》歸咎德國，奪取其領土和殖民地，並限制其軍隊。", "《凡尔赛条约》归咎德国，夺取其领土和殖民地，并限制其军队。"), "cinnabar",
             L("Article 231 became the war-guilt clause.", "第 231 條成為戰爭罪責條款。", "第 231 条成为战争罪责条款。"),
             L("The treaty cannot by itself settle July 1914 responsibility.", "和約本身不能判定 1914 年七月的責任。", "和约本身不能判定 1914 年七月的责任。")),
            ("v2", L("Reparations", "賠款", "赔款"), L("France needed money to rebuild. The 132 billion gold marks figure came later.", "法國需款重建。1320 億金馬克的總額其後才定。", "法国需款重建。1320 亿金马克的总额其后才定。"), "ochre",
             L("Germans resented both payment and guilt.", "德國人不滿付款，也不滿罪責。", "德国人不满付款，也不满罪责。"),
             L("Money and memory both shaped politics.", "金錢與記憶都塑造政治。", "金钱与记忆都塑造政治。")),
            ("v3", L("League", "國聯", "国联"), L("The League was created to keep peace through collective security.", "國際聯盟旨在以集體安全維持和平。", "国际联盟旨在以集体安全维持和平。"), "jade",
             L("The United States did not join.", "美國沒有加入。", "美国没有加入。"),
             L("A peace body without great-power unity stayed weak.", "沒有大國團結的和平機構仍然軟弱。", "没有大国团结的和平机构仍然软弱。")),
            ("v4", L("Limits", "限制", "限制"), L("The League had little power to stop aggression in Manchuria or Ethiopia.", "國聯缺乏力量阻止東北或埃塞俄比亞的侵略。", "国联缺乏力量阻止东北或埃塞俄比亚的侵略。"), "ink",
             L("Condemnation did not reverse occupation.", "譴責未能扭轉佔領。", "谴责未能扭转占领。"),
             L("Collective security needs means as well as words.", "集體安全需要手段，不只是言辭。", "集体安全需要手段，不只是言辞。")),
        ],
    ))
    write_diag(flow4(
        "depression-totalitarianism", "two-world-wars", "versailles-interwar",
        L("Depression and totalitarianism", "經濟大衰退與極權主義", "经济大衰退与极权主义"),
        L("Fascism, Nazism and Japanese militarism.", "法西斯主義、納粹主義與日本軍國主義。", "法西斯主义、纳粹主义与日本军国主义。"),
        [
            ("d1", L("1929", "1929年", "1929年"), L("The Great Depression began in 1929. Unemployment and fear weakened democracies.", "經濟大衰退在 1929 年開始。失業和恐懼削弱民主政體。", "经济大衰退在 1929 年开始。失业和恐惧削弱民主政体。"), "ochre",
             L("Crisis made radical promises more attractive.", "危機使激進承諾更有吸引力。", "危机使激进承诺更有吸引力。"),
             L("Depression did not by itself cause the next war.", "大衰退本身並沒有造成下一場戰爭。", "大衰退本身并没有造成下一场战争。")),
            ("d2", L("Fascism", "法西斯", "法西斯"), L("Mussolini’s Fascists took power in Italy.", "墨索里尼的法西斯黨在意大利掌權。", "墨索里尼的法西斯党在意大利掌权。"), "cinnabar",
             L("The March on Rome came in 1922.", "進軍羅馬發生在 1922 年。", "进军罗马发生在 1922 年。"),
             L("A one-party state crushed open opposition.", "一黨國家壓制公開反對。", "一党国家压制公开反对。")),
            ("d3", L("Nazism", "納粹", "纳粹"), L("Hitler’s Nazis took power in Germany in 1933.", "希特拉的納粹黨在 1933 年於德國掌權。", "希特勒的纳粹党在 1933 年于德国掌权。"), "ink",
             L("The Nuremberg Laws of 1935 stripped Jews of civil rights.", "1935 年紐倫堡法案剝奪猶太人公民權利。", "1935 年纽伦堡法案剥夺犹太人公民权利。"),
             L("Totalitarianism joined racism to state power.", "極權主義把種族主義與國家權力結合。", "极权主义把种族主义与国家权力结合。")),
            ("d4", L("Japan", "日本", "日本"), L("Japanese militarists expanded in China, seizing Manchuria in 1931.", "日本軍國主義者在中國擴張，1931 年侵佔東北。", "日本军国主义者在中国扩张，1931 年侵占东北。"), "jade",
             L("These regimes later formed the Axis Powers.", "這些政權後來組成軸心國。", "这些政权后来组成轴心国。"),
             L("Compare ideology, but also each country’s path.", "比較意識形態，也要看各國自己的道路。", "比较意识形态，也要看各国自己的道路。")),
        ],
        also=["totalitarianism-wwii"],
    ))
    write_diag(flow4(
        "appeasement-road-wwii", "two-world-wars", "totalitarianism-wwii",
        L("Appeasement and the road to war", "綏靖與戰爭之路", "绥靖与战争之路"),
        L("From Manchuria to Poland, 1931–1939.", "由東北到波蘭，1931–1939 年。", "由东北到波兰，1931–1939 年。"),
        [
            ("a1", L("1931", "1931年", "1931年"), L("Japan seized Manchuria. The League could not reverse the occupation.", "日本侵佔東北。國聯未能扭轉佔領。", "日本侵占东北。国联未能扭转占领。"), "ochre",
             L("The victim gained condemnation without protection.", "受害者得到譴責，卻沒有保護。", "受害者得到谴责，却没有保护。"),
             L("Start the road to war in Asia, not only in 1939.", "戰爭之路應從亞洲說起，不只從 1939 年。", "战争之路应从亚洲说起，不只从 1939 年。")),
            ("a2", L("1935", "1935年", "1935年"), L("Italy invaded Ethiopia. Sanctions excluded oil.", "意大利入侵埃塞俄比亞。制裁不包括石油。", "意大利入侵埃塞俄比亚。制裁不包括石油。"), "cinnabar",
             L("Britain and France feared losing Italy.", "英法擔心失去意大利。", "英法担心失去意大利。"),
             L("Fear of a wider war shaped weak responses.", "害怕更大戰爭塑造了軟弱回應。", "害怕更大战争塑造了软弱回应。")),
            ("a3", L("Munich", "慕尼黑", "慕尼黑"), L("The Munich Agreement of 1938 accepted German demands on Czechoslovakia.", "1938 年《慕尼黑協定》接受德國對捷克斯洛伐克的要求。", "1938 年《慕尼黑协定》接受德国对捷克斯洛伐克的要求。"), "ink",
             L("Appeasement hoped to avoid another war.", "綏靖政策希望避免再戰。", "绥靖政策希望避免再战。"),
             L("Czechoslovakia was not at the table.", "捷克斯洛伐克並不在談判桌上。", "捷克斯洛伐克并不在谈判桌上。")),
            ("a4", L("1939", "1939年", "1939年"), L("Germany invaded Poland on 1 September 1939.", "德國在 1939 年 9 月 1 日入侵波蘭。", "德国在 1939 年 9 月 1 日入侵波兰。"), "jade",
             L("The European war then began.", "歐洲戰事由此開始。", "欧洲战事由此开始。"),
             L("Ask whether 1939 continued 1914, or opened a new war.", "要問 1939 年是延續 1914 年，還是另一場戰爭。", "要问 1939 年是延续 1914 年，还是另一场战争。")),
        ],
    ))
    write_diag(flow4(
        "wwii-turning-impact", "two-world-wars", "totalitarianism-wwii",
        L("Turning points and impact of WWII", "二戰轉捩點與影響", "二战转折点与影响"),
        L("Human cost, the UN and a bipolar order.", "人命代價、聯合國與兩極格局。", "人命代价、联合国与两极格局。"),
        [
            ("w1", L("Turns", "轉折", "转折"), L("Midway, Stalingrad and Normandy shifted the initiative in different theatres.", "中途島、斯大林格勒和諾曼第在不同戰場扭轉主動。", "中途岛、斯大林格勒和诺曼底在不同战场扭转主动。"), "cinnabar",
             L("Name which side could attack afterwards.", "指出其後哪一方能夠進攻。", "指出其后哪一方能够进攻。"),
             L("A turning point needs evidence of later offensives.", "轉捩點需要其後攻勢的證據。", "转折点需要其后攻势的证据。")),
            ("w2", L("Human cost", "人命代價", "人命代价"), L("The war killed soldiers and civilians. The Holocaust was the Nazi genocide of Jews.", "戰爭奪去軍人和平民的生命。猶太大屠殺是納粹對猶太人的種族滅絕。", "战争夺去军人和平民的生命。犹太大屠杀是纳粹对犹太人的种族灭绝。"), "ink",
             L("The Nuremberg Laws had already stripped rights in 1935.", "紐倫堡法案已在 1935 年剝奪權利。", "纽伦堡法案已在 1935 年剥夺权利。"),
             L("Count military and civilian suffering together.", "把軍人與平民的苦難一起計算。", "把军人与平民的苦难一起计算。")),
            ("w3", L("UN 1945", "1945年聯合國", "1945年联合国"), L("The United Nations began work in October 1945 to keep peace.", "聯合國在 1945 年 10 月開始工作，以維持和平。", "联合国在 1945 年 10 月开始工作，以维持和平。"), "jade",
             L("The Charter replaced the weaker League.", "憲章取代較弱的國聯。", "宪章取代较弱的国联。"),
             L("A new organisation still depended on states.", "新組織仍然依靠各國。", "新组织仍然依靠各国。")),
            ("w4", L("Two camps", "兩大陣營", "两大阵营"), L("The United States and the Soviet Union emerged as superpowers.", "美國和蘇聯崛起為超級大國。", "美国和苏联崛起为超级大国。"), "ochre",
             L("Decolonisation and the Cold War both followed.", "非殖民地化與冷戰都隨之而來。", "非殖民地化与冷战都随之而来。"),
             L("1945 ended one war and opened new conflicts.", "1945 年結束一場戰爭，也開啟新的衝突。", "1945 年结束一场战争，也开启新的冲突。")),
        ],
        also=["decolonisation", "holocaust", "wars-inventions"],
    ))
    write_diag(flow4(
        "capitalism-communism-divide", "cold-war", "cold-war-causes",
        L("Capitalism and communism", "資本主義與共產主義", "资本主义与共产主义"),
        L("Ideology, economy and the post-war split.", "意識形態、經濟與戰後分裂。", "意识形态、经济与战后分裂。"),
        [
            ("c1", L("Allies", "盟友", "盟友"), L("The United States and the Soviet Union had been wartime allies.", "美國和蘇聯曾是戰時盟友。", "美国和苏联曾是战时盟友。"), "jade",
             L("Victory did not keep the partnership.", "勝利並沒有保住伙伴關係。", "胜利并没有保住伙伴关系。"),
             L("Start from wartime cooperation.", "從戰時合作說起。", "从战时合作说起。")),
            ("c2", L("Markets", "市場", "市场"), L("Capitalism trusted private property and markets.", "資本主義信任私有財產和市場。", "资本主义信任私有财产和市场。"), "ochre",
             L("US aid came with a trading system Moscow distrusted.", "美國援助伴隨莫斯科不信任的貿易體系。", "美国援助伴随莫斯科不信任的贸易体系。"),
             L("Economics and security mixed.", "經濟與安全混合在一起。", "经济与安全混合在一起。")),
            ("c3", L("Planning", "計劃", "计划"), L("Communism stressed state planning and party rule.", "共產主義強調國家計劃和一黨統治。", "共产主义强调国家计划和一党统治。"), "cinnabar",
             L("Stalin saw control of neighbours as a safeguard.", "斯大林視控制鄰國為保障。", "斯大林视控制邻国为保障。"),
             L("Ideology sat beside fear of invasion.", "意識形態與被入侵的恐懼並存。", "意识形态与被入侵的恐惧并存。")),
            ("c4", L("Split", "分裂", "分裂"), L("Disagreement over Germany and Eastern Europe deepened the Cold War.", "在德國和東歐問題上的分歧加深冷戰。", "在德国和东欧问题上的分歧加深冷战。"), "ink",
             L("The Cold War was a long confrontation without full-scale war between the superpowers.", "冷戰是超級大國之間的長期對峙，但沒有全面開戰。", "冷战是超级大国之间的长期对峙，但没有全面开战。"),
             L("Note propaganda on both sides.", "留意雙方都使用宣傳。", "留意双方都使用宣传。")),
        ],
    ))
    write_diag(flow4(
        "cold-war-phases", "cold-war", "cold-war-developments",
        L("Phases of the Cold War", "冷戰的階段", "冷战的阶段"),
        L("Containment, coexistence, detente and the end.", "圍堵、共處、緩和與結束。", "围堵、共处、缓和与结束。"),
        [
            ("p1", L("Containment", "圍堵", "围堵"), L("The Truman Doctrine, Marshall Plan and NATO sought to stop Soviet expansion.", "杜魯門主義、馬歇爾計劃和北約旨在阻止蘇聯擴張。", "杜鲁门主义、马歇尔计划和北约旨在阻止苏联扩张。"), "ink",
             L("Containment did not mean invading the USSR.", "圍堵不一定表示入侵蘇聯。", "围堵不一定表示入侵苏联。"),
             L("Link speeches, aid and alliances.", "把演說、援助和同盟連起來。", "把演说、援助和同盟连起来。")),
            ("p2", L("Crises", "危機", "危机"), L("Berlin, Korea, Cuba and Vietnam tested the two camps.", "柏林、韓戰、古巴和越南考驗兩大陣營。", "柏林、韩战、古巴和越南考验两大阵营。"), "cinnabar",
             L("Some crises became hot wars.", "有些危機變成熱戰。", "有些危机变成热战。"),
             L("A divided city or peninsula could become a world crisis.", "分裂的城市或半島可以變成世界危機。", "分裂的城市或半岛可以变成世界危机。")),
            ("p3", L("Detente", "緩和", "缓和"), L("Nixon’s 1972 visits to Beijing and Moscow used the Sino-Soviet split.", "尼克遜 1972 年訪問北京和莫斯科，利用了中蘇分裂。", "尼克松 1972 年访问北京和莫斯科，利用了中苏分裂。"), "ochre",
             L("Talks did not end rivalry.", "會談並沒有結束對峙。", "会谈并没有结束对峙。"),
             L("The 1979 Afghan war showed the limits of detente.", "1979 年阿富汗戰爭顯示緩和的限度。", "1979 年阿富汗战争显示缓和的限度。")),
            ("p4", L("End", "結束", "结束"), L("1989 in Eastern Europe, 1990 German unity and 1991 Soviet collapse ended the bipolar order.", "1989 年東歐轉變、1990 年德國統一和 1991 年蘇聯解體結束兩極格局。", "1989 年东欧转变、1990 年德国统一和 1991 年苏联解体结束两极格局。"), "jade",
             L("Different dates answer different questions.", "不同日期回答不同問題。", "不同日期回答不同问题。"),
             L("The post-Cold War world was no longer bipolar.", "後冷戰世界不再是兩極格局。", "后冷战世界不再是两极格局。")),
        ],
        also=["end-and-post"],
    ))
    write_diag(flow4(
        "nuclear-deterrence-arms", "cold-war", "cold-war-developments",
        L("Nuclear deterrence and arms talks", "核威懾與軍備談判", "核威慑与军备谈判"),
        L("Arms race, crisis and later limits.", "軍備競賽、危機與後來的限制。", "军备竞赛、危机与后来的限制。"),
        [
            ("n1", L("Arms race", "軍備競賽", "军备竞赛"), L("Both superpowers built nuclear weapons after 1945.", "1945 年後兩個超級大國都發展核武器。", "1945 年后两个超级大国都发展核武器。"), "cinnabar",
             L("Each side feared the other’s lead.", "雙方都害怕對方領先。", "双方都害怕对方领先。"),
             L("Deterrence rested on fear of retaliation.", "威懾建基於害怕報復。", "威慑建基于害怕报复。")),
            ("n2", L("Cuba 1962", "1962年古巴", "1962年古巴"), L("Soviet missiles in Cuba brought the world close to nuclear war.", "蘇聯在古巴部署導彈，使世界瀕臨核戰。", "苏联在古巴部署导弹，使世界濒临核战。"), "ink",
             L("Aerial reconnaissance supplied evidence.", "空中偵察提供證據。", "空中侦察提供证据。"),
             L("Crisis showed how quickly escalation could run.", "危機顯示升級可以多麼迅速。", "危机显示升级可以多么迅速。")),
            ("n3", L("Talks", "談判", "谈判"), L("Later arms talks tried to limit the race without ending rivalry.", "後來的軍備談判試圖限制競賽，但沒有結束對峙。", "后来的军备谈判试图限制竞赛，但没有结束对峙。"), "ochre",
             L("Treaties recorded bargains, not trust.", "條約記錄討價還價，不是信任。", "条约记录讨价还价，不是信任。"),
             L("Ask what each side agreed to stop.", "要問雙方同意停止甚麼。", "要问双方同意停止什么。")),
            ("n4", L("Limits", "限度", "限度"), L("Nuclear weapons did not prevent regional wars such as Korea or Vietnam.", "核武器並沒有阻止韓戰或越南等地區戰爭。", "核武器并没有阻止韩战或越南等地区战争。"), "jade",
             L("Deterrence and hot war could exist together.", "威懾與熱戰可以同時存在。", "威慑与热战可以同时存在。"),
             L("Judge nuclear peace beside local wars.", "在地區戰爭旁邊判斷核和平。", "在地区战争旁边判断核和平。")),
        ],
    ))
    write_diag(flow4(
        "gorbachev-soviet-collapse", "cold-war", "end-and-post",
        L("Gorbachev’s reforms to Soviet collapse", "戈巴卓夫改革到蘇聯解體", "戈尔巴乔夫改革到苏联解体"),
        L("Openness, Eastern Europe and 1991.", "開放、東歐與 1991 年。", "开放、东欧与 1991 年。"),
        [
            ("g1", L("Reform", "改革", "改革"), L("Gorbachev wanted to revitalise the Soviet economy.", "戈巴卓夫希望振興蘇聯經濟。", "戈尔巴乔夫希望振兴苏联经济。"), "ochre",
             L("Glasnost and perestroika are the usual names.", "這些改革通常稱為開放政策和改革政策。", "这些改革通常称为开放政策和改革政策。"),
             L("Separate original aims from later results.", "把原意與後來結果分開。", "把原意与后来结果分开。")),
            ("g2", L("Openness", "開放", "开放"), L("Greater openness let people discuss shortages and past state violence.", "較大的開放讓人們討論物資短缺和過去的國家暴力。", "较大的开放让人们讨论物资短缺和过去的国家暴力。"), "jade",
             L("Critics gained a platform.", "批評者得到發聲平台。", "批评者得到发声平台。"),
             L("Openness weakened central control.", "開放削弱中央控制。", "开放削弱中央控制。")),
            ("g3", L("1989", "1989年", "1989年"), L("Eastern European communist governments fell. The Berlin Wall opened in November.", "東歐共產黨政府倒台。柏林圍牆在 11 月開放。", "东欧共产党政府倒台。柏林墙在 11 月开放。"), "cinnabar",
             L("Solidarity and civic protest both mattered.", "團結工聯與公民抗議都重要。", "团结工会与公民抗议都重要。"),
             L("Connect the Wall to the wider collapse.", "把圍牆與全面瓦解連起來。", "把围墙与全面瓦解连起来。")),
            ("g4", L("1991", "1991年", "1991年"), L("A failed August coup weakened Moscow. The USSR ceased to exist in December 1991.", "八月政變失敗削弱莫斯科。蘇聯在 1991 年 12 月不復存在。", "八月政变失败削弱莫斯科。苏联在 1991 年 12 月不复存在。"), "ink",
             L("Republics demanded independence.", "加盟共和國要求獨立。", "加盟共和国要求独立。"),
             L("Economic trouble and nationalism also count.", "經濟困難與民族主義也要計算。", "经济困难与民族主义也要计算。")),
        ],
        also=["cold-war-leaders"],
    ))
    write_diag(flow4(
        "post-cold-war-world", "cold-war", "end-and-post",
        L("After the Cold War", "冷戰之後", "冷战之后"),
        L("Multipolarity, regional wars and global links.", "多極、區域戰爭與全球連繫。", "多极、区域战争与全球连系。"),
        [
            ("q1", L("Not bipolar", "非兩極", "非两极"), L("After 1991 the world was no longer bipolar.", "1991 年後世界不再是兩極格局。", "1991 年后世界不再是两极格局。"), "jade",
             L("The EU, China and India became more important.", "歐盟、中國和印度更為重要。", "欧盟、中国和印度更为重要。"),
             L("Multipolar does not mean equal power.", "多極不表示力量相等。", "多极不表示力量相等。")),
            ("q2", L("Gulf 1991", "1991年海灣", "1991年海湾"), L("A US-led coalition drove Iraqi forces from Kuwait in 1991.", "美國領導的聯軍在 1991 年把伊軍逐出科威特。", "美国领导的联军在 1991 年把伊军逐出科威特。"), "ochre",
             L("Permanent members cooperated more than in many Cold War votes.", "常任理事國比許多冷戰表決時更合作。", "常任理事国比许多冷战表决时更合作。"),
             L("A mandate still needed soldiers and political will.", "授權仍需要士兵和政治意志。", "授权仍需要士兵和政治意志。")),
            ("q3", L("New wars", "新戰爭", "新战争"), L("The Yugoslav wars of the 1990s showed that conflict did not disappear.", "1990 年代南斯拉夫內戰顯示衝突並未消失。", "1990 年代南斯拉夫内战显示冲突并未消失。"), "cinnabar",
             L("Rwanda in 1994 showed the cost of inaction.", "1994 年盧旺達顯示不行動的代價。", "1994 年卢旺达显示不行动的代价。"),
             L("The end of bipolarity did not end violence.", "兩極結束並沒有結束暴力。", "两极结束并没有结束暴力。")),
            ("q4", L("2001", "2001年", "2001年"), L("The terrorist attacks of 11 September 2001 showed new dangers.", "2001 年 911 恐怖襲擊顯示新的危險。", "2001 年 911 恐怖袭击显示新的危险。"), "ink",
             L("Globalisation linked markets and also threats.", "全球化連繫市場，也連繫威脅。", "全球化连系市场，也连系威胁。"),
             L("Ask which problems still need joint action.", "要問哪些問題仍需要共同行動。", "要问哪些问题仍需要共同行动。")),
        ],
    ))
    write_diag(flow4(
        "un-principal-organs", "international-cooperation", "united-nations",
        L("UN principal organs", "聯合國主要機關", "联合国主要机关"),
        L("Assembly, Security Council and the wider system.", "大會、安全理事會與整個體系。", "大会、安全理事会与整个体系。"),
        [
            ("u1", L("Assembly", "大會", "大会"), L("Each member has one General Assembly vote.", "大會每個會員國有一票。", "大会每个会员国有一票。"), "jade",
             L("Formal equality is not the same as equal influence.", "形式上的平等不等於影響力相等。", "形式上的平等不等于影响力相等。"),
             L("Read Article 18 beside Security Council rules.", "把第十八條與安理會規則一起讀。", "把第十八条与安全理事会规则一起读。")),
            ("u2", L("Council", "安理會", "安理会"), L("A permanent member can block a substantive resolution.", "常任理事國可否決實質議案。", "常任理事国可否决实质议案。"), "cinnabar",
             L("Nine votes are not enough if a veto is used.", "如果使用否決權，九票贊成仍不足夠。", "如果使用否决权，九票赞成仍不足够。"),
             L("Great-power disagreement can limit action.", "大國分歧可以限制行動。", "大国分歧可以限制行动。")),
            ("u3", L("Court", "國際法院", "国际法院"), L("The International Court of Justice settles legal disputes between states.", "國際法院解決國家之間的法律爭端。", "国际法院解决国家之间的法律争端。"), "ochre",
             L("Law is one UN tool among several.", "法律是聯合國多種工具之一。", "法律是联合国多种工具之一。"),
             L("A judgment still needs states to comply.", "判決仍需要國家遵守。", "判决仍需要国家遵守。")),
            ("u4", L("Secretariat", "秘書處", "秘书处"), L("The Secretary-General and Secretariat carry out daily work.", "秘書長和秘書處執行日常工作。", "秘书长和秘书处执行日常工作。"), "ink",
             L("ECOSOC and the Trusteeship Council also share the Charter’s work.", "經濟及社會理事會和托管理事會也分擔憲章工作。", "经济及社会理事会和托管理事会也分担宪章工作。"),
             L("Organs share tasks; they do not replace states.", "各機關分擔工作，但不能取代國家。", "各机关分担工作，但不能取代国家。")),
        ],
    ))
    write_diag(flow4(
        "un-humanitarian-agencies", "international-cooperation", "united-nations",
        L("UN relief, health and children", "聯合國救援、衞生與兒童工作", "联合国救援、卫生与儿童工作"),
        L("WHO, UNICEF, refugees and education.", "世衞、兒童基金會、難民與教育。", "世卫、儿童基金会、难民与教育。"),
        [
            ("h1", L("WHO", "世衞", "世卫"), L("The World Health Organization works from Geneva on disease and health.", "世界衞生組織在日內瓦處理疾病與衞生。", "世界卫生组织在日内瓦处理疾病与卫生。"), "jade",
             L("Epidemic disease crosses borders.", "傳染病跨越邊界。", "传染病跨越边界。"),
             L("Health cooperation is a practical need.", "衞生合作是實際需要。", "卫生合作是实际需要。")),
            ("h2", L("UNICEF", "兒童基金", "儿童基金"), L("UNICEF supports children’s welfare, schooling and emergency supplies.", "聯合國兒童基金會支援兒童福利、教育和緊急物資。", "联合国儿童基金会支援儿童福利、教育和紧急物资。"), "ochre",
             L("A supply box is evidence of relief, not of every child’s life.", "物資箱是救援證據，不是每個兒童的全部生活。", "物资箱是救援证据，不是每个儿童的全部生活。"),
             L("Compare national data before generalising.", "概括之前先比較全國數據。", "概括之前先比较全国数据。")),
            ("h3", L("Refugees", "難民", "难民"), L("UN refugee work seeks protection and humanitarian access.", "聯合國難民工作尋求保護和人道救援通道。", "联合国难民工作寻求保护和人道救援通道。"), "cinnabar",
             L("Displacement follows war and persecution.", "流離失所隨戰爭和迫害而來。", "流离失所随战争和迫害而来。"),
             L("Access depends on governments as well as agencies.", "進入當地取決於政府，也取決於機構。", "进入当地取决于政府，也取决于机构。")),
            ("h4", L("UNESCO", "教科文", "教科文"), L("UNESCO supports education, science and cultural heritage.", "教科文組織支援教育、科學和文化遺產。", "教科文组织支援教育、科学和文化遗产。"), "ink",
             L("The 1949 Geneva Conventions wrote shared rules after catastrophe.", "1949 年《日內瓦公約》在災難後訂立共同規則。", "1949 年《日内瓦公约》在灾难后订立共同规则。"),
             L("Relief and rules both belong to post-war cooperation.", "救援與規則都屬於戰後合作。", "救援与规则都属于战后合作。")),
        ],
        also=["cooperation-background"],
    ))
    write_diag(flow4(
        "cultural-scientific-cooperation", "international-cooperation", "regional-ngos",
        L("Culture, science, climate and sport", "文化、科學、氣候與體育", "文化、科学、气候与体育"),
        L("Heritage, environment, Olympics and shared research.", "遺產、環境、奧運與共同研究。", "遗产、环境、奥运与共同研究。"),
        [
            ("k1", L("Heritage", "遺產", "遗产"), L("UNESCO and museums treat cultural sites as a shared human record.", "教科文組織和博物館把文化地點視為人類共同紀錄。", "教科文组织和博物馆把文化地点视为人类共同记录。"), "ochre",
             L("Heritage work needs local consent and care.", "遺產工作需要地方同意和保護。", "遗产工作需要地方同意和保护。"),
             L("Culture is part of international cooperation.", "文化是國際合作的一部分。", "文化是国际合作的一部分。")),
            ("k2", L("Climate", "氣候", "气候"), L("Industrialisation damaged air, water and land, so states later wrote environmental agreements.", "工業化破壞空氣、水源和土地，各國後來訂立環境協議。", "工业化破坏空气、水源和土地，各国后来订立环境协议。"), "jade",
             L("No one country can solve climate change alone.", "沒有一個國家可以單獨解決氣候變化。", "没有一个国家可以单独解决气候变化。"),
             L("Agreements still depend on national action.", "協議仍依靠各國行動。", "协议仍依靠各国行动。")),
            ("k3", L("Olympics", "奧運", "奥运"), L("The Olympic Games gather athletes across political divides.", "奧運會讓運動員跨越政治分歧聚在一起。", "奥运会让运动员跨越政治分歧聚在一起。"), "cinnabar",
             L("Sport can symbolise peace, but boycotts also show conflict.", "體育可以象徵和平，抵制也顯示衝突。", "体育可以象征和平，抵制也显示冲突。"),
             L("Read ceremonies beside politics.", "把儀式與政治一起閱讀。", "把仪式与政治一起阅读。")),
            ("k4", L("NGOs", "非政府", "非政府"), L("The Red Cross, Oxfam, Greenpeace and MSF work across borders.", "紅十字、樂施會、綠色和平和無國界醫生跨國工作。", "红十字、乐施会、绿色和平和无国界医生跨国工作。"), "ink",
             L("ASEAN, founded in 1967, is a regional organisation of governments.", "1967 年成立的東盟是政府組成的區域組織。", "1967 年成立的东盟是政府组成的区域组织。"),
             L("Do not treat NGOs and regional bodies as the same kind of organisation.", "不要把非政府組織與區域機構視為同一類組織。", "不要把非政府组织与区域机构视为同一类组织。")),
        ],
        also=["cooperation-background"],
    ))
    write_diag(flow4(
        "hk-constitutional-evolution", "hong-kong-20th-century", "postwar-return",
        L("Hong Kong government, 1900–1997", "1900–1997 年香港政制", "1900–1997 年香港政制"),
        L("Governor, councils, district administration and return.", "總督、兩局、地方行政與回歸。", "总督、两局、地方行政与回归。"),
        [
            ("b1", L("Governor", "總督", "总督"), L("A British governor headed the colonial government.", "英國總督領導殖民地政府。", "英国总督领导殖民地政府。"), "ink",
             L("Executive and Legislative Councils advised and passed laws.", "行政局和立法局提供意見並通過法例。", "行政局和立法局提供意见并通过法例。"),
             L("Chinese unofficial members gained a larger public role.", "華人非官守議員的公共角色擴大。", "华人非官守议员的公共角色扩大。")),
            ("b2", L("Districts", "地方", "地方"), L("District administration developed in the 1960s.", "地方行政在 1960 年代發展。", "地方行政在 1960 年代发展。"), "ochre",
             L("Local boards brought government closer to neighbourhoods.", "地方委員會使政府更接近社區。", "地方委员会使政府更接近社区。"),
             L("Ask who could vote or be consulted.", "要問誰可以投票或被諮詢。", "要问谁可以投票或被咨询。")),
            ("b3", L("1980s", "1980年代", "1980年代"), L("Representative government developed in the 1980s.", "代議政制在 1980 年代發展。", "代议政制在 1980 年代发展。"), "jade",
             L("The ICAC had already been set up in 1974.", "廉政公署已在 1974 年成立。", "廉政公署已在 1974 年成立。"),
             L("Clean government and elections were separate reforms.", "廉潔政府與選舉是不同改革。", "廉洁政府与选举是不同改革。")),
            ("b4", L("1997", "1997年", "1997年"), L("The HKSAR was established on 1 July 1997.", "香港特別行政區在 1997 年 7 月 1 日成立。", "香港特别行政区在 1997 年 7 月 1 日成立。"), "cinnabar",
             L("The Basic Law came into effect that day.", "《基本法》在當天生效。", "《基本法》在当天生效。"),
             L("Colonial institutions ended; ‘one country, two systems’ began.", "殖民體制結束；「一國兩制」開始。", "殖民体制结束；「一国两制」开始。")),
        ],
        also=["interwar-hk"],
    ))
    write_diag(flow4(
        "hk-economic-transformation", "hong-kong-20th-century", "postwar-return",
        L("Hong Kong’s economic transformation", "香港經濟轉型", "香港经济转型"),
        L("Entrepôt, factories, then finance and services.", "轉口港、工廠，再到金融和服務業。", "转口港、工厂，再到金融和服务业。"),
        [
            ("e1", L("Entrepôt", "轉口港", "转口港"), L("Between the wars Hong Kong remained a British colony and an entrepôt.", "兩次大戰之間香港仍是英國殖民地和轉口港。", "两次大战之间香港仍是英国殖民地和转口港。"), "ochre",
             L("Local industry also grew in textiles, garments and food.", "紡織、成衣和食品等本地工業也有發展。", "纺织、成衣和食品等本地工业也有发展。"),
             L("A port economy was already changing before 1941.", "港口經濟在 1941 年前已經在變。", "港口经济在 1941 年前已经在变。")),
            ("e2", L("Occupation", "日佔", "日占"), L("Japanese occupation from 1941 to 1945 brought scarcity and military yen.", "1941 至 1945 年日佔時期帶來短缺和軍票。", "1941 至 1945 年日占时期带来短缺和军票。"), "cinnabar",
             L("Hong Kong was liberated in August 1945.", "香港在 1945 年 8 月重光。", "香港在 1945 年 8 月重光。"),
             L("Recovery started from a damaged trading city.", "恢復從受損的貿易城市開始。", "恢复从受损的贸易城市开始。")),
            ("e3", L("Industry", "工業", "工业"), L("From the 1950s to the 1970s Hong Kong became an industrial centre.", "1950 至 1970 年代香港成為工業中心。", "1950 至 1970 年代香港成为工业中心。"), "jade",
             L("Labour and capital from the mainland mattered.", "來自內地的勞動力和資金很重要。", "来自内地的劳动力和资金很重要。"),
             L("Harbour, law and trade networks also counted.", "港口、法制和貿易網絡也很重要。", "港口、法制和贸易网络也很重要。")),
            ("e4", L("Finance", "金融", "金融"), L("From the 1970s the city shifted towards finance and services.", "1970 年代起香港轉向金融和服務業。", "1970 年代起香港转向金融和服务业。"), "ink",
             L("After 1978 some factories moved across the border.", "1978 年後部分工廠遷往境外。", "1978 年后部分工厂迁往境外。"),
             L("Falling factory jobs could sit beside rising trade.", "工廠職位減少可以與貿易上升同時出現。", "工厂职位减少可以与贸易上升同时出现。")),
        ],
        also=["interwar-hk", "japanese-occupation"],
    ))
    write_diag(flow4(
        "hk-housing-welfare-gov", "hong-kong-20th-century", "postwar-return",
        L("Housing, education and clean government", "房屋、教育與廉潔政府", "房屋、教育与廉洁政府"),
        L("Shek Kip Mei, new towns, free education and the ICAC.", "石硤尾、新市鎮、免費教育與廉政公署。", "石硖尾、新市镇、免费教育与廉政公署。"),
        [
            ("s1", L("1953 fire", "1953年大火", "1953年大火"), L("The public housing programme began after the 1953 Shek Kip Mei fire.", "1953 年石硤尾大火後開始發展公營房屋。", "1953 年石硖尾大火后开始发展公营房屋。"), "cinnabar",
             L("Refugees and crowding had already strained housing.", "難民和擠迫早已令房屋緊張。", "难民和挤迫早已令房屋紧张。"),
             L("A fire photograph is evidence of a turning point.", "火災照片是轉捩點的證據。", "火灾照片是转折点的证据。")),
            ("s2", L("New towns", "新市鎮", "新市镇"), L("Tsuen Wan, Sha Tin and Tuen Mun housed a growing population.", "荃灣、沙田和屯門安置增長的人口。", "荃湾、沙田和屯门安置增长的人口。"), "ochre",
             L("Planned towns needed transport as well as flats.", "規劃市鎮需要交通，也不只是樓宇。", "规划市镇需要交通，也不只是楼宇。"),
             L("Ask who moved and what they left behind.", "要問誰遷入、誰留下甚麼。", "要问谁迁入、谁留下什么。")),
            ("s3", L("Education", "教育", "教育"), L("Nine-year free education began in 1978.", "九年免費教育在 1978 年開始。", "九年免费教育在 1978 年开始。"), "jade",
             L("Free education expanded in the 1970s.", "免費教育在 1970 年代擴展。", "免费教育在 1970 年代扩展。"),
             L("Schooling changed life chances for factory families.", "教育改變工廠家庭的出路。", "教育改变工厂家庭的出路。")),
            ("s4", L("ICAC 1974", "1974年廉署", "1974年廉署"), L("The ICAC was set up in 1974.", "廉政公署在 1974 年成立。", "廉政公署在 1974 年成立。"), "ink",
             L("Clean government became a public demand.", "廉潔政府成為公眾要求。", "廉洁政府成为公众要求。"),
             L("Governance reform sat beside housing and schools.", "管治改革與房屋、學校並行。", "管治改革与房屋、学校并行。")),
        ],
    ))
    write_diag(flow4(
        "hk-cultural-identity", "hong-kong-20th-century", "popular-culture",
        L("Hong Kong popular culture", "香港普及文化", "香港普及文化"),
        L("East-meets-West film, songs, television and identity.", "中西交匯的電影、歌曲、電視與身份。", "中西交汇的电影、歌曲、电视与身份。"),
        [
            ("p1", L("Film", "電影", "电影"), L("Cantonese and Mandarin films, later kung-fu cinema, reached local and overseas audiences.", "粵語和國語電影、後來的功夫片，接觸本地和海外觀眾。", "粤语和国语电影、后来的功夫片，接触本地和海外观众。"), "cinnabar",
             L("Cinema carried Hong Kong stories abroad.", "電影把香港故事帶到外地。", "电影把香港故事带到外地。"),
             L("A film still is evidence of taste, not of every viewer.", "電影劇照是口味的證據，不是每個觀眾的全部。", "电影剧照是口味的证据，不是每个观众的全部。")),
            ("p2", L("TV 1967", "1967年電視", "1967年电视"), L("Television Broadcasts Limited began free-to-air broadcasting in 1967.", "電視廣播有限公司在 1967 年開始免費電視廣播。", "电视广播有限公司在 1967 年开始免费电视广播。"), "ochre",
             L("Television dramas entered everyday leisure.", "電視劇進入日常消閒。", "电视剧进入日常消闲。"),
             L("Mass media helped form a shared city culture.", "大眾傳媒協助形成共同的城市文化。", "大众传媒协助形成共同的城市文化。")),
            ("p3", L("Songs", "流行曲", "流行曲"), L("Popular songs mixed Chinese and Western styles.", "流行曲混合中西風格。", "流行曲混合中西风格。"), "jade",
             L("Cantopop later became a local voice.", "粵語流行曲後來成為本地聲音。", "粤语流行曲后来成为本地声音。"),
             L("Listen for language as well as melody.", "既聽旋律，也聽語言。", "既听旋律，也听语言。")),
            ("p4", L("Identity", "身份", "身份"), L("Culture reflected refugee experience, factory work, youth life and a growing local identity.", "文化反映難民經驗、工廠工作、青年生活和逐漸形成的本地身份。", "文化反映难民经验、工厂工作、青年生活和逐渐形成的本地身份。"), "ink",
             L("East-meets-West was lived, not only advertised.", "中西交匯是生活經驗，不只是宣傳。", "中西交汇是生活经验，不只是宣传。"),
             L("Use culture as historical evidence, with care.", "小心把文化當作歷史證據。", "小心把文化当作历史证据。")),
        ],
    ))
    write_diag(flow4(
        "hk-joint-declaration-handover", "hong-kong-20th-century", "postwar-return",
        L("Joint Declaration, Basic Law and 1997", "聯合聲明、基本法與 1997 年", "联合声明、基本法与 1997 年"),
        L("Three documents and the return under ‘one country, two systems’.", "三份文件，以及在「一國兩制」下回歸。", "三份文件，以及在「一国两制」下回归。"),
        [
            ("j1", L("Lease 1997", "1997年租約", "1997年租约"), L("The New Territories lease was due to expire in 1997.", "新界租約於 1997 年屆滿。", "新界租约于 1997 年届满。"), "ochre",
             L("By the 1980s water, transport and housing already linked the whole territory.", "到 1980 年代，供水、交通和住屋已把全港連成一體。", "到 1980 年代，供水、交通和住屋已把全港连成一体。"),
             L("The date concerned more than one leased district.", "這個日期涉及的不只是一塊租地。", "这个日期涉及的不只是一块租地。")),
            ("j2", L("1984", "1984年", "1984年"), L("The Sino-British Joint Declaration of 1984 set out arrangements for the whole of Hong Kong.", "1984 年《中英聯合聲明》為整個香港作出安排。", "1984 年《中英联合声明》为整个香港作出安排。"), "jade",
             L("It stated China’s basic policies.", "聲明列出中國的基本方針政策。", "声明列出中国的基本方针政策。"),
             L("Distinguish the lease parties from the declaring governments.", "分辨訂立租約的雙方與發表聲明的政府。", "分辨订立租约的双方与发表声明的政府。")),
            ("j3", L("1990", "1990年", "1990年"), L("The National People’s Congress adopted the Basic Law in 1990.", "全國人民代表大會在 1990 年通過《基本法》。", "全国人民代表大会在 1990 年通过《基本法》。"), "ink",
             L("The Basic Law is the constitutional document of the HKSAR.", "《基本法》是香港特別行政區的憲制文件。", "《基本法》是香港特别行政区的宪制文件。"),
             L("A legislature enacted the law; governments had made the declaration.", "立法機關制定法律；政府發表聲明。", "立法机关制定法律；政府发表声明。")),
            ("j4", L("1 July 1997", "1997年7月1日", "1997年7月1日"), L("The HKSAR was established on 1 July 1997 under ‘one country, two systems’.", "香港特別行政區在 1997 年 7 月 1 日在「一國兩制」下成立。", "香港特别行政区在 1997 年 7 月 1 日在「一国两制」下成立。"), "cinnabar",
             L("The Basic Law came into effect that day.", "《基本法》在當天生效。", "《基本法》在当天生效。"),
             L("The return completed a political, not only a ceremonial, change.", "回歸完成的是政治轉變，不只是儀式。", "回归完成的是政治转变，不只是仪式。")),
        ],
    ))


def main():
    for builder in [
        sim_wwi, sim_1930s, sim_wwii, sim_post1945,
        sim_cold_europe, sim_flashpoints, sim_sino_soviet, sim_1989,
        sim_un, sim_hk_urban, sim_hk_role,
    ]:
        write_sim(builder())
    build_diagrams()


if __name__ == "__main__":
    main()
