"""ORV-style system window cards for the profile README.

Static cards: character information (tech stack as skills), constellation
messages, sponsor selection. Live cards: Star Stream channel stats and the
scenario log (recent public pushes). Text is rendered as vector paths with
DM Mono (OFL, vendored in scripts/fonts) so it looks identical everywhere.

Usage:
  GH_TOKEN=... python scripts/orv_cards.py
Runs daily via .github/workflows/orv-cards.yml.
"""
import datetime as dt
import json
import os
import pathlib
import urllib.request

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "orv"
DATA = ROOT / "scripts" / "data" / "orv.json"
LOGIN = "Arpit-oo"

BG = "#0f1626"
BG2 = "#16213a"
ICE = "#8fb3ff"
ICE_L = "#cfe3ff"
TXT = "#e9eef7"
DIM = "#8a97b0"
RED = "#e8483a"
GOLD = "#f2c46d"


# ---------------------------------------------------------------- font
class Font:
    def __init__(self, path):
        tt = TTFont(path)
        self.gs, self.cmap, self.upm = tt.getGlyphSet(), tt.getBestCmap(), tt["head"].unitsPerEm
        self.cache = {}

    def glyph(self, ch):
        if ch not in self.cache:
            g = self.cmap.get(ord(ch)) or self.cmap[ord("?")]
            pen = SVGPathPen(self.gs)
            self.gs[g].draw(pen)
            self.cache[ch] = (pen.getCommands(), self.gs[g].width)
        return self.cache[ch]

    def width(self, s, size):
        return sum(self.glyph(c)[1] for c in s) * size / self.upm

    def text(self, s, x, y, size, fill=TXT, anchor="start", cls=""):
        k = size / self.upm
        if anchor == "middle":
            x -= self.width(s, size) / 2
        elif anchor == "end":
            x -= self.width(s, size)
        parts, cx = [], 0
        for c in s:
            d, adv = self.glyph(c)
            if d:
                parts.append(f'<path transform="translate({cx} 0)" d="{d}"/>')
            cx += adv
        c = f' class="{cls}"' if cls else ""
        return (f'<g{c} fill="{fill}" transform="translate({x:.1f} {y:.1f}) scale({k:.5f} {-k:.5f})">'
                f'{"".join(parts)}</g>')


F = Font(ROOT / "scripts" / "fonts" / "DMMono-Medium.ttf")


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def frame(W, H, title, extra_css="", subtitle=None):
    sub = F.text(subtitle, W / 2, 92, 14, DIM, anchor="middle") if subtitle else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">
<title>{esc(title)}</title>
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="{BG2}"/></linearGradient>
  <style>
    .glow{{animation:glow 2.8s ease-in-out infinite}}@keyframes glow{{0%,100%{{opacity:.35}}50%{{opacity:1}}}}
    {extra_css}
  </style>
