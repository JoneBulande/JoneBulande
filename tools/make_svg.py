"""
Generates dark_mode.svg and light_mode.svg (ASCII portrait + info panel).
today.py later fills in the live GitHub numbers.

Usage: python tools/make_svg.py tools/lain-avatar.jpg
"""
import sys
from html import escape
from PIL import Image, ImageOps, ImageEnhance, ImageDraw

COLS, ROWS = 68, 50          # portrait size in characters (8px font, 10px line height)
ART_FONT, ART_LH = 8, 10
ART_COLOR = None             # e.g. '#e5738f' to tint the portrait; None = theme text colour
RAMP = " .:-=+*#%@"   # few levels + error diffusion = dithered look

INFO = {
    "title": "jone@bulande",
    "top": [
        ("OS", "Windows, Linux"),
        ("Host", "Mozambique"),
        ("Kernel", "Full Stack Developer (MERN + Flutter)"),
        ("IDE", "VSCode"),
    ],
    "langs": [
        ("Languages.Programming", "JavaScript, TypeScript, Dart"),
        ("Languages.Computer", "HTML, CSS, JSON, YAML"),
        ("Languages.Real", "Portuguese, English"),
    ],
    "hobbies": [
        ("Stack.Web", "React, Node.js, Express, MongoDB"),
        ("Stack.Mobile", "Flutter, Riverpod / Bloc, Firebase"),
    ],
    "contact": [
        ("LinkedIn", "JoneBulande"),
        ("GitHub", "JoneBulande"),
    ],
}
W = 985
X = 370
THEMES = {
    "dark_mode.svg": dict(bg="#161b22", fg="#c9d1d9", key="#ffa657", value="#a5d6ff", add="#3fb950", dele="#f85149", cc="#616e7f", invert=False),
    "light_mode.svg": dict(bg="#f6f8fa", fg="#24292f", key="#953800", value="#0a3069", add="#1a7f37", dele="#cf222e", cc="#c2cfde", invert=True),
}


def ascii_art(path, invert=False):
    """Floyd-Steinberg dithered ASCII. Dark theme: light areas dense. Light theme: dark areas dense (invert=True)."""
    img = Image.open(path).convert("L")
    if not invert:
        # dark theme: light areas (face, neck) are drawn dense, dark areas (hair, outlines) stay faint,
        # and the white background is removed entirely
        orig = img.copy()
        w, h = img.size
        for pt in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w - 1, h // 2), (0, h // 2)]:
            if img.getpixel(pt) > 200:
                ImageDraw.floodfill(img, pt, 0, thresh=40)
        o, f = orig.load(), img.load()
        out = Image.new("L", (w, h))
        po = out.load()
        for yy in range(h):
            for xx in range(w):
                changed = f[xx, yy] == 0 and o[xx, yy] > 200
                po[xx, yy] = 0 if changed else int(255 * (0.22 + 0.78 * o[xx, yy] / 255))
        img = out
    # a character cell is ~4.8px wide x 10px tall at 8px font, so crop to that visual ratio first
    img = ImageOps.fit(img, (COLS * 48, ROWS * 100), centering=(0.5, 0.5))
    img = img.resize((COLS, ROWS), Image.LANCZOS)
    img = ImageOps.autocontrast(img, cutoff=1)
    n = len(RAMP) - 1
    v = [[(1 - img.getpixel((x, y)) / 255) if invert else img.getpixel((x, y)) / 255 for x in range(COLS)] for y in range(ROWS)]
    lines = []
    for y in range(ROWS):
        row = ""
        for x in range(COLS):
            old = v[y][x]
            lvl = min(n, max(0, round(old * n)))
            err = old - lvl / n
            row += RAMP[lvl]
            if x + 1 < COLS: v[y][x + 1] += err * 7 / 16
            if y + 1 < ROWS:
                if x > 0: v[y + 1][x - 1] += err * 3 / 16
                v[y + 1][x] += err * 5 / 16
                if x + 1 < COLS: v[y + 1][x + 1] += err * 1 / 16
        lines.append(row.rstrip())
    return lines


def dots(label_len, total=60, value_len=0):
    n = max(2, total - label_len - value_len)
    return " " + "." * n + " "


