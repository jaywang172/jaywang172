"""產生主頁用的 SVG。改文案只要動 LINES / CARDS，然後跑：python3 scripts/build.py"""
import random
from html import escape
from pathlib import Path

from sprites import BASE, CARD_SPRITES, EYES, MOUTH, SPRITE_COLORS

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

# 對話框台詞：文字（最多約 18 個全形字，"/" 是手機版換行處）、停留秒數、機器人表情
LINES = [
    ("你好，我是 Jay。", 4.5, "happy"),
    ("白天教機器人送藥，/晚上教模型解謎。", 4.5, "open"),
    ("偶爾也做做/視覺小說的工具。", 4, "star"),
    ("那麼，/要走哪一條路線？", 9, "curious"),
]

# 最後一句時，名字方塊會變形成這三個圖示
ROUTES = [
    ("醫療路線", RED, ["..###..", "..###..", "#######", "#######", "#######", "..###..", "..###.."]),
    ("模型路線", BLUE, [".#.#.#.", "#######", ".#...#.", "##.#.##", ".#...#.", "#######", ".#.#.#."]),
    ("日常路線", PINK, [".##.##.", "#######", "#######", "#######", ".#####.", "..###..", "...#..."]),
]

# 專案卡片：檔名、標題、兩行說明、技術、主色、動畫秒數（像素圖在 sprites.py）
CARDS = [
    ("med-robot", "med_robot", "醫院送藥車的離線語音與導航控制", "LLM 下的指令，先過規則式安全檢查", "Python / ROS 2 / llama.cpp", RED, 1.4),
    ("care-rag", "care-rag-prototype", "給居服員的照護問答，附原文引用", "引文在原文裡找不到，就不回答", "Node.js / Gemini API / 零 npm 依賴", GREEN, 2.6),
    ("launch-doctor", "mi300x-launch-doctor", "評估 repo 搬到 AMD ROCm 的難度", "給出分數，順手產生起步用的部署檔", "Python / Gradio / Docker", ORANGE, 1.8),
    ("arc-agi-2", "ARC-AGI-2 實驗紀錄", "Kaggle ARC Prize 2026 解題實驗", "145/172 的成績查出外洩，作廢", "Python / PyTorch / 以 NVARC 為基底", BLUE, 3.0),
    ("renpy-builder", "renpy-galgame-builder", "做 Ren'Py 視覺小說的 Codex skill", "會抓缺圖、錯尺寸和沒去背的立繪", "Python / Pillow / Ren'Py", PINK, 2.8,
     ("缺少的圖片", "錯誤的尺寸", "沒去背的立繪")),
]


def width_em(s):
    return sum(0.28 if c == " " else 0.56 if ord(c) < 0x2E80 else 1 for c in s)


def grid(w, h, c):
    return (f'<defs><pattern id="g" width="{c}" height="{c}" patternUnits="userSpaceOnUse">'
            f'<path d="M{c} 0H0V{c}" fill="none" stroke="{GRID}"/></pattern></defs>'
            f'<rect width="{w}" height="{h}" fill="{INK}"/><rect width="{w}" height="{h}" fill="url(#g)"/>')


def frame(w, h):
    """深色 GitHub 上也看得出邊界的細框"""
    return f'<path d="{notched(1, 1, w-2, h-2)}" fill="none" stroke="#fff" stroke-opacity=".14" stroke-width="2"/>'


def sprite(rows, px, colors=SPRITE_COLORS):
    """同一列同色的像素合併，檔案小很多"""
    paths = {}
    for y, r in enumerate(rows):
        x = 0
        while x < len(r):
            n = 1
            while x + n < len(r) and r[x + n] == r[x]:
                n += 1
            if r[x] != ".":
                paths.setdefault(r[x], []).append(f"M{x*px} {y*px}h{n*px}v{px}h-{n*px}z")
            x += n
    return "".join(f'<path fill="{colors[k]}" d="{"".join(d)}"/>' for k, d in paths.items())