</defs>
<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="10" fill="url(#bg)" stroke="{ICE}" stroke-opacity=".35" stroke-width="2"/>
<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="10" fill="none" stroke="{ICE}" stroke-width="2" class="glow"/>
<path d="M18 44 V18 H44 M{W - 44} 18 H{W - 18} V44 M{W - 18} {H - 44} V{H - 18} H{W - 44} M44 {H - 18} H18 V{H - 44}" stroke="{ICE_L}" stroke-width="2.5" fill="none"/>
{F.text(f"[ {title} ]", W / 2, 62, 21, ICE, anchor="middle")}
{sub}
<line x1="70" y1="{106 if subtitle else 84}" x2="{W - 70}" y2="{106 if subtitle else 84}" stroke="{ICE}" stroke-opacity=".3"/>
'''


def bar(x, y, w, frac, color=ICE, h=8):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h / 2}" fill="#24304a"/>'
            f'<rect x="{x}" y="{y}" width="{max(h, w * frac):.0f}" height="{h}" rx="{h / 2}" fill="{color}"/>')


def save(name, svg):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(svg + "</svg>\n", encoding="utf-8")


# ---------------------------------------------------------------- static cards
SKILLS = [
    # (ORV skill, what it actually is, level, max)
    ("Omniscient Reader's Viewpoint", "LLMs, agents, Claude API, prompting", 9, 10),
    ("Fourth Wall", "TypeScript. the types keep the chaos out", 9, 10),
    ("Bookmark", "Python. can summon any library", 9, 10),
    ("Character List", "React, Next.js, Tailwind", 8, 10),
    ("Ways of Survival", "FastAPI, WebSockets, SQLite, Docker", 7, 10),
    ("Sage's Eye", "PyTorch, RL, OpenCV", 7, 10),
    ("Breaking the Sky Swordsmanship", "Rust. the borrow checker bowed, eventually", 6, 10),
    ("Electrification", "ESP32, C, things with wires", 6, 10),
]


def character():
    W, H = 1280, 640
    s = [frame(W, H, "Character Information")]
    # left column: identity
    rows = [
        ("Name", "Arpit Walia"),
        ("Age", "old enough to know better"),
        ("Sponsor", "Shiba of the Burning House"),
        ("Class", "Ronin (CSE '27, Thapar)"),
        ("Attributes", "Jack of All Trades (Legendary)"),
        ("", "Head-First Diver (Hero)"),
        ("", "Main Character (unverified)"),
    ]
    y = 132
    for k, v in rows:
        if k:
            s.append(F.text(k, 80, y, 16, ICE))
        s.append(F.text(v, 210, y, 16, TXT))
        y += 32
    y += 10
    s.append(F.text("Overall Stats", 80, y, 16, ICE))
    y += 30
    for name, val, frac, col in [("Stamina", "Lv. 3 AM", .82, ICE), ("Strength", "Lv. ??", .5, ICE),
                                 ("Agility", "Lv. HIGH", .9, ICE), ("Magic Power", "Lv. TypeScript", .95, GOLD)]:
        s.append(F.text(name, 96, y, 15, DIM))
        s.append(bar(230, y - 10, 210, frac, col))
        s.append(F.text(val, 456, y, 14, TXT))
        y += 30
    s.append(F.text("Stigma", 80, y + 10, 16, ICE))
    s.append(F.text("[Jump First Lv. MAX]  [This Is Fine Lv. 5]", 210, y + 10, 15, RED))

    # right column: tech stack as exclusive skills
    x0 = 640
    s.append(f'<line x1="{x0 - 30}" y1="112" x2="{x0 - 30}" y2="{H - 60}" stroke="{ICE}" stroke-opacity=".2"/>')
    s.append(F.text("Exclusive Skills", x0, 132, 16, ICE))
    y = 172
    for i, (skill, real, lv, mx) in enumerate(SKILLS):
        s.append(f'<g class="sk" style="animation-delay:{i * .18:.2f}s">')
        s.append(F.text(f"[{skill}]", x0, y, 15, TXT))
        s.append(F.text(f"Lv. {lv}", W - 80, y, 15, GOLD if lv >= 9 else ICE_L, anchor="end"))
        s.append(F.text(real, x0 + 14, y + 22, 13, DIM))
        s.append(bar(W - 250, y + 13, 170, lv / mx, GOLD if lv >= 9 else ICE, 6))
        s.append("</g>")
        y += 54
    s[0] = s[0].replace("{extra}", "")
    svg = "".join(s).replace(
        "<style>", "<style>.sk{animation:sk .6s ease-out both}@keyframes sk{from{opacity:0;transform:translateX(12px)}to{opacity:1;transform:none}}", 1)
    save("character.svg", svg)


CONSTELLATIONS = [
    ("Demon-like Judge of Fire", "approves of your 3 AM commit."),
    ("Prisoner of the Golden Headband", "is laughing at your merge conflict."),
    ("Abyssal Black Flame Dragon", "says your banner is dark enough. barely."),
    ("Secretive Plotter", "has starred one of your repositories."),
    ("Maritime War God", "respects the whale."),
    ("Shiba of the Burning House", "says this is fine."),
]


def constellations():
    W, H = 1280, 470
    CYCLE = 15.0
    n = len(CONSTELLATIONS) + 1
    css = []
    for i in range(n):
        a = i * 1.2 / CYCLE * 100
        css.append(f"@keyframes m{i}{{0%,{a:.1f}%{{opacity:0;transform:translateY(8px)}}"
                   f"{a + 2.5:.1f}%,90%{{opacity:1;transform:none}}96%,100%{{opacity:0}}}}"
                   f".m{i}{{opacity:0;animation:m{i} {CYCLE}s ease-out infinite}}")
    s = [frame(W, H, "Indirect messages from the constellations", "".join(css))]
    y = 136
    for i, (who, what) in enumerate(CONSTELLATIONS):
        line_a, line_c = "[The constellation '", f"' {what}]"
        xa = 80
        xb = xa + F.width(line_a, 17)
        xc = xb + F.width(who, 17)
        s.append(f'<g class="m{i}">{F.text(line_a, xa, y, 17, TXT)}{F.text(who, xb, y, 17, GOLD)}'
                 f'{F.text(line_c, xc, y, 17, TXT)}</g>')
        y += 40
    s.append(f'<g class="m{n - 1}">{F.text("[100 coins have been sponsored.]", 80, y + 14, 17, ICE)}</g>')
    save("constellations.svg", "".join(s))


def sponsors():
    W, H = 1280, 330
    s = [frame(W, H, "Several constellations wish to contact you", subtitle="choose your sponsor. links are right below this window.")]
    opts = [("arpitwalia.me", "the dojo. everything lives here."),
            ("x · @arpot_00", "where the yapping happens."),
            ("arpit13walia@gmail.com", "for scenarios, offers, and dog photos.")]
    x = 80
    w = (W - 160 - 40) / 3
    for i, (a, b) in enumerate(opts):
        bx = x + i * (w + 20)
        s.append(f'<rect x="{bx:.0f}" y="132" width="{w:.0f}" height="130" rx="8" fill="#0b1120" stroke="{ICE}" stroke-opacity=".45"/>')
        s.append(F.text(f"Option {i + 1}", bx + 20, 166, 14, DIM))
        s.append(F.text(a, bx + 20, 200, 18, GOLD if i == 0 else TXT))
        s.append(F.text(b, bx + 20, 236, 13, DIM))
    save("sponsors.svg", "".join(s))


# ---------------------------------------------------------------- live cards
def gql(query, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql", data=json.dumps({"query": query}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "orv-cards"})
    with urllib.request.urlopen(req) as r:
        out = json.load(r)
    if "errors" in out:
        raise SystemExit(out["errors"])
    return out["data"]


def fetch(token):
    q = f'''{{
  user(login: "{LOGIN}") {{
    followers {{ totalCount }}
    pub: repositories(ownerAffiliations: OWNER, privacy: PUBLIC, first: 100, orderBy: {{field: PUSHED_AT, direction: DESC}}) {{
      totalCount
      nodes {{ name isFork pushedAt stargazerCount primaryLanguage {{ name color }}
        defaultBranchRef {{ target {{ ... on Commit {{ messageHeadline committedDate }} }} }} }}
    }}
    priv: repositories(ownerAffiliations: OWNER, privacy: PRIVATE) {{ totalCount }}
    contributionsCollection {{
      totalCommitContributions restrictedContributionsCount totalPullRequestContributions
      contributionCalendar {{ totalContributions weeks {{ contributionDays {{ date contributionCount }} }} }}
    }}
  }}
}}'''
    return gql(q, token)


def streaks(days):
    today = dt.date.today()
    days = [d for d in days if dt.date.fromisoformat(d["date"]) <= today]
    longest = cur = 0
    for d in days:
        cur = cur + 1 if d["contributionCount"] else 0
        longest = max(longest, cur)
    current = 0
    for d in reversed(days):
        if d["contributionCount"]:
            current += 1
        elif d["date"] == today.isoformat():
            continue  # today isn't over yet
        else:
            break
    return current, longest


def ago(iso):
    t = dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))
    s = (dt.datetime.now(dt.timezone.utc) - t).total_seconds()
    if s < 3600:
        return f"{int(s // 60)}m ago"
    if s < 86400:
        return f"{int(s // 3600)}h ago"
    return f"{int(s // 86400)}d ago"


def channel(d):
    u = d["user"]
    data = json.loads(DATA.read_text()) if DATA.exists() else {}
    # GITHUB_TOKEN in Actions can't see private repos; keep the last count seen by the owner's own token.
    if not os.environ.get("GITHUB_ACTIONS") and u["priv"]["totalCount"]:
        data["private_repos"] = u["priv"]["totalCount"]
        DATA.write_text(json.dumps(data, indent=2) + "\n")
    repos = u["pub"]["totalCount"] + data.get("private_repos", 0)
    cc = u["contributionsCollection"]
    days = [x for w in cc["contributionCalendar"]["weeks"] for x in w["contributionDays"]]
    cur, longest = streaks(days)
    total = cc["contributionCalendar"]["totalContributions"]
    commits = cc["totalCommitContributions"] + cc["restrictedContributionsCount"]

    langs = {}
    for n in u["pub"]["nodes"]:
        if n["primaryLanguage"] and not n["isFork"]:
            k = n["primaryLanguage"]["name"]
            langs.setdefault(k, [0, n["primaryLanguage"]["color"] or ICE])[0] += 1
    top = sorted(langs.items(), key=lambda kv: -kv[1][0])[:6]
    tot = sum(v[0] for _, v in top) or 1

    W, H = 1280, 560
    s = [frame(W, H, "Star Stream · Channel #ARP-0027",
               ".live{animation:live 1.2s steps(1) infinite}@keyframes live{50%{opacity:.2}}"
               ".gr{animation:gr 1.6s ease-out both}@keyframes gr{from{transform:scaleY(0)}to{transform:scaleY(1)}}",
               subtitle=f"the dokkaebi Bihyung is broadcasting · updated {dt.date.today().isoformat()}")]
    s.append(f'<circle cx="94" cy="56" r="6" fill="{RED}" class="live"/>{F.text("LIVE", 108, 62, 14, RED)}')

    stats = [
        ("Scenarios cleared", f"{commits:,}", "commits, last 12 months"),
        ("Total contributions", f"{total:,}", "the stars are watching"),
        ("Worldlines owned", f"{repos}", "repositories, public + private"),
        ("Current streak", f"{cur} days", f"longest: {longest} days"),
        ("Viewers", f"{u['followers']['totalCount']}", "followers. the channel is growing"),
        ("Coins earned", f"{total * 100:,}", "1 contribution = 100 coins"),
    ]
    for i, (k, v, note) in enumerate(stats):
        cx = 80 + (i % 3) * 380
        cy = 140 + (i // 3) * 112
        s.append(f'<rect x="{cx}" y="{cy}" width="350" height="92" rx="8" fill="#0b1120" stroke="{ICE}" stroke-opacity=".3"/>')
        s.append(F.text(k, cx + 18, cy + 28, 14, DIM))
        s.append(F.text(v, cx + 18, cy + 62, 28, GOLD if i in (0, 5) else TXT))
        s.append(F.text(note, cx + 18, cy + 82, 11, DIM))

    # last 30 days, as a bar chart
    last = [x for x in days if dt.date.fromisoformat(x["date"]) <= dt.date.today()][-30:]
    mx = max([x["contributionCount"] for x in last] + [1])
    bx, by, bw, bh = 80, 470, 560, 70
    s.append(F.text("last 30 days", bx, by - bh - 14, 13, DIM))
    gap = bw / len(last)
    for i, x in enumerate(last):
        h = max(2, bh * x["contributionCount"] / mx)
        col = RED if i == len(last) - 1 else ICE
        s.append(f'<rect class="gr" style="transform-origin:{bx + i * gap:.0f}px {by}px;animation-delay:{i * .03:.2f}s" '
                 f'x="{bx + i * gap:.1f}" y="{by - h:.1f}" width="{gap * .7:.1f}" height="{h:.1f}" rx="2" fill="{col}"/>')
    s.append(f'<line x1="{bx}" y1="{by + 2}" x2="{bx + bw}" y2="{by + 2}" stroke="{ICE}" stroke-opacity=".3"/>')

    # attribute distribution = languages across public repos
    lx = 700
    s.append(F.text("attribute distribution (public repos)", lx, by - bh - 14, 13, DIM))
    x = lx
    for name, (n, col) in top:
        w = 500 * n / tot
        s.append(f'<rect x="{x:.1f}" y="{by - 52}" width="{w - 2:.1f}" height="14" fill="{col}"/>')
        x += w
    lx2, ly = lx, by - 14
    for name, (n, col) in top:
        label = f"{name} {n}"
        s.append(f'<rect x="{lx2}" y="{ly - 9}" width="9" height="9" fill="{col}"/>{F.text(label, lx2 + 14, ly, 12, TXT)}')
        lx2 += 26 + F.width(label, 12)
        if lx2 > W - 140:
            lx2, ly = lx, ly + 20
    save("channel.svg", "".join(s))
    return u


def scenario_log(u):
    items = []
    for n in u["pub"]["nodes"]:
        if n["isFork"] or n["name"] in (LOGIN,) or not n["defaultBranchRef"]:
            continue
        c = n["defaultBranchRef"]["target"]
        items.append((n["name"], c["messageHeadline"], c["committedDate"], n["primaryLanguage"]))
        if len(items) == 5:
            break
    W, H = 1280, 140 + 62 * len(items) + 50
    css = ".r{animation:r .5s ease-out both}@keyframes r{from{opacity:0;transform:translateX(-10px)}to{opacity:1;transform:none}}"
    s = [frame(W, H, "Scenario Log · recently cleared", css)]
    y = 130
    for i, (name, msg, when, lang) in enumerate(items):
        msg = msg if len(msg) <= 64 else msg[:61] + "..."
        s.append(f'<g class="r" style="animation-delay:{i * .15:.2f}s">')
        s.append(F.text(f"#{i + 1:02d}", 80, y + 6, 15, DIM))
        s.append(F.text(f"<{name}>", 140, y + 6, 17, GOLD))
        s.append(F.text("CLEARED", W - 80, y + 6, 14, "#7fd48b", anchor="end"))
        s.append(F.text(f"\"{msg}\"", 140, y + 32, 14, TXT))
        tag = f"{ago(when)}" + (f" · {lang['name']}" if lang else "")
        s.append(F.text(tag, W - 80, y + 32, 13, DIM, anchor="end"))
        s.append("</g>")
        y += 62
    s.append(F.text("[Rewards will be paid out after the scenario ends.]", W / 2, H - 34, 14, DIM, anchor="middle"))
    save("scenario-log.svg", "".join(s))


if __name__ == "__main__":
    character()
    constellations()
    sponsors()
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        u = channel(fetch(token))
        scenario_log(u)
    else:
        print("no token: skipped live cards")
    for f in sorted(OUT.glob("*.svg")):
        print(f.name, f.stat().st_size // 1024, "KB")
