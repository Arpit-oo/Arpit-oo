"""Generate the README art (hero, quote card, divider, hidden scenario card).

All text is converted to vector paths so it renders identically on GitHub
(SVGs loaded through <img> can't fetch web fonts).

Usage:
  python scripts/art/build.py <font_dir>

<font_dir> must contain (all from google/fonts, OFL):
  ShipporiMinchoB1-ExtraBold.ttf, ShipporiMinchoB1-Bold.ttf,
  DMMono-Medium.ttf, YujiBoku-Regular.ttf
"""
import math
import pathlib
import random
import sys

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

FONT_DIR = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "../_fonts")
OUT = pathlib.Path(__file__).resolve().parents[2] / "assets"

# palette: washi paper, sumi ink, one vermilion
PAPER = "#f4efe6"
PAPER_D = "#e9e1d3"
INK = "#1e1a17"
INK_S = "#4a433d"
VERM = "#c8381f"
VERM_D = "#9e2a17"
SKY_T = "#d5dded"
SKY_M = "#e6e6ec"
SNOW = "#ffffff"
SNOW_SH = "#c9d3e3"
STRAW = "#d9b26a"
STRAW_D = "#b88f45"
SHIBA = "#d8843d"
SHIBA_D = "#b8682a"
CREAM = "#f7e9d2"


class Font:
    def __init__(self, name):
        self.tt = TTFont(FONT_DIR / name)
        self.gs = self.tt.getGlyphSet()
        self.cmap = self.tt.getBestCmap()
        self.upm = self.tt["head"].unitsPerEm
        self.cache = {}

    def glyph(self, ch):
        if ch not in self.cache:
            gname = self.cmap.get(ord(ch))
            if gname is None:
                gname = self.cmap[ord("?")]
            pen = SVGPathPen(self.gs)
            self.gs[gname].draw(pen)
            self.cache[ch] = (pen.getCommands(), self.gs[gname].width)
        return self.cache[ch]

    def width(self, s, size, tracking=0):
        k = size / self.upm
        return sum(self.glyph(c)[1] * k + tracking for c in s) - tracking

    def text(self, s, x, y, size, fill=INK, tracking=0, anchor="start", extra=""):
        """Horizontal text as one <g> of glyph paths. y is the baseline."""
        k = size / self.upm
        w = self.width(s, size, tracking)
        if anchor == "middle":
            x -= w / 2
        elif anchor == "end":
            x -= w
        parts, cx = [], 0.0
        for c in s:
            d, adv = self.glyph(c)
            if d:
                parts.append(f'<path transform="translate({cx / k:.1f} 0)" d="{d}"/>')
            cx += adv * k + tracking
        return (f'<g fill="{fill}" {extra} transform="translate({x:.1f} {y:.1f}) '
                f'scale({k:.5f} {-k:.5f})">{"".join(parts)}</g>')

    def vtext(self, s, x, y, size, fill=INK, gap=1.08):
        """Vertical CJK column, x = column center, y = top."""
        out = []
        for i, c in enumerate(s):
            cy = y + (i + 0.86) * size * gap
            out.append(self.text(c, x, cy, size, fill, anchor="middle"))
        return "".join(out)


ser_xb = Font("ShipporiMinchoB1-ExtraBold.ttf")
ser_b = Font("ShipporiMinchoB1-Bold.ttf")
mono = Font("DMMono-Medium.ttf")
brush = Font("YujiBoku-Regular.ttf")


# ---------------------------------------------------------------- helpers
def snow_layers(w, h, seed, specs, region=None):
    """specs: list of (count, rmin, rmax, dur, dx, opacity, blur, streak)."""
    rnd = random.Random(seed)
    css, body = [], []
    for i, (n, r0, r1, dur, dx, op, blur, streak) in enumerate(specs):
        flakes = []
        for _ in range(n):
            x, y = rnd.uniform(-40, w + 40), rnd.uniform(0, h)
            r = rnd.uniform(r0, r1)
            if streak:
                rot = rnd.uniform(-35, -20)
                flakes.append(
                    f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{r * 2.2:.1f}" ry="{r:.1f}" '
                    f'transform="rotate({rot:.0f} {x:.0f} {y:.0f})"/>')
            else:
                flakes.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}"/>')
        name = f"s{seed}_{i}"
        css.append(f"@keyframes {name}{{from{{transform:translate(0,0)}}"
                   f"to{{transform:translate({dx}px,{h}px)}}}}"
                   f".{name}{{animation:{name} {dur}s linear infinite}}")
        filt = f' filter="url(#{blur})"' if blur else ""
        body.append(
            f'<g class="{name}" opacity="{op}"{filt}><g id="{name}L" fill="{SNOW}" '
            f'stroke="#aab6ca" stroke-width="0.6">{"".join(flakes)}</g>'
            f'<use href="#{name}L" x="{-dx}" y="{-h}"/></g>')
    return "".join(css), "".join(body)