def kv(y, key, value, vid=None, did=None, total=54):
    if key == "Uptime":
        pass
    label = key
    parts = key.split(".")
    keyspans = '.'.join(f'<tspan class="key">{p}</tspan>' for p in parts)
    vtxt = value
    d = dots(len(label) + 1, total, len(vtxt) if not vid else 26)
    did_attr = f' id="{did}"' if did else ""
    vid_attr = f' id="{vid}"' if vid else ""
    return (f'<tspan x="{X}" y="{y}" class="cc">. </tspan>{keyspans}:'
            f'<tspan class="cc"{did_attr}>{d}</tspan><tspan class="value"{vid_attr}>{escape(vtxt)}</tspan>')


def header(y, title, total=56):
    fill = "—" * max(2, total - len(title) - 3)
    return f'<tspan x="{X}" y="{y}">{escape(title)}</tspan> -{fill}-—-'


def build(theme, art):
    t = THEMES[theme]
    out = [
        "<?xml version='1.0' encoding='UTF-8'?>",
        f'<svg xmlns="http://www.w3.org/2000/svg" font-family="ConsolasFallback,Consolas,monospace" width="{W}px" height="530px" font-size="16px">',
        "<style>",
        "@font-face {", "src: local('Consolas'), local('Consolas Bold');", "font-family: 'ConsolasFallback';",
        "font-display: swap;", "-webkit-size-adjust: 109%;", "size-adjust: 109%;", "}",
        f".key {{fill: {t['key']};}}", f".value {{fill: {t['value']};}}", f".addColor {{fill: {t['add']};}}",
        f".delColor {{fill: {t['dele']};}}", f".cc {{fill: {t['cc']};}}", "text, tspan {white-space: pre;}", "</style>",
        f'<rect width="{W}px" height="530px" fill="{t["bg"]}" rx="15"/>',
        f'<text x="15" y="30" fill="{ART_COLOR or t["fg"]}" class="ascii" font-size="{ART_FONT}px">',
    ]
    for i, line in enumerate(art):
        out.append(f'<tspan x="15" y="{30 + ART_LH * i}">{escape(line)}</tspan>')
    out.append("</text>")
    out.append(f'<text x="{X}" y="30" fill="{t["fg"]}">')
    y = 30
    out.append(header(y, INFO["title"])); y += 20
    for k, v in INFO["top"]:
        if k == "Uptime":
            out.append(kv(y, k, "0 years, 0 months, 0 days", "age_data", "age_data_dots"))
        else:
            out.append(kv(y, k, v))
        y += 20
    for group in ("langs", "hobbies"):
        out.append(f'<tspan x="{X}" y="{y}" class="cc">. </tspan>'); y += 20
        for k, v in INFO[group]:
            out.append(kv(y, k, v)); y += 20
    y += 20
    out.append(header(y, "- Contact")); y += 20
    for k, v in INFO["contact"]:
        out.append(kv(y, k, v)); y += 20
    y = 450
    out.append(header(y, "- GitHub Stats")); y += 20
    out.append(
        f'<tspan x="{X}" y="{y}" class="cc">. </tspan><tspan class="key">Repos</tspan>:<tspan class="cc" id="repo_data_dots"> .... </tspan>'
        '<tspan class="value" id="repo_data">—</tspan> {<tspan class="key">Contributed</tspan>: <tspan class="value" id="contrib_data">—</tspan>} | '
        '<tspan class="key">Stars</tspan>:<tspan class="cc" id="star_data_dots"> ........... </tspan><tspan class="value" id="star_data">—</tspan>')
    y += 20
    out.append(
        f'<tspan x="{X}" y="{y}" class="cc">. </tspan><tspan class="key">Commits</tspan>:<tspan class="cc" id="commit_data_dots"> ................. </tspan>'
        '<tspan class="value" id="commit_data">—</tspan> | <tspan class="key">Followers</tspan>:<tspan class="cc" id="follower_data_dots"> ....... </tspan>'
        '<tspan class="value" id="follower_data">—</tspan>')
    y += 20
    out.append(
        f'<tspan x="{X}" y="{y}" class="cc">. </tspan><tspan class="key">Lines of Code on GitHub</tspan>:<tspan class="cc" id="loc_data_dots">. </tspan>'
        '<tspan class="value" id="loc_data">—</tspan> ( <tspan class="addColor" id="loc_add">—</tspan><tspan class="addColor">++</tspan>, '
        '<tspan id="loc_del_dots"> </tspan><tspan class="delColor" id="loc_del">—</tspan><tspan class="delColor">--</tspan> )')
    out.append("</text>")
    out.append("</svg>")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    photo = sys.argv[1]
    for name, t in THEMES.items():
        with open(name, "w", encoding="utf-8") as f:
            f.write(build(name, ascii_art(photo, t["invert"])))
        print("wrote", name)
