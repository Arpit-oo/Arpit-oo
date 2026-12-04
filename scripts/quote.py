"""Rotate the 'scroll of the day' quote inside README.md.

Picks a quote by day-of-year so it changes daily and is deterministic.
Run by .github/workflows/daily-scroll.yml.
"""
import datetime
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
QUOTES = json.loads((ROOT / "scripts" / "quotes.json").read_text(encoding="utf-8"))

today = datetime.datetime.now(datetime.timezone.utc).date()
text, who = QUOTES[today.toordinal() % len(QUOTES)]

block = (
    "<!--SCROLL:START-->\n"
    f"> *“{text}”*  \n"
    f"> — {who}  \n"
    f"> <sub>scroll unrolled on {today.isoformat()} · a new one falls every dawn ❄</sub>\n"
    "<!--SCROLL:END-->"
)

readme = README.read_text(encoding="utf-8")
new = re.sub(r"<!--SCROLL:START-->.*?<!--SCROLL:END-->", block, readme, flags=re.S)
if new != readme:
    README.write_text(new, encoding="utf-8")
    print("scroll updated:", text)
else:
    print("scroll unchanged")