def blob_union(circles, fill, stroke=INK, sw=5, shade=None):
    """Union of circles with one ink outline; soft shadow bottom-right, white top-left."""
    o = "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r + sw / 2:.0f}"/>' for x, y, r in circles)
    out = f'<g fill="{stroke}">{o}</g>'
    if shade:
        sh = "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.0f}"/>' for x, y, r in circles)
        hi = "".join(f'<circle cx="{x - r * .14:.0f}" cy="{y - r * .2:.0f}" r="{r * .84:.0f}"/>' for x, y, r in circles)
        out += f'<g fill="{shade}">{sh}</g><g fill="{fill}">{hi}</g>'
    else:
        f = "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.0f}"/>' for x, y, r in circles)
        out += f'<g fill="{fill}">{f}</g>'
    return out


def pagoda(cx, base, scale=1.0):
    s = scale
    out = [f'<g stroke="{INK}" stroke-width="{2.6 * s:.1f}" stroke-linejoin="round">']
    # stone base
    out.append(f'<path d="M{cx - 92 * s} {base} h{184 * s} l-10 {-16 * s} h{-164 * s} z" '
               f'fill="#d9d4cc"/>')
    y = base - 16 * s
    tiers = 5
    for i in range(tiers):
        bw = (120 - i * 15) * s
        bh = (30 - i * 1.5) * s
        rw = bw / 2 + 34 * s
        # vermilion body with railing
        out.append(f'<rect x="{cx - bw / 2:.1f}" y="{y - bh:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="{VERM}"/>')
        for k in range(1, 4):
            xx = cx - bw / 2 + bw * k / 4
            out.append(f'<line x1="{xx:.1f}" y1="{y - bh + 4 * s:.1f}" x2="{xx:.1f}" y2="{y - 3 * s:.1f}" '
                       f'stroke="{VERM_D}" stroke-width="{2 * s:.1f}"/>')
        out.append(f'<rect x="{cx - bw / 2:.1f}" y="{y - 9 * s:.1f}" width="{bw:.1f}" height="{6 * s:.1f}" '
                   f'fill="{VERM_D}" stroke-width="{1.6 * s:.1f}"/>')
        y -= bh
        # roof: dark tiles + upturned eaves
        ry = y + 4 * s
        top = ry - 20 * s
        out.append(
            f'<path d="M{cx - rw:.1f} {ry - 9 * s:.1f} Q{cx - rw * .6:.1f} {ry + 2 * s:.1f} {cx - rw * .35:.1f} {ry:.1f} '
            f'L{cx + rw * .35:.1f} {ry:.1f} Q{cx + rw * .6:.1f} {ry + 2 * s:.1f} {cx + rw:.1f} {ry - 9 * s:.1f} '
            f'L{cx + rw * .32:.1f} {top:.1f} L{cx - rw * .32:.1f} {top:.1f} Z" fill="#3b3531"/>')
        # snow on roof
        out.append(
            f'<path d="M{cx - rw - 2 * s:.1f} {ry - 11 * s:.1f} L{cx - rw * .32:.1f} {top - 4 * s:.1f} '
            f'L{cx + rw * .32:.1f} {top - 4 * s:.1f} L{cx + rw + 2 * s:.1f} {ry - 11 * s:.1f} '
            f'Q{cx + rw * .7:.1f} {ry - 3 * s:.1f} {cx + rw * .5:.1f} {ry - 8 * s:.1f} '
            f'Q{cx + rw * .25:.1f} {ry - 2 * s:.1f} {cx:.1f} {ry - 7 * s:.1f} '
            f'Q{cx - rw * .25:.1f} {ry - 2 * s:.1f} {cx - rw * .5:.1f} {ry - 8 * s:.1f} '
            f'Q{cx - rw * .7:.1f} {ry - 3 * s:.1f} {cx - rw - 2 * s:.1f} {ry - 11 * s:.1f} Z" fill="{SNOW}"/>')
        y = top
    # sorin spire
    out.append(f'<rect x="{cx - 3 * s:.1f}" y="{y - 70 * s:.1f}" width="{6 * s:.1f}" height="{70 * s:.1f}" fill="#3b3531"/>')
    for k in range(7):
        yy = y - 12 * s - k * 8 * s
        out.append(f'<ellipse cx="{cx}" cy="{yy:.1f}" rx="{8 * s:.1f}" ry="{2.2 * s:.1f}" fill="#3b3531" stroke-width="{1.4 * s:.1f}"/>')
    out.append(f'<circle cx="{cx}" cy="{y - 76 * s:.1f}" r="{5 * s:.1f}" fill="{VERM}"/>')
    out.append("</g>")
    return "".join(out)


