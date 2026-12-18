#!/usr/bin/env python3
"""Assemble README.md with dual-theme <picture> artboards, inline cinema reel,
Sonic Deck, clickable 2x2 exhibition cards, and native GitHub WebGL STL / GeoJSON / KaTeX / Mermaid drawers."""

from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent.parent
STL_SRC = Path("/tmp/inference_torus.stl")
STL_DST = ROOT / "assets" / "inference-torus.stl"
if STL_SRC.exists():
    shutil.copyfile(STL_SRC, STL_DST)

stl_text = STL_DST.read_text(encoding="utf-8").strip()

TEMPLATE = r"""<div align="center">

<!-- 01 // HERO MASTHEAD & FARADAY INFERENCE MANIFOLD -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/hero-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/hero-light.svg">
  <img alt="Steve Xu (Hyzenciaga) — I contain multitudes. Archive of Inference." src="./assets/hero-light.svg" width="100%">
</picture>

<br/>

<!-- 02 // 24FPS DIRECTOR'S CUT LAUNCH REEL (ZERO-CLICK INLINE CINEMA) -->
<a href="https://hyzenciaga.github.io/Hyzenciaga/" title="Enter Sonic Screening Room — Watch 24fps Launch Film with Stereo Score">
  <img alt="Archive of Inference — 24fps Director's Reel (Click for Stereo Audio)" src="./assets/inference-reel.gif" width="100%">
</a>

<!-- 02B // 33 1/3 RPM SONIC ARCHIVE & WEBAUDIO 4-STEM DJ DECK -->
<a href="https://hyzenciaga.github.io/Hyzenciaga/" title="Launch Full Film with Stereo Audio + Live 4-Stem Tokyo Minimal Synth Deck">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/sonic-deck-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/sonic-deck-light.svg">
    <img alt="Sonic Archive — Archive of Inference (Tokyo Night Shift) · 120 BPM" src="./assets/sonic-deck-light.svg" width="100%">
  </picture>
</a>

<br/>

<!-- 03 // ARCHITECTURE OF SELF: THREE MULTITUDES & SIX OBSESSIONS -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/multitudes-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/multitudes-light.svg">
  <img alt="Three Multitudes: Engineer, Designer, Maker — and Six Obsessions" src="./assets/multitudes-light.svg" width="100%">
</picture>

<br/>

<!-- 04 // LIVE EMPIRICAL TELEMETRY & 53-WEEK SEISMOGRAPH -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/telemetry-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/telemetry-light.svg">
  <img alt="Empirical Telemetry — 53-Week Seismograph & Public Codebase Spectrum" src="./assets/telemetry-light.svg" width="100%">
</picture>

<br/>

<!-- 05 // SELECTED ARTIFACTS: EXHIBITION HEADER + 2x2 CLICKABLE BENTO GRID -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/section-works-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/section-works-light.svg">
  <img alt="Selected Artifacts — Exhibition of Works" src="./assets/section-works-light.svg" width="100%">
</picture>

</div>

<p align="center">
  <a href="https://github.com/Hyzenciaga/token-dance-releases"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/card-tokendance-dark.svg"><source media="(prefers-color-scheme: light)" srcset="./assets/card-tokendance-light.svg"><img alt="Token Dance — macOS AI Token & Cost Sankey Tracker" src="./assets/card-tokendance-light.svg" width="49%"></picture></a>
  <a href="https://github.com/Hyzenciaga/claude-dance"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/card-claudedance-dark.svg"><source media="(prefers-color-scheme: light)" srcset="./assets/card-claudedance-light.svg"><img alt="ClaudeDance — Visual & Rewindable Desktop Workspace for Claude Code" src="./assets/card-claudedance-light.svg" width="49%"></picture></a>
</p>

<p align="center">
  <a href="https://github.com/Hyzenciaga/super-grill"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/card-supergrill-dark.svg"><source media="(prefers-color-scheme: light)" srcset="./assets/card-supergrill-light.svg"><img alt="Super Grill — Agentic Engineering Governance & Premise Cross-Examination" src="./assets/card-supergrill-light.svg" width="49%"></picture></a>
  <a href="https://github.com/Hyzenciaga/bambu-studio-ai"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/card-bambu-dark.svg"><source media="(prefers-color-scheme: light)" srcset="./assets/card-bambu-light.svg"><img alt="Bambu Studio AI — Full-Stack 3D Fabrication Agent Skill" src="./assets/card-bambu-light.svg" width="49%"></picture></a>
</p>

---

### `ARCHIVE DRAWERS` · Interactive 3D Fabrication, Geospatial & Evaluation Specs

<details>
<summary><b>ARCHIVE I &nbsp;//&nbsp; INTERACTIVE 3D FABRICATION MANIFOLD — TWISTED TORUS (DRAG TO ORBIT IN WEBGL · χ(M) = 0)</b></summary>
<br/>

> [!TIP]
> **Native GitHub WebGL 3D Viewport** — Drag to orbit, scroll to zoom, or toggle **Wireframe / Solid / Surface Normals** in the toolbar. Watertight 224-facet genus-1 architectural Möbius ring (`0` non-manifold edges, ready for Bambu Studio slicing).

```stl
__STL_MESH__
```

</details>

<details>
<summary><b>ARCHIVE II &nbsp;//&nbsp; GEOSPATIAL FOOTPRINT — TOKYO DESIGN &amp; LISTENING CORRIDOR (35.6762°N, 139.6503°E)</b></summary>
<br/>

```geojson
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "properties": {
        "name": "Daikanyama — Spatial & Industrial Design Cafes",
        "marker-color": "#C45A38",
        "marker-size": "medium"
      },
      "geometry": { "type": "Point", "coordinates": [139.7031, 35.6489] }
    },
    {
      "type": "Feature",
      "properties": {
        "name": "Shibuya — Vinyl Listening Bars & 120 BPM Minimal Sets",
        "marker-color": "#D97757",
        "marker-size": "large"
      },
      "geometry": { "type": "Point", "coordinates": [139.7016, 35.6595] }
    },
    {
      "type": "Feature",
      "properties": {
        "name": "Minami-Aoyama — Garment Structure & Architecture Galleries",
        "marker-color": "#8C6D46",
        "marker-size": "medium"
      },
      "geometry": { "type": "Point", "coordinates": [139.7126, 35.6654] }
    },
    {
      "type": "Feature",
      "properties": {
        "name": "Nakameguro — Quiet Morning PKM & LLM Evaluation Notes",
        "marker-color": "#4A7864",
        "marker-size": "medium"
      },
      "geometry": { "type": "Point", "coordinates": [139.6989, 35.6443] }
    },
    {
      "type": "Feature",
      "properties": {
        "stroke": "#D97757",
        "stroke-width": 3,
        "stroke-opacity": 0.85,
        "name": "Tokyo Creative Walk"
      },
      "geometry": {
        "type": "LineString",
        "coordinates": [
          [139.6989, 35.6443],
          [139.7031, 35.6489],
          [139.7016, 35.6595],
          [139.7126, 35.6654]
        ]
      }
    }
  ]
}
```

</details>

<details>
<summary><b>ARCHIVE III &nbsp;//&nbsp; AI EVALUATION FORMALISM &amp; AGENTIC HARNESS TOPOLOGY (KATEX + MERMAID)</b></summary>
<br/>

> *“In the AI era, engineering teams need more than people who write code—they need people who can define rigorous standards for what **good** means.”*

For an agentic policy $\pi_\theta$ operating over multimodal task distribution $\mathcal{D}$, evaluation optimizes semantic fidelity $\mathcal{S}$ while bounding hallucination divergence and token-latency cost:

$$\mathcal{J}(\pi_\theta) = \mathbb{E}_{(x, r) \sim \mathcal{D}}\Big[ \mathcal{S}_{\text{rubric}}\big(\pi_\theta(x),\, r\big) - \lambda_{\text{hall}} \cdot D_{\mathrm{KL}}\big(P_{\text{grounded}}(\cdot \mid x) \,\|\, \pi_\theta(\cdot \mid x)\big) - \eta \cdot \log\big(1 + C_{\text{token}}(\pi_\theta)\big) \Big]$$

```mermaid
flowchart LR
    H["Premise & Spec"] --> SG["Super Grill<br/>(Forensic Premise Audit)"]
    SG -->|"Verified Frontier"| CD["ClaudeDance<br/>(Visual Rewindable Execution)"]
    CD -->|"Session Telemetry"| TD["Token Dance<br/>(Cache & Cost Sankey)"]
    CD -->|"Physical Output"| BS["Bambu Studio AI<br/>(3D Slicing & Print)"]
    TD -->|"Pareto Feedback J(π)"| EV["LLM Evaluation Harness"]
    EV -->|"Rubric Calibration"| SG
```

</details>

<br/>

<!-- 06 // TACTILE CORRESPONDENCE ROW -->
<p align="center">
  <a href="https://hexahaix.pages.dev/en/"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/connect-web-dark.svg"><source media="(prefers-color-scheme: light)" srcset="./assets/connect-web-light.svg"><img alt="Website — hexahaix.pages.dev" src="./assets/connect-web-light.svg" width="24%"></picture></a>
  <a href="https://hyzenciaga.github.io/Hyzenciaga/"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/connect-room-dark.svg"><source media="(prefers-color-scheme: light)" srcset="./assets/connect-room-light.svg"><img alt="Sonic & Film Screening Room" src="./assets/connect-room-light.svg" width="24%"></picture></a>
  <a href="mailto:steve.xuhaixiang@icloud.com"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/connect-mail-dark.svg"><source media="(prefers-color-scheme: light)" srcset="./assets/connect-mail-light.svg"><img alt="Email — steve.xuhaixiang@icloud.com" src="./assets/connect-mail-light.svg" width="24%"></picture></a>
  <a href="https://github.com/Hyzenciaga"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/connect-gh-dark.svg"><source media="(prefers-color-scheme: light)" srcset="./assets/connect-gh-light.svg"><img alt="GitHub — @Hyzenciaga" src="./assets/connect-gh-light.svg" width="24%"></picture></a>
</p>

<!-- 07 // EDITORIAL COLOPHON -->
<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/footer-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/footer-light.svg">
    <img alt="Colophon — Designed & Engineered in Tokyo by Steve Xu" src="./assets/footer-light.svg" width="100%">
  </picture>
</div>
"""

readme = TEMPLATE.replace("__STL_MESH__", stl_text)
(ROOT / "README.md").write_text(readme, encoding="utf-8")
print("Wrote README.md:", len(readme), "bytes")
