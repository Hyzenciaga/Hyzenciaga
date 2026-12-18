#!/usr/bin/env python3
"""
Archive of Inference — Dual-Theme Editorial & Kinetic SVG Generator
Designed for Steve Xu (Hyzenciaga) · Tokyo, Japan
Aesthetic synthesis:
  - Moonshot Kimi K3 ("Archive of Inference" scientific dossier & Faraday topology)
  - Anthropic Claude Opus 5.5 ("Literary Salon" parchment/obsidian editorial typography & cubic-bezier motion)
  - Swiss International Grid & Teenage Engineering / Dieter Rams industrial precision
"""

from __future__ import annotations
import json
import math
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
SNAPSHOT_PATH = ROOT / "scripts" / "telemetry_snapshot.json"

THEMES = {
    "dark": {
        "name": "dark",
        "bg": "#0D0D0C",
        "bg_elev": "#151513",
        "bg_panel": "#111110",
        "border": "#272623",
        "grid": "#1E1D1B",
        "rule": "#2E2C28",
        "tick": "#4A4740",
        "ink": "#F2EFE9",
        "ink_sec": "#A9A49B",
        "ink_muted": "#6E6A62",
        "accent": "#D97757",       # Phosphor Terracotta
        "accent_soft": "#332019",
        "brass": "#C8A97E",        # Instrument Brass
        "sage": "#7FA896",         # Oscilloscope Celadon
        "vinyl_groove": "#252422",
        "vinyl_body": "#141413",
        "heat_0": "#1F1E1C",
        "heat_1": "#543428",
        "heat_2": "#8A4D38",
        "heat_3": "#BA6447",
        "heat_4": "#E48361",
    },
    "light": {
        "name": "light",
        "bg": "#FAF8F3",
        "bg_elev": "#F2EFE7",
        "bg_panel": "#F5F2EA",
        "border": "#DFDAD0",
        "grid": "#ECE8DF",
        "rule": "#DAD4C8",
        "tick": "#B8B1A3",
        "ink": "#141413",
        "ink_sec": "#524E47",
        "ink_muted": "#878176",
        "accent": "#C45A38",       # Archival Vermilion Clay
        "accent_soft": "#F2E2DA",
        "brass": "#8C6D46",        # Warm Archival Ochre
        "sage": "#4A7864",         # Botanical Telemetry Sage
        "vinyl_groove": "#33312E",
        "vinyl_body": "#1B1A18",
        "heat_0": "#E5E0D5",
        "heat_1": "#E2BFB0",
        "heat_2": "#D6957C",
        "heat_3": "#C97051",
        "heat_4": "#B84D2B",
    },
}

FONT_SERIF = "'Iowan Old Style', 'Palatino Linotype', 'Book Antiqua', Palatino, 'Songti SC', 'Noto Serif CJK SC', Georgia, serif"
FONT_SANS = "-apple-system, BlinkMacSystemFont, 'SF Pro Text', 'Helvetica Neue', 'PingFang SC', 'Hiragino Sans', Arial, sans-serif"
FONT_MONO = "'SF Mono', ui-monospace, 'JetBrains Mono', 'Menlo', 'Consolas', monospace"


def common_style(t: dict) -> str:
    return f"""
    .serif {{ font-family: {FONT_SERIF}; }}
    .sans {{ font-family: {FONT_SANS}; }}
    .mono {{ font-family: {FONT_MONO}; }}
    .ink {{ fill: {t['ink']}; }}
    .sec {{ fill: {t['ink_sec']}; }}
    .muted {{ fill: {t['ink_muted']}; }}
    .accent {{ fill: {t['accent']}; }}
    .brass {{ fill: {t['brass']}; }}
    .sage {{ fill: {t['sage']}; }}
    .caps {{ letter-spacing: 0.14em; text-transform: uppercase; }}

    @keyframes pulseBeacon {{
      0%, 100% {{ opacity: 1; transform: scale(1); }}
      50% {{ opacity: 0.35; transform: scale(0.86); }}
    }}
    @keyframes dashFlow {{
      from {{ stroke-dashoffset: 320; }}
      to {{ stroke-dashoffset: 0; }}
    }}
    @keyframes dashFlowReverse {{
      from {{ stroke-dashoffset: 0; }}
      to {{ stroke-dashoffset: 240; }}
    }}
    @keyframes slowBreath {{
      0%, 100% {{ opacity: 0.82; }}
      50% {{ opacity: 0.38; }}
    }}
    @keyframes scene1 {{
      0%, 30% {{ opacity: 1; transform: translateY(0px); }}
      33.33%, 96% {{ opacity: 0; transform: translateY(5px); }}
      100% {{ opacity: 1; transform: translateY(0px); }}
    }}
    @keyframes scene2 {{
      0%, 30% {{ opacity: 0; transform: translateY(5px); }}
      33.33%, 63.33% {{ opacity: 1; transform: translateY(0px); }}
      66.66%, 100% {{ opacity: 0; transform: translateY(5px); }}
    }}
    @keyframes scene3 {{
      0%, 63.33% {{ opacity: 0; transform: translateY(5px); }}
      66.66%, 96.66% {{ opacity: 1; transform: translateY(0px); }}
      100% {{ opacity: 0; transform: translateY(5px); }}
    }}
    @keyframes barEq {{
      0%, 100% {{ transform: scaleY(0.28); }}
      45% {{ transform: scaleY(1.0); }}
      72% {{ transform: scaleY(0.55); }}
    }}
    @keyframes scanSweep {{
      0% {{ transform: translateX(0px); opacity: 0; }}
      8% {{ opacity: 0.75; }}
      92% {{ opacity: 0.75; }}
      100% {{ transform: translateX(680px); opacity: 0; }}
    }}
    .beacon {{
      animation: pulseBeacon 2.8s cubic-bezier(0.4, 0, 0.2, 1) infinite;
      transform-box: fill-box;
      transform-origin: center;
    }}
    .flow-line {{
      stroke-dasharray: 8 14;
      animation: dashFlow 9s linear infinite;
    }}
    .flow-packet {{
      stroke-dasharray: 28 292;
      animation: dashFlow 5.5s cubic-bezier(0.2, 0, 0, 1) infinite;
    }}
    .scene-a {{ animation: scene1 10.5s cubic-bezier(0.2, 0, 0, 1) infinite; }}
    .scene-b {{ animation: scene2 10.5s cubic-bezier(0.2, 0, 0, 1) infinite; }}
    .scene-c {{ animation: scene3 10.5s cubic-bezier(0.2, 0, 0, 1) infinite; }}
    """


def crosshair(x: float, y: float, color: str, size: float = 4.5) -> str:
    return (
        f'<g stroke="{color}" stroke-width="0.85">'
        f'<line x1="{x - size:.1f}" y1="{y:.1f}" x2="{x + size:.1f}" y2="{y:.1f}"/>'
        f'<line x1="{x:.1f}" y1="{y - size:.1f}" x2="{x:.1f}" y2="{y + size:.1f}"/>'
        f"</g>"
    )