def shiba(x, y, s=1.0):
    """Sticker-style shiba ronin in a straw kasa. (x,y) = point between front paws on the ground."""
    o = INK
    sw = 4.2
    return f'''
<g transform="translate({x} {y}) scale({s})" stroke="{o}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round">
  <ellipse cx="4" cy="2" rx="96" ry="13" fill="{SNOW_SH}" stroke="none" opacity=".9"/>
  <!-- tail -->
  <g class="wag">
    <path d="M44 -46 C78 -52 96 -84 80 -108 C66 -128 36 -118 40 -96 C43 -80 62 -84 62 -96" fill="{SHIBA}"/>
    <path d="M62 -96 C62 -84 43 -80 40 -96 C38 -108 52 -114 60 -106" fill="{CREAM}" stroke-width="3"/>
  </g>
  <!-- katana slung across the back: hilt over the left shoulder, saya tip past the right hip -->
  <g>
    <path d="M-56 -72 L74 -6" stroke="{INK}" stroke-width="11"/>
    <path d="M-56 -72 L74 -6" stroke="#3b3531" stroke-width="5"/>
    <path d="M-104 -114 L-60 -76" stroke="{INK}" stroke-width="14"/>
    <path d="M-104 -114 L-60 -76" stroke="#f1ece3" stroke-width="7" stroke-dasharray="5 5"/>
    <ellipse cx="-59" cy="-75" rx="14" ry="5.5" transform="rotate(-49 -59 -75)" fill="{STRAW_D}"/>
  </g>
  <!-- body -->
  <path d="M-52 -8 C-62 -46 -46 -78 0 -80 C46 -78 62 -46 52 -8 C40 4 -40 4 -52 -8 Z" fill="{SHIBA}"/>
  <path d="M-26 -66 C-32 -36 -24 -8 0 -4 C24 -8 32 -36 26 -66 C12 -58 -12 -58 -26 -66 Z" fill="{CREAM}" stroke-width="3.2"/>
  <!-- front legs -->
  <path d="M-34 -36 L-36 -6 C-36 4 -12 4 -12 -6 L-14 -36" fill="{SHIBA}"/>
  <path d="M14 -36 L12 -6 C12 4 36 4 36 -6 L34 -36" fill="{SHIBA}"/>
  <path d="M-36 -10 C-36 4 -12 4 -12 -10 C-18 -14 -30 -14 -36 -10 Z" fill="{CREAM}" stroke-width="3"/>
  <path d="M12 -10 C12 4 36 4 36 -10 C30 -14 18 -14 12 -10 Z" fill="{CREAM}" stroke-width="3"/>
  <path d="M-24 -3 v-6 M24 -3 v-6" stroke-width="2.4"/>
  <!-- scarf -->
  <g class="scarf">
    <path d="M30 -86 C50 -92 70 -84 92 -94 C88 -80 96 -74 104 -70 C80 -64 62 -74 40 -70 Z" fill="{VERM}"/>
  </g>
  <path d="M-44 -92 C-20 -78 20 -78 44 -92 L46 -76 C20 -62 -20 -62 -46 -76 Z" fill="{VERM}"/>
  <!-- head -->
  <g class="head">
    <path d="M-50 -150 L-62 -196 L-24 -170 Z" fill="{SHIBA}"/>
    <path d="M50 -150 L62 -196 L24 -170 Z" fill="{SHIBA}"/>
    <path d="M-48 -158 L-55 -184 L-34 -168 Z M48 -158 L55 -184 L34 -168 Z" fill="#f0b9a0" stroke-width="2.4"/>
    <path d="M0 -180 C46 -180 70 -152 68 -122 C66 -96 40 -82 0 -82 C-40 -82 -66 -96 -68 -122 C-70 -152 -46 -180 0 -180 Z" fill="{SHIBA}"/>
    <path d="M-62 -116 C-58 -90 -30 -84 0 -84 C30 -84 58 -90 62 -116 C50 -104 36 -112 22 -122 C14 -128 -14 -128 -22 -122 C-36 -112 -50 -104 -62 -116 Z" fill="{CREAM}" stroke-width="3.2"/>
    <ellipse cx="-24" cy="-148" rx="7" ry="4.5" fill="{CREAM}" stroke="none"/>
    <ellipse cx="24" cy="-148" rx="7" ry="4.5" fill="{CREAM}" stroke="none"/>
    <g class="blink">
      <ellipse cx="-25" cy="-128" rx="6.5" ry="8" fill="{INK}" stroke="none"/>
      <ellipse cx="25" cy="-128" rx="6.5" ry="8" fill="{INK}" stroke="none"/>
      <circle cx="-23" cy="-131" r="2.2" fill="#fff" stroke="none"/>
      <circle cx="27" cy="-131" r="2.2" fill="#fff" stroke="none"/>
    </g>
    <ellipse cx="-44" cy="-110" rx="9" ry="5" fill="#ee9a86" stroke="none" opacity=".75"/>
    <ellipse cx="44" cy="-110" rx="9" ry="5" fill="#ee9a86" stroke="none" opacity=".75"/>
    <path d="M-7 -112 C-7 -118 7 -118 7 -112 C7 -107 2 -104 0 -104 C-2 -104 -7 -107 -7 -112 Z" fill="{INK}" stroke-width="2"/>
    <path d="M0 -104 v5 M-10 -97 C-6 -93 -2 -94 0 -99 C2 -94 6 -93 10 -97" fill="none" stroke-width="2.6"/>
    <!-- kasa (straw hat) -->
    <g class="hat">
      <path d="M-104 -166 C-60 -150 60 -150 104 -166 L8 -224 C3 -227 -3 -227 -8 -224 Z" fill="{STRAW}"/>
      <path d="M0 -224 L-60 -160 M0 -224 L-28 -155 M0 -224 L0 -153 M0 -224 L28 -155 M0 -224 L60 -160" stroke="{STRAW_D}" stroke-width="2.2"/>
      <path d="M-74 -183 C-30 -172 30 -172 74 -183 M-46 -199 C-16 -192 16 -192 46 -199" stroke="{STRAW_D}" stroke-width="2.2" fill="none"/>
      <path d="M-104 -166 C-60 -150 60 -150 104 -166" fill="none"/>
      <path d="M-8 -224 C-18 -232 -2 -244 6 -236 C16 -244 28 -230 14 -222 C8 -226 -2 -226 -8 -224 Z" fill="{SNOW}" stroke-width="3"/>
      <path d="M-62 -178 C-56 -186 -40 -184 -38 -176 C-46 -172 -56 -173 -62 -178 Z" fill="{SNOW}" stroke-width="2.6"/>
    </g>
    <path d="M-58 -160 C-62 -130 -56 -110 -46 -100 M58 -160 C62 -130 56 -110 46 -100" fill="none" stroke="{INK_S}" stroke-width="1.6"/>
  </g>
</g>'''


