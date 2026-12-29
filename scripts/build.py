"""產生主頁用的 SVG。改文案只要動 LINES / CARDS，然後跑：python3 scripts/build.py"""
import random
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
FONT = "'PingFang TC','Microsoft JhengHei','Noto Sans TC','Noto Sans CJK TC','Heiti TC',system-ui,sans-serif"
INK, GRID, PAPER, TEXT = "#14151c", "#242633", "#f7f0e1", "#1d1c24"
# ARC-AGI 的標準色盤
BLUE, RED, GREEN, YELLOW, PINK, ORANGE, SKY = (
    "#1e93ff", "#f93c31", "#4fcc30", "#ffdc00", "#e53aa3", "#ff851b", "#87d8f1")
PALETTE = [BLUE, RED, GREEN, YELLOW, PINK, ORANGE, SKY]

GLYPHS = {
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "10101", "01010"],
    "N": ["10001", "11001", "11001", "10101", "10011", "10011", "10001"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01110"],
}

# 對話框台詞（每句最多 24 個全形字）
LINES = [
    "你好，我是 Jay。",
    "白天教機器人送藥，晚上教模型解謎。",
    "偶爾也做做視覺小說的工具。",
    "那麼，要走哪一條路線？",
]

FACE = [
    ".....yy.....",
    "......k.....",
    "..wwwwwwww..",
    ".wwwwwwwwww.",
    ".wkkkkkkkkw.",
    "bwkekkkkekwb",
    "bwkekkkkekwb",
    ".wkkkmmkkkw.",
    ".wwwwwwwwww.",
    "...wwwwww...",
    ".wwwwrrwwww.",
    ".wwwrrrrwww.",
]


# 專案卡片：檔名、標題、兩行說明、技術、主色、像素圖（兩格動畫）
CARDS = [
    ("med-robot", "med_robot", "醫院送藥車的離線語音與導航控制", "LLM 下的指令，先過規則式安全檢查", "Python / ROS 2 / llama.cpp", RED,
     ["..........", ".wwwwww...", ".wwrrww...", ".wrrrrw...", ".wrrrrw...", ".wwrrww.b.", ".wwwwwwbb.", ".bbbbbbbb.", "..y....y..", ".........."],
     ["..........", "..........", ".wwwwww...", ".wwrrww...", ".wrrrrw...", ".wrrrrw.b.", ".wwrrwwbb.", ".bbbbbbbb.", "..y....y..", ".........."]),
    ("care-rag", "care-rag-prototype", "給居服員的照護問答，附原文引用", "引文在原文裡找不到，就不回答", "Node.js / Gemini API / 零 npm 依賴", GREEN,
     ["..........", "..wwwwww..", "..wggggw..", "..wwwwww..", "..wkkkkw..", "..wwwwww..", "..wkkkkw..", "..wwwwww..", "..wwwwww..", ".........."],
     ["..........", "..wwwwww..", "..wkkkkw..", "..wwwwww..", "..wkkkkw..", "..wwwwww..", "..wggggw..", "..wwwwww..", "..wwwwww..", ".........."]),
    ("launch-doctor", "mi300x-launch-doctor", "評估 repo 搬到 AMD ROCm 的難度", "給出分數，順手產生起步用的部署檔", "Python / Gradio / Docker", ORANGE,
     ["..o.oo.o..", "..........", "o.wwwwww.o", "..yyyyyy..", "o.wkkkkw.o", "o.wkkkkw.o", "..wkkkkw..", "o.wwwwww.o", "..........", "..o.oo.o.."],
     ["..o.oo.o..", "..........", "o.wwwwww.o", "..wkkkkw..", "o.wkkkkw.o", "o.wkkkkw.o", "..yyyyyy..", "o.wwwwww.o", "..........", "..o.oo.o.."]),
    ("arc-agi-2", "ARC-AGI-2 實驗紀錄", "Kaggle ARC Prize 2026 的解題實驗", "拿到 145/172，查出是資料外洩，作廢", "Python / PyTorch / 以 NVARC 為基底", BLUE,
     ["bbb....rrr", "b.b....r.r", "bbb....rrr", "..........", "....yy....", "....yy....", "..........", "ggg....kkk", "g.g....k.k", "ggg....kkk"],
     ["bbb....rrr", "byb....ryr", "bbb....rrr", "..........", "..........", "..........", "..........", "ggg....ppp", "gyg....pyp", "ggg....ppp"]),
    ("renpy-builder", "renpy-galgame-builder", "做 Ren'Py 視覺小說的 Codex skill", "會抓缺圖、錯尺寸和沒去背的立繪", "Python / Pillow / Ren'Py", PINK,
     ["..........", ".pp....pp.", "pwwp..pppp", "pwpppppppp", "pppppppppp", ".pppppppp.", "..pppppp..", "...pppp...", "....pp....", ".........."],
     ["..........", "..........", "..pp..pp..", ".pwpppppp.", ".pppppppp.", ".pppppppp.", "..pppppp..", "...pppp...", "....pp....", ".........."]),
]