def dipole_field_paths(cx: float, cy: float, scale: float) -> list[tuple[str, bool]]:
    """Trace true 2D magnetic dipole / Faraday inference streamlines r = L * sin^2(theta)."""
    paths: list[tuple[str, bool]] = []
    shells = [0.46, 0.64, 0.82, 1.02, 1.24, 1.48]
    for idx, L in enumerate(shells):
        for sign in (-1.0, 1.0):
            pts = []
            steps = 72
            for i in range(steps + 1):
                theta = 0.14 + (math.pi - 0.28) * (i / steps)
                r = L * (math.sin(theta) ** 2) * scale
                # Tilt by -18 degrees for architectural dynamism
                raw_x = sign * r * math.sin(theta)
                raw_y = -r * math.cos(theta) * 0.88
                ang = math.radians(-18)
                px = cx + raw_x * math.cos(ang) - raw_y * math.sin(ang)
                py = cy + raw_x * math.sin(ang) + raw_y * math.cos(ang)
                pts.append(f"{px:.1f},{py:.1f}")
            d = "M " + " L ".join(pts)
            paths.append((d, idx in (1, 3)))
    return paths


def toroidal_manifold_paths(cx: float, cy: float, radius: float) -> list[str]:
    """3D-projected Clifford / Toroidal topological ring (homage to Kimi K3 topological ink)."""
    curves = []
    n_rings = 14
    tilt = math.radians(58)
    rot_z = math.radians(-18)
    for k in range(n_rings):
        phi = 2 * math.pi * k / n_rings
        pts = []
        steps = 64
        for s in range(steps + 1):
            u = 2 * math.pi * s / steps
            R = radius * 0.68
            r = radius * 0.29
            x3 = (R + r * math.cos(u)) * math.cos(phi + 0.35 * math.sin(u))
            y3 = (R + r * math.cos(u)) * math.sin(phi + 0.35 * math.sin(u))
            z3 = r * math.sin(u)
            # Rotate around X by tilt
            y_t = y3 * math.cos(tilt) - z3 * math.sin(tilt)
            # Rotate in screen plane
            sx = cx + x3 * math.cos(rot_z) - y_t * math.sin(rot_z)
            sy = cy + x3 * math.sin(rot_z) + y_t * math.cos(rot_z)
            pts.append(f"{sx:.1f},{sy:.1f}")
        curves.append("M " + " L ".join(pts))
    return curves