def sticker_pill(x, y, label, font=mono, size=15, fill=PAPER, color=INK, dot=None, pad=18):
    w = font.width(label, size) + pad * 2 + (18 if dot else 0)
    h = size + 20
    tx = x + pad + (18 if dot else 0)
    dot_svg = f'<circle cx="{x + pad + 5}" cy="{y + h / 2}" r="5" fill="{dot}" stroke="{INK}" stroke-width="1.6"/>' if dot else ""
    return (f'<rect x="{x + 3}" y="{y + 4}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{INK}"/>'
            f'<rect x="{x}" y="{y}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{fill}" stroke="{INK}" stroke-width="2.4"/>'
            f'{dot_svg}{font.text(label, tx, y + h / 2 + size * 0.36, size, color)}'), w


# ---------------------------------------------------------------- hero
def hero():
    W, H, BAND = 1280, 620, 50
    SH = H - BAND
    css_snow, snow = snow_layers(W, SH, 7, [
        (70, 1.0, 1.8, 16, 60, .9, None, False),
        (40, 2.2, 3.4, 10, 90, .95, None, False),
        (14, 4.0, 6.0, 7, 120, .8, "blur", True),
    ])

    quotes = [
        "all strong people are truly kind",
        "think only about your art",
        "invincible is just a word",
        "respect the gods, but do not count on them",
        "today is victory over yourself of yesterday",
        "do not regret what you have done",
    ]
    marquee = "    ❄    ".join(quotes) + "    ❄    "
    marquee = marquee.replace("❄", "·")
    mq_size = 18
    mq_w = ser_b.width(marquee, mq_size, 0.6)

    # snowy shrubs in a few clusters, leaving the ground visible
    rnd = random.Random(3)

    def cluster(cx, base, n, rmin, rmax, spread):
        pts = []
        for i in range(n):
            x = cx + (i - (n - 1) / 2) * spread + rnd.uniform(-6, 6)
            r = rnd.uniform(rmin, rmax) * (1 - abs(i - (n - 1) / 2) / n * .6)
            pts.append((x, base - r * .55 - rnd.uniform(0, 8), r))
        return pts

    trees_back = []
    for cx, n in [(40, 5), (330, 4), (580, 4), (1060, 3)]:
        trees_back += cluster(cx, SH - 54, n, 22, 34, 34)
    trees_front = []
    for cx, n in [(150, 6), (470, 3), (700, 3), (1240, 4)]:
        trees_front += cluster(cx, SH - 6, n, 20, 30, 32)
    branches = []
    pills = []
    px = 72
    for label, dot in [("CSE ’27 · Thapar", VERM), ("anime · manga · webnovels", None), ("one dog, accepting more", None)]:
        svg, w = sticker_pill(px, 352, label, dot=dot)
        pills.append(svg)
        px += w + 16

    # vertical brush column: 我事において後悔をせず (Musashi, Dokkōdō)
    vcol = brush.vtext("我事において後悔をせず", 862, 66, 21, INK_S, gap=1.02)

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">
<title>Arpit Walia. A shiba ronin in a straw hat sits in the snow below a vermilion pagoda and Mount Fuji.</title>
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{SKY_T}"/><stop offset=".55" stop-color="{SKY_M}"/><stop offset="1" stop-color="{PAPER}"/>
  </linearGradient>
  <linearGradient id="fuji" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#a9b3cb"/><stop offset="1" stop-color="#c9c3cf"/>
  </linearGradient>
  <filter id="blur"><feGaussianBlur stdDeviation="1.4"/></filter>
  <filter id="paper" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="4" result="n"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 .3  0 0 0 0 .25  0 0 0 0 .2  0 0 0 .07 0"/>
  </filter>
  <style>
    {css_snow}
    @keyframes wag{{0%,100%{{transform:rotate(0)}}50%{{transform:rotate(-9deg)}}}}
    .wag{{animation:wag 1.1s ease-in-out infinite;transform-box:fill-box;transform-origin:0% 100%}}
    @keyframes scarf{{0%,100%{{transform:skewY(0) scaleX(1)}}50%{{transform:skewY(-7deg) scaleX(1.1)}}}}
    .scarf{{animation:scarf 1.4s ease-in-out infinite;transform-box:fill-box;transform-origin:0% 50%}}
    @keyframes blink{{0%,92%,100%{{transform:scaleY(1)}}95%{{transform:scaleY(.1)}}}}
    .blink{{animation:blink 4.5s infinite;transform-box:fill-box;transform-origin:50% 50%}}
    @keyframes bob{{0%,100%{{transform:translateY(0) rotate(0)}}50%{{transform:translateY(1.5px) rotate(-1.5deg)}}}}
    .head{{animation:bob 3.2s ease-in-out infinite;transform-box:fill-box;transform-origin:50% 100%}}
    @keyframes mq{{from{{transform:translateX(0)}}to{{transform:translateX(-{mq_w:.1f}px)}}}}
    .mq{{animation:mq 60s linear infinite}}
  </style>