def width_em(s):
    return sum(0.56 if ord(c) < 0x2E80 else 1 for c in s)


def grid(w, h, c):
    return (f'<defs><pattern id="g" width="{c}" height="{c}" patternUnits="userSpaceOnUse">'
            f'<path d="M{c} 0H0V{c}" fill="none" stroke="{GRID}"/></pattern></defs>'
            f'<rect width="{w}" height="{h}" fill="{INK}"/><rect width="{w}" height="{h}" fill="url(#g)"/>')


def hero():
    rnd = random.Random(172)
    c, cols, rows = 18, 47, 24
    w, h = c * cols, c * rows
    cells = []
    for i, ch in enumerate("JAYWANG"):
        for y, row in enumerate(GLYPHS[ch]):
            for x, bit in enumerate(row):
                if bit == "1":
                    cells.append((3 + i * 6 + x, 3 + y, PALETTE[i]))
    spots = rnd.sample([(x, y) for x in range(cols) for y in range(13)], len(cells))
    px = []
    for (x, y, col), (sx, sy) in zip(cells, spots):
        d = round(x * 0.018 + rnd.random() * 0.35, 2)
        px.append(f'<rect class="p" x="{x*c+1}" y="{y*c+1}" width="{c-1}" height="{c-1}" fill="{col}" '
                  f'style="--x:{(sx-x)*c}px;--y:{(sy-y)*c}px;animation-delay:{d}s"/>')

    # 台詞：每句佔 slot 秒，輪播
    slot, fs = 4.5, 31
    total = slot * len(LINES)
    bx, by, bw, bh = 27, 252, w - 54, 153
    tx, ty = bx + 158, by + 91
    css, body = [], []
    for i, s in enumerate(LINES):
        tw = round(width_em(s) * fs, 1)
        a, b = i / len(LINES) * 100, (i + 1) / len(LINES) * 100
        typed = a + min(len(s) * 0.075, slot * 0.6) / total * 100
        last = i == len(LINES) - 1
        css.append(
            f"@keyframes t{i}{{0%{{transform:scaleX(0)}}"
            f"{a:.2f}%{{transform:scaleX(0);animation-timing-function:steps({len(s)})}}"
            f"{typed:.2f}%{{transform:scaleX(1)}}{b-0.01:.2f}%{{transform:scaleX(1)}}"
            + ("" if last else f"{b:.2f}%,100%{{transform:scaleX(0)}}") + "}"
            f"#r{i}{{transform-origin:{tx}px 0;animation:t{i} {total}s linear infinite}}")
        body.append(
            f'<clipPath id="c{i}"><rect id="r{i}" class="{"" if i == 0 else "off"}" x="{tx}" y="{ty-36}" width="{tw+4}" height="52"/></clipPath>'
            f'<text clip-path="url(#c{i})" x="{tx}" y="{ty}" font-size="{fs}" textLength="{tw}" fill="{TEXT}">{escape(s)}</text>')

    fc = 9
    colors = {"w": "#ffffff", "k": INK, "e": SKY, "m": SKY, "y": YELLOW, "b": BLUE, "r": RED}
    face = "".join(
        f'<rect class="{ {"e": "eye", "m": "mouth"}.get(k, "") }" x="{x*fc}" y="{y*fc}" width="{fc}" height="{fc}" fill="{colors[k]}"/>'
        for y, r in enumerate(FACE) for x, k in enumerate(r) if k != ".").replace(' class=""', "")

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="{FONT}" role="img" aria-labelledby="t">
<title id="t">JAYWANG：{escape(" ".join(LINES))}</title>
<style>
.p{{animation:solve {total}s infinite both}}
@keyframes solve{{0%,3%{{transform:translate(var(--x),var(--y));animation-timing-function:cubic-bezier(.7,0,.2,1)}}
7%{{transform:translate(0,var(--y));animation-timing-function:cubic-bezier(.7,0,.2,1)}}
11%,92%{{transform:none;animation-timing-function:cubic-bezier(.7,0,.2,1)}}
95%{{transform:translate(0,var(--y));animation-timing-function:cubic-bezier(.7,0,.2,1)}}
98%,100%{{transform:translate(var(--x),var(--y))}}}}
.eye{{transform-box:fill-box;animation:blink 3.7s infinite}}
@keyframes blink{{0%,94%,100%{{opacity:1}}96%,98%{{opacity:0}}}}
.mouth{{animation:talk .36s steps(2,jump-none) infinite}}
@keyframes talk{{to{{opacity:.25}}}}
.next{{animation:bob .9s ease-in-out infinite alternate}}
@keyframes bob{{to{{transform:translateY(5px)}}}}
.off{{transform:scaleX(0)}}
{"".join(css)}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<clipPath id="round"><rect width="{w}" height="{h}" rx="12"/></clipPath>
<g clip-path="url(#round)">{grid(w, h, c)}
{"".join(px)}
<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="6" fill="{PAPER}"/>
<rect x="{bx+18}" y="{by+18}" width="117" height="117" fill="{BLUE}" opacity=".18"/>
<g shape-rendering="crispEdges" transform="translate({bx+22} {by+22})">{face}</g>
<rect x="{tx}" y="{by-17}" width="92" height="36" fill="{RED}"/><text x="{tx+46}" y="{by+8}" font-size="20" font-weight="700" text-anchor="middle" fill="#fff">Jay</text>
{"".join(body)}
<path class="next" d="M{bx+bw-40} {by+bh-32}h20l-10 12z" fill="{RED}"/>
</g></svg>'''


def sprite(rows, px, colors):
    return "".join(f'<rect x="{x*px}" y="{y*px}" width="{px}" height="{px}" fill="{colors[k]}"/>'
                   for y, r in enumerate(rows) for x, k in enumerate(r) if k != ".")


def card(title, d1, d2, tech, accent, a, b):
    w, h = 400, 140
    colors = {"w": "#ffffff", "k": "#4a4d61", "r": RED, "b": BLUE, "g": GREEN,
              "y": YELLOW, "o": ORANGE, "p": PINK, "s": SKY}
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h+8}" font-family="{FONT}" role="img" aria-labelledby="t">
<title id="t">{escape(title)}：{escape(d1)}。{escape(d2)}。</title>
<style>.a{{animation:f 1.6s steps(1) infinite}}.b{{opacity:0;animation:f 1.6s steps(1) -.8s infinite}}
@keyframes f{{0%{{opacity:1}}50%,100%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<clipPath id="round"><rect width="{w}" height="{h}" rx="10"/></clipPath>
<g clip-path="url(#round)"><rect width="{w}" height="{h}" fill="{INK}"/>
<rect width="100" height="{h}" fill="{accent}" opacity=".2"/>
<g shape-rendering="crispEdges" transform="translate(15 35)"><g class="a">{sprite(a, 7, colors)}</g><g class="b">{sprite(b, 7, colors)}</g></g>
<text x="116" y="37" font-size="19" font-weight="700" fill="{accent}">{escape(title)}</text>
<text x="116" y="66" font-size="15" fill="#fff">{escape(d1)}</text>
<text x="116" y="89" font-size="15" fill="#fff">{escape(d2)}</text>
<text x="116" y="119" font-size="13" fill="#a9acbf">{escape(tech)}</text>
</g></svg>'''