def generate_hero(t: dict) -> str:
    W, H = 1200, 500
    cx, cy = 924, 260

    # Background architectural micro-grid inside lightbox panel
    grid_lines = []
    for gx in range(704, 1148, 28):
        grid_lines.append(
            f'<line x1="{gx}" y1="76" x2="{gx}" y2="444" stroke="{t["grid"]}" stroke-width="0.6"/>'
        )
    for gy in range(76, 445, 28):
        grid_lines.append(
            f'<line x1="704" y1="{gy}" x2="1148" y2="{gy}" stroke="{t["grid"]}" stroke-width="0.6"/>'
        )

    dipole_svg = []
    for i, (d, highlight) in enumerate(dipole_field_paths(cx, cy, 118)):
        color = t["accent"] if highlight else t["tick"]
        op = "0.52" if highlight else "0.26"
        dipole_svg.append(
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="0.85" stroke-opacity="{op}"/>'
        )
        if highlight and i % 2 == 0:
            dipole_svg.append(
                f'<path d="{d}" fill="none" stroke="{t["accent"]}" stroke-width="1.35" '
                f'stroke-linecap="round" class="flow-packet" stroke-opacity="0.95"/>'
            )

    torus_svg = []
    for idx, d in enumerate(toroidal_manifold_paths(cx, cy, 132)):
        stroke = t["ink"] if idx % 3 == 0 else t["brass"]
        op = "0.22" if idx % 3 == 0 else "0.18"
        torus_svg.append(
            f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="0.75" stroke-opacity="{op}"/>'
        )

    # Orbital nodes on manifold
    orbit_ring = (
        f'<g>'
        f'<ellipse cx="{cx}" cy="{cy}" rx="148" ry="86" transform="rotate(-18 {cx} {cy})" '
        f'fill="none" stroke="{t["accent"]}" stroke-width="0.9" stroke-dasharray="3 7" stroke-opacity="0.65"/>'
        f'<circle cx="{cx}" cy="{cy}" r="3.5" fill="{t["accent"]}"/>'
        f'<circle cx="{cx}" cy="{cy}" r="11" fill="none" stroke="{t["accent"]}" stroke-width="0.9" stroke-opacity="0.55">'
        f'<animate attributeName="r" values="8;18;8" dur="5s" repeatCount="indefinite"/>'
        f'<animate attributeName="stroke-opacity" values="0.7;0.1;0.7" dur="5s" repeatCount="indefinite"/>'
        f"</circle>"
        f"</g>"
    )

    # Rotating precision compass ring around sculpture
    compass_ticks = []
    for deg in range(0, 360, 10):
        rad = math.radians(deg)
        r1 = 162
        r2 = 168 if deg % 30 == 0 else 165
        x1, y1 = cx + r1 * math.cos(rad), cy + r1 * math.sin(rad)
        x2, y2 = cx + r2 * math.cos(rad), cy + r2 * math.sin(rad)
        compass_ticks.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{t["tick"]}" stroke-width="0.75" stroke-opacity="0.55"/>'
        )
    rotating_dial = (
        f'<g>{"".join(compass_ticks)}'
        f'<animateTransform attributeName="transform" type="rotate" '
        f'from="0 {cx} {cy}" to="360 {cx} {cy}" dur="72s" repeatCount="indefinite"/>'
        f"</g>"
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
  <defs>
    <style>{common_style(t)}</style>
    <clipPath id="lightboxClip">
      <rect x="704" y="76" width="444" height="368" rx="8"/>
    </clipPath>
    <radialGradient id="fieldGlow" cx="50%" cy="50%" r="55%">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="0.14"/>
      <stop offset="65%" stop-color="{t['brass']}" stop-opacity="0.04"/>
      <stop offset="100%" stop-color="{t['bg']}" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <!-- Outer Archival Sheet -->
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="14" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>

  <!-- Top Archival Metadata Bar -->
  <text x="52" y="37" class="mono muted" font-size="10.5" letter-spacing="1.6">ARCHIVE OF INFERENCE  //  DOSSIER VOL. 2026.XII</text>
  <text x="456" y="37" class="mono sec" font-size="10.5" letter-spacing="1.8">STEVE XU · 徐海翔 · @HYZENCIAGA</text>
  <circle cx="842" cy="33.5" r="3.6" fill="{t['sage']}" class="beacon"/>
  <text x="1148" y="37" text-anchor="end" class="mono sec" font-size="10.5" letter-spacing="1.3">TOKYO, JPN · 35.6762°N 139.6503°E · UTC+9</text>

  <!-- Primary Horizontal Hairline & Registration Crosshairs -->
  <line x1="36" y1="54" x2="1164" y2="54" stroke="{t['rule']}" stroke-width="0.85"/>
  {crosshair(52, 54, t['tick'])}
  {crosshair(680, 54, t['tick'])}
  {crosshair(1148, 54, t['tick'])}

  <!-- Vertical Spine Divider -->
  <line x1="680" y1="54" x2="680" y2="458" stroke="{t['rule']}" stroke-width="0.85"/>

  <!-- LEFT EDITORIAL SALON COLUMN -->
  <rect x="52" y="84" width="8" height="8" fill="{t['accent']}"/>
  <text x="68" y="92" class="mono accent" font-size="11" font-weight="600" letter-spacing="2.0">01 — IDENTITY &amp; THESIS</text>

  <!-- Commanding Literary Serif Masthead -->
  <text x="52" y="168" class="serif ink" font-size="68" font-weight="400" letter-spacing="-0.8">I contain</text>
  <text x="52" y="238" class="serif accent" font-size="70" font-style="italic" font-weight="400" letter-spacing="-0.5">multitudes.</text>

  <!-- Architectural Dimension Callout next to Masthead -->
  <line x1="418" y1="216" x2="646" y2="216" stroke="{t['rule']}" stroke-width="0.85"/>
  <circle cx="418" cy="216" r="2.2" fill="{t['accent']}"/>
  <text x="428" y="207" class="mono muted" font-size="9.5" letter-spacing="1.4">ENGINEER × DESIGNER × MAKER</text>
  <text x="428" y="232" class="serif sec" font-size="13.5">一念万象 · 秩序、审美与智能边界</text>

  <!-- Bilingual Editorial Statement -->
  <text x="52" y="286" class="sans ink" font-size="15" font-weight="500">AI Evaluation Engineer, Industrial Designer &amp; Agentic Toolmaker in Tokyo.</text>
  <text x="52" y="311" class="sans sec" font-size="13.5">Defining what “good” means for frontier models—building evaluation harnesses,</text>
  <text x="52" y="332" class="sans sec" font-size="13.5">tactile human-AI interfaces, and sensory experiments across code, form, and sound.</text>

  <!-- KINETIC 3-SCENE DIRECTOR'S STORYBOARD STRIP (120 BPM / Opus Motion Choreography) -->
  <rect x="52" y="358" width="600" height="78" rx="8" fill="{t['bg_elev']}" stroke="{t['border']}" stroke-width="0.85"/>
  <line x1="52" y1="382" x2="652" y2="382" stroke="{t['rule']}" stroke-width="0.7"/>
  <text x="68" y="374" class="mono accent" font-size="9.5" letter-spacing="1.6">DIRECTOR’S CUT // KINETIC REEL · 120 BPM</text>
  <text x="636" y="374" text-anchor="end" class="mono muted" font-size="9.5" letter-spacing="1.2">CUBIC-BEZIER(0.2, 0, 0, 1)</text>

  <g opacity="1">
    <animate attributeName="opacity" values="1;1;0;0;0;0;1" keyTimes="0;0.29;0.33;0.66;0.96;0.99;1" dur="10.5s" repeatCount="indefinite"/>
    <text x="68" y="405" class="mono ink" font-size="11.5" font-weight="600" letter-spacing="1.1">[SCENE 01/03]  SEMANTIC EVALUATION HARNESS</text>
    <text x="68" y="424" class="sans sec" font-size="12.5">From deterministic QA to LLM behavioral rubrics, RAG fidelity &amp; multimodal alignment.</text>
  </g>
  <g opacity="0">
    <animate attributeName="opacity" values="0;0;1;1;0;0;0" keyTimes="0;0.30;0.34;0.62;0.66;0.96;1" dur="10.5s" repeatCount="indefinite"/>
    <text x="68" y="405" class="mono ink" font-size="11.5" font-weight="600" letter-spacing="1.1">[SCENE 02/03]  INDUSTRIAL ORDER &amp; TACTILE UX</text>
    <text x="68" y="424" class="sans sec" font-size="12.5">Less, but better — translating Swiss typographic rigor &amp; Japanese calm into software.</text>
  </g>
  <g opacity="0">
    <animate attributeName="opacity" values="0;0;0;1;1;0" keyTimes="0;0.63;0.67;0.70;0.95;1" dur="10.5s" repeatCount="indefinite"/>
    <text x="68" y="405" class="mono ink" font-size="11.5" font-weight="600" letter-spacing="1.1">[SCENE 03/03]  AGENTIC WORKFLOWS &amp; NEW MEDIA</text>
    <text x="68" y="424" class="sans sec" font-size="12.5">Crafting Token Dance, ClaudeDance, Super Grill, 3D fabrication &amp; minimal techno sets.</text>
  </g>

  <!-- RIGHT SCIENTIFIC LIGHTBOX: FARADAY INFERENCE TOPOLOGY -->
  <rect x="704" y="76" width="444" height="368" rx="8" fill="{t['bg_panel']}" stroke="{t['border']}" stroke-width="0.9"/>
  <g clip-path="url(#lightboxClip)">
    {"".join(grid_lines)}
    <circle cx="{cx}" cy="{cy}" r="195" fill="url(#fieldGlow)"/>
    {rotating_dial}
    {"".join(torus_svg)}
    {"".join(dipole_svg)}
    {orbit_ring}
  </g>

  <!-- Lightbox Corner Annotations & Eastern Archival Seal -->
  <text x="720" y="98" class="mono muted" font-size="9.5" letter-spacing="1.5">FIG. 1.1 // FARADAY INFERENCE MANIFOLD</text>
  <text x="1046" y="98" class="mono accent" font-size="9.5" letter-spacing="1.4">χ(M) = 0 · RK4</text>

  <!-- Minimalist Vermilion Archival Seal Stamp (海翔 / HYZ) -->
  <g transform="translate(1096, 392)">
    <rect x="0" y="0" width="36" height="36" rx="3" fill="none" stroke="{t['accent']}" stroke-width="1.2" stroke-opacity="0.88"/>
    <line x1="18" y1="3" x2="18" y2="33" stroke="{t['accent']}" stroke-width="0.75" stroke-opacity="0.7"/>
    <text x="9" y="23" text-anchor="middle" class="serif accent" font-size="13" font-weight="600">海</text>
    <text x="27" y="23" text-anchor="middle" class="serif accent" font-size="13" font-weight="600">翔</text>
  </g>

  <text x="720" y="428" class="mono muted" font-size="9.5" letter-spacing="1.3">FIELD: ∇ × B = μ₀J_θ  ·  LATENT TOPOLOGY</text>

  <!-- Bottom Archival Footer Rule -->
  <line x1="36" y1="458" x2="1164" y2="458" stroke="{t['rule']}" stroke-width="0.85"/>
  {crosshair(52, 458, t['tick'])}
  {crosshair(680, 458, t['tick'])}
  {crosshair(1148, 458, t['tick'])}

  <text x="52" y="481" class="mono muted" font-size="10" letter-spacing="1.5">SYSTEMS THINKING  ·  LONG-TERMISM  ·  CLEAN AESTHETICS  ·  MEANINGFUL TECHNOLOGY</text>
  <text x="1148" y="481" text-anchor="end" class="mono sec" font-size="10" letter-spacing="1.5">SHEET 01 / 05</text>
</svg>
"""


def generate_sonic_deck(t: dict) -> str:
    W, H = 1200, 236
    vx, vy = 152, 122

    # Vinyl concentric micro-grooves (strictly inside r=72 platter)
    grooves = []
    for r in range(27, 70, 4):
        grooves.append(
            f'<circle cx="0" cy="0" r="{r}" fill="none" stroke="{t["vinyl_groove"]}" stroke-width="0.8"/>'
        )

    # 40-bar animated spectrum analyzer synced to 120 BPM
    bars = []
    n_bars = 42
    bx0 = 294
    by_base = 178
    for i in range(n_bars):
        x = bx0 + i * 12.8
        # Musical formant envelope (sub-bass bump + warm mid Rhodes + crisp air)
        norm = i / n_bars
        env = (
            0.85 * math.exp(-((norm - 0.12) ** 2) / 0.012)
            + 0.95 * math.exp(-((norm - 0.42) ** 2) / 0.035)
            + 0.62 * math.exp(-((norm - 0.76) ** 2) / 0.025)
            + 0.18
        )
        max_h = min(46.0, max(12.0, env * 44.0))
        dur = 0.95 + (i % 7) * 0.16
        delay = (i * 0.07) % 1.2
        color = t["accent"] if i % 5 == 0 else (t["brass"] if i % 3 == 0 else t["ink_sec"])
        bars.append(
            f'<rect x="{x:.1f}" y="{by_base - max_h:.1f}" width="6.5" height="{max_h:.1f}" rx="2" '
            f'fill="{color}" opacity="0.88" '
            f'style="transform-box: fill-box; transform-origin: bottom; '
            f'animation: barEq {dur:.2f}s cubic-bezier(0.4, 0, 0.2, 1) -{delay:.2f}s infinite;"/>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
  <defs>
    <style>{common_style(t)}</style>
    <linearGradient id="vinylSheen" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.08"/>
      <stop offset="45%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="55%" stop-color="#FFFFFF" stop-opacity="0.09"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="14" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>

  <!-- Top Deck Strip -->
  <text x="52" y="32" class="mono accent" font-size="10" font-weight="600" letter-spacing="1.8">SONIC ARCHIVE  //  TOKYO LISTENING BAR · 33⅓ RPM</text>
  <text x="1148" y="32" text-anchor="end" class="mono muted" font-size="10" letter-spacing="1.5">STEREO · 48KHZ · FM RHODES / MICRO-HOUSE</text>
  <line x1="36" y1="45" x2="1164" y2="45" stroke="{t['rule']}" stroke-width="0.8"/>

  <!-- Platter Housing -->
  <rect x="52" y="57" width="212" height="162" rx="10" fill="{t['bg_elev']}" stroke="{t['border']}" stroke-width="0.85"/>

  <!-- Spinning Vinyl Record (SMIL 33.3 RPM feel) -->
  <g transform="translate({vx}, {vy})">
    <g>
      <circle cx="0" cy="0" r="72" fill="{t['vinyl_body']}" stroke="{t['rule']}" stroke-width="1"/>
      {"".join(grooves)}
      <circle cx="0" cy="0" r="72" fill="url(#vinylSheen)"/>
      <!-- Record Label -->
      <circle cx="0" cy="0" r="23" fill="{t['accent']}"/>
      <circle cx="0" cy="0" r="18.5" fill="none" stroke="{t['bg']}" stroke-width="0.7" stroke-opacity="0.65"/>
      <text x="0" y="-6" text-anchor="middle" class="mono" fill="#FAF8F3" font-size="6.5" font-weight="700" letter-spacing="1">HYZ-01</text>
      <text x="0" y="12" text-anchor="middle" class="mono" fill="#FAF8F3" font-size="5.8" letter-spacing="0.8">120 BPM</text>
      <circle cx="0" cy="0" r="3.2" fill="{t['bg']}"/>
      <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="6.5s" repeatCount="indefinite"/>
    </g>
  </g>

  <!-- Precision Pivoted Tonearm -->
  <g>
    <circle cx="238" cy="76" r="9" fill="{t['bg_panel']}" stroke="{t['tick']}" stroke-width="1.1"/>
    <circle cx="238" cy="76" r="3.5" fill="{t['brass']}"/>
    <path d="M 238 76 L 216 142 L 198 154" fill="none" stroke="{t['brass']}" stroke-width="2.0" stroke-linecap="round"/>
    <rect x="192" y="151" width="9" height="5" rx="1" transform="rotate(-28 196 153)" fill="{t['accent']}"/>
  </g>

  <!-- CENTER: Track Metadata & Live 42-Band Spectrum Oscilloscope -->
  <circle cx="298" cy="69" r="3.5" fill="{t['accent']}" class="beacon"/>
  <text x="310" y="73" class="mono accent" font-size="10.5" font-weight="600" letter-spacing="1.6">NOW SPINNING · ORIGINAL GENERATIVE SCORE</text>

  <text x="294" y="104" class="serif ink" font-size="27" font-weight="400">Archive of Inference <tspan font-style="italic" fill="{t['ink_sec']}">(Tokyo Night Shift)</tspan></text>
  <text x="294" y="124" class="mono muted" font-size="10.5" letter-spacing="1.2">PROGRESSION: Fm9 → A♭maj9 → D♭maj9 → C7alt   ·   CURATED BY STEVE XU</text>

  <!-- Spectrum Bars -->
  {"".join(bars)}
  <line x1="294" y1="181" x2="832" y2="181" stroke="{t['rule']}" stroke-width="0.9"/>

  <!-- Animated Progress Scrubber -->
  <text x="294" y="202" class="mono muted" font-size="10">00:08</text>
  <rect x="338" y="196" width="410" height="3" rx="1.5" fill="{t['rule']}"/>
  <rect x="338" y="196" width="160" height="3" rx="1.5" fill="{t['accent']}">
    <animate attributeName="width" values="36;410;36" dur="16s" repeatCount="indefinite"/>
  </rect>
  <text x="832" y="202" text-anchor="end" class="mono muted" font-size="10">00:16 LOOP</text>

  <!-- RIGHT: Tactile Screening Room & Interactive Synth CTA Button -->
  <rect x="866" y="57" width="282" height="162" rx="10" fill="{t['bg_elev']}" stroke="{t['accent']}" stroke-width="1.15"/>
  <rect x="884" y="75" width="246" height="40" rx="6" fill="{t['accent']}"/>
  <polygon points="906,88 906,102 918,95" fill="#FAF8F3"/>
  <text x="930" y="99" class="mono" fill="#FAF8F3" font-size="11.5" font-weight="700" letter-spacing="1.4">PLAY WITH AUDIO ↗</text>

  <text x="884" y="140" class="sans ink" font-size="13" font-weight="600">Enter Sonic Screening Room</text>
  <text x="884" y="160" class="sans sec" font-size="12">Full 24fps Launch Film (.MP4) +</text>
  <text x="884" y="177" class="sans sec" font-size="12">Interactive 4-Stem Tokyo DJ Mixer</text>
  <text x="884" y="202" class="mono brass" font-size="9.5" letter-spacing="1.3">HYZENCIAGA.GITHUB.IO/HYZENCIAGA</text>
</svg>
"""


def generate_multitudes(t: dict) -> str:
    W, H = 1200, 392
    obsessions = [
        ("01 / AI CREATION", "Image · Video · Sound", "图像 · 视频 · 声音实验"),
        ("02 / 3D PRINTING", "Digital Fabrication", "数字制造 · 快速原型"),
        ("03 / FASHION", "Garment Structure", "服装结构 · 材料表达"),
        ("04 / PHOTOGRAPHY", "Drone · Street · Form", "无人机 · 街头 · 建筑"),
        ("05 / DJ · MIXING", "Electronic Curation", "电子音乐 · 节奏编排"),
        ("06 / MIXOLOGY", "Sensory Architecture", "风味探索 · 感官设计"),
    ]
    obs_cells = []
    cell_w = (1148 - 52) / 6.0
    for idx, (code, en, zh) in enumerate(obsessions):
        cx0 = 52 + idx * cell_w
        if idx > 0:
            obs_cells.append(
                f'<line x1="{cx0:.1f}" y1="292" x2="{cx0:.1f}" y2="366" stroke="{t["rule"]}" stroke-width="0.75"/>'
            )
        tx = cx0 + (14 if idx > 0 else 0)
        obs_cells.append(
            f'<text x="{tx:.1f}" y="312" class="mono accent" font-size="9.5" font-weight="600" letter-spacing="1.1">{escape(code)}</text>'
            f'<text x="{tx:.1f}" y="334" class="sans ink" font-size="12.5" font-weight="600">{escape(en)}</text>'
            f'<text x="{tx:.1f}" y="354" class="sans muted" font-size="11.5">{escape(zh)}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
  <defs>
    <style>{common_style(t)}</style>
  </defs>

  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="14" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>

  <!-- Section Header -->
  <rect x="52" y="25" width="8" height="8" fill="{t['accent']}"/>
  <text x="68" y="33" class="mono accent" font-size="10.5" font-weight="600" letter-spacing="1.8">02 — ARCHITECTURE OF SELF  //  THREE MULTITUDES &amp; SIX OBSESSIONS</text>
  <text x="1148" y="33" text-anchor="end" class="mono muted" font-size="10" letter-spacing="1.4">SHEET 02 / 05</text>
  <line x1="36" y1="48" x2="1164" y2="48" stroke="{t['rule']}" stroke-width="0.85"/>

  <!-- 3 Vertical Column Dividers -->
  <line x1="418" y1="48" x2="418" y2="278" stroke="{t['rule']}" stroke-width="0.85"/>
  <line x1="784" y1="48" x2="784" y2="278" stroke="{t['rule']}" stroke-width="0.85"/>

  <!-- COLUMN A: ENGINEER -->
  <text x="52" y="80" class="mono accent" font-size="11" font-weight="600" letter-spacing="1.6">[A]  ENGINEER · 工程师</text>
  <text x="52" y="114" class="serif ink" font-size="28">AI Evaluation</text>
  <text x="52" y="142" class="sans sec" font-size="13">专注 AI 原生应用——从评测体系到工程闭环，</text>
  <text x="52" y="162" class="sans sec" font-size="13">为大模型与多模态智能体定义可靠的“好”与标准。</text>
  <!-- Mini Evaluation Pareto & Distribution Curve -->
  <rect x="52" y="182" width="338" height="54" rx="6" fill="{t['bg_elev']}" stroke="{t['border']}" stroke-width="0.75"/>
  <path d="M 68 224 C 118 222, 146 192, 188 192 C 230 192, 260 218, 372 222" fill="none" stroke="{t['tick']}" stroke-width="1" stroke-dasharray="3 3"/>
  <path d="M 68 224 C 128 220, 178 196, 232 195 C 286 194, 326 206, 372 214" fill="none" stroke="{t['accent']}" stroke-width="1.6" class="flow-packet"/>
  <path d="M 68 224 C 128 220, 178 196, 232 195 C 286 194, 326 206, 372 214" fill="none" stroke="{t['accent']}" stroke-width="1.1" stroke-opacity="0.45"/>
  <circle cx="232" cy="195" r="3.2" fill="{t['accent']}" class="beacon"/>
  <text x="244" y="199" class="mono accent" font-size="8.8">PARETO OPTIMUM · J(π)</text>
  <text x="52" y="258" class="mono muted" font-size="9.8" letter-spacing="0.8">LLM EVAL · RAG QA · MULTIMODAL · AGENT HARNESS</text>

  <!-- COLUMN B: DESIGNER -->
  <text x="444" y="80" class="mono brass" font-size="11" font-weight="600" letter-spacing="1.6">[B]  DESIGNER · 设计师</text>
  <text x="444" y="114" class="serif ink" font-size="28">Industrial &amp; UX Order</text>
  <text x="444" y="142" class="sans sec" font-size="13">设计人与技术的交互界面——好的产品不止功能，</text>
  <text x="444" y="162" class="sans sec" font-size="13">更是体验、极简审美、日式克制与几何秩序的统一。</text>
  <!-- Mini Bezier Handle & Golden Ratio Diagram -->
  <rect x="444" y="182" width="314" height="54" rx="6" fill="{t['bg_elev']}" stroke="{t['border']}" stroke-width="0.75"/>
  <line x1="468" y1="224" x2="532" y2="192" stroke="{t['brass']}" stroke-width="0.9" stroke-opacity="0.7"/>
  <line x1="734" y1="194" x2="668" y2="224" stroke="{t['brass']}" stroke-width="0.9" stroke-opacity="0.7"/>
  <path d="M 468 224 C 532 192, 668 224, 734 194" fill="none" stroke="{t['ink']}" stroke-width="1.4"/>
  <rect x="529" y="189" width="6" height="6" fill="{t['bg']}" stroke="{t['brass']}" stroke-width="1.2"/>
  <rect x="665" y="221" width="6" height="6" fill="{t['bg']}" stroke="{t['brass']}" stroke-width="1.2"/>
  <text x="562" y="203" class="mono brass" font-size="8.8">φ = 1.618 · FORM &amp; RHYTHM</text>
  <text x="444" y="258" class="mono muted" font-size="9.8" letter-spacing="0.8">SWISS GRID · INDUSTRIAL FORM · HUMAN-AI UX</text>

  <!-- COLUMN C: MAKER -->
  <text x="810" y="80" class="mono sage" font-size="11" font-weight="600" letter-spacing="1.6">[C]  MAKER · 创造者</text>
  <text x="810" y="114" class="serif ink" font-size="28">Tools &amp; New Media</text>
  <text x="810" y="142" class="sans sec" font-size="13">探索让想法成真的媒介——凡是能够创造新事物的技术，</text>
  <text x="810" y="162" class="sans sec" font-size="13">从桌面智能体到数字制造与电子混音，皆亲手锻造。</text>
  <!-- Mini Toolpath + Waveform Diagram -->
  <rect x="810" y="182" width="338" height="54" rx="6" fill="{t['bg_elev']}" stroke="{t['border']}" stroke-width="0.75"/>
  <path d="M 828 210 Q 846 190 864 210 T 900 210 T 936 210 T 972 210 T 1008 210 T 1044 210 T 1080 210 T 1128 210"
        fill="none" stroke="{t['sage']}" stroke-width="1.4" class="flow-line"/>
  <text x="1024" y="200" class="mono sage" font-size="8.8">G-CODE × SYNTH</text>
  <text x="810" y="258" class="mono muted" font-size="9.8" letter-spacing="0.8">MACOS APPS · 3D SLICING · GENERATIVE AV · PKM</text>

  <!-- Horizontal Divider above 6 Obsessions -->
  <line x1="36" y1="278" x2="1164" y2="278" stroke="{t['rule']}" stroke-width="0.85"/>
  {crosshair(418, 278, t['tick'])}
  {crosshair(784, 278, t['tick'])}

  <!-- 6 Obsession Cells -->
  {"".join(obs_cells)}
</svg>
"""


def generate_telemetry(t: dict, snap: dict) -> str:
    W, H = 1200, 436
    weeks: list[list[int]] = snap["weeks"]
    weekly_sums = [sum(w) for w in weeks]
    max_w = max(max(weekly_sums), 1)

    # Seismograph area: x = 68..748 (width 680), y_top = 212, y_base = 286
    sx0 = 68.0
    sw = 680.0
    n_w = len(weeks)
    step_x = sw / max(n_w - 1, 1)

    seismo_pts = []
    stems = []
    peak_labels = []
    for i, val in enumerate(weekly_sums):
        px = sx0 + i * step_x
        norm = val / max_w
        py = 286.0 - norm * 66.0
        seismo_pts.append((px, py))
        if val > 0:
            stems.append(
                f'<line x1="{px:.1f}" y1="286" x2="{px:.1f}" y2="{py:.1f}" '
                f'stroke="{t["accent"]}" stroke-width="1.6" stroke-opacity="0.72"/>'
            )
        if val >= 24:
            peak_labels.append(
                f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2.8" fill="{t["accent"]}"/>'
                f'<text x="{px:.1f}" y="{py - 7:.1f}" text-anchor="middle" class="mono accent" font-size="8.5" font-weight="600">{val}</text>'
            )

    poly_line = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in seismo_pts)
    area_path = (
        poly_line
        + f" L {seismo_pts[-1][0]:.1f},286 L {seismo_pts[0][0]:.1f},286 Z"
    )

    # 53x7 Topographic Dot Matrix: y = 308..386
    dots = []
    for wi, w in enumerate(weeks):
        px = sx0 + wi * step_x
        for di, cnt in enumerate(w):
            py = 310.0 + di * 11.2
            if cnt == 0:
                fill, r = t["heat_0"], 1.9
            elif cnt <= 2:
                fill, r = t["heat_1"], 2.7
            elif cnt <= 5:
                fill, r = t["heat_2"], 3.2
            elif cnt <= 10:
                fill, r = t["heat_3"], 3.7
            else:
                fill, r = t["heat_4"], 4.2
            dots.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r}" fill="{fill}"/>')

    # Language spectrum calculation
    langs = snap.get("languages", {})
    total_bytes = max(sum(langs.values()), 1)
    ordered = [
        ("Python", langs.get("Python", 0), t["accent"], "LLM Eval · FastAPI · Agents"),
        ("TypeScript", langs.get("TypeScript", 0), t["brass"], "ClaudeDance · Electron · React"),
        ("CSS / UI", langs.get("CSS", 0), t["sage"], "Design Systems · Motion Rules"),
        ("Astro", langs.get("Astro", 0), t["ink"], "Knowledge Monorepo · Editorial"),
        ("Shell / CLI", langs.get("Shell", 0) + langs.get("JavaScript", 0) + langs.get("HTML", 0), t["ink_muted"], "macOS Tooling · Release Pipes"),
    ]

    # Proportional stacked bar x=814..1144 (width 330)
    bar_x = 814.0
    bar_w = 330.0
    stacked_rects = []
    cur_x = bar_x
    lang_rows = []
    for idx, (name, bcount, col, note) in enumerate(ordered):
        pct = (bcount / total_bytes) * 100.0
        seg_w = max(4.0, (bcount / total_bytes) * bar_w)
        if idx == len(ordered) - 1:
            seg_w = max(4.0, bar_x + bar_w - cur_x)
        stacked_rects.append(
            f'<rect x="{cur_x:.1f}" y="220" width="{max(1.5, seg_w - 2):.1f}" height="8" rx="1.5" fill="{col}"/>'
        )
        cur_x += seg_w

        ry = 256 + idx * 31
        lang_rows.append(
            f'<rect x="814" y="{ry - 8}" width="7" height="7" rx="1.5" fill="{col}"/>'
            f'<text x="829" y="{ry - 1}" class="mono ink" font-size="11" font-weight="600">{escape(name)}</text>'
            f'<text x="930" y="{ry - 1}" class="sans muted" font-size="11">{escape(note)}</text>'
            f'<text x="1144" y="{ry - 1}" text-anchor="end" class="mono sec" font-size="11">{pct:4.1f}%</text>'
            f'<line x1="814" y1="{ry + 9}" x2="1144" y2="{ry + 9}" stroke="{t["grid"]}" stroke-width="0.7"/>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
  <defs>
    <style>{common_style(t)}</style>
    <linearGradient id="seismoFill" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="{t['accent']}" stop-opacity="0.0"/>
    </linearGradient>
  </defs>

  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="14" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>

  <!-- Header -->
  <rect x="52" y="25" width="8" height="8" fill="{t['accent']}"/>
  <text x="68" y="33" class="mono accent" font-size="10.5" font-weight="600" letter-spacing="1.8">03 — EMPIRICAL TELEMETRY  //  INFERENCE SEISMOGRAPH &amp; STACK SPECTRUM</text>
  <text x="1148" y="33" text-anchor="end" class="mono muted" font-size="10" letter-spacing="1.3">AUTO-SYNCED VIA GITHUB GRAPHQL · SHEET 03 / 05</text>
  <line x1="36" y1="48" x2="1164" y2="48" stroke="{t['rule']}" stroke-width="0.85"/>

  <!-- 4 KPI Editorial Callout Blocks -->
  <g>
    <text x="52" y="76" class="mono muted" font-size="9.5" letter-spacing="1.5">ANNUAL SIGNALS (12M)</text>
    <text x="52" y="124" class="serif ink" font-size="46">{snap['total_contributions']}</text>
    <text x="52" y="146" class="sans sec" font-size="12">Total recorded contributions</text>

    <line x1="316" y1="62" x2="316" y2="156" stroke="{t['rule']}" stroke-width="0.8"/>
    <text x="342" y="76" class="mono muted" font-size="9.5" letter-spacing="1.5">VERIFIED COMMITS</text>
    <text x="342" y="124" class="serif ink" font-size="46">{snap['commits']}</text>
    <text x="342" y="146" class="sans sec" font-size="12">Direct branch &amp; main pushes</text>

    <line x1="588" y1="62" x2="588" y2="156" stroke="{t['rule']}" stroke-width="0.8"/>
    <text x="614" y="76" class="mono muted" font-size="9.5" letter-spacing="1.5">PULL REQUESTS &amp; REVIEWS</text>
    <text x="614" y="124" class="serif accent" font-size="46">{snap['prs']}</text>
    <text x="614" y="146" class="sans sec" font-size="12">Open-source &amp; agent skills</text>

    <line x1="876" y1="62" x2="876" y2="156" stroke="{t['rule']}" stroke-width="0.8"/>
    <text x="902" y="76" class="mono muted" font-size="9.5" letter-spacing="1.5">PRIVATE LAB RUNS</text>
    <text x="902" y="124" class="serif brass" font-size="46">{snap['private_runs']}</text>
    <text x="902" y="146" class="sans sec" font-size="12">Evaluation &amp; R&amp;D sandboxes</text>
  </g>

  <line x1="36" y1="170" x2="1164" y2="170" stroke="{t['rule']}" stroke-width="0.85"/>
  <line x1="784" y1="170" x2="784" y2="412" stroke="{t['rule']}" stroke-width="0.85"/>

  <!-- LEFT: 53-Week Seismograph + Topographic Dot Matrix -->
  <text x="52" y="196" class="mono sec" font-size="10" letter-spacing="1.5">53-WEEK VELOCITY WAVEFORM &amp; DAILY DENSITY TOPOGRAPHY</text>
  <text x="752" y="196" text-anchor="end" class="mono muted" font-size="9.5" letter-spacing="1.2">PEAK: {max_w} SIGNALS / WK</text>

  <!-- Baseline guides -->
  <line x1="68" y1="220" x2="748" y2="220" stroke="{t['grid']}" stroke-width="0.7" stroke-dasharray="2 4"/>
  <line x1="68" y1="253" x2="748" y2="253" stroke="{t['grid']}" stroke-width="0.7" stroke-dasharray="2 4"/>
  <line x1="68" y1="286" x2="748" y2="286" stroke="{t['rule']}" stroke-width="0.9"/>

  <path d="{area_path}" fill="url(#seismoFill)"/>
  {"".join(stems)}
  <path d="{poly_line}" fill="none" stroke="{t['accent']}" stroke-width="1.5" stroke-linejoin="round"/>
  {"".join(peak_labels)}

  <!-- Animated Vertical Telemetry Scanline -->
  <line x1="68" y1="208" x2="68" y2="390" stroke="{t['sage']}" stroke-width="1.1" stroke-opacity="0.65"
        style="animation: scanSweep 11s cubic-bezier(0.4, 0, 0.2, 1) infinite;"/>

  <!-- 53x7 Dot Matrix -->
  {"".join(dots)}

  <text x="68" y="410" class="mono muted" font-size="9" letter-spacing="1.2">DEC 2025</text>
  <text x="408" y="410" text-anchor="middle" class="mono muted" font-size="9" letter-spacing="1.2">JUN 2026</text>
  <text x="748" y="410" text-anchor="end" class="mono accent" font-size="9" letter-spacing="1.2">DEC 2026 · LIVE</text>

  <!-- RIGHT: Language & Modality Spectrum -->
  <text x="814" y="196" class="mono sec" font-size="10" letter-spacing="1.5">PUBLIC CODEBASE SPECTRUM</text>
  <text x="1144" y="196" text-anchor="end" class="mono muted" font-size="9.5">SINCE {snap['since']}</text>
  {"".join(stacked_rects)}
  {"".join(lang_rows)}

  <text x="814" y="410" class="mono muted" font-size="9.2" letter-spacing="0.9">+ JAVA / SPRINGBOOT / DOCKER / REDIS / PYTORCH</text>
</svg>
"""


def generate_section_banner(t: dict, num: str, title_en: str, title_zh: str, right_meta: str) -> str:
    W, H = 1200, 74
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
  <defs><style>{common_style(t)}</style></defs>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="12" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>
  <rect x="44" y="22" width="8" height="8" fill="{t['accent']}"/>
  <text x="60" y="30" class="mono accent" font-size="10.5" font-weight="600" letter-spacing="1.8">{escape(num)}</text>
  <text x="44" y="55" class="serif ink" font-size="22">{escape(title_en)}<tspan font-family="{FONT_SANS}" fill="{t['ink_sec']}" font-size="14">  ·  {escape(title_zh)}</tspan></text>
  <text x="1156" y="44" text-anchor="end" class="mono muted" font-size="10" letter-spacing="1.5">{escape(right_meta)}</text>
</svg>
"""


def generate_project_card(
    t: dict,
    idx: str,
    title: str,
    tag: str,
    desc1: str,
    desc2: str,
    stack: str,
    diagram_kind: str,
) -> str:
    W, H = 590, 256

    if diagram_kind == "sankey":
        diag = f"""
        <g>
          <rect x="34" y="156" width="522" height="54" rx="7" fill="{t['bg_elev']}" stroke="{t['border']}" stroke-width="0.75"/>
          <path d="M 56 172 C 170 172, 230 170, 340 170 C 415 170, 455 176, 534 176" fill="none" stroke="{t['accent']}" stroke-width="3.2" stroke-opacity="0.32"/>
          <path d="M 56 172 C 170 172, 230 170, 340 170 C 415 170, 455 176, 534 176" fill="none" stroke="{t['accent']}" stroke-width="2.4" class="flow-packet"/>
          <path d="M 56 186 C 175 186, 225 196, 340 194 C 420 192, 462 182, 534 182" fill="none" stroke="{t['brass']}" stroke-width="2.2" stroke-opacity="0.45"/>
          <path d="M 56 196 C 165 196, 240 180, 340 182 C 420 184, 460 196, 534 196" fill="none" stroke="{t['sage']}" stroke-width="1.8" class="flow-line"/>
          <text x="58" y="167" class="mono muted" font-size="8.5" letter-spacing="1.1">CLAUDE / CODEX / GEMINI</text>
          <text x="532" y="167" text-anchor="end" class="mono accent" font-size="8.5" letter-spacing="1.1">CACHE · COST SANKEY</text>
        </g>"""
    elif diagram_kind == "rewind":
        diag = f"""
        <g>
          <rect x="34" y="156" width="522" height="54" rx="7" fill="{t['bg_elev']}" stroke="{t['border']}" stroke-width="0.75"/>
          <line x1="62" y1="188" x2="526" y2="188" stroke="{t['rule']}" stroke-width="1.4"/>
          <path d="M 224 188 C 254 188, 266 170, 304 170 L 468 170" fill="none" stroke="{t['accent']}" stroke-width="1.6" class="flow-line"/>
          <circle cx="110" cy="188" r="4" fill="{t['ink_sec']}"/>
          <circle cx="224" cy="188" r="4.5" fill="{t['brass']}"/>
          <circle cx="304" cy="170" r="4.5" fill="{t['accent']}" class="beacon"/>
          <circle cx="468" cy="170" r="4" fill="{t['sage']}"/>
          <text x="62" y="172" class="mono muted" font-size="8.5" letter-spacing="1.1">REWINDABLE CHECKPOINT</text>
          <text x="528" y="203" text-anchor="end" class="mono brass" font-size="8.5" letter-spacing="1.1">MCP · PERMISSION UI · SUB-AGENTS</text>
        </g>"""
    elif diagram_kind == "grill":
        diag = f"""
        <g>
          <rect x="34" y="156" width="522" height="54" rx="7" fill="{t['bg_elev']}" stroke="{t['border']}" stroke-width="0.75"/>
          <line x1="84" y1="183" x2="196" y2="171" stroke="{t['tick']}" stroke-width="1.1"/>
          <line x1="84" y1="183" x2="196" y2="195" stroke="{t['tick']}" stroke-width="1.1"/>
          <line x1="196" y1="171" x2="346" y2="183" stroke="{t['accent']}" stroke-width="1.4" class="flow-line"/>
          <line x1="346" y1="183" x2="504" y2="183" stroke="{t['sage']}" stroke-width="1.6"/>
          <rect x="78" y="177" width="12" height="12" rx="2" fill="{t['bg']}" stroke="{t['ink']}" stroke-width="1.2"/>
          <circle cx="196" cy="171" r="4" fill="{t['accent']}"/>
          <circle cx="196" cy="195" r="3.5" fill="{t['ink_muted']}"/>
          <circle cx="346" cy="183" r="4.5" fill="{t['brass']}"/>
          <circle cx="504" cy="183" r="4.5" fill="{t['sage']}" class="beacon"/>
          <text x="212" y="199" class="mono muted" font-size="8.3" letter-spacing="1.0">REJECTED SAUCES REGISTRY</text>
          <text x="526" y="172" text-anchor="end" class="mono sage" font-size="8.5" letter-spacing="1.0">VERIFIED SEAL ✓</text>
        </g>"""
    else:
        diag = f"""
        <g>
          <rect x="34" y="156" width="522" height="54" rx="7" fill="{t['bg_elev']}" stroke="{t['border']}" stroke-width="0.75"/>
          <polygon points="160,196 220,182 280,196 220,206" fill="none" stroke="{t['tick']}" stroke-width="0.9"/>
          <polygon points="160,187 220,173 280,187 220,197" fill="none" stroke="{t['brass']}" stroke-width="1.0"/>
          <polygon points="160,178 220,164 280,178 220,188" fill="none" stroke="{t['accent']}" stroke-width="1.4" class="flow-line"/>
          <text x="56" y="186" class="mono muted" font-size="8.5" letter-spacing="1.0">MESH → SLICE</text>
          <text x="314" y="180" class="mono ink" font-size="8.8" letter-spacing="1.0">NOZZLE: 0.4MM · 220°C</text>
          <text x="314" y="196" class="mono sage" font-size="8.5" letter-spacing="1.0">LIVE TELEMETRY STREAM</text>
        </g>"""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
  <defs><style>{common_style(t)}</style></defs>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="13" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>

  <text x="34" y="36" class="mono accent" font-size="10" font-weight="600" letter-spacing="1.6">{escape(idx)}  //  {escape(tag)}</text>
  <text x="556" y="36" text-anchor="end" class="mono sec" font-size="11" font-weight="600">OPEN REPO ↗</text>
  <line x1="34" y1="49" x2="556" y2="49" stroke="{t['rule']}" stroke-width="0.75"/>

  <text x="34" y="84" class="serif ink" font-size="27">{escape(title)}</text>
  <text x="34" y="112" class="sans sec" font-size="13">{escape(desc1)}</text>
  <text x="34" y="132" class="sans sec" font-size="13">{escape(desc2)}</text>

  {diag}

  <text x="34" y="234" class="mono muted" font-size="9.5" letter-spacing="1.2">{escape(stack)}</text>
</svg>
"""


def generate_connect_pill(t: dict, label: str, value: str, accent_dot: str) -> str:
    W, H = 290, 62
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
  <defs><style>{common_style(t)}</style></defs>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="10" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>
  <circle cx="24" cy="22" r="3.2" fill="{accent_dot}"/>
  <text x="35" y="25" class="mono muted" font-size="9.2" letter-spacing="1.5">{escape(label)}</text>
  <text x="268" y="25" text-anchor="end" class="mono accent" font-size="10">↗</text>
  <text x="22" y="46" class="serif ink" font-size="15.5">{escape(value)}</text>
</svg>
"""


def generate_footer(t: dict) -> str:
    W, H = 1200, 108
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
  <defs><style>{common_style(t)}</style></defs>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="12" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>
  <line x1="44" y1="36" x2="1156" y2="36" stroke="{t['rule']}" stroke-width="0.75"/>
  {crosshair(44, 36, t['tick'], 3.5)}
  {crosshair(600, 36, t['tick'], 3.5)}
  {crosshair(1156, 36, t['tick'], 3.5)}
  <text x="44" y="24" class="mono muted" font-size="9.5" letter-spacing="1.6">COLOPHON  //  ARCHIVE OF INFERENCE · DESIGNED &amp; ENGINEERED IN TOKYO</text>
  <text x="1156" y="24" text-anchor="end" class="mono accent" font-size="9.5" letter-spacing="1.6">SHEET 05 / 05 · FIN</text>

  <text x="44" y="66" class="serif ink" font-size="18" font-style="italic">“Evaluate with rigor; build with warmth; leave room for silence.”</text>
  <text x="44" y="88" class="mono muted" font-size="9.8" letter-spacing="1.3">© 2026 STEVE XU (徐海翔 · @HYZENCIAGA)  ·  TYPESET IN IOWAN OLD STYLE &amp; SF MONO</text>
  <text x="1156" y="78" text-anchor="end" class="serif sec" font-size="15">東京 · 渋谷 / 代官山</text>
</svg>
"""


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    snap = json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))

    projects = [
        (
            "tokendance",
            "ARTIFACT 01",
            "Token Dance",
            "MACOS MENU BAR · AI COST TELEMETRY",
            "Tracks AI token usage, estimated spend & prompt-cache flows in the",
            "macOS menu bar across Claude Code, Codex, Antigravity & Gemini CLI.",
            "APPLE SILICON · SANKEY FLOW · SESSION LOG ENGINE",
            "sankey",
        ),
        (
            "claudedance",
            "ARTIFACT 02",
            "ClaudeDance",
            "DESKTOP WORKSPACE · AGENT CHOREOGRAPHY",
            "Turns terminal Claude Code sessions into a visual, manageable &",
            "rewindable desktop workspace with permission UI, MCP & sub-agents.",
            "TYPESCRIPT · ELECTRON · REACT · MCP ORCHESTRATION",
            "rewind",
        ),
        (
            "supergrill",
            "ARTIFACT 03",
            "Super Grill",
            "ENGINEERING GOVERNANCE · ★ 3",
            "Cross-examines every architectural premise from initial hunch to",
            "verified delivery—forensic transcript audits, ADR checks & handoffs.",
            "PYTHON · AGENTIC GOVERNANCE · DECISION TREES",
            "grill",
        ),
        (
            "bambu",
            "ARTIFACT 04",
            "Bambu Studio AI",
            "DIGITAL FABRICATION · AGENT SKILL",
            "Full-stack Bambu Lab 3D printing skill for coding agents—search,",
            "generate, inspect geometry, slice toolpaths, print & monitor live.",
            "PYTHON · 3D FABRICATION · OPENCLAW SKILL",
            "bambu",
        ),
    ]

    for mode, t in THEMES.items():
        (ASSETS / f"hero-{mode}.svg").write_text(generate_hero(t), encoding="utf-8")
        (ASSETS / f"sonic-deck-{mode}.svg").write_text(generate_sonic_deck(t), encoding="utf-8")
        (ASSETS / f"multitudes-{mode}.svg").write_text(generate_multitudes(t), encoding="utf-8")
        (ASSETS / f"telemetry-{mode}.svg").write_text(generate_telemetry(t, snap), encoding="utf-8")
        (ASSETS / f"section-works-{mode}.svg").write_text(
            generate_section_banner(
                t,
                "04 — SELECTED ARTIFACTS  //  AGENTIC TOOLS & INTERFACES",
                "Exhibition of Works",
                "代表作品与开源造物（点击卡片直达仓库）",
                "4 CURATED REPOSITORIES · SHEET 04 / 05",
            ),
            encoding="utf-8",
        )
        for slug, idx, title, tag, d1, d2, stack, kind in projects:
            (ASSETS / f"card-{slug}-{mode}.svg").write_text(
                generate_project_card(t, idx, title, tag, d1, d2, stack, kind),
                encoding="utf-8",
            )

        pills = [
            ("web", "PERSONAL EDITORIAL SITE", "hexahaix.pages.dev", t["accent"]),
            ("room", "SONIC & FILM ROOM", "Launch Film + DJ Synth", t["sage"]),
            ("mail", "DIRECT CORRESPONDENCE", "steve.xuhaixiang@icloud.com", t["brass"]),
            ("gh", "GITHUB ARCHIVE", "github.com/Hyzenciaga", t["ink"]),
        ]
        for slug, lbl, val, dot in pills:
            (ASSETS / f"connect-{slug}-{mode}.svg").write_text(
                generate_connect_pill(t, lbl, val, dot),
                encoding="utf-8",
            )
        (ASSETS / f"footer-{mode}.svg").write_text(generate_footer(t), encoding="utf-8")

    print(f"Generated {len(list(ASSETS.glob('*.svg')))} SVG artboards in {ASSETS}")


if __name__ == "__main__":
    main()
