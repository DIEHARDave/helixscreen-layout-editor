"""Generate the HelixScreen Layout Editor logos and favicons.

Usage: python make_logo.py Poppins-Bold.ttf OUTPUT_DIR

The mark is a printer touchscreen showing a HelixScreen home layout (navbar
on the left, widget tiles); one teal widget is lifted out of its dashed slot
and dragged by a cursor. It is drawn like the PrintWarden and Printer Plugins
Manager marks (flat, ink outlines), so the Printer Tools logos look like one
family. The wordmark is Poppins Bold (SIL OFL), converted to outlines, with a
teal HELIXSCREEN tag.

Small sizes: 32-48 px drop the navbar dots and the widget's chart line;
16 px keeps the screen, two tiles, the lifted widget and the cursor.
favicon.svg holds the light and dark small mark and follows the browser's
color scheme. Dark variants (-dark) give the outer outline a light edge.
PNG and ICO output needs resvg-py and Pillow (pip install resvg-py pillow).
"""
import io, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

FONT, OUT = sys.argv[1], sys.argv[2]
NAME, TITLE = "helixscreen-layout-editor", "HelixScreen Layout Editor"

INK = "#1b2632"
SLATE_D = "#243241"
SLATE = "#3a4e63"
SLATE_L = "#5a7189"
GLASS = "#12202e"
TEAL = "#22b8a0"
WHITE = "#ffffff"
LIGHT = "#eef2f6"
BG_DARK = "#0f1720"
EDGE_DARK = "#7590ad"
ACCENT = TEAL

# screen x 47..353, y 79..319; lifted widget and cursor reach x 362, y 340
MARK_VIEW = (42, 40, 320, 320)