def notched(x, y, w, h, n=6):
    """像素風缺角方框"""
    return (f"M{x+n} {y}h{w-2*n}v{n}h{n}v{h-2*n}h-{n}v{n}h-{w-2*n}v-{n}h-{n}v-{h-2*n}h{n}z")


def show(name, windows, total):
    """只在指定時段（秒）顯示的動畫"""
    pts = [(0, 0)]
    for a, b in windows:
        pts += [(a, 1), (b, 0)]
    seen = {round(t / total * 100, 2): v for t, v in pts}
    return (f"#{name}{{animation:{name} {total}s steps(1) infinite}}@keyframes {name}{{"
            + "".join(f"{t}%{{opacity:{v}}}" for t, v in sorted(seen.items())) + "}")


def hero(mobile=False):
    rnd = random.Random(172)
    c, cols, rows = 18, 47, 30 if mobile else 24
    w, h = c * cols, c * rows
    starts = [0]
    for _, sec, _ in LINES:
        starts.append(starts[-1] + sec)
    total = starts[-1]
    menu = starts[-2]                       # 最後一句開始時，名字變形成選單
    pct = lambda t: f"{t / total * 100:.2f}%"

    # --- 名字方塊：亂序 -> 名字 -> 三條路線的圖示 ---
    cells = []
    for i, ch in enumerate("JAYWANG"):
        for y, row in enumerate(GLYPHS[ch]):
            cells += [(3 + i * 6 + x, 3 + y, PALETTE[i]) for x, bit in enumerate(row) if bit == "1"]
    spots = rnd.sample([(x, y) for x in range(cols) for y in range(13)], len(cells))
    cells.sort()
    targets = []
    for k, (_, color, icon) in enumerate(ROUTES):
        t = [(6 + k * 14 + x, 2 + y, color) for y, r in enumerate(icon) for x, b in enumerate(r) if b == "#"]
        part = len(cells) * (k + 1) // 3 - len(cells) * k // 3
        targets += sorted((t * 9)[:part])
    px = []
    for (x, y, col), (sx, sy), (ix, iy, ic) in zip(cells, spots, targets):
        d = round(x * 0.016 + rnd.random() * 0.3, 2)
        px.append(f'<g class="p" fill="{col}" style="--c:{col};--i:{ic};--x:{(sx-x)*c}px;--y:{(sy-y)*c}px;'
                  f'--u:{(ix-x)*c}px;--v:{(iy-y)*c}px;animation-delay:{d}s">'
                  f'<use href="#q" x="{x*c}" y="{y*c}"/></g>')
    name_path = "".join(f"M{x*c+1} {y*c+1}h17v17h-17z" for x, y, _ in cells)
    dust = "".join(
        f'<rect class="dust" x="{x*c+1}" y="{y*c+1}" width="17" height="17" fill="{rnd.choice(PALETTE)}" style="animation-delay:-{rnd.random()*7:.1f}s"/>'
        for x, y in rnd.sample([(x, y) for x in range(cols) for y in (0, 1, 11, 12)], 16))

    # 掃光以整格為單位，不破壞像素感
    shine = "".join(f'<path fill="#fff" fill-opacity="{o}" d="' + "".join(
        f"M{(12-y)*c+dx} {y*c}h{ww}v{c}h-{ww}z" for y in range(13) for dx, ww in parts) + '"/>'
        for o, parts in ((.55, [(0, 54)]), (.25, [(-18, 18), (54, 18)])))

    # --- 路線選單 ---
    sel = (total - 2 - (menu + 1.4)) / 3
    panels, veils, css = [], [], []
    lfs, lx = (38, 10) if mobile else (25, 36)
    for k, (label, color, _) in enumerate(ROUTES):
        x0 = (3 + k * 14) * c
        a = menu + 1.4 + k * sel
        css.append(show(f"s{k}", [(a, a + sel)], total))
        panels.append(
            f'<path d="{notched(x0, 18, 13*c, 206)}" fill="{color}" fill-opacity=".1"/>'
            f'<g id="s{k}" class="hide"><path d="{notched(x0, 18, 13*c, 206)}" fill="{color}" fill-opacity=".16" stroke="{color}" stroke-width="3"/>'
            f'<path d="M{x0+lx} 187h3v3h3v3h3v3h3v3h-3v3h-3v3h-3v3h-3z" fill="#fff"/></g>'
            f'<text x="{x0+6.5*c}" y="{197 + lfs*.36:.0f}" font-size="{lfs}" font-weight="700" text-anchor="middle" fill="#fff">{label}</text>')
        # 沒選到的路線壓暗
        css.append(show(f"v{k}", [(menu + 1.4 + j*sel, menu + 1.4 + (j+1)*sel - .001) for j in range(3) if j != k], total))
        veils.append(f'<path id="v{k}" class="hide" d="{notched(x0, 18, 13*c, 206)}" fill="{INK}" fill-opacity=".55"/>')

    # --- 對話框 ---
    fs, bh, z = (52, 250, 8) if mobile else (31, 153, 6)
    bx, by, bw = 27, 252, w - 54
    fx, fy = bx + 17, by + bh - 16 - 24 * z      # 機器人左上角（貼齊頭像框底）
    tx = fx + 24 * z + (22 if mobile else 19)
    body, talk, done = [], [], []
    for i, (s, sec, _) in enumerate(LINES):
        a, b = starts[i], starts[i + 1]
        segs = s.split("/") if mobile else [s.replace("/", "")]
        n0, out = 0, ""
        for j, seg in enumerate(segs):
            tw = round(width_em(seg) * fs, 1)
            ty = by + 91 if not mobile else by + (106 + j * 72 if len(segs) > 1 else 142)
            # 打字效果：蓋一塊紙色，從左往右一字一字縮掉（不用動態 clipPath，Safari 比較穩）
            css.append(
                f"@keyframes t{i}{j}{{0%{{transform:none}}"
                + "".join(f"{pct(a + (n0 + n)*.075)}{{transform:scaleX({1 - width_em(seg[:n]) / width_em(seg):.4f})}}"
                          for n in range(1, len(seg) + 1))
                + f"100%{{transform:scaleX(0)}}}}"
                f"#t{i}{j}{{transform:scaleX(0);transform-origin:{tx+tw}px 0;animation:t{i}{j} {total}s step-end infinite}}")
            out += (f'<text x="{tx}" y="{ty}" font-size="{fs}" textLength="{tw}" fill="{TEXT}">{escape(seg)}</text>'
                    f'<rect id="t{i}{j}" x="{tx}" y="{ty-fs*1.1:.0f}" width="{tw}" height="{fs*1.45:.0f}" fill="{PAPER}"/>')
            n0 += len(seg)
        typed = a + n0 * .075
        talk += [(a + n * .3, a + n * .3 + .15) for n in range(int((typed - a) / .3))]
        done.append((typed + .2, b - .05))
        css.append(show(f"l{i}", [(a, b - .001)], total))
        body.append(f'<g id="l{i}"{"" if i == 0 else ' class="hide"'}>{out}</g>')
    css.append(show("nx", done, total))

    # --- 機器人表情：跟著台詞換，偶爾眨眼 ---
    blinks = [(starts[i + 1] - 1.3, starts[i + 1] - 1.15) for i in range(len(LINES))]
    face = [f'<g>{sprite(BASE, z)}</g>']
    for mood in dict.fromkeys(m for _, _, m in LINES):
        win = []
        for i, (_, _, m) in enumerate(LINES):
            if m == mood:
                win += [(starts[i], blinks[i][0]), (blinks[i][1], starts[i + 1] - .001)]
        css.append(show(f"e_{mood}", win, total))
        face.append(f'<g id="e_{mood}"{"" if mood == LINES[0][2] else ' class="hide"'}>{sprite(EYES[mood], z)}</g>')
    css.append(show("blink", blinks, total))
    face.append(f'<g id="blink" class="hide">{sprite(EYES["blink"], z)}</g>')
    css.append(show("mo", talk, total))
    rest, prev = [], 0.0
    for a, b in talk:
        if a > prev:
            rest.append((prev, a))
        prev = b
    css.append(show("ms", rest + [(prev, total)], total))
    face.append(f'<g id="mo" class="hide">{sprite(MOUTH["open"], z)}</g><g id="ms">{sprite(MOUTH["smile"], z)}</g>')

    alt = " ".join(s.replace("/", "") for s, _, _ in LINES)
    plate = fy + 25                     # 頭像框上緣；天線會突出去
    tagw, tagh, tagf = (140, 54, 32) if mobile else (96, 38, 21)
    ease = "animation-timing-function:cubic-bezier(.7,0,.2,1)"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="{FONT}" role="img" aria-labelledby="t">
