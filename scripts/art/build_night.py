"""Night edition art: banner, burning house, quote card, divider.

Reuses the glyph-path font engine, snow and the shiba from build.py.

Usage:
  python scripts/art/build_night.py <font_dir>
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build as lib  # noqa: E402

OUT = lib.OUT
ser_xb, ser_b, mono, brush = lib.ser_xb, lib.ser_b, lib.mono, lib.brush

NIGHT_T = "#0b1020"
NIGHT_M = "#1a2440"
NIGHT_B = "#3a4a6b"
MOON = "#e8483a"
SILH = "#0a0c14"
SNOW_C = "#e9eef7"
ICE = "#8fb3ff"
TEXT = "#f2f6fb"
SUB = "#b9c6dc"
VERM = "#e8483a"

SIL_FILTER = ('<filter id="sil"><feColorMatrix type="matrix" '
              'values="0 0 0 0 .04  0 0 0 0 .05  0 0 0 0 .08  0 0 0 1 0"/></filter>')


# ---------------------------------------------------------------- pieces
def ronin(x, y, s=1.0):
    """Vagabond-style silhouette: wild tied hair, haori and hair whipping in the wind, two swords."""
    return f'''
<g transform="translate({x} {y}) scale({s})" fill="{SILH}">
  <g class="cloth">
    <path d="M-22 -136 C-56 -132 -86 -112 -112 -118 C-100 -104 -84 -98 -96 -88 C-70 -90 -52 -98 -26 -100 Z"/>
  </g>
  <g class="hair">
    <path d="M-6 -176 C-22 -186 -40 -184 -58 -196 C-50 -184 -54 -178 -66 -176 C-48 -170 -36 -172 -26 -166 C-40 -160 -48 -152 -62 -152 C-44 -146 -26 -152 -12 -160 Z"/>
  </g>
  <circle cx="0" cy="-166" r="12.5"/>
  <path d="M8 -172 C14 -170 16 -164 13 -158 L9 -158 Z"/>
  <path d="M-8 -154 L8 -154 L12 -146 L-12 -146 Z"/>
  <path d="M-16 -148 C-8 -151 8 -151 16 -148 L34 -126 L30 -84 L-30 -84 L-34 -126 Z"/>
  <path d="M-34 -126 L-50 -98 L-44 -82 L-28 -92 Z"/>
  <path d="M34 -126 L44 -100 L40 -86 L28 -92 Z"/>
  <path d="M-30 -88 L30 -88 L46 0 L10 0 L1 -46 L-8 0 L-46 0 Z"/>
  <path d="M-48 0 h22 l-2 -5 h-20 z M8 0 h22 l-2 -5 h-20 z"/>
  <path d="M-26 -92 L58 -62" stroke="{SILH}" stroke-width="5.5" stroke-linecap="round"/>
  <path d="M-22 -86 L44 -48" stroke="{SILH}" stroke-width="4.5" stroke-linecap="round"/>
  <path d="M-30 -94 L-44 -98" stroke="{SILH}" stroke-width="7" stroke-linecap="round"/>
</g>'''


def flame_paths(cx, base, w, h, seed, layers, dur):
    """One living flame tongue: 4 colour layers, each morphing its path with SMIL."""
    rnd = random.Random(seed)
    out = []
    for li, color in enumerate(layers):
        k = 1 - li * 0.22
        lw, lh = w * k, h * (1 - li * 0.18)
        frames = []
        for _ in range(5):
            tx = cx + rnd.uniform(-w * .35, w * .35)
            hh = lh * rnd.uniform(.78, 1.08)
            bulge = rnd.uniform(.35, .6)
            frames.append(
                f"M{cx - lw / 2:.1f} {base:.1f} "
                f"C{cx - lw / 2:.1f} {base - hh * bulge:.1f} {tx - lw * .18:.1f} {base - hh * .72:.1f} {tx:.1f} {base - hh:.1f} "
                f"C{tx + lw * .18:.1f} {base - hh * .72:.1f} {cx + lw / 2:.1f} {base - hh * bulge:.1f} {cx + lw / 2:.1f} {base:.1f} Z")
        frames.append(frames[0])
        d = dur * rnd.uniform(.85, 1.15)
        out.append(f'<path d="{frames[0]}" fill="{color}"><animate attributeName="d" dur="{d:.2f}s" '
                   f'repeatCount="indefinite" values="{";".join(frames)}"/></path>')
    return "".join(out)


FIRE = ["#c22a1c", "#ff6a2b", "#ffb238", "#ffe9a8"]


def fire_cluster(cx, base, width, height, n, seed, dur=1.1):
    rnd = random.Random(seed)
    tongues = []
    for i in range(n):
        x = cx + (i - (n - 1) / 2) * width / n + rnd.uniform(-8, 8)
        mid = 1 - abs(i - (n - 1) / 2) / n
        tongues.append(flame_paths(x, base, width / n * 1.9, height * (.55 + .5 * mid) * rnd.uniform(.85, 1.1),
                                   seed * 100 + i, FIRE, dur * rnd.uniform(.8, 1.3)))
    return f'<g>{"".join(tongues)}</g>'


def embers(x0, x1, base, top, n, seed):
    rnd = random.Random(seed)
    out = []
    for _ in range(n):
        x = rnd.uniform(x0, x1)
        dur = rnd.uniform(2.2, 4.5)
        delay = -rnd.uniform(0, dur)
        dx = rnd.uniform(-40, 40)
        r = rnd.uniform(1.2, 2.8)
        col = rnd.choice(["#ffb238", "#ffe9a8", "#ff6a2b"])
        rise = base - top
        out.append(
            f'<circle cx="{x:.0f}" cy="{base:.0f}" r="{r:.1f}" fill="{col}">'
            f'<animateTransform attributeName="transform" type="translate" values="0 0;{dx / 2:.0f} {-rise / 2:.0f};{dx:.0f} {-rise:.0f}" '
            f'dur="{dur:.2f}s" begin="{delay:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;1;.8;0" dur="{dur:.2f}s" begin="{delay:.2f}s" repeatCount="indefinite"/>'
            f'</circle>')
    return "".join(out)


def flicker_values(seed, n=14, lo=.35, hi=1.0):
    rnd = random.Random(seed)
    v = [f"{rnd.uniform(lo, hi):.2f}" for _ in range(n)]
    return ";".join(v + [v[0]])


# ---------------------------------------------------------------- banner
def banner():
    W, H, BAND = 1280, 600, 46
    SH = H - BAND
    css_snow, snow = lib.snow_layers(W, SH, 11, [
        (80, 0.9, 1.6, 17, 50, .55, None, False),
        (46, 1.8, 2.8, 11, 80, .8, None, False),
        (16, 3.4, 5.0, 7, 110, .7, "blur", True),
    ])
    rnd = random.Random(8)
    stars = "".join(
        f'<circle cx="{rnd.uniform(0, W):.0f}" cy="{rnd.uniform(0, SH * .55):.0f}" r="{rnd.uniform(.5, 1.4):.1f}"'
        + (f' class="tw" style="animation-delay:-{rnd.uniform(0, 3):.1f}s"' if rnd.random() < .35 else "") + "/>"
        for _ in range(90))

    quotes = ["lore maxing", "today is victory over yourself of yesterday",
              "think lightly of yourself and deeply of the world", "perceive that which cannot be seen",
              "the way is in training", "do nothing which is of no use"]
    marquee = "     ·     ".join(quotes) + "     ·     "
    mq_size = 17
    mq_w = ser_b.width(marquee, mq_size, 0.6)

    # pines on the left hill
    pines = []
    for px, ph in [(40, 70), (78, 96), (118, 64), (168, 84), (205, 58), (1230, 80), (1262, 60)]:
        base = SH - 98 if px < 600 else SH - 120
        pines.append(f'<path d="M{px - ph * .28:.0f} {base} L{px} {base - ph} L{px + ph * .28:.0f} {base} Z '
                     f'M{px - ph * .22:.0f} {base - ph * .35:.0f} L{px} {base - ph * 1.15:.0f} L{px + ph * .22:.0f} {base - ph * .35:.0f} Z"/>')
        pines.append(f'<path d="M{px - 5} {base - ph + 14} L{px} {base - ph - 2} L{px + 5} {base - ph + 14} Z" fill="{SNOW_C}" opacity=".85"/>')

    mx, my, mr = 968, 236, 128
    import re
    sil_shiba = lib.shiba(mx + 78, SH - 150, 0.4)
    sil_shiba = re.sub(r'<ellipse cx="4" cy="2"[^>]*/>', '', sil_shiba)
    sil_shiba = re.sub(r'#[0-9a-fA-F]{6}(?![0-9a-fA-F])|#fff(?![0-9a-fA-F])', SILH, sil_shiba)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">
<title>Arpit Walia. A lone ronin and his shiba stand on a snowy ridge against a blood moon.</title>
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{NIGHT_T}"/><stop offset=".6" stop-color="{NIGHT_M}"/><stop offset="1" stop-color="{NIGHT_B}"/>
  </linearGradient>
  <radialGradient id="glow"><stop offset="0" stop-color="{MOON}" stop-opacity=".5"/><stop offset=".55" stop-color="{MOON}" stop-opacity=".12"/><stop offset="1" stop-color="{MOON}" stop-opacity="0"/></radialGradient>
  <radialGradient id="moonFace" cx=".38" cy=".35" r=".75"><stop offset="0" stop-color="#ff6b54"/><stop offset="1" stop-color="#c8301f"/></radialGradient>
  <linearGradient id="ground" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e9eef7"/><stop offset="1" stop-color="#aebbd2"/></linearGradient>
  <filter id="blur"><feGaussianBlur stdDeviation="1.3"/></filter>
  {SIL_FILTER}
  <style>
    {css_snow}
    .tw{{animation:tw 2.6s ease-in-out infinite}}@keyframes tw{{0%,100%{{opacity:.25}}50%{{opacity:1}}}}
    .cloth{{animation:cloth 1.5s ease-in-out infinite;transform-box:fill-box;transform-origin:100% 20%}}
    @keyframes cloth{{0%,100%{{transform:skewY(0) scaleX(1)}}50%{{transform:skewY(5deg) scaleX(1.12)}}}}
    .hair{{animation:hair 1.1s ease-in-out infinite;transform-box:fill-box;transform-origin:100% 50%}}
    @keyframes hair{{0%,100%{{transform:rotate(0)}}50%{{transform:rotate(-6deg) scaleX(1.06)}}}}
    .wag{{animation:wag 1.1s ease-in-out infinite;transform-box:fill-box;transform-origin:0% 100%}}
    @keyframes wag{{0%,100%{{transform:rotate(0)}}50%{{transform:rotate(-9deg)}}}}
    .scarf{{animation:scarf 1.4s ease-in-out infinite;transform-box:fill-box;transform-origin:0% 50%}}
    @keyframes scarf{{0%,100%{{transform:skewY(0) scaleX(1)}}50%{{transform:skewY(-7deg) scaleX(1.1)}}}}
    .head{{animation:bob 3.2s ease-in-out infinite;transform-box:fill-box;transform-origin:50% 100%}}
    @keyframes bob{{0%,100%{{transform:rotate(0)}}50%{{transform:rotate(-2deg)}}}}
    .glow{{animation:pulse 6s ease-in-out infinite;transform-origin:{mx}px {my}px}}
    @keyframes pulse{{0%,100%{{opacity:.85;transform:scale(1)}}50%{{opacity:1;transform:scale(1.04)}}}}
    @keyframes mq{{from{{transform:translateX(0)}}to{{transform:translateX(-{mq_w:.1f}px)}}}}.mq{{animation:mq 70s linear infinite}}
  </style>
</defs>
<rect width="{W}" height="{SH}" fill="url(#sky)"/>
<g fill="#cfe3ff">{stars}</g>

<circle class="glow" cx="{mx}" cy="{my}" r="{mr * 2.2:.0f}" fill="url(#glow)"/>
<circle cx="{mx}" cy="{my}" r="{mr}" fill="url(#moonFace)"/>
<g fill="#b52a1b" opacity=".45">
  <circle cx="{mx - 40}" cy="{my - 34}" r="16"/><circle cx="{mx + 44}" cy="{my + 22}" r="24"/>
  <circle cx="{mx - 12}" cy="{my + 58}" r="11"/><circle cx="{mx + 30}" cy="{my - 62}" r="8"/>
</g>

<!-- far range -->
<path d="M0 {SH - 150} L110 {SH - 210} L200 {SH - 180} L320 {SH - 236} L430 {SH - 190} L540 {SH - 250} L650 {SH - 186} L760 {SH - 214} L860 {SH - 176} L990 {SH - 206} L1100 {SH - 174} L1200 {SH - 200} L{W} {SH - 180} L{W} {SH} L0 {SH} Z" fill="#33446a"/>
<path d="M320 {SH - 236} L298 {SH - 220} L310 {SH - 222} L320 {SH - 213} L331 {SH - 223} L343 {SH - 219} Z M540 {SH - 250} L514 {SH - 231} L528 {SH - 234} L540 {SH - 223} L552 {SH - 234} L566 {SH - 230} Z M760 {SH - 214} L742 {SH - 201} L752 {SH - 203} L760 {SH - 195} L768 {SH - 203} L779 {SH - 200} Z M110 {SH - 210} L94 {SH - 198} L103 {SH - 200} L110 {SH - 193} L117 {SH - 200} L126 {SH - 197} Z" fill="{SNOW_C}" opacity=".85"/>
<path d="M0 {SH - 120} C120 {SH - 150} 240 {SH - 140} 380 {SH - 160} C520 {SH - 178} 640 {SH - 130} 780 {SH - 140} C900 {SH - 150} 1060 {SH - 128} {W} {SH - 140} L{W} {SH} L0 {SH} Z" fill="#2a3858"/>

<!-- torii on the left hill -->
<path d="M-10 {SH - 92} C140 {SH - 130} 300 {SH - 110} 480 {SH - 78} C560 {SH - 62} 620 {SH - 40} 700 {SH - 20} L700 {SH} L-10 {SH} Z" fill="#334262"/>
<g fill="{SILH}">{"".join(pines)}</g>
<g transform="translate(290 {SH - 116})">
  <rect x="-34" y="-62" width="7" height="64" fill="#8e2a22"/><rect x="27" y="-62" width="7" height="64" fill="#8e2a22"/>
  <rect x="-44" y="-66" width="88" height="6" rx="2" fill="#8e2a22"/>
  <path d="M-54 -76 Q0 -84 54 -76 L50 -69 Q0 -76 -50 -69 Z" fill="#a8322a"/>
  <path d="M-54 -76 Q0 -84 54 -76 L53 -80 Q0 -88 -53 -80 Z" fill="{SNOW_C}"/>
  <rect x="-40" y="-50" width="80" height="5" fill="#8e2a22"/>
</g>

<!-- ridge the ronin stands on (silhouetted against the moon) -->
<path d="M560 {SH} C700 {SH - 70} 860 {SH - 150} {mx} {SH - 156} C1080 {SH - 150} 1180 {SH - 110} {W} {SH - 96} L{W} {SH} Z" fill="#2c3a58"/>
<path d="M560 {SH} C700 {SH - 70} 860 {SH - 150} {mx} {SH - 156} C1080 {SH - 150} 1180 {SH - 110} {W} {SH - 96}" stroke="{SNOW_C}" stroke-width="3" fill="none" opacity=".7"/>
{ronin(mx - 10, SH - 152, 1.18)}
{sil_shiba}

<!-- snowy foreground -->
<path d="M0 {SH - 40} C220 {SH - 64} 520 {SH - 30} 760 {SH - 46} C960 {SH - 60} 1120 {SH - 34} {W} {SH - 48} L{W} {SH} L0 {SH} Z" fill="url(#ground)"/>

<!-- title -->
{mono.text("ARPIT-OO  /  CSE ’27, THAPAR", 72, 96, 14, VERM, tracking=2)}
{ser_xb.text("Arpit Walia", 66, 196, 100, TEXT, tracking=-1)}
{brush.text("雪の中の浪人", 72, 252, 30, VERM, tracking=10)}
{ser_b.text("jumps in head first, figures it out on the way down.", 72, 300, 22, SUB)}

<g transform="translate(676 116) rotate(-6)">
  <rect width="60" height="60" rx="6" fill="none" stroke="{VERM}" stroke-width="3"/>
  {brush.text("必", 30, 27, 21, VERM, anchor="middle")}
  {brush.text("成", 30, 51, 21, VERM, anchor="middle")}
</g>
<rect x="1213" y="76" width="1" height="200" fill="{VERM}" opacity=".5"/>
{brush.vtext("独行道", 1238, 72, 30, VERM, gap=1.12)}

{snow}

<rect y="{SH}" width="{W}" height="{BAND}" fill="#070a14"/>
<rect y="{SH}" width="{W}" height="2" fill="{VERM}"/>
<g class="mq">
  {ser_b.text(marquee, 20, SH + 29, mq_size, "#cfd6e2", tracking=0.6)}
  {ser_b.text(marquee, 20 + mq_w, SH + 29, mq_size, "#cfd6e2", tracking=0.6)}
</g>
</svg>'''
    (OUT / "banner.svg").write_text(svg, encoding="utf-8")


# ---------------------------------------------------------------- burning house
def burning_house():
    W, H = 1280, 520
    FLOOR = 430
    # shoji walls: paper glows and flickers from the fire behind it
    shoji = []
    for i, (x, w) in enumerate([(40, 250), (990, 250)]):
        shoji.append(
            f'<rect x="{x}" y="70" width="{w}" height="{FLOOR - 70}" fill="#f2b45e">'
            f'<animate attributeName="fill" values="#f2b45e;#ffd58a;#e99a48;#ffc56e;#f2b45e" dur="{1.3 + i * .4:.1f}s" repeatCount="indefinite"/></rect>')
        # flame silhouettes cast on the paper from behind
        shoji.append(f'<g opacity=".35" fill="#8a2a12">{fire_cluster(x + w / 2, FLOOR, w, 300, 4, 40 + i, 1.6)}</g>'
                     .replace('fill="#c22a1c"', 'fill="#8a2a12"').replace('fill="#ff6a2b"', 'fill="#a8361a"')
                     .replace('fill="#ffb238"', 'fill="#b8461f"').replace('fill="#ffe9a8"', 'fill="#c45624"'))
        grid = "".join(f'<path d="M{x + w * k / 4:.0f} 70 V{FLOOR}"/>' for k in range(1, 4))
        grid += "".join(f'<path d="M{x} {70 + (FLOOR - 70) * k / 5:.0f} H{x + w}"/>' for k in range(1, 5))
        shoji.append(f'<g stroke="#2a130c" stroke-width="5">{grid}</g>'
                     f'<rect x="{x}" y="70" width="{w}" height="{FLOOR - 70}" fill="none" stroke="#2a130c" stroke-width="9"/>')

    smoke = []
    rnd = random.Random(21)
    for i in range(9):
        cx, r = rnd.uniform(0, W), rnd.uniform(40, 80)
        dur = rnd.uniform(7, 12)
        smoke.append(
            f'<circle cx="{cx:.0f}" cy="{rnd.uniform(10, 60):.0f}" r="{r:.0f}" fill="#120808">'
            f'<animateTransform attributeName="transform" type="translate" values="0 0;{rnd.uniform(-60, 60):.0f} -40" dur="{dur:.1f}s" begin="-{rnd.uniform(0, dur):.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;.85;0" dur="{dur:.1f}s" begin="-{rnd.uniform(0, dur):.1f}s" repeatCount="indefinite"/></circle>')

    bubble_text = ser_xb.text("i am fine.", 0, 0, 34, "#1e1a17", anchor="middle")
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">
<title>A shiba in a straw hat sips tea in a burning room and says: i am fine.</title>
<defs>
  <linearGradient id="room" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a0b08"/><stop offset=".6" stop-color="#4a1a10"/><stop offset="1" stop-color="#7a2a14"/></linearGradient>
  <filter id="smk" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>
  <radialGradient id="heat" cx=".5" cy=".85" r=".7"><stop offset="0" stop-color="#ff8a2b" stop-opacity=".55"/><stop offset="1" stop-color="#ff8a2b" stop-opacity="0"/></radialGradient>
  <style>
    .wag{{animation:wag 1.1s ease-in-out infinite;transform-box:fill-box;transform-origin:0% 100%}}
    @keyframes wag{{0%,100%{{transform:rotate(0)}}50%{{transform:rotate(-9deg)}}}}
    .scarf{{animation:scarf 1.4s ease-in-out infinite;transform-box:fill-box;transform-origin:0% 50%}}
    @keyframes scarf{{0%,100%{{transform:skewY(0) scaleX(1)}}50%{{transform:skewY(-7deg) scaleX(1.1)}}}}
    .blink{{animation:blink 4.5s infinite;transform-box:fill-box;transform-origin:50% 50%}}
    @keyframes blink{{0%,92%,100%{{transform:scaleY(1)}}95%{{transform:scaleY(.1)}}}}
    .head{{animation:bob 3.2s ease-in-out infinite;transform-box:fill-box;transform-origin:50% 100%}}
    @keyframes bob{{0%,100%{{transform:rotate(0)}}50%{{transform:rotate(-2deg)}}}}
    .steam path{{animation:steam 2.6s ease-in-out infinite}}
    .steam path:nth-child(2){{animation-delay:-1.3s}}
    @keyframes steam{{0%{{opacity:0;transform:translateY(0)}}40%{{opacity:.9}}100%{{opacity:0;transform:translateY(-22px)}}}}
    .bub{{animation:bub 3s ease-in-out infinite;transform-box:fill-box;transform-origin:0% 100%}}
    @keyframes bub{{0%,100%{{transform:rotate(0)}}50%{{transform:rotate(1.5deg)}}}}
  </style>
</defs>
<rect width="{W}" height="{H}" rx="14" fill="url(#room)"/>

<!-- ceiling beams -->
<g fill="#140806"><rect x="0" y="40" width="{W}" height="22"/><rect x="0" y="0" width="{W}" height="14"/>
<rect x="300" y="0" width="18" height="62"/><rect x="640" y="0" width="18" height="62"/><rect x="962" y="0" width="18" height="62"/></g>

{"".join(shoji)}

<!-- fire licking along the ceiling beam -->
<g transform="translate(0 {62}) scale(1 -1) translate(0 -{62})">{fire_cluster(470, 62, 260, 60, 7, 7, 1.0)}{fire_cluster(820, 62, 200, 50, 5, 8, 1.1)}</g>

<!-- big fires at the walls -->
{fire_cluster(165, FLOOR, 300, 330, 7, 1, 1.0)}
{fire_cluster(1115, FLOOR, 300, 350, 7, 2, 1.05)}
{fire_cluster(380, FLOOR, 90, 120, 3, 3, .9)}
{fire_cluster(915, FLOOR, 110, 150, 3, 4, .95)}

<g filter="url(#smk)">{"".join(smoke)}</g>

<!-- heat glow, flickering -->
<rect width="{W}" height="{H}" rx="14" fill="url(#heat)"><animate attributeName="opacity" values="{flicker_values(5)}" dur="2.2s" repeatCount="indefinite"/></rect>

<!-- tatami -->
<rect x="0" y="{FLOOR}" width="{W}" height="{H - FLOOR}" fill="#9c7f3e"/>
<path d="M0 {FLOOR} H{W}" stroke="#2a130c" stroke-width="5"/>
<g stroke="#7a6230" stroke-width="2"><path d="M320 {FLOOR} V{H} M640 {FLOOR} V{H} M960 {FLOOR} V{H}"/></g>
<rect x="0" y="{FLOOR}" width="{W}" height="{H - FLOOR}" fill="#ff8a2b" opacity=".15"><animate attributeName="opacity" values="{flicker_values(9, lo=.05, hi=.25)}" dur="1.7s" repeatCount="indefinite"/></rect>

<!-- low table + tea -->
<rect x="700" y="{FLOOR - 34}" width="190" height="13" rx="3" fill="#3b2414" stroke="#140806" stroke-width="3"/>
<rect x="712" y="{FLOOR - 22}" width="10" height="24" fill="#3b2414" stroke="#140806" stroke-width="2.5"/>
<rect x="868" y="{FLOOR - 22}" width="10" height="24" fill="#3b2414" stroke="#140806" stroke-width="2.5"/>
<path d="M760 {FLOOR - 62} h34 l-5 28 h-24 z" fill="#e9eef7" stroke="#140806" stroke-width="3" stroke-linejoin="round"/>
<path d="M764 {FLOOR - 52} h26" stroke="#5f8a5a" stroke-width="4"/>
<g class="steam" stroke="#f2f6fb" stroke-width="2.5" fill="none" stroke-linecap="round">
  <path d="M770 {FLOOR - 70} q-6 -10 2 -18 q6 -8 0 -16"/><path d="M784 {FLOOR - 70} q-6 -10 2 -18 q6 -8 0 -16"/>
</g>

<!-- the shiba, unbothered -->
{lib.shiba(620, FLOOR + 6, 1.15).replace('fill="' + lib.SNOW_SH + '" stroke="none" opacity=".9"', 'fill="#1a0b08" stroke="none" opacity=".45"')}

<!-- speech bubble -->
<g class="bub">
  <path d="M740 120 h220 a22 22 0 0 1 22 22 v44 a22 22 0 0 1 -22 22 h-160 l-46 34 l10 -34 h-24 a22 22 0 0 1 -22 -22 v-44 a22 22 0 0 1 22 -22 z" fill="#f2f6fb" stroke="#140806" stroke-width="4" stroke-linejoin="round"/>
  <g transform="translate(850 177)">{bubble_text}</g>
</g>

<!-- embers -->
{embers(40, 330, FLOOR - 40, 60, 26, 1)}
{embers(950, 1240, FLOOR - 40, 60, 26, 2)}
{embers(330, 950, 120, 20, 10, 3)}

<rect x="0" y="{H - 44}" width="{W}" height="44" fill="#140806" opacity=".55"/>
{mono.text("me, three days before a deadline, starting something new", W / 2, H - 16, 16, "#f2d4b0", anchor="middle")}
<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="13" fill="none" stroke="#140806" stroke-width="4"/>
</svg>'''
    (OUT / "this-is-fine.svg").write_text(svg, encoding="utf-8")


# ---------------------------------------------------------------- quote card (night)
def quote_card():
    W, H = 1280, 340
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">
<title>All strong people are truly kind. (Vagabond)</title>
<defs>
  <filter id="rough"><feTurbulence type="fractalNoise" baseFrequency=".05" numOctaves="3" seed="9"/><feDisplacementMap in="SourceGraphic" scale="9"/></filter>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{NIGHT_T}"/><stop offset="1" stop-color="{NIGHT_M}"/></linearGradient>
  <style>@keyframes draw{{from{{stroke-dashoffset:1400}}to{{stroke-dashoffset:0}}}}.ens path:first-child{{stroke-dasharray:1400;animation:draw 2.6s ease-out both}}</style>
</defs>
<rect width="{W}" height="{H}" rx="14" fill="url(#bg)"/>
<g class="ens">{lib.enso(1040, 170, 108, VERM, 24)}</g>
{brush.text("強", 1040, 202, 92, TEXT, anchor="middle")}
{ser_xb.text("All strong people", 90, 140, 70, TEXT, tracking=-0.5)}
{ser_xb.text("are truly kind.", 90, 224, 70, TEXT, tracking=-0.5)}
<rect x="94" y="262" width="44" height="3" fill="{VERM}"/>
{mono.text("VAGABOND", 152, 270, 15, SUB, tracking=3)}
<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="13" fill="none" stroke="#3a4a6b" stroke-width="3"/>
</svg>'''
    (OUT / "quote.svg").write_text(svg, encoding="utf-8")


def creed():
    W, H = 1280, 400
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">
<title>Words I live by: lore maxing. If you're afraid, don't LARP it. If you LARP it, don't be afraid.</title>
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#070a14"/><stop offset="1" stop-color="{NIGHT_M}"/></linearGradient>
  <radialGradient id="g" cx=".85" cy=".5" r=".45"><stop offset="0" stop-color="{VERM}" stop-opacity=".22"/><stop offset="1" stop-color="{VERM}" stop-opacity="0"/></radialGradient>
  <style>.pulse{{animation:p 3.2s ease-in-out infinite}}@keyframes p{{0%,100%{{opacity:.7}}50%{{opacity:1}}}}</style>
</defs>
<rect width="{W}" height="{H}" rx="14" fill="url(#bg)"/>
<rect width="{W}" height="{H}" rx="14" fill="url(#g)" class="pulse"/>
{mono.text("WORDS I LIVE BY", 92, 76, 15, VERM, tracking=4)}
{ser_xb.text("Lore maxing.", 86, 172, 84, TEXT, tracking=-1)}
<rect x="92" y="204" width="56" height="3" fill="{VERM}"/>
{ser_b.text("If you’re afraid, don’t LARP it.", 92, 262, 34, SUB)}
{ser_b.text("If you LARP it, don’t be afraid.", 92, 314, 34, TEXT)}
<g transform="translate(1010 70)">
  <rect width="150" height="260" rx="10" fill="none" stroke="{VERM}" stroke-width="3"/>
  {brush.text("覚", 75, 112, 92, VERM, anchor="middle")}
  {brush.text("悟", 75, 222, 92, VERM, anchor="middle")}
</g>
{mono.text("kakugo · resolve", 1085, 360, 12, SUB, anchor="middle", tracking=2)}
<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="13" fill="none" stroke="#3a4a6b" stroke-width="3"/>
</svg>'''
    (OUT / "creed.svg").write_text(svg, encoding="utf-8")


def divider():
    W, H = 1280, 34
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="">
<style>.spin{{animation:spin 14s linear infinite;transform-origin:640px 17px}}@keyframes spin{{to{{transform:rotate(360deg)}}}}</style>
<line x1="120" y1="17" x2="600" y2="17" stroke="{ICE}" stroke-opacity=".45" stroke-width="1.4"/>
<line x1="680" y1="17" x2="1160" y2="17" stroke="{ICE}" stroke-opacity=".45" stroke-width="1.4"/>
<circle cx="600" cy="17" r="2.5" fill="{VERM}"/><circle cx="680" cy="17" r="2.5" fill="{VERM}"/>
<g class="spin" stroke="{ICE}" stroke-width="2" stroke-linecap="round" fill="none">
  <path d="M640 3 V31 M627.9 10 L652.1 24 M627.9 24 L652.1 10"/>
  <path d="M635 6 L640 9 L645 6 M635 28 L640 25 L645 28"/>
</g>
</svg>'''
    (OUT / "divider.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    banner()
    burning_house()
    quote_card()
    creed()
    divider()
    lib.scenario()
    for f in ("banner.svg", "this-is-fine.svg", "quote.svg", "creed.svg", "divider.svg", "scenario.svg"):
        print(f, (OUT / f).stat().st_size // 1024, "KB")