def f(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s == "-0" else s


def cursor(x, y, s, sw):
    p = [(0, 0), (0, 60), (15, 46), (26, 70), (38, 64), (27, 41), (47, 41)]
    d = "M" + "L".join(f"{f(x+a*s)} {f(y+b*s)}" for a, b in p) + "Z"
    return f'<path id="cursor" d="{d}" fill="{WHITE}" stroke="{INK}" stroke-width="{f(sw)}" stroke-linejoin="round"/>'


def mark(uid, small=False, tiny=False, dark=False):
    small = small or tiny
    edge = EDGE_DARK if dark else INK   # outer outline: ink vanishes on dark backgrounds
    k = 1.7 if tiny else 1.4 if small else 1.0
    o = ['<g id="layout-editor-mark">']
    o.append(f'<rect id="bezel" x="52" y="84" width="296" height="230" rx="22" fill="{SLATE}" stroke="{edge}" stroke-width="{f(10*k)}"/>')
    o.append(f'<rect id="display" x="70" y="102" width="260" height="194" rx="8" fill="{GLASS}" stroke="{INK}" stroke-width="{f(5*k)}"/>')
    if tiny:
        tiles = [(84, 116, 104, 76), (84, 202, 70, 80)]
    else:
        o.append(f'<rect id="navbar" x="76" y="108" width="26" height="182" rx="5" fill="{SLATE_D}"/>')
        if not small:
            for i in range(4):
                o.append(f'<circle cx="89" cy="{130+i*44}" r="7" fill="{TEAL if i == 0 else SLATE_L}"/>')
        tiles = [(110, 108, 100, 84, 0), (218, 108, 106, 38, 0), (218, 154, 52, 38, 0), (110, 200, 52, 90, 0)]
        tiles = [t[:4] for t in tiles]
    for x, y, w, h in tiles:
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{SLATE_L}"/>')
    if not tiny:
        # the widget's empty slot
        o.append(f'<rect id="slot" x="173" y="203" width="148" height="84" rx="8" fill="none" stroke="{TEAL}" stroke-width="{f(5*k)}" stroke-dasharray="12 9"/>')
    # lifted widget with its shadow
    wx, wy, ww, wh = 186, 200, 158, 96
    o.append(f'<rect x="{wx+10}" y="{wy+14}" width="{ww}" height="{wh}" rx="10" fill="#000" opacity="0.35"/>')
    o.append(f'<rect id="widget" x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="10" fill="{TEAL}" stroke="{INK}" stroke-width="{f(8*k)}"/>')
    if not small:
        o.append(f'<path d="M206 270L236 236L258 256L290 222L322 252" fill="none" stroke="{WHITE}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>')
    o.append(cursor(296, 252, 1.25 if small else 1.15, 6 * k))
    o.append("</g>")
    return "\n".join(o)


# ---------------- shared lockup code (same in helix-plugin-manager's make_web_logo.py) ----------------
_FONT = TTFont(FONT)


def glyphs(text, x, baseline, size, tracking=-0.01):
    gs, cmap = _FONT.getGlyphSet(), _FONT.getBestCmap()
    s = size / _FONT["head"].unitsPerEm
    ds, box, px = [], None, x
    for ch in text:
        g = gs[cmap[ord(ch)]]
        sp, bp = SVGPathPen(gs, ntos=lambda v: f(v)), BoundsPen(gs)
        t = (s, 0, 0, -s, px, baseline)
        g.draw(TransformPen(sp, t))
        g.draw(TransformPen(bp, t))
        ds.append(sp.getCommands())
        if bp.bounds:
            b = bp.bounds
            box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
        px += g.width * s + tracking * size
    return "".join(ds), box, px


def wordmark(w1, w2, tag, x, baseline, size, dark):
    """w1 in ink/light, w2 in the accent, a tag under it right-aligned with
    the ink. Returns svg and the ink box (tag included)."""
    d1, b1, x1 = glyphs(w1, x, baseline, size)
    d2, b2, _ = glyphs(w2, x1 + 0.25 * size, baseline, size)
    box = (b1[0], min(b1[1], b2[1]), b2[2], max(b1[3], b2[3]))
    k = size / 128
    ts, pad, h, gap = 40 * k, 16 * k, 56 * k, 11 * k
    _, _, end = glyphs(tag, 0, 0, ts, 0.02)
    rw = end - 0.02 * ts + 2 * pad
    rx, top = box[2] - rw, box[3] + gap
    dt, _, _ = glyphs(tag, rx + pad, top + h / 2 + 0.35 * ts, ts, 0.02)
    svg = (f'<g id="wordmark" aria-label="{TITLE}"><path fill="{LIGHT if dark else SLATE_D}" d="{d1}"/>'
           f'<path fill="{ACCENT}" d="{d2}"/><g id="tag"><rect x="{f(rx)}" y="{f(top)}" width="{f(rw)}" height="{f(h)}" '
           f'rx="{f(12*k)}" fill="{ACCENT}"/><path fill="{WHITE}" d="{dt}"/></g></g>')
    return svg, (box[0], box[1], box[2], top + h)


def doc(vb, body, w=None, h=None, bg=None):
    x, y, vw, vh = vb
    back = f'<rect x="{f(x)}" y="{f(y)}" width="{f(vw)}" height="{f(vh)}" fill="{bg}"/>\n' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{f(x)} {f(y)} {f(vw)} {f(vh)}" width="{f(w or vw)}" height="{f(h or vh)}">\n'
            f"<title>{TITLE}</title>\n{back}{body}\n</svg>\n")


def place(svg, x, y, size):
    k = size / MARK_VIEW[2]
    return f'<g transform="translate({f(x - MARK_VIEW[0]*k)} {f(y - MARK_VIEW[1]*k)}) scale({f(k)})">{svg}</g>'