<title id="t">JAYWANG：{escape(alt)}</title>
<style>
.p{{animation:solve {total}s infinite both}}
@keyframes solve{{0%,{pct(.4)}{{transform:translate(var(--x),var(--y));fill:var(--c);{ease}}}
{pct(1.2)}{{transform:translate(0,var(--y));{ease}}}
{pct(2)},{pct(menu)}{{transform:none;fill:var(--c);{ease}}}
{pct(menu+.9)},{pct(total-2)}{{transform:translate(var(--u),var(--v));fill:var(--i);{ease}}}
{pct(total-1.1)},100%{{transform:translate(var(--x),var(--y));fill:var(--c)}}}}
.dust{{opacity:0;animation:dust 7s infinite}}
@keyframes dust{{50%{{opacity:.16}}}}
#shine{{transform:translateX(-306px);animation:shine {total}s infinite}}
@keyframes shine{{0%,{pct(3.6)}{{transform:translateX(-306px);animation-timing-function:steps(80)}}{pct(5)}{{transform:translateX({w+288}px);animation-timing-function:step-end}}{pct(8)}{{transform:translateX(-306px);animation-timing-function:steps(80)}}{pct(9.4)},100%{{transform:translateX({w+288}px)}}}}
#menu{{opacity:0;animation:menu {total}s infinite}}
@keyframes menu{{0%,{pct(menu+.7)}{{opacity:0}}{pct(menu+1.2)},{pct(total-2)}{{opacity:1}}{pct(total-1.6)},100%{{opacity:0}}}}
.next{{animation:bob .8s steps(2,jump-none) infinite alternate}}
@keyframes bob{{to{{transform:translateY(6px)}}}}
.hide{{opacity:0}}
{"".join(css)}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<defs><g id="q"><rect x="1" y="1" width="17" height="17"/><path d="M1 1h17v3h-14v14h-3z" fill="#fff" fill-opacity=".34"/><path d="M18 4v14h-14v-3h11v-11z" fill="#000" fill-opacity=".2"/></g>
<clipPath id="n"><path d="{name_path}"/></clipPath>
<clipPath id="round"><path d="{notched(0, 0, w, h)}"/></clipPath></defs>
<g clip-path="url(#round)">{grid(w, h, c)}
{dust}
<g id="menu">{"".join(panels)}</g>
{"".join(px)}
{"".join(veils)}
<g clip-path="url(#n)"><g id="shine">{shine}</g></g>
<path d="{notched(bx+6, by+6, bw, bh)}" fill="#000" fill-opacity=".45"/>
<path d="{notched(bx, by, bw, bh)}" fill="{PAPER}"/>
<path d="{notched(bx+7, by+7, bw-14, bh-14)}" fill="none" stroke="{TEXT}" stroke-opacity=".16" stroke-width="2"/>
<path d="{notched(fx-6, plate-6, 24*z+12, by+bh-10-plate+6)}" fill="#4a9fc0"/>
<path d="M{fx} {plate}h{24*z}V{by+bh-16}h-{24*z}z" fill="#bfe0ee"/><path d="M{fx} {(plate+by+bh)//2}h{24*z}V{by+bh-16}h-{24*z}z" fill="#87d8f1"/>
<g shape-rendering="crispEdges" transform="translate({fx} {fy})">{"".join(face)}</g>
<path d="{notched(tx, by-tagh//2, tagw, tagh, 4)}" fill="{RED}"/><text x="{tx+tagw//2}" y="{by+tagf*.36:.0f}" font-size="{tagf}" font-weight="700" text-anchor="middle" fill="#fff">Jay</text>
{"".join(body)}
<g id="nx"><path class="next" d="M{bx+bw-46} {by+bh-34}h22v4h-4v4h-4v4h-6v-4h-4v-4h-4z" fill="{RED}"/></g>
{frame(w, h)}</g></svg>'''


def flipbook(frames, px, sec=1.4):
    """逐格動畫：回傳 (css, svg)"""
    n = len(frames)
    css = (f".f{{opacity:0;animation:f {sec}s steps(1) infinite}}.f0{{opacity:1}}"
           f"@keyframes f{{0%{{opacity:1}}{100/n:.2f}%,100%{{opacity:0}}}}")
    svg = "".join(f'<g class="f f{i}" style="animation-delay:{-sec + i*sec/n:.2f}s">{sprite(fr, px)}</g>'
                  for i, fr in enumerate(frames))
    return css, f'<g shape-rendering="crispEdges">{svg}</g>'


def card(name, title, d1, d2, tech, accent, sec, checks=()):
    w, h = (804 if checks else 400), 144
    frames = CARD_SPRITES[name]
    css, art = flipbook(frames + frames[-1:] * 2 if sec > 2 else frames, 6, sec)   # 慢的那幾張，完成畫面多停一下
    extra = ""
    if checks:      # 寬版卡片右側：逐項打勾
        css += ".k{animation:6s steps(1) infinite both}" + "".join(
            f"@keyframes k{i}{{0%{{opacity:0}}{(1+i*.6)/6*100:.2f}%{{opacity:1}}94%,100%{{opacity:0}}}}" for i in range(len(checks)))
        extra = f'<path d="{notched(524, 20, 232, 104)}" fill="#fff" fill-opacity=".06"/>' + "".join(
            f'<text x="582" y="{52+i*29}" font-size="16" fill="#fff">{escape(t)}</text>'
            f'<path d="M546 {38+i*29}h17v17h-17z" fill="none" stroke="{accent}" stroke-width="2"/>'
            f'<path class="k" style="animation-name:k{i}" d="M547 {45+i*29}h3v3h3v-3h3v-3h3v-3h3v6h-3v3h-3v3h-3v3h-3v-3h-3v-3h-3z" fill="{GREEN}"/>'
            for i, t in enumerate(checks))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h+8}" font-family="{FONT}" role="img" aria-labelledby="t">
<title id="t">{escape(title)}：{escape(d1)}。{escape(d2)}。</title>
<style>{css}.go{{animation:go .8s steps(2,jump-none) infinite alternate}}@keyframes go{{to{{transform:translateX(5px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<defs><pattern id="g" width="12" height="12" patternUnits="userSpaceOnUse"><path d="M12 0H0V12" fill="none" stroke="{accent}" stroke-opacity=".16"/></pattern>
<clipPath id="round"><path d="{notched(0, 0, w, h)}"/></clipPath></defs>
<g clip-path="url(#round)"><rect width="{w}" height="{h}" fill="{INK}"/>
<rect width="120" height="{h}" fill="{accent}" fill-opacity=".2"/><rect width="120" height="{h}" fill="url(#g)"/>
<g transform="translate(12 24)">{art}</g>
<text x="136" y="37" font-size="19" font-weight="700" fill="{accent}">{escape(title)}</text>
<text x="136" y="67" font-size="15" fill="#fff">{escape(d1)}</text>
<text x="136" y="90" font-size="15" fill="#fff">{escape(d2)}</text>
<text x="136" y="122" font-size="13" fill="#a9acbf">{escape(tech)}</text>
{extra}
<path class="go" d="M{w-34} 106h3v3h3v3h3v3h3v3h-3v3h-3v3h-3v3h-3z" fill="{accent}"/>
{frame(w, h)}</g></svg>'''


