#!/usr/bin/env python3
"""
Minimalist Liquid Glass SVG Generator for @hyzenciaga
Pure visual restraint: transparent outer canvas, generous negative space,
iridescent Fresnel glass capsules, breathing 120 BPM sound filaments,
horizon activity curve, and jewel-like contact pills. Zero clutter.
"""

from __future__ import annotations
import json
import math
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
SNAPSHOT_PATH = ROOT / "scripts" / "telemetry_snapshot.json"

FONT_MONO = "'SF Mono', ui-monospace, 'JetBrains Mono', Menlo, Consolas, monospace"

THEMES = {
    "dark": {
        "ink": "#EEF2F8",
        "sec": "#9BA4B4",
        "glass_top": "#1E2634",
        "glass_bot": "#131822",
        "glass_op_top": "0.72",
        "glass_op_bot": "0.52",
        "rim_hi": "#FFFFFF",
        "rim_hi_op": "0.34",
        "rim_prism_a": "#7CE8FF",
        "rim_prism_b": "#FF8FA3",
        "rim_low": "#2A3444",
        "divider": "#283242",
        "curve": "#DCE6F7",
        "dot": "#7CE8FF",
        "shadow_op": "0.38",
    },
    "light": {
        "ink": "#12151C",
        "sec": "#525B6B",
        "glass_top": "#F8FAFE",
        "glass_bot": "#EDF2F9",
        "glass_op_top": "0.88",
        "glass_op_bot": "0.72",
        "rim_hi": "#FFFFFF",
        "rim_hi_op": "0.95",
        "rim_prism_a": "#38BDF8",
        "rim_prism_b": "#F472B6",
        "rim_low": "#CBD5E1",
        "divider": "#DCE3EE",
        "curve": "#1E2430",
        "dot": "#0EA5E9",
        "shadow_op": "0.08",
    },
}


def smooth_sparkline_path(values: list[int], x0: float, width: float, y_base: float, height: float) -> tuple[str, float, float]:
    if not values:
        raise ValueError("GitHub returned an empty contribution calendar")
    # Group the contribution calendar into two-week intervals.
    binned = []
    for i in range(0, len(values), 2):
        binned.append(sum(values[i : i + 2]))
    mx = max(max(binned), 1)
    n = len(binned)
    pts = []
    for i, v in enumerate(binned):
        px = x0 + (i / max(n - 1, 1)) * width
        py = y_base - (v / mx) * height
        pts.append((px, py))

    # Catmull-Rom / cubic Bezier smoothing
    d = [f"M {pts[0][0]:.1f},{pts[0][1]:.1f}"]
    for i in range(len(pts) - 1):
        p0 = pts[max(0, i - 1)]
        p1 = pts[i]
        p2 = pts[i + 1]
        p3 = pts[min(len(pts) - 1, i + 2)]
        c1x = p1[0] + (p2[0] - p0[0]) / 6.0
        c1y = min(y_base, p1[1] + (p2[1] - p0[1]) / 6.0)
        c2x = p2[0] - (p3[0] - p1[0]) / 6.0
        c2y = min(y_base, p2[1] - (p3[1] - p1[1]) / 6.0)
        d.append(f"C {c1x:.1f},{c1y:.1f} {c2x:.1f},{c2y:.1f} {p2[0]:.1f},{p2[1]:.1f}")
    return " ".join(d), pts[-1][0], pts[-1][1]