def build(w1, w2, tag):
    files = {}
    for dark in (False, True):
        sfx = "-dark" if dark else ""
        files[f"{NAME}-mark{sfx}.svg"] = doc(MARK_VIEW, mark("m", dark=dark))
        files[f"{NAME}-mark-small{sfx}.svg"] = doc(MARK_VIEW, mark("s", small=True, dark=dark))
        files[f"{NAME}-mark-tiny{sfx}.svg"] = doc(MARK_VIEW, mark("t", tiny=True, dark=dark))
    # favicon.svg: one file, follows the browser's color scheme
    files["favicon.svg"] = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(map(str, MARK_VIEW))}">\n<title>{TITLE}</title>\n'
        '<style>.d{display:none}@media (prefers-color-scheme: dark){.l{display:none}.d{display:inline}}</style>\n'
        f'<g class="l">{mark("fl", small=True)}</g>\n<g class="d">{mark("fd", small=True, dark=True)}</g>\n</svg>\n')
    PAD, MS, GAP, WS = 24, 240, 28, 112
    SMS, SWS, SGAP = 260, 96, 20
    for dark in (False, True):
        sfx = "-dark" if dark else ""
        _, box = wordmark(w1, w2, tag, 0, 0, WS, dark)
        base = PAD + MS / 2 - (box[1] + box[3]) / 2
        wm, box = wordmark(w1, w2, tag, PAD + MS + GAP - box[0], base, WS, dark)
        files[f"{NAME}-logo{sfx}.svg"] = doc((0, 0, box[2] + PAD, MS + 2 * PAD), place(mark("h", dark=dark), PAD, PAD, MS) + "\n" + wm)
        _, box = wordmark(w1, w2, tag, 0, 0, SWS, dark)
        W = max(SMS, box[2] - box[0]) + 2 * PAD
        wm, box = wordmark(w1, w2, tag, W / 2 - (box[0] + box[2]) / 2, PAD + SMS + SGAP - box[1], SWS, dark)
        files[f"{NAME}-logo-stacked{sfx}.svg"] = doc((0, 0, W, box[3] + PAD), place(mark("v", dark=dark), (W - SMS) / 2, PAD, SMS) + "\n" + wm)
    for n, svg in files.items():
        open(f"{OUT}/{n}", "w", encoding="utf-8").write(svg)

    try:
        import resvg_py
        from PIL import Image
    except ImportError:
        print("resvg-py / Pillow missing: SVGs only")
        return

    def png(svg, w, h=None):
        i = svg.index(' width="')
        svg = svg[:i] + f' width="{w}" height="{h or w}"' + svg[svg.index(">", i):]
        return bytes(resvg_py.svg_to_bytes(svg_string=svg))

    def save(n, data):
        open(f"{OUT}/{n}", "wb").write(data)

    for dark in (False, True):
        sfx = "-dark" if dark else ""
        imgs = []
        for s in (16, 32, 48):
            data = png(files[f"{NAME}-mark-tiny{sfx}.svg" if s == 16 else f"{NAME}-mark-small{sfx}.svg"], s)
            save(f"favicon{sfx}-{s}.png", data)
            imgs.append(Image.open(io.BytesIO(data)).convert("RGBA"))
        imgs[-1].save(f"{OUT}/favicon{sfx}.ico", sizes=[(16, 16), (32, 32), (48, 48)], append_images=imgs[:-1])
        for s in (192, 512):
            save(f"icon{sfx}-{s}.png", png(files[f"{NAME}-mark{sfx}.svg"], s))
        m = 180 * 0.1
        save(f"apple-touch-icon{sfx}.png", png(doc((0, 0, 180, 180), place(mark("a", dark=dark), m, m, 180 - 2 * m),
                                                    bg=BG_DARK if dark else LIGHT), 180))
        for n in (f"{NAME}-logo{sfx}", f"{NAME}-logo-stacked{sfx}"):
            vb = [float(v) for v in files[n + ".svg"].split('viewBox="')[1].split('"')[0].split()]
            save(n + ".png", png(files[n + ".svg"], round(vb[2] * 2), round(vb[3] * 2)))
    print("wrote", len(files), "SVGs + PNGs/ICO to", OUT)


build("Layout", "Editor", "HELIXSCREEN")