</defs>

<rect width="{W}" height="{SH}" fill="url(#sky)"/>

<!-- Fuji, far and pale -->
<path d="M420 {SH - 150} C520 360 610 260 676 196 C684 190 700 190 708 196 C770 258 860 350 1000 {SH - 150} Z" fill="url(#fuji)" stroke="{INK_S}" stroke-width="1.6" stroke-opacity=".5"/>
<path d="M640 230 C656 214 668 202 676 196 C684 190 700 190 708 196 C722 208 736 222 752 238 L738 246 L726 236 L712 252 L700 238 L688 254 L676 240 L662 252 L652 240 Z" fill="{SNOW}" stroke="{INK_S}" stroke-width="1.4" stroke-opacity=".5"/>

<!-- far snowy plain -->
<path d="M0 {SH - 150} C300 {SH - 170} 900 {SH - 140} {W} {SH - 160} L{W} {SH} L0 {SH} Z" fill="#eef0f4"/>

<!-- pagoda -->
{pagoda(1168, SH - 96, 1.0)}

<!-- back trees -->
{blob_union(trees_back, SNOW, INK, 4, SNOW_SH)}
<g stroke="{INK}" stroke-width="3" stroke-linecap="round">{"".join(branches)}</g>

<!-- ground -->
<path d="M-10 {SH - 36} C200 {SH - 70} 420 {SH - 24} 640 {SH - 44} C860 {SH - 64} 1060 {SH - 30} {W + 10} {SH - 58} L{W + 10} {SH + 5} L-10 {SH + 5} Z" fill="{SNOW}" stroke="{INK}" stroke-width="3"/>

