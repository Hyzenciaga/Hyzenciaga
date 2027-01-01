#!/usr/bin/env python3
"""Build the theme-aware profile README for @Hyzenciaga."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GLASS = "https://hyzenciaga.github.io/Hyzenciaga/"
EMAIL = "steve.xuhaixiang@icloud.com"
# Keep the existing profile counter. Only the README should request this badge.
VIEWS = (
    "https://visitor-badge.laobi.icu/badge?page_id=hyzenciaga"
    "&amp;left_text=views&amp;left_color=%23233043&amp;right_color=%23265065&amp;radius=10&amp;height=24"
)


def contact(name: str, href: str, label: str) -> str:
    asset = f"./assets/link-{name}"
    return f"""<a href="{href}" title="{label}"><picture>
    <source media="(max-width: 899px) and (prefers-color-scheme: dark)" srcset="{asset}-compact-dark.svg">
    <source media="(max-width: 899px)" srcset="{asset}-compact-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="{asset}-dark.svg">
    <img alt="{label}" src="{asset}-light.svg" height="24"></picture></a>"""


README = f"""<p align="center">
  <a href="{GLASS}" title="Explore the interactive ASCII ocean"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/abyss-dark.gif">
    <img alt="Hyzenciaga · an ASCII shark swims behind liquid glass" src="./assets/abyss-light.gif" width="100%">
  </picture></a>
  <br>
  <a href="{GLASS}" title="Open the ocean and turn on sound"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/pulse-dark.svg">
    <img alt="120 bpm · GitHub contributions over the past year" src="./assets/pulse-light.svg" width="520">
  </picture></a>
</p>

<p align="center">
  <img alt="Profile views" src="{VIEWS}" height="24">
  &nbsp;
  {contact("mail", f"mailto:{EMAIL}", EMAIL)}
  &nbsp;
  {contact("play", GLASS, "Interactive glass")}
</p>
"""

(ROOT / "README.md").write_text(README, encoding="utf-8")
print("Wrote README.md")