def generate_pulse(t: dict, snap: dict) -> str:
    W, H = 520, 84
    cx0, cy0, cw, ch = 9, 17, 502, 50
    r = ch // 2

    weekly_sums = [sum(w) for w in snap["weeks"]]
    spark_d, tip_x, tip_y = smooth_sparkline_path(weekly_sums, 264, 76, 52, 20)
    contributions = snap["total_contributions"]

    bars = []
    for i in range(16):
        bx = 32 + i * 4
        env = 0.35 + 0.65 * math.sin(math.pi * (i + 0.5) / 16.0) ** 1.4
        bh = 8.0 + 18.0 * env
        by = H / 2 - bh * 0.5
        dur = 1.1 + (i % 5) * 0.22
        delay = (i * 0.09) % 1.1
        col = t["dot"] if i in (5, 9) else t["ink"]
        op = "0.85" if i in (5, 9) else "0.62"
        bars.append(
            f'<rect x="{bx:.1f}" y="{by:.1f}" width="2.0" height="{bh:.1f}" rx="1" '
            f'fill="{col}" opacity="{op}" '
            f'style="transform-box:fill-box;transform-origin:center;'
            f'animation:wave {dur:.2f}s ease-in-out -{delay:.2f}s infinite;"/>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
  <defs>
    <style>
      .mono {{ font-family: {FONT_MONO}; font-size: 11.5px; letter-spacing: 0.5px; }}
      @media (max-width: 440px) {{
        .mono {{ font-size: 17px; letter-spacing: 0; }}
        .detail {{ display: none; }}
        .activity {{ transform: translateX(-52px); }}
      }}
      @keyframes wave {{
        0%, 100% {{ transform: scaleY(0.35); opacity: 0.42; }}
        50% {{ transform: scaleY(1.0); opacity: 0.92; }}
      }}
      @keyframes breathe {{
        0%, 100% {{ opacity: 0.95; r: 2.6; }}
        50% {{ opacity: 0.35; r: 4.0; }}
      }}
    </style>
    <linearGradient id="glassBody" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t['glass_top']}" stop-opacity="{t['glass_op_top']}"/>
      <stop offset="100%" stop-color="{t['glass_bot']}" stop-opacity="{t['glass_op_bot']}"/>
    </linearGradient>
    <linearGradient id="fresnelRim" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['rim_hi']}" stop-opacity="{t['rim_hi_op']}"/>
      <stop offset="28%" stop-color="{t['rim_prism_a']}" stop-opacity="0.32"/>
      <stop offset="68%" stop-color="{t['rim_low']}" stop-opacity="0.45"/>
      <stop offset="90%" stop-color="{t['rim_prism_b']}" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="{t['rim_hi']}" stop-opacity="0.30"/>
    </linearGradient>
    <linearGradient id="shimmer" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.11"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
      <animateTransform attributeName="gradientTransform" type="translate" from="-1 0" to="2 0" dur="8s" repeatCount="indefinite"/>
    </linearGradient>
    <filter id="softDrop" x="-10%" y="-25%" width="120%" height="165%">
      <feDropShadow dx="0" dy="8" stdDeviation="10" flood-color="#000000" flood-opacity="{t['shadow_op']}"/>
    </filter>
    <clipPath id="pillClip">
      <rect x="{cx0}" y="{cy0}" width="{cw}" height="{ch}" rx="{r}"/>
    </clipPath>
  </defs>

  <!-- Liquid glass -->
  <g filter="url(#softDrop)">
    <rect x="{cx0}" y="{cy0}" width="{cw}" height="{ch}" rx="{r}" fill="url(#glassBody)"/>
  </g>
  <g clip-path="url(#pillClip)">
    <rect x="{cx0}" y="{cy0}" width="{cw}" height="{ch}" fill="url(#shimmer)"/>
    <!-- Top specular meniscus gleam -->
    <path d="M {cx0 + 24} {cy0 + 1.5} L {cx0 + cw - 24} {cy0 + 1.5}" stroke="#FFFFFF" stroke-width="1.1" stroke-opacity="{t['rim_hi_op']}" stroke-linecap="round"/>
  </g>
  <rect x="{cx0}" y="{cy0}" width="{cw}" height="{ch}" rx="{r}" fill="none" stroke="url(#fresnelRim)" stroke-width="1.15"/>

  {"".join(bars)}
  <text x="106" y="46" class="mono" fill="{t['ink']}">120 bpm<tspan class="detail"> · sound ↗</tspan></text>
  <g class="activity">
    <line x1="244" y1="29" x2="244" y2="55" stroke="{t['divider']}"/>
    <path d="{spark_d}" fill="none" stroke="{t['curve']}" stroke-width="1.35" stroke-linecap="round" stroke-opacity="0.82"/>
    <circle cx="{tip_x:.1f}" cy="{tip_y:.1f}" r="2.8" fill="{t['dot']}" style="animation:breathe 3s ease-in-out infinite;"/>
    <text x="354" y="46" class="mono" fill="{t['sec']}">{contributions} contributions</text>
  </g>
</svg>
"""


def generate_pill(t: dict, label: str, width: int) -> str:
    W, H = width, 24
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
  <defs>
    <style>
      .mono {{ font-family: {FONT_MONO}; }}
    </style>
    <linearGradient id="pBody" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t['glass_top']}" stop-opacity="{t['glass_op_top']}"/>
      <stop offset="100%" stop-color="{t['glass_bot']}" stop-opacity="{t['glass_op_bot']}"/>
    </linearGradient>
    <linearGradient id="pRim" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['rim_hi']}" stop-opacity="{t['rim_hi_op']}"/>
      <stop offset="40%" stop-color="{t['rim_prism_a']}" stop-opacity="0.26"/>
      <stop offset="100%" stop-color="{t['rim_low']}" stop-opacity="0.50"/>
    </linearGradient>
  </defs>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="11.5" fill="url(#pBody)" stroke="url(#pRim)"/>
  <path d="M 12 1.5 H {W - 12}" stroke="#FFFFFF" stroke-width="0.85" stroke-opacity="{t['rim_hi_op']}"/>
  <text x="{W / 2:.1f}" y="16" text-anchor="middle" class="mono" fill="{t['ink']}" font-size="11" letter-spacing="0.1">{escape(label)}</text>
</svg>
"""


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    snap = json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))
    for mode, t in THEMES.items():
        (ASSETS / f"pulse-{mode}.svg").write_text(generate_pulse(t, snap), encoding="utf-8")
        views = generate_pill(t, f"{snap['views']} views", 86)
        (ASSETS / f"views-{mode}.svg").write_text(views, encoding="utf-8")
        # Identical side widths keep the counter on the centerline in both layouts.
        for name, label, width in (
            ("mail", "steve.xuhaixiang@icloud.com", 200),
            ("mail-compact", "email ↗", 65),
            ("play", "interactive glass ↗", 200),
            ("play-compact", "play ↗", 65),
        ):
            pill = generate_pill(t, label, width)
            (ASSETS / f"link-{name}-{mode}.svg").write_text(pill, encoding="utf-8")

    print("Generated profile SVGs in", ASSETS)


if __name__ == "__main__":
    main()
