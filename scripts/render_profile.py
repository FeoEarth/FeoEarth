#!/usr/bin/env python3
"""
Minimalist Flat Kinetic Mural for FeoEarth/FeoEarth.

Design principles:
- ONE cohesive monumental 4x3 kinetic exhibition poster + palette-matched contribution snake.
- ZERO text, ZERO gradients, ZERO glow/filters, ZERO cartoon outlines, ZERO button bars, ZERO dividers.
- Pure flat archival modernist pigments (Swiss / Braun / Kyoto / Albers) on both Light & Dark modes.
- Every single tile is directly clickable:
    tile:0..10  -> rotates / morphs that kinetic tile in place
    pal:next    -> bottom-right Albers color-study tile cycles the entire mural + snake palette
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Any

REPO = "FeoEarth/FeoEarth"
NUM_KINETIC_TILES = 11  # indices 0..10; index 11 is the palette-study corner tile
NUM_KINDS = 8
PALETTE_ORDER = ["swiss", "ram", "kyoto", "albers"]

PALETTES: dict[str, dict[str, dict[str, str]]] = {
    "swiss": {
        "light": {
            "bone": "#F2EFE9",
            "stone": "#E5E0D5",
            "ink": "#18181B",
            "c1": "#D94126",  # International Vermilion
            "c2": "#224699",  # Prussian Cobalt
            "c3": "#E5B749",  # Warm Ochre
            "snake": "#D94126",
            "dots": "#EBE8E1,#EED492,#7C96CE,#224699,#18181B",
        },
        "dark": {
            "bone": "#1B2028",
            "stone": "#242B35",
            "ink": "#EAE5DB",
            "c1": "#E25338",
            "c2": "#3A68D8",
            "c3": "#EBBF52",
            "snake": "#E25338",
            "dots": "#161B22,#40351B,#1E356B,#3A68D8,#EBBF52",
        },
    },
    "ram": {
        "light": {
            "bone": "#F3F2EE",
            "stone": "#E2E0D8",
            "ink": "#1B1C1E",
            "c1": "#E85B26",  # Braun Orange
            "c2": "#4D6B59",  # Industrial Sage
            "c3": "#C4B99E",  # Warm Titanium
            "snake": "#E85B26",
            "dots": "#EAE9E4,#CFD6CF,#8DA695,#4D6B59,#1B1C1E",
        },
        "dark": {
            "bone": "#1B1E23",
            "stone": "#262A31",
            "ink": "#ECEAE3",
            "c1": "#F06B38",
            "c2": "#668F77",
            "c3": "#B5AA90",
            "snake": "#F06B38",
            "dots": "#161B22,#24332A,#3D5948,#668F77,#ECEAE3",
        },
    },
    "kyoto": {
        "light": {
            "bone": "#F4F0E8",
            "stone": "#E5DDD0",
            "ink": "#1D2228",
            "c1": "#CE4F3A",  # Persimmon
            "c2": "#28465E",  # Indigo
            "c3": "#7C9473",  # Matcha
            "snake": "#CE4F3A",
            "dots": "#ECE7DD,#B9C8B2,#7C9473,#28465E,#1D2228",
        },
        "dark": {
            "bone": "#181D23",
            "stone": "#232A32",
            "ink": "#EFEAE0",
            "c1": "#DF624D",
            "c2": "#467396",
            "c3": "#8AA680",
            "snake": "#DF624D",
            "dots": "#161B22,#243327,#375240,#467396,#EFEAE0",
        },
    },
    "albers": {
        "light": {
            "bone": "#F5F1EB",
            "stone": "#E7DDD2",
            "ink": "#211C19",
            "c1": "#C75636",  # Terracotta
            "c2": "#2C5E63",  # Petrol
            "c3": "#D99C3B",  # Ochre Gold
            "snake": "#C75636",
            "dots": "#EDE6DC,#E7C58B,#779A9D,#2C5E63,#211C19",
        },
        "dark": {
            "bone": "#1D1918",
            "stone": "#2A2422",
            "ink": "#F0EAE1",
            "c1": "#DA6A49",
            "c2": "#43848A",
            "c3": "#E4AB4E",
            "snake": "#DA6A49",
            "dots": "#161B22,#42331C,#214447,#43848A,#E4AB4E",
        },
    },
}


def apply_action(state: dict[str, Any], raw_action: str) -> tuple[bool, bool]:
    action = raw_action.strip().lower()
    changed = False
    palette_changed = False

    if action == "pal:next":
        cur = state.get("palette", "swiss")
        idx = PALETTE_ORDER.index(cur) if cur in PALETTE_ORDER else 0
        state["palette"] = PALETTE_ORDER[(idx + 1) % len(PALETTE_ORDER)]
        changed = True
        palette_changed = True
    elif action.startswith("pal:"):
        pal = action.split(":", 1)[1].strip()
        if pal in PALETTES:
            if state["palette"] != pal:
                state["palette"] = pal
                palette_changed = True
            changed = True
    elif action.startswith("tile:"):
        arg = action.split(":", 1)[1].strip()
        if arg.isdigit():
            idx = int(arg)
            tiles = state.get("tiles", [])
            if 0 <= idx < len(tiles):
                t = tiles[idx]
                rot = (int(t.get("rot", 0)) + 1) % 4
                t["rot"] = rot
                # Every full rotation advances to the next kinetic archetype so every click feels rewarding
                if rot == 0:
                    t["kind"] = (int(t.get("kind", 0)) + 1) % NUM_KINDS
                changed = True

    if changed:
        state["rev"] = int(state.get("rev", 30)) + 1
    return changed, palette_changed


# ---------------------------------------------------------------------------
# Color pairing per tile tone — pure figure/ground harmony, ZERO outlines!
# ---------------------------------------------------------------------------

def _tile_colors(p: dict[str, str], tone: str) -> tuple[str, str, str, str]:
    """Return (bg, fg_main, fg_accent, fg_soft) with guaranteed crisp contrast."""
    if tone == "ink":
        return p["ink"], p["bone"], p["c1"], p["c3"]
    if tone == "c1":
        return p["c1"], p["bone"], p["ink"], p["c3"]
    if tone == "c2":
        return p["c2"], p["bone"], p["c3"], p["c1"]
    if tone == "c3":
        return p["c3"], p["ink"], p["c1"], p["bone"]
    if tone == "stone":
        return p["stone"], p["ink"], p["c2"], p["c1"]
    # default: bone
    return p["bone"], p["ink"], p["c1"], p["c2"]


# ---------------------------------------------------------------------------
# 8 Museum-Grade Pure-Flat Kinetic Tile Archetypes (200x200 inner canvas)
# ---------------------------------------------------------------------------

def _art_eclipse(bg: str, fg: str, acc: str, soft: str, idx: int) -> str:
    """Type 0: Minimalist Solar Transit — high-contrast flat disc eclipsed by silent harmonic shadow."""
    dur = 9.0 + (idx % 3) * 1.4
    beg = -(idx * 1.3)
    return (
        f'<circle cx="100" cy="100" r="56" fill="{acc}"/>'
        f'<circle cx="100" cy="100" r="54" fill="{bg}">'
        f'<animate attributeName="cx" values="28;172;28" '
        f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" '
        f'dur="{dur:.1f}s" begin="{beg:.1f}s" repeatCount="indefinite"/>'
        f'</circle>'
        f'<circle cx="100" cy="100" r="8" fill="{fg}"/>'
    )


def _art_quarter_orbit(bg: str, fg: str, acc: str, soft: str, idx: int) -> str:
    """Type 1: Cut-paper opposing quarter-circles with a serene gliding dot."""
    dur = 6.2 + (idx % 3) * 0.9
    beg = -(idx * 0.9)
    return (
        f'<path d="M 0 0 L 128 0 A 128 128 0 0 1 0 128 Z" fill="{acc}"/>'
        f'<path d="M 200 200 L 72 200 A 128 128 0 0 1 200 72 Z" fill="{fg}"/>'
        f'<circle cx="56" cy="56" r="14" fill="{soft}">'
        f'<animate attributeName="cx" values="54;146;54" '
        f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" '
        f'dur="{dur:.1f}s" begin="{beg:.1f}s" repeatCount="indefinite"/>'
        f'<animate attributeName="cy" values="54;146;54" '
        f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" '
        f'dur="{dur:.1f}s" begin="{beg:.1f}s" repeatCount="indefinite"/>'
        f'</circle>'
    )


def _art_newton(bg: str, fg: str, acc: str, soft: str, idx: int) -> str:
    """Type 2: Dieter Rams ultra-minimal Newton pendulum — 4 pure flat discs, hairline threads, zero clipping."""
    top_y = 0
    ball_y = 128
    r = 14
    xs = [58, 86, 114, 142]
    mids = (
        f'<line x1="{xs[1]}" y1="{top_y}" x2="{xs[1]}" y2="{ball_y}" stroke="{fg}" stroke-width="1.1" opacity="0.42"/>'
        f'<line x1="{xs[2]}" y1="{top_y}" x2="{xs[2]}" y2="{ball_y}" stroke="{fg}" stroke-width="1.1" opacity="0.42"/>'
        f'<circle cx="{xs[1]}" cy="{ball_y}" r="{r}" fill="{fg}"/>'
        f'<circle cx="{xs[2]}" cy="{ball_y}" r="{r}" fill="{fg}"/>'
    )
    left = (
        f'<g><animateTransform attributeName="transform" type="rotate" '
        f'values="0 {xs[0]} {top_y}; 16 {xs[0]} {top_y}; 0 {xs[0]} {top_y}; 0 {xs[0]} {top_y}" '
        f'keyTimes="0;0.25;0.5;1" calcMode="spline" keySplines="0.22 0.88 0.36 1; 0.64 0 0.78 0.12; 0 0 1 1" '
        f'dur="3.0s" begin="-0.45s" repeatCount="indefinite"/>'
        f'<line x1="{xs[0]}" y1="{top_y}" x2="{xs[0]}" y2="{ball_y}" stroke="{fg}" stroke-width="1.1" opacity="0.42"/>'
        f'<circle cx="{xs[0]}" cy="{ball_y}" r="{r}" fill="{soft}"/>'
        f'</g>'
    )
    right = (
        f'<g><animateTransform attributeName="transform" type="rotate" '
        f'values="0 {xs[3]} {top_y}; 0 {xs[3]} {top_y}; -16 {xs[3]} {top_y}; 0 {xs[3]} {top_y}" '
        f'keyTimes="0;0.5;0.75;1" calcMode="spline" keySplines="0 0 1 1; 0.22 0.88 0.36 1; 0.64 0 0.78 0.12" '
        f'dur="3.0s" begin="-0.45s" repeatCount="indefinite"/>'
        f'<line x1="{xs[3]}" y1="{top_y}" x2="{xs[3]}" y2="{ball_y}" stroke="{fg}" stroke-width="1.1" opacity="0.42"/>'
        f'<circle cx="{xs[3]}" cy="{ball_y}" r="{r}" fill="{acc}"/>'
        f'</g>'
    )
    return mids + left + right


def _art_horizon_wave(bg: str, fg: str, acc: str, soft: str, idx: int) -> str:
    """Type 3: Minimalist Rising Sun & Layered Flat Horizon Strata."""
    dur = 7.4 + (idx % 3) * 0.8
    beg = -(idx * 1.1)
    return (
        f'<circle cx="100" cy="106" r="44" fill="{acc}">'
        f'<animate attributeName="cy" values="126;82;126" '
        f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" '
        f'dur="{dur:.1f}s" begin="{beg:.1f}s" repeatCount="indefinite"/>'
        f'</circle>'
        f'<rect x="0" y="108" width="200" height="92" fill="{soft}">'
        f'<animate attributeName="y" values="104;118;104" '
        f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" '
        f'dur="{dur*0.8:.1f}s" begin="{beg:.1f}s" repeatCount="indefinite"/>'
        f'</rect>'
        f'<rect x="0" y="148" width="200" height="60" fill="{fg}">'
        f'<animate attributeName="y" values="144;160;144" '
        f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" '
        f'dur="{dur*0.65:.1f}s" begin="{beg-1.2:.1f}s" repeatCount="indefinite"/>'
        f'</rect>'
    )


def _art_louvers(bg: str, fg: str, acc: str, soft: str, idx: int) -> str:
    """Type 4: Kinetic Optical Venetian Slats — uniform 24px Swiss margin with traveling wave."""
    bars = []
    n = 7
    margin = 24
    step = (200 - 2 * margin) / n
    for i in range(n):
        cx = margin + (i + 0.5) * step
        col = fg if i % 2 == 0 else acc
        beg = -(i * 0.42 + idx * 0.3)
        bars.append(
            f'<rect x="{cx - 5:.1f}" y="{margin}" width="10" height="{200-2*margin}" fill="{col}">'
            f'<animate attributeName="width" values="4;18;4" '
            f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" '
            f'dur="4.4s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="x" values="{cx-2:.1f};{cx-9:.1f};{cx-2:.1f}" '
            f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" '
            f'dur="4.4s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
            f'</rect>'
        )
    return "".join(bars)


def _art_concentric(bg: str, fg: str, acc: str, soft: str, idx: int) -> str:
    """Type 5: Josef Albers 'Homage to the Square' — subtly breathing nested pure color fields."""
    # Classic Albers downward-weighted nesting
    layers = [
        (140, 100, 108, soft, 0.95, 1.03, 0.0),
        (96, 100, 114, fg, 0.93, 1.05, -0.9),
        (54, 100, 120, acc, 0.90, 1.08, -1.8),
    ]
    parts = []
    for sz, cx, cy, col, s0, s1, beg in layers:
        s2 = sz / 2
        parts.append(
            f'<g transform="translate({cx} {cy})"><g>'
            f'<animateTransform attributeName="transform" type="scale" values="{s0};{s1};{s0}" '
            f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" '
            f'dur="6.4s" begin="{beg:.1f}s" repeatCount="indefinite"/>'
            f'<rect x="{-s2:.1f}" y="{-s2:.1f}" width="{sz}" height="{sz}" fill="{col}"/>'
            f'</g></g>'
        )
    return "".join(parts)


def _art_split_disc(bg: str, fg: str, acc: str, soft: str, idx: int) -> str:
    """Type 6: Bruno Munari Precision Stepped Split-Disc Sculpture (rotates 90°, pauses, repeats)."""
    beg = -(idx * 1.1)
    # 90-degree stepped motion with crisp Swiss ease-in-out pauses
    vals = "0;90;90;180;180;270;270;360"
    kts = "0;0.14;0.25;0.39;0.5;0.64;0.75;0.89"
    # Ensure final keyTime is 1.0
    vals_outer = "0;90;90;180;180;270;270;360;360"
    vals_inner = "360;270;270;180;180;90;90;0;0"
    kt = "0;0.12;0.25;0.37;0.5;0.62;0.75;0.87;1"
    ks = ";".join(["0.65 0 0.35 1", "0 0 1 1"] * 4)
    return (
        f'<g transform="translate(100 100)">'
        f'<g>'
        f'<animateTransform attributeName="transform" type="rotate" values="{vals_outer}" keyTimes="{kt}" '
        f'calcMode="spline" keySplines="{ks}" dur="12s" begin="{beg:.1f}s" repeatCount="indefinite"/>'
        f'<path d="M -68 0 A 68 68 0 0 1 68 0 Z" fill="{fg}"/>'
        f'<path d="M -68 0 A 68 68 0 0 0 68 0 Z" fill="{acc}"/>'
        f'</g>'
        f'<g>'
        f'<animateTransform attributeName="transform" type="rotate" values="{vals_inner}" keyTimes="{kt}" '
        f'calcMode="spline" keySplines="{ks}" dur="12s" begin="{beg-1.5:.1f}s" repeatCount="indefinite"/>'
        f'<path d="M -32 0 A 32 32 0 0 1 32 0 Z" fill="{bg}"/>'
        f'<path d="M -32 0 A 32 32 0 0 0 32 0 Z" fill="{soft}"/>'
        f'</g>'
        f'</g>'
    )


def _art_pendulum_dots(bg: str, fg: str, acc: str, soft: str, idx: int) -> str:
    """Type 7: 5 Pure Floating Pigment Dots oscillating in detuned harmonic sine wave."""
    cols = [acc, fg, soft, fg, acc]
    dots = []
    for i in range(5):
        px = 38 + i * 31
        dur = 12.0 / (2.4 + i * 0.35)
        dots.append(
            f'<circle cx="{px}" cy="100" r="11" fill="{cols[i]}">'
            f'<animate attributeName="cy" values="46;154;46" '
            f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" '
            f'dur="{dur:.3f}s" begin="-{2.4 + i*0.25:.2f}s" repeatCount="indefinite"/>'
            f'</circle>'
        )
    return "".join(dots)


ART_FUNCS = [
    _art_eclipse,
    _art_quarter_orbit,
    _art_newton,
    _art_horizon_wave,
    _art_louvers,
    _art_concentric,
    _art_split_disc,
    _art_pendulum_dots,
]


def render_kinetic_tile(state: dict[str, Any], idx: int, mode: str) -> str:
    """Render one 210x210 tile with balanced transparent gutter (5px H, 3px V + browser ~4px descender)."""
    p = PALETTES[state["palette"]][mode]
    spec = state["tiles"][idx]
    kind = int(spec.get("kind", 0)) % NUM_KINDS
    rot = (int(spec.get("rot", 0)) % 4) * 90
    tone = spec.get("tone", "bone")
    bg, fg, acc, soft = _tile_colors(p, tone)

    art = ART_FUNCS[kind](bg, fg, acc, soft, idx)
    # 210x206 outer box, 200x200 tile centered with 5px L/R gutter and 3px T/B gutter
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 210 206" width="210" height="206" role="img" aria-label="">
  <defs>
    <clipPath id="tClip">
      <rect x="0" y="0" width="200" height="200" rx="3"/>
    </clipPath>
  </defs>
  <g transform="translate(5 3)">
    <g clip-path="url(#tClip)">
      <rect x="0" y="0" width="200" height="200" fill="{bg}"/>
      <g transform="rotate({rot} 100 100)">
        {art}
      </g>
    </g>
  </g>
</svg>
'''


def render_palette_tile(state: dict[str, Any], mode: str) -> str:
    """Tile 11 (bottom-right): Pure flat 4-color Swiss pigment plate. Clicking cycles palette."""
    p = PALETTES[state["palette"]][mode]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 210 206" width="210" height="206" role="img" aria-label="">
  <defs>
    <clipPath id="pClip">
      <rect x="0" y="0" width="200" height="200" rx="3"/>
    </clipPath>
  </defs>
  <g transform="translate(5 3)">
    <g clip-path="url(#pClip)">
      <rect x="0" y="0" width="100" height="100" fill="{p['c1']}"/>
      <rect x="100" y="0" width="100" height="100" fill="{p['c2']}"/>
      <rect x="0" y="100" width="100" height="100" fill="{p['c3']}"/>
      <rect x="100" y="100" width="100" height="100" fill="{p['ink']}"/>
      <g transform="translate(100 100)">
        <circle cx="0" cy="0" r="34" fill="{p['bone']}"/>
        <rect x="-15" y="-15" width="30" height="30" fill="{p['ink']}">
          <animateTransform attributeName="transform" type="rotate" values="0;90;90;180;180;270;270;360;360"
            keyTimes="0;0.14;0.25;0.39;0.5;0.64;0.75;0.89;1"
            calcMode="spline" keySplines="0.65 0 0.35 1;0 0 1 1;0.65 0 0.35 1;0 0 1 1;0.65 0 0.35 1;0 0 1 1;0.65 0 0.35 1;0 0 1 1"
            dur="12s" repeatCount="indefinite"/>
        </rect>
      </g>
    </g>
  </g>
</svg>
'''


# ---------------------------------------------------------------------------
# README.md Renderer — ONE monumental 4x3 mural + quiet floating snake. NOTHING ELSE.
# ---------------------------------------------------------------------------

def _pic(base_raw: str, name: str, rev: int, width: str) -> str:
    return (
        f'<picture>'
        f'<source media="(prefers-color-scheme: dark)" srcset="{base_raw}/{name}-dark.svg?v={rev}"/>'
        f'<source media="(prefers-color-scheme: light)" srcset="{base_raw}/{name}-light.svg?v={rev}"/>'
        f'<img alt="" width="{width}" src="{base_raw}/{name}-light.svg?v={rev}"/>'
        f'</picture>'
    )


def render_readme(state: dict[str, Any]) -> str:
    rev = int(state.get("rev", 30))
    base_raw = f"https://raw.githubusercontent.com/{REPO}/output"
    issue_base = f"https://github.com/{REPO}/issues/new"

    cells = []
    for i in range(NUM_KINETIC_TILES):
        cells.append(
            f'<a href="{issue_base}?title=tile:{i}&body=%E2%97%BB%EF%B8%8F">'
            f'{_pic(base_raw, f"tile-{i}", rev, "24.5%")}</a>'
        )
    cells.append(
        f'<a href="{issue_base}?title=pal:next&body=%F0%9F%8E%A8">'
        f'{_pic(base_raw, "tile-11", rev, "24.5%")}</a>'
    )

    row0 = "".join(cells[0:4])
    row1 = "".join(cells[4:8])
    row2 = "".join(cells[8:12])

    return f'''<p align="center">
{row0}<br/>
{row1}<br/>
{row2}
</p>

<br/>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="{base_raw}/github-contribution-grid-snake-dark.svg?v={rev}"/>
    <source media="(prefers-color-scheme: light)" srcset="{base_raw}/github-contribution-grid-snake.svg?v={rev}"/>
    <img alt="" width="98%" src="{base_raw}/github-contribution-grid-snake.svg?v={rev}"/>
  </picture>
</p>
'''


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--state", type=Path, default=Path("state.json"))
    parser.add_argument("--out-dir", type=Path, default=Path("dist"))
    parser.add_argument("--readme", type=Path, default=Path("README.md"))
    parser.add_argument("--action", type=str, default="")
    parser.add_argument("--write-readme", action="store_true")
    args = parser.parse_args()

    state = json.loads(args.state.read_text(encoding="utf-8"))
    if state.get("palette") not in PALETTES:
        state["palette"] = "swiss"

    changed = False
    palette_changed = False
    if args.action:
        changed, palette_changed = apply_action(state, args.action)
        if changed:
            args.state.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    for mode in ("light", "dark"):
        for i in range(NUM_KINETIC_TILES):
            (args.out_dir / f"tile-{i}-{mode}.svg").write_text(
                render_kinetic_tile(state, i, mode), encoding="utf-8"
            )
        (args.out_dir / f"tile-11-{mode}.svg").write_text(
            render_palette_tile(state, mode), encoding="utf-8"
        )

    if args.write_readme:
        args.readme.write_text(render_readme(state), encoding="utf-8")

    pl = PALETTES[state["palette"]]["light"]
    pd = PALETTES[state["palette"]]["dark"]
    gh_out = os.environ.get("GITHUB_OUTPUT")
    if gh_out:
        with open(gh_out, "a", encoding="utf-8") as f:
            f.write(f"changed={'true' if changed else 'false'}\n")
            f.write(f"palette_changed={'true' if palette_changed else 'false'}\n")
            f.write(f"palette={state['palette']}\n")
            f.write(f"snake_light={pl['snake']}\n")
            f.write(f"snake_dark={pd['snake']}\n")
            f.write(f"dots_light={pl['dots']}\n")
            f.write(f"dots_dark={pd['dots']}\n")
            f.write(f"rev={state['rev']}\n")

    print(
        f"Rendered palette={state['palette']} rev={state['rev']} "
        f"changed={changed} palette_changed={palette_changed}"
    )


if __name__ == "__main__":
    main()