def trophy_banner(count, repo, note, narrow=False):
    w, h = (400 if narrow else 804), 144
    css, art = flipbook(CARD_SPRITES["trophy"], 6, 1.8)
    # 每個方塊代表一個已進主線的 PR，依序點亮
    dots = "".join(
        f'<g class="d" style="animation-delay:{i*.18:.2f}s" fill="{PALETTE[i % 7]}"><use href="#q" x="{w-42-(count-i)*42}" y="54"/></g>'
        for i in range(count))
    if narrow:
        dots, slots = "", ""
        for i in range(count):
            at = f"translate({140+i*32} 98) scale(.7)"
            slots += f'<rect transform="{at}" x="1" y="1" width="34" height="34" fill="none" stroke="#fff" stroke-opacity=".2"/>'
            dots += (f'<g transform="{at}"><g class="d" style="animation-delay:{i*.18:.2f}s" fill="{PALETTE[i % 7]}">'
                     f'<use href="#q"/></g></g>')
    else:
        slots = "".join(f'<rect x="{w-42-(count-i)*42+1}" y="55" width="34" height="34" fill="none" stroke="#fff" stroke-opacity=".2"/>' for i in range(count))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h+8}" font-family="{FONT}" role="img" aria-labelledby="t">
<title id="t">{escape(repo)}：{escape(note)}</title>
<style>{css}.d{{transform-box:fill-box;transform-origin:center;animation:pop 6s infinite both}}
@keyframes pop{{0%,4%{{transform:scale(0)}}8%{{transform:scale(1.25)}}11%,94%{{transform:none}}98%,100%{{transform:scale(0)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<defs><g id="q"><rect width="36" height="36"/><path d="M0 0h36v5h-31v31h-5z" fill="#fff" fill-opacity=".34"/><path d="M36 5v31h-31v-5h26v-26z" fill="#000" fill-opacity=".2"/></g>
<clipPath id="round"><path d="{notched(0, 0, w, h)}"/></clipPath></defs>
<g clip-path="url(#round)">{grid(w, h, 18)}
<rect width="126" height="{h}" fill="{YELLOW}" fill-opacity=".18"/>
<g transform="translate(15 24)">{art}</g>
<text x="{140 if narrow else 144}" y="{42 if narrow else 68}" font-size="{23 if narrow else 33}" font-weight="700" fill="{YELLOW}">{escape(repo)}</text>
<text x="{140 if narrow else 144}" y="{76 if narrow else 106}" font-size="{18 if narrow else 24}" fill="#fff">{escape(note)}</text>
{slots}{dots}{frame(w, h)}</g></svg>'''


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    (OUT / "hero.svg").write_text(hero(), encoding="utf-8")
    (OUT / "hero-m.svg").write_text(hero(mobile=True), encoding="utf-8")
    # 寬版圖在手機上會縮太小，另外輸出一份窄版（README 用 <picture> 切換）
    for suffix, narrow in (("", False), ("-m", True)):
        (OUT / f"opensource{suffix}.svg").write_text(
            trophy_banner(5, "google/adk-python", "5 個 PR 已進主線", narrow), encoding="utf-8")
    for row in CARDS:
        (OUT / f"{row[0]}.svg").write_text(card(*row), encoding="utf-8")
        if len(row) > 7:
            (OUT / f"{row[0]}-m.svg").write_text(card(*row[:7]), encoding="utf-8")