TROPHY = [
    "..........", ".yyyyyyyy.", "yywyyyyyyy", "y.wyyyyy.y", "yywyyyyyyy",
    "..yyyyyy..", "...yyyy...", "....yy....", "....yy....", "..oooooo.."]


def trophy_banner(count, repo, note):
    w, h = 804, 150
    # 每個方塊代表一個已進主線的 PR，依序點亮
    dots = "".join(f'<rect class="d" style="animation-delay:{i*.25}s" x="{w-50-(count-i)*38}" y="59" width="32" height="32" fill="{PALETTE[i % 7]}"/>'
                   for i in range(count))
    title = f"{count} 個 PR 已進 {repo} 主線"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="{FONT}" role="img" aria-labelledby="t">
<title id="t">{escape(title)}。{escape(note)}</title>
<style>.d{{transform-box:fill-box;transform-origin:center;animation:pop 5s infinite both}}
@keyframes pop{{0%{{transform:scale(0)}}5%{{transform:scale(1.25)}}8%,92%{{transform:none}}97%,100%{{transform:scale(0)}}}}
.t{{animation:hop 1.2s steps(2,jump-none) infinite alternate}}@keyframes hop{{to{{transform:translateY(-6px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<clipPath id="round"><rect width="{w}" height="{h}" rx="10"/></clipPath>
<g clip-path="url(#round)">{grid(w, h, 18)}
<rect width="140" height="{h}" fill="{YELLOW}" opacity=".2"/>
<g shape-rendering="crispEdges" transform="translate(25 33)"><g class="t">{sprite(TROPHY, 9, {"y": YELLOW, "w": "#ffffff", "o": ORANGE})}</g></g>
<text x="166" y="69" font-size="32" font-weight="700" fill="{YELLOW}">{escape(repo)}</text>
<text x="166" y="108" font-size="24" fill="#fff">{escape(note)}</text>
{dots}</g></svg>'''


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    (OUT / "hero.svg").write_text(hero(), encoding="utf-8")
    for name, *rest in CARDS:
        (OUT / f"{name}.svg").write_text(card(*rest), encoding="utf-8")
    (OUT / "opensource.svg").write_text(
        trophy_banner(5, "google/adk-python", "5 個 PR 已進主線"), encoding="utf-8")