<!-- shiba ronin -->
{shiba(930, SH - 14, 1.12)}

<!-- front trees -->
{blob_union(trees_front, SNOW, INK, 4, SNOW_SH)}

<!-- title block -->
{mono.text("ARPIT-OO  /  wandering, mostly in the snow", 74, 96, 14, VERM, tracking=1.5)}
{ser_xb.text("Arpit Walia", 70, 196, 104, INK, tracking=-1)}
{ser_b.text("jumps in head first,", 74, 252, 30, INK_S)}
{ser_b.text("figures it out on the way down.", 74, 292, 30, INK_S)}
{"".join(pills)}

<!-- hanko -->
<g transform="translate(690 120) rotate(-5)">
  <rect x="0" y="0" width="64" height="64" rx="7" fill="{VERM}"/>
  <rect x="5" y="5" width="54" height="54" rx="4" fill="none" stroke="{PAPER}" stroke-width="2"/>
  {brush.text("必", 32, 30, 24, PAPER, anchor="middle")}
  {brush.text("成", 32, 55, 24, PAPER, anchor="middle")}
</g>
{vcol}

<!-- snow -->
{snow}

<rect width="{W}" height="{SH}" filter="url(#paper)"/>

<!-- quote marquee -->
<rect y="{SH}" width="{W}" height="{BAND}" fill="{INK}"/>
<line x1="0" y1="{SH + 4}" x2="{W}" y2="{SH + 4}" stroke="{VERM}" stroke-width="2"/>
<g class="mq">
  {ser_b.text(marquee, 20, SH + 32, mq_size, PAPER, tracking=0.6)}
  {ser_b.text(marquee, 20 + mq_w, SH + 32, mq_size, PAPER, tracking=0.6)}
</g>
</svg>'''
    (OUT / "hero.svg").write_text(svg, encoding="utf-8")


# ---------------------------------------------------------------- quote card
def enso(cx, cy, r, color, sw=26):
    # brush circle: thick partial arc + thinner tail, roughened
    a0, a1 = math.radians(-70), math.radians(250)
    pts = []
    for i in range(80):
        t = a0 + (a1 - a0) * i / 79
        rr = r + math.sin(i * .7) * 1.5
        pts.append(f"{cx + rr * math.cos(t):.1f} {cy + rr * math.sin(t):.1f}")
    d = "M" + " L".join(pts)
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" '
            f'filter="url(#rough)" opacity=".92"/>'
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw * .35:.0f}" stroke-linecap="round" '
            f'stroke-dasharray="3 9" transform="translate(4 3)" filter="url(#rough)" opacity=".5"/>')


def quote_card():
    W, H = 1280, 360
    q1 = "All strong people"
    q2 = "are truly kind."
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">
<title>All strong people are truly kind. (Vagabond)</title>
<defs>
  <filter id="rough"><feTurbulence type="fractalNoise" baseFrequency=".05" numOctaves="3" seed="9"/>
    <feDisplacementMap in="SourceGraphic" scale="9"/></filter>
  <filter id="paper" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="2" result="n"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 .3  0 0 0 0 .25  0 0 0 0 .2  0 0 0 .08 0"/>
  </filter>
  <style>@keyframes draw{{from{{stroke-dashoffset:1400}}to{{stroke-dashoffset:0}}}}
  .ens path:first-child{{stroke-dasharray:1400;animation:draw 2.6s ease-out both}}</style>
</defs>
<rect width="{W}" height="{H}" rx="14" fill="{PAPER}"/>
<rect width="{W}" height="{H}" rx="14" filter="url(#paper)"/>
<g class="ens">{enso(1030, 180, 112, VERM, 24)}</g>
{brush.text("強", 1030, 212, 96, INK, anchor="middle")}
{ser_xb.text(q1, 90, 150, 72, INK, tracking=-0.5)}
{ser_xb.text(q2, 90, 236, 72, INK, tracking=-0.5)}
<rect x="94" y="276" width="44" height="3" fill="{VERM}"/>
{mono.text("VAGABOND", 152, 284, 15, INK_S, tracking=3)}
<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="13" fill="none" stroke="{INK}" stroke-width="3"/>
</svg>'''
    (OUT / "quote.svg").write_text(svg, encoding="utf-8")


