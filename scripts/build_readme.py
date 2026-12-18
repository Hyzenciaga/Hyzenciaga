#!/usr/bin/env python3
"""Assemble ultra-minimalist, whitespace-first README.md for @hyzenciaga."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

README = """<div align="center">

<br/>

<a href="https://hyzenciaga.github.io/Hyzenciaga/" title="hyzenciaga — interactive liquid glass × ascii abyss">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/abyss-dark.gif">
    <source media="(prefers-color-scheme: light)" srcset="./assets/abyss-light.gif">
    <img alt="hyzenciaga" src="./assets/abyss-light.gif" width="100%">
  </picture>
</a>

<br/>

<a href="https://hyzenciaga.github.io/Hyzenciaga/" title="launch interactive liquid glass &amp; 120 bpm ambient synth">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/pulse-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/pulse-light.svg">
    <img alt="120 bpm · signals · views" src="./assets/pulse-light.svg" width="100%">
  </picture>
</a>

<br/>

<p align="center">
  <a href="https://hexahaix.pages.dev/en/"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/link-web-dark.svg"><source media="(prefers-color-scheme: light)" srcset="./assets/link-web-light.svg"><img alt="hexahaix.pages.dev" src="./assets/link-web-light.svg" height="44"></picture></a>
  &nbsp;&nbsp;
  <a href="mailto:steve.xuhaixiang@icloud.com"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/link-mail-dark.svg"><source media="(prefers-color-scheme: light)" srcset="./assets/link-mail-light.svg"><img alt="email" src="./assets/link-mail-light.svg" height="44"></picture></a>
  &nbsp;&nbsp;
  <a href="https://hyzenciaga.github.io/Hyzenciaga/"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/link-play-dark.svg"><source media="(prefers-color-scheme: light)" srcset="./assets/link-play-light.svg"><img alt="interactive glass" src="./assets/link-play-light.svg" height="44"></picture></a>
</p>

<br/>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://hits.sh/github.com/Hyzenciaga/Hyzenciaga.svg?style=flat-square&amp;label=visitors&amp;extraCount=124&amp;labelColor=0d1117&amp;color=0d1117">
  <source media="(prefers-color-scheme: light)" srcset="https://hits.sh/github.com/Hyzenciaga/Hyzenciaga.svg?style=flat-square&amp;label=visitors&amp;extraCount=124&amp;labelColor=18181b&amp;color=27272a">
  <img alt="visitors" src="https://hits.sh/github.com/Hyzenciaga/Hyzenciaga.svg?style=flat-square&amp;label=visitors&amp;extraCount=124&amp;labelColor=18181b&amp;color=27272a" height="18">
</picture>

<br/><br/>

</div>
"""

(ROOT / "README.md").write_text(README, encoding="utf-8")
print("Wrote minimalist README.md:", len(README), "bytes")
