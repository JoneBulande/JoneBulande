"""
Generates dark_mode.svg and light_mode.svg (ASCII portrait + info panel).
today.py later fills in the live GitHub numbers.

Usage: python tools/make_svg.py path/to/photo.png
"""
import sys
from html import escape
from PIL import Image, ImageOps, ImageEnhance

COLS, ROWS = 34, 25          # portrait size in characters (20px line height)
RAMP = " .`'^\",:;Il!i><~+_-?][}{1)(|/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"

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


def ascii_art(path, invert):
    img = Image.open(path).convert("L")
    img = ImageOps.fit(img, (COLS, ROWS), centering=(0.5, 0.5))
    img = ImageOps.autocontrast(img, cutoff=2)
    img = ImageEnhance.Contrast(img).enhance(1.3)
    img = img.point(lambda p: int(255 * (p / 255) ** 0.6))  # brighten dark scenes
    # characters are ~2x taller than wide, so the source was fitted to COLS x ROWS at aspect 2:1 on purpose
    ramp = RAMP if not invert else RAMP[::-1]
    # dark theme: bright pixels = dense chars; light theme: dark pixels = dense chars
    px = img.load()
    lines = []
    for y in range(ROWS):
        row = ""
        for x in range(COLS):
            v = px[x, y] / 255
            if invert:
                v = 1 - v
            row += RAMP[int(v * (len(RAMP) - 1))]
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
        f'<text x="15" y="30" fill="{t["fg"]}" class="ascii">',
    ]
    for i, line in enumerate(art):
        out.append(f'<tspan x="15" y="{30 + 20 * i}">{escape(line)}</tspan>')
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