# ---------------------------------------------------------------- divider
def divider():
    W, H = 1280, 40
    rnd = random.Random(5)
    # tapered brush stroke drawn as a polygon
    top, bot = [], []
    n = 60
    for i in range(n + 1):
        x = 160 + (W - 320) * i / n
        t = i / n
        thick = 1 + 5.5 * math.sin(math.pi * t) ** 0.7 * (1 - .35 * t)
        yc = 20 + math.sin(t * 5) * 1.2
        top.append(f"{x:.1f} {yc - thick + rnd.uniform(-.4, .4):.1f}")
        bot.append(f"{x:.1f} {yc + thick + rnd.uniform(-.4, .4):.1f}")
    d = "M" + " L".join(top) + " L" + " L".join(reversed(bot)) + " Z"
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="">
<path d="{d}" fill="#8a8078" opacity=".9"/>
<circle cx="{W / 2}" cy="20" r="7" fill="{VERM}"/>
</svg>'''
    (OUT / "divider.svg").write_text(svg, encoding="utf-8")


# ---------------------------------------------------------------- hidden scenario
def scenario():
    W, H = 1100, 400
    rows = [
        ("Category", "Main"),
        ("Difficulty", "F. he will make it happen."),
        ("Clear", "hand Arpit a problem. he will build a whole lore around it."),
        ("Time limit", "before he finishes another 2,000-chapter webnovel"),
        ("Reward", "one finished thing, 300 coins, one extra dog"),
        ("Failure", "???"),
    ]
    body = []
    y = 150
    for k, v in rows:
        body.append(mono.text(f"{k:<11}", 90, y, 19, "#8fb3ff"))
        body.append(mono.text(v, 260, y, 19, VERM if v == "???" else "#e9eef7"))
        y += 34
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">
<title>A new scenario has arrived: Hire the ronin.</title>
<style>@keyframes g{{0%,100%{{opacity:.45}}50%{{opacity:1}}}}.g{{animation:g 2.8s ease-in-out infinite}}</style>
<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="10" fill="#0f1626" stroke="#8fb3ff" stroke-opacity=".4" stroke-width="2"/>
<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="10" fill="none" stroke="#8fb3ff" stroke-width="2" class="g"/>
<path d="M18 44 V18 H44 M{W - 44} 18 H{W - 18} V44 M{W - 18} {H - 44} V{H - 18} H{W - 44} M44 {H - 18} H18 V{H - 44}" stroke="#cfe3ff" stroke-width="2.5" fill="none"/>
{mono.text("[ A new scenario has arrived ]", W / 2, 62, 21, "#8fb3ff", anchor="middle", tracking=1)}
<line x1="80" y1="84" x2="{W - 80}" y2="84" stroke="#8fb3ff" stroke-opacity=".35"/>
{mono.text("<Main Scenario #27: Hire the Ronin>", 90, 116, 19, "#cfe3ff")}
{"".join(body)}
<line x1="80" y1="{H - 56}" x2="{W - 80}" y2="{H - 56}" stroke="#8fb3ff" stroke-opacity=".35"/>
{mono.text("[The constellation 'Shiba in a Straw Hat' is wagging its tail.]", W / 2, H - 26, 16, "#b9c6dc", anchor="middle")}
</svg>'''
    (OUT / "scenario.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    hero()
    quote_card()
    divider()
    scenario()
    for f in ("hero.svg", "quote.svg", "divider.svg", "scenario.svg"):
        print(f, (OUT / f).stat().st_size // 1024, "KB")
