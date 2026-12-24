#!/usr/bin/env python3
"""
Upgraded Zero-Text Minimalist Flat Kinetic Exhibition for FeoEarth/FeoEarth.

Builds directly on the clean 4x3 Swiss/Albers pure-flat mural + matching snake:
- 12 pure-flat, zero-outline, zero-gradient kinetic sculpture archetypes
  (including Seesaw Balance, Optical Aperture, Minimalist Hourglass, Concentric Ripples)
- Direct click interaction:
    tile:0..10  -> immediately morphs tile to next kinetic sculpture + magnetically nudges neighbor
    pal:next    -> cycles 5 curated museum palettes (swiss, ram, kyoto, albers, mono) + syncs snake
- Real-world living state:
    - True astronomical lunar phase (calculated from UTC date) drives the eclipse & astrolabe
    - Real 7-day GitHub activity drives kinetic tempo & Room II architectural bar pulse
- Zero-reload in-page nested secret rooms (<details><summary>) triggered by a tiny minimalist glyph:
    - Room II: Giant Harmonic Pendulum Wave + Real-Time Lunar Astrolabe + 7-Day Activity Horizon
    - Room III: Hypnotic Breathing Infinite Albers Corridor
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
from pathlib import Path
from typing import Any

REPO = "FeoEarth/FeoEarth"
NUM_KINETIC_TILES = 11  # indices 0..10; index 11 is the palette corner tile
NUM_KINDS = 12
PALETTE_ORDER = ["swiss", "ram", "kyoto", "albers", "mono"]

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
    "mono": {
        "light": {
            "bone": "#F4F4F2",
            "stone": "#E3E3DF",
            "ink": "#141414",
            "c1": "#E03122",  # Single Signal Vermilion
            "c2": "#525252",  # Architectural Graphite
            "c3": "#A3A39E",  # Cast Concrete
            "snake": "#E03122",
            "dots": "#E9E9E6,#C6C6C1,#8A8A85,#444442,#141414",
        },
        "dark": {
            "bone": "#17181B",
            "stone": "#23252A",
            "ink": "#F0F0EC",
            "c1": "#ED4132",
            "c2": "#8E929B",
            "c3": "#565A63",
            "snake": "#ED4132",
            "dots": "#161B22,#2D3036,#555A64,#9EA3AE,#F0F0EC",
        },
    },
}


# ---------------------------------------------------------------------------
# Real-World Astronomy & Tempo Signals
# ---------------------------------------------------------------------------

def lunar_phase_fraction(now: dt.datetime | None = None) -> float:
    """Return real lunar phase in [0, 1): 0=New Moon, 0.25=First Quarter, 0.5=Full, 0.75=Last Quarter."""
    if now is None:
        now = dt.datetime.now(dt.timezone.utc)
    # Known new moon epoch: 2000-01-06 18:14 UTC
    epoch = dt.datetime(2000, 1, 6, 18, 14, tzinfo=dt.timezone.utc)
    synodic = 29.53058867
    days = (now - epoch).total_seconds() / 86400.0
    return (days % synodic) / synodic


def tempo_multiplier(activity: list[int]) -> float:
    """Convert 7-day commit activity into a gentle animation duration multiplier [0.78..1.18]."""
    total = sum(max(0, int(x)) for x in activity) if activity else 0
    # More commits -> slightly brisker; quiet week -> calmer, slower gallery breathing
    norm = min(1.0, total / 40.0)
    return 1.16 - 0.36 * norm


# ---------------------------------------------------------------------------
# State Mutation with Immediate Morph + Magnetic Neighbor Ripple
# ---------------------------------------------------------------------------

def _neighbors_4x3(idx: int) -> list[int]:
    r, c = divmod(idx, 4)
    out = []
    for dr, dc in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
        nr, nc = r + dr, c + dc
        ni = nr * 4 + nc
        if 0 <= nr < 3 and 0 <= nc < 4 and ni < NUM_KINETIC_TILES:
            out.append(ni)
    return out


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
                # Every click immediately morphs to a fresh kinetic sculpture & rotates 90 deg
                t["kind"] = (int(t.get("kind", 0)) + 1) % NUM_KINDS
                t["rot"] = (int(t.get("rot", 0)) + 1) % 4
                # Magnetic ripple: gently rotate one adjacent neighbor to create living chain reaction
                nbrs = _neighbors_4x3(idx)
                if nbrs:
                    pick = nbrs[int(state.get("clicks", 0)) % len(nbrs)]
                    tiles[pick]["rot"] = (int(tiles[pick].get("rot", 0)) + 1) % 4
                state["clicks"] = int(state.get("clicks", 0)) + 1
                changed = True

    if changed:
        state["rev"] = int(state.get("rev", 40)) + 1
    return changed, palette_changed


# ---------------------------------------------------------------------------
# Color Pairing per Tile Tone — Pure Figure/Ground Harmony, ZERO Outlines!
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
    return p["bone"], p["ink"], p["c1"], p["c2"]


# ---------------------------------------------------------------------------
# 12 Museum-Grade Pure-Flat Kinetic Tile Archetypes (200x200 inner canvas)
# ---------------------------------------------------------------------------

def _art_eclipse(bg: str, fg: str, acc: str, soft: str, idx: int, tempo: float, moon: float) -> str:
    """0: Astronomical Transit — crescent offset reflects today's real lunar phase."""
    dur = (9.2 + (idx % 3) * 1.2) * tempo
    # Shift start phase smoothly according to real moon phase [0..1)
    beg = -(moon * dur)
    return (
        f'<circle cx="100" cy="100" r="56" fill="{acc}"/>'
        f'<circle cx="100" cy="100" r="54" fill="{bg}">'
        f'<animate attributeName="cx" values="28;172;28" '
        f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" '
        f'dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
        f'</circle>'
        f'<circle cx="100" cy="100" r="8" fill="{fg}"/>'
    )


def _art_quarter_orbit(bg: str, fg: str, acc: str, soft: str, idx: int, tempo: float, moon: float) -> str:
    """1: Cut-paper opposing quarter-circles with a serene gliding sphere."""
    dur = (6.2 + (idx % 3) * 0.8) * tempo
    beg = -(idx * 0.9)
    return (
        f'<path d="M 0 0 L 128 0 A 128 128 0 0 1 0 128 Z" fill="{acc}"/>'
        f'<path d="M 200 200 L 72 200 A 128 128 0 0 1 200 72 Z" fill="{fg}"/>'
        f'<circle cx="56" cy="56" r="14" fill="{soft}">'
        f'<animate attributeName="cx" values="54;146;54" '
        f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" '
        f'dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
        f'<animate attributeName="cy" values="54;146;54" '
        f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" '
        f'dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
        f'</circle>'
    )


def _art_newton(bg: str, fg: str, acc: str, soft: str, idx: int, tempo: float, moon: float) -> str:
    """2: Dieter Rams ultra-minimal Newton pendulum — pure flat discs, hairline threads, zero clipping."""
    top_y = 0
    ball_y = 128
    r = 14
    xs = [58, 86, 114, 142]
    dur = 3.0 * tempo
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
        f'dur="{dur:.2f}s" begin="-0.45s" repeatCount="indefinite"/>'
        f'<line x1="{xs[0]}" y1="{top_y}" x2="{xs[0]}" y2="{ball_y}" stroke="{fg}" stroke-width="1.1" opacity="0.42"/>'
        f'<circle cx="{xs[0]}" cy="{ball_y}" r="{r}" fill="{soft}"/>'
        f'</g>'
    )
    right = (
        f'<g><animateTransform attributeName="transform" type="rotate" '
        f'values="0 {xs[3]} {top_y}; 0 {xs[3]} {top_y}; -16 {xs[3]} {top_y}; 0 {xs[3]} {top_y}" '
        f'keyTimes="0;0.5;0.75;1" calcMode="spline" keySplines="0 0 1 1; 0.22 0.88 0.36 1; 0.64 0 0.78 0.12" '
        f'dur="{dur:.2f}s" begin="-0.45s" repeatCount="indefinite"/>'
        f'<line x1="{xs[3]}" y1="{top_y}" x2="{xs[3]}" y2="{ball_y}" stroke="{fg}" stroke-width="1.1" opacity="0.42"/>'
        f'<circle cx="{xs[3]}" cy="{ball_y}" r="{r}" fill="{acc}"/>'
        f'</g>'
    )
    return mids + left + right


def _art_horizon_wave(bg: str, fg: str, acc: str, soft: str, idx: int, tempo: float, moon: float) -> str:
    """3: Minimalist Rising Sun & Layered Flat Horizon Strata."""
    dur = (7.4 + (idx % 3) * 0.8) * tempo
    beg = -(idx * 1.1)
    return (
        f'<circle cx="100" cy="106" r="44" fill="{acc}">'
        f'<animate attributeName="cy" values="126;82;126" '
        f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" '
        f'dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
        f'</circle>'
        f'<rect x="0" y="108" width="200" height="92" fill="{soft}">'
        f'<animate attributeName="y" values="104;118;104" '
        f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" '
        f'dur="{dur*0.8:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
        f'</rect>'
        f'<rect x="0" y="148" width="200" height="60" fill="{fg}">'
        f'<animate attributeName="y" values="144;160;144" '
        f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" '
        f'dur="{dur*0.65:.2f}s" begin="{beg-1.2:.2f}s" repeatCount="indefinite"/>'
        f'</rect>'
    )


def _art_louvers(bg: str, fg: str, acc: str, soft: str, idx: int, tempo: float, moon: float) -> str:
    """4: Kinetic Optical Venetian Slats — uniform 24px Swiss margin with traveling wave."""
    bars = []
    n = 7
    margin = 24
    step = (200 - 2 * margin) / n
    dur = 4.4 * tempo
    for i in range(n):
        cx = margin + (i + 0.5) * step
        col = fg if i % 2 == 0 else acc
        beg = -(i * 0.42 + idx * 0.3)
        bars.append(
            f'<rect x="{cx - 5:.1f}" y="{margin}" width="10" height="{200-2*margin}" fill="{col}">'
            f'<animate attributeName="width" values="4;18;4" '
            f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" '
            f'dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="x" values="{cx-2:.1f};{cx-9:.1f};{cx-2:.1f}" '
            f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" '
            f'dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
            f'</rect>'
        )
    return "".join(bars)


def _art_concentric(bg: str, fg: str, acc: str, soft: str, idx: int, tempo: float, moon: float) -> str:
    """5: Josef Albers 'Homage to the Square' — breathing nested pure color fields."""
    dur = 6.4 * tempo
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
            f'dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
            f'<rect x="{-s2:.1f}" y="{-s2:.1f}" width="{sz}" height="{sz}" fill="{col}"/>'
            f'</g></g>'
        )
    return "".join(parts)


def _art_split_disc(bg: str, fg: str, acc: str, soft: str, idx: int, tempo: float, moon: float) -> str:
    """6: Bruno Munari Precision Stepped Split-Disc Sculpture."""
    dur = 12.0 * tempo
    beg = -(idx * 1.1)
    vals_outer = "0;90;90;180;180;270;270;360;360"
    vals_inner = "360;270;270;180;180;90;90;0;0"
    kt = "0;0.12;0.25;0.37;0.5;0.62;0.75;0.87;1"
    ks = ";".join(["0.65 0 0.35 1", "0 0 1 1"] * 4)
    return (
        f'<g transform="translate(100 100)">'
        f'<g>'
        f'<animateTransform attributeName="transform" type="rotate" values="{vals_outer}" keyTimes="{kt}" '
        f'calcMode="spline" keySplines="{ks}" dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
        f'<path d="M -68 0 A 68 68 0 0 1 68 0 Z" fill="{fg}"/>'
        f'<path d="M -68 0 A 68 68 0 0 0 68 0 Z" fill="{acc}"/>'
        f'</g>'
        f'<g>'
        f'<animateTransform attributeName="transform" type="rotate" values="{vals_inner}" keyTimes="{kt}" '
        f'calcMode="spline" keySplines="{ks}" dur="{dur:.2f}s" begin="{beg-1.5:.2f}s" repeatCount="indefinite"/>'
        f'<path d="M -32 0 A 32 32 0 0 1 32 0 Z" fill="{bg}"/>'
        f'<path d="M -32 0 A 32 32 0 0 0 32 0 Z" fill="{soft}"/>'
        f'</g>'
        f'</g>'
    )


def _art_pendulum_dots(bg: str, fg: str, acc: str, soft: str, idx: int, tempo: float, moon: float) -> str:
    """7: 5 Pure Floating Pigment Dots oscillating in detuned harmonic sine wave."""
    cols = [acc, fg, soft, fg, acc]
    dots = []
    for i in range(5):
        px = 38 + i * 31
        dur = (12.0 / (2.4 + i * 0.35)) * tempo
        dots.append(
            f'<circle cx="{px}" cy="100" r="11" fill="{cols[i]}">'
            f'<animate attributeName="cy" values="46;154;46" '
            f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" '
            f'dur="{dur:.3f}s" begin="-{2.4 + i*0.25:.2f}s" repeatCount="indefinite"/>'
            f'</circle>'
        )
    return "".join(dots)


def _art_aperture(bg: str, fg: str, acc: str, soft: str, idx: int, tempo: float, moon: float) -> str:
    """8: Leica Optical Aperture — 4 flat interlocking circular blades breathing open & shut."""
    dur = 6.8 * tempo
    beg = -(idx * 0.7)
    blades = []
    colors = [fg, acc, fg, soft]
    for i in range(4):
        ang = i * 90
        blades.append(
            f'<g transform="rotate({ang} 100 100)">'
            f'<g>'
            f'<animateTransform attributeName="transform" type="translate" values="0 0; 20 -20; 0 0" '
            f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" '
            f'dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
            f'<path d="M 100 32 A 68 68 0 0 1 168 100 L 100 100 Z" fill="{colors[i]}"/>'
            f'</g></g>'
        )
    center = (
        f'<circle cx="100" cy="100" r="14" fill="{bg}">'
        f'<animate attributeName="r" values="8;26;8" '
        f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" '
        f'dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
        f'</circle>'
    )
    return "".join(blades) + center


def _art_seesaw(bg: str, fg: str, acc: str, soft: str, idx: int, tempo: float, moon: float) -> str:
    """9: Minimalist Kinetic Seesaw — flat fulcrum triangle, tilting beam, rolling solid sphere."""
    dur = 4.6 * tempo
    beg = -(idx * 0.6)
    return (
        # Crisp fulcrum triangle resting at bottom-center
        f'<polygon points="100,126 126,172 74,172" fill="{fg}"/>'
        # Tilting balance assembly around fulcrum apex (100, 126)
        f'<g>'
        f'<animateTransform attributeName="transform" type="rotate" values="-16 100 126; 16 100 126; -16 100 126" '
        f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" '
        f'dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
        f'<rect x="30" y="118" width="140" height="10" fill="{acc}"/>'
        # Pure flat sphere rolling along the top surface of the beam (y = 118 - 16 = 102)
        f'<circle cx="100" cy="102" r="16" fill="{soft}">'
        f'<animate attributeName="cx" values="50;150;50" '
        f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" '
        f'dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
        f'</circle>'
        f'</g>'
    )


def _art_ripples(bg: str, fg: str, acc: str, soft: str, idx: int, tempo: float, moon: float) -> str:
    """10: Pure-Flat Optical Pulse Rings — alternating solid & ground expanding flat waves."""
    dur = 5.4 * tempo
    rings = []
    # 5 nested concentric rings expanding continuously from center
    for i in range(5):
        beg = -(i * (dur / 5.0))
        col = fg if i % 2 == 0 else acc
        rings.append(
            f'<circle cx="100" cy="100" r="10" fill="none" stroke="{col}" stroke-width="10" opacity="0">'
            f'<animate attributeName="r" values="10;122" dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.95;0.95;0" keyTimes="0;0.1;0.75;1" dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
            f'</circle>'
        )
    return "".join(rings) + f'<circle cx="100" cy="100" r="12" fill="{soft}"/>'


def _art_hourglass(bg: str, fg: str, acc: str, soft: str, idx: int, tempo: float, moon: float) -> str:
    """11: Minimalist Architectural Hourglass — pure flat sand levels without washed-out opacity."""
    dur = 3.0 * tempo
    grains = []
    for i in range(3):
        beg = -(i * (dur / 3.0))
        grains.append(
            f'<rect x="96" y="100" width="8" height="8" fill="{soft}" opacity="0">'
            f'<animate attributeName="y" values="98;164" dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.1;0.85;1" dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
            f'</rect>'
        )
    return (
        f'<polygon points="44,30 156,30 100,98" fill="{fg}"/>'
        f'<polygon points="62,48 138,48 100,96" fill="{acc}">'
        f'<animate attributeName="points" values="56,42 144,42 100,96; 84,76 116,76 100,96; 56,42 144,42 100,96" '
        f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" '
        f'dur="{dur*3:.2f}s" repeatCount="indefinite"/>'
        f'</polygon>'
        f'<polygon points="100,102 156,170 44,170" fill="{fg}"/>'
        f'<polygon points="100,132 134,170 66,170" fill="{acc}">'
        f'<animate attributeName="points" values="100,152 118,170 82,170; 100,122 142,170 58,170; 100,152 118,170 82,170" '
        f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" '
        f'dur="{dur*3:.2f}s" repeatCount="indefinite"/>'
        f'</polygon>'
        + "".join(grains)
    )


ART_FUNCS = [
    _art_eclipse,
    _art_quarter_orbit,
    _art_newton,
    _art_horizon_wave,
    _art_louvers,
    _art_concentric,
    _art_split_disc,
    _art_pendulum_dots,
    _art_aperture,
    _art_seesaw,
    _art_ripples,
    _art_hourglass,
]


def _row_aligned(tiles: list[dict[str, Any]], idx: int) -> bool:
    """True when all kinetic tiles in this row share the exact same orientation (Row Resonance Easter Egg!)."""
    row = idx // 4
    start = row * 4
    end = min(start + 4, len(tiles))
    rots = {int(tiles[i].get("rot", 0)) % 4 for i in range(start, end)}
    return len(rots) == 1 and (end - start) >= 3


def render_kinetic_tile(state: dict[str, Any], idx: int, mode: str, tempo: float, moon: float) -> str:
    p = PALETTES[state["palette"]][mode]
    tiles = state["tiles"]
    spec = tiles[idx]
    kind = int(spec.get("kind", 0)) % NUM_KINDS
    rot = (int(spec.get("rot", 0)) % 4) * 90
    tone = spec.get("tone", "bone")
    bg, fg, acc, soft = _tile_colors(p, tone)

    art = ART_FUNCS[kind](bg, fg, acc, soft, idx, tempo, moon)

    # Subtle Resonance Easter Egg: when a whole row aligns to the same angle, a quiet tiny dot pulses in the corner
    resonance = ""
    if _row_aligned(tiles, idx):
        resonance = (
            f'<circle cx="186" cy="14" r="3.5" fill="{acc}">'
            f'<animate attributeName="opacity" values="0.25;1;0.25" dur="2.2s" repeatCount="indefinite"/>'
            f'</circle>'
        )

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
      {resonance}
    </g>
  </g>
</svg>
'''


def render_palette_tile(state: dict[str, Any], mode: str, tempo: float) -> str:
    """Tile 11 (bottom-right): Pure flat 4-color Swiss pigment plate. Clicking cycles palette."""
    p = PALETTES[state["palette"]][mode]
    dur = 12.0 * tempo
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
            dur="{dur:.2f}s" repeatCount="indefinite"/>
        </rect>
      </g>
    </g>
  </g>
</svg>
'''


# ---------------------------------------------------------------------------
# Zero-Reload In-Page Secret Rooms (Pure Flat, Zero Outlines, Zero Text!)
# ---------------------------------------------------------------------------

def render_trigger_glyph(state: dict[str, Any], mode: str, variant: int = 1) -> str:
    """Ultra-quiet floating minimalist geometric glyph (no box, no border, pure whitespace)."""
    p = PALETTES[state["palette"]][mode]
    if variant == 1:
        # Three quiet micro-shapes: circle, rotating square, triangle
        return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 24" width="96" height="24" role="img" aria-label="">
  <circle cx="20" cy="12" r="5" fill="{p['c1']}"/>
  <rect x="43" y="7" width="10" height="10" fill="{p['c3']}">
    <animateTransform attributeName="transform" type="rotate" from="0 48 12" to="360 48 12" dur="14s" repeatCount="indefinite"/>
  </rect>
  <polygon points="76,6 82,17 70,17" fill="{p['c2']}"/>
</svg>
'''
    # Second deeper door: single breathing nested Albers dot
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 24" width="48" height="24" role="img" aria-label="">
  <rect x="17" y="5" width="14" height="14" fill="{p['c2']}"/>
  <circle cx="24" cy="12" r="4" fill="{p['c3']}">
    <animate attributeName="r" values="3;5;3" dur="3.6s" repeatCount="indefinite"/>
  </circle>
</svg>
'''


def render_room_two(state: dict[str, Any], mode: str, tempo: float, moon: float) -> str:
    """Room II (880 x 400): Giant Harmonic Pendulum Wave + Real Lunar Phase Dial + 7-Day Activity Strata."""
    p = PALETTES[state["palette"]][mode]
    activity = state.get("activity") or [3, 6, 4, 9, 5, 8, 7]
    w, h = 880, 400

    # Left-main chamber (0..580, 0..400): 15-sphere floating harmonic pendulum wave on bone
    wave_bg = p["bone"]
    n = 15
    cols = [p["c1"], p["ink"], p["c2"], p["c3"]]
    wave_dots = []
    for i in range(n):
        px = 48 + i * ((580 - 96) / (n - 1))
        dur = (22.0 / (5.0 + i * 0.42)) * tempo
        col = cols[i % len(cols)]
        r = 12 if i % 2 == 0 else 9.5
        wave_dots.append(
            f'<line x1="{px:.1f}" y1="42" x2="{px:.1f}" y2="{h-42}" stroke="{p["ink"]}" stroke-width="1" opacity="0.10"/>'
            f'<circle cx="{px:.1f}" cy="{h//2}" r="{r}" fill="{col}">'
            f'<animate attributeName="cy" values="64;{h-64};64" '
            f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" '
            f'dur="{dur:.3f}s" begin="-4.5s" repeatCount="indefinite"/>'
            f'</circle>'
        )

    # Top-right chamber (590..880, 0..195): Real-World Astronomical Lunar Phase Sculpture
    rx0, rw = 590, 290
    mcx, mcy, mr = rx0 + rw // 2, 97, 50
    # True illumination: 0.0=New Moon (fully shadowed), 0.5=Quarter, 1.0=Full Moon (fully lit)
    illum = 0.5 * (1.0 - math.cos(moon * 2 * math.pi))
    direction = 1.0 if moon < 0.5 else -1.0
    shadow_dx = direction * (illum * 2.08 * mr)
    lunar_chamber = (
        f'<rect x="{rx0}" y="0" width="{rw}" height="195" rx="3" fill="{p["ink"]}"/>'
        f'<g clip-path="url(#moonClip)">'
        f'<circle cx="{mcx}" cy="{mcy}" r="{mr}" fill="{p["c1"]}"/>'
        f'<circle cx="{mcx + shadow_dx:.1f}" cy="{mcy}" r="{mr}" fill="{p["ink"]}">'
        f'<animate attributeName="cx" values="{mcx + shadow_dx - 5:.1f};{mcx + shadow_dx + 5:.1f};{mcx + shadow_dx - 5:.1f}" '
        f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" dur="8s" repeatCount="indefinite"/>'
        f'</circle>'
        f'</g>'
        f'<g transform="translate({mcx} {mcy})"><g>'
        f'<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="{16*tempo:.1f}s" repeatCount="indefinite"/>'
        f'<circle cx="72" cy="0" r="6.5" fill="{p["c2"]}"/>'
        f'</g></g>'
    )

    # Bottom-right chamber (590..880, 205..400): Real 7-Day Activity Sculptural Bars on cobalt (or stone)
    act_vals = [max(0, int(x)) for x in activity[-7:]]
    while len(act_vals) < 7:
        act_vals.insert(0, 0)
    peak = max(1, max(act_vals))
    bars = []
    bar_w = 24
    gap = 12
    start_x = rx0 + (rw - (7 * bar_w + 6 * gap)) // 2
    base_y = 368
    for i, val in enumerate(act_vals):
        bh = int(18 + (val / peak) * 116)
        bh_low = max(14, int(bh * 0.78))
        bx = start_x + i * (bar_w + gap)
        col = p["c1"] if i == 6 else (p["c3"] if val == peak else p["bone"])
        dur = (3.6 + (i % 3) * 0.6) * tempo
        bars.append(
            f'<rect x="{bx}" y="{base_y - bh}" width="{bar_w}" height="{bh}" fill="{col}">'
            f'<animate attributeName="height" values="{bh_low};{bh};{bh_low}" '
            f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" '
            f'dur="{dur:.2f}s" begin="-{i*0.35:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{base_y - bh_low};{base_y - bh};{base_y - bh_low}" '
            f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" '
            f'dur="{dur:.2f}s" begin="-{i*0.35:.2f}s" repeatCount="indefinite"/>'
            f'</rect>'
        )
    activity_chamber = (
        f'<rect x="{rx0}" y="205" width="{rw}" height="195" rx="3" fill="{p["c2"]}"/>'
        + "".join(bars)
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="">
  <defs>
    <clipPath id="waveClip"><rect x="0" y="0" width="580" height="{h}" rx="3"/></clipPath>
    <clipPath id="moonClip"><circle cx="{mcx}" cy="{mcy}" r="{mr}"/></clipPath>
  </defs>
  <g clip-path="url(#waveClip)">
    <rect x="0" y="0" width="580" height="{h}" fill="{wave_bg}"/>
    {''.join(wave_dots)}
  </g>
  {lunar_chamber}
  {activity_chamber}
</svg>
'''


def render_room_three(state: dict[str, Any], mode: str, tempo: float) -> str:
    """Room III (880 x 360): Pure-Flat Infinite Breathing Albers/Escher Corridor (ZERO outlines!)."""
    p = PALETTES[state["palette"]][mode]
    w, h = 880, 360
    cx, cy = w // 2, h // 2
    cycle = [p["ink"], p["bone"], p["c2"], p["stone"], p["c1"], p["c3"]]
    dur = 9.0 * tempo

    # 12 nested pure-flat rectangles smoothly expanding outward like an endless modernist corridor
    # Static depth-layered breathing frames + rotating inner monolith
    frames = []
    n_layers = 10
    for i in range(n_layers):
        frac = 1.0 - (i / n_layers)
        rw = int(w * frac)
        rh = int(h * frac)
        col = cycle[i % len(cycle)]
        # Staggered subtle hypnotic scale breathing & gentle sway
        s0 = 0.96
        s1 = 1.04
        beg = -(i * (dur / n_layers))
        frames.append(
            f'<g transform="translate({cx} {cy})"><g>'
            f'<animateTransform attributeName="transform" type="scale" values="{s0};{s1};{s0}" '
            f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" '
            f'dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
            f'<rect x="{-rw/2:.1f}" y="{-rh/2:.1f}" width="{rw}" height="{rh}" fill="{col}"/>'
            f'</g></g>'
        )

    # Center spinning jewel disc
    center = (
        f'<g transform="translate({cx} {cy})">'
        f'<circle cx="0" cy="0" r="22" fill="{p["bone"]}"/>'
        f'<g><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="{10*tempo:.1f}s" repeatCount="indefinite"/>'
        f'<path d="M -14 0 A 14 14 0 0 1 14 0 Z" fill="{p["c1"]}"/>'
        f'<path d="M -14 0 A 14 14 0 0 0 14 0 Z" fill="{p["ink"]}"/>'
        f'</g></g>'
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="">
  <defs>
    <clipPath id="r3Clip"><rect x="0" y="0" width="{w}" height="{h}" rx="3"/></clipPath>
  </defs>
  <g clip-path="url(#r3Clip)">
    {''.join(frames)}
    {center}
  </g>
</svg>
'''


# ---------------------------------------------------------------------------
# README.md Renderer — Same Clean 4x3 Mural + Snake + Ultra-Quiet In-Page Rooms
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
    rev = int(state.get("rev", 40))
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

<details align="center">
  <summary>{_pic(base_raw, "glyph-1", rev, "96")}</summary>
  <br/>
  <p align="center">
    {_pic(base_raw, "room-2", rev, "98%")}
  </p>
  <details align="center">
    <summary>{_pic(base_raw, "glyph-2", rev, "48")}</summary>
    <br/>
    <p align="center">
      {_pic(base_raw, "room-3", rev, "98%")}
    </p>
  </details>
</details>
'''


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--state", type=Path, default=Path("state.json"))
    parser.add_argument("--out-dir", type=Path, default=Path("dist"))
    parser.add_argument("--readme", type=Path, default=Path("README.md"))
    parser.add_argument("--action", type=str, default="")
    parser.add_argument("--activity", type=str, default="", help="Comma-separated 7 daily commit counts")
    parser.add_argument("--write-readme", action="store_true")
    args = parser.parse_args()

    state = json.loads(args.state.read_text(encoding="utf-8"))
    if state.get("palette") not in PALETTES:
        state["palette"] = "swiss"

    changed = False
    palette_changed = False

    if args.activity:
        try:
            vals = [max(0, int(v.strip())) for v in args.activity.split(",") if v.strip() != ""]
            if len(vals) == 7 and vals != state.get("activity"):
                state["activity"] = vals
                changed = True
        except ValueError:
            pass

    if args.action:
        act_changed, palette_changed = apply_action(state, args.action)
        changed = changed or act_changed
        if act_changed:
            args.state.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    elif changed:
        state["rev"] = int(state.get("rev", 40)) + 1
        args.state.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")

    tempo = tempo_multiplier(state.get("activity") or [])
    moon = lunar_phase_fraction()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    for mode in ("light", "dark"):
        for i in range(NUM_KINETIC_TILES):
            (args.out_dir / f"tile-{i}-{mode}.svg").write_text(
                render_kinetic_tile(state, i, mode, tempo, moon), encoding="utf-8"
            )
        (args.out_dir / f"tile-11-{mode}.svg").write_text(
            render_palette_tile(state, mode, tempo), encoding="utf-8"
        )
        (args.out_dir / f"glyph-1-{mode}.svg").write_text(
            render_trigger_glyph(state, mode, variant=1), encoding="utf-8"
        )
        (args.out_dir / f"glyph-2-{mode}.svg").write_text(
            render_trigger_glyph(state, mode, variant=2), encoding="utf-8"
        )
        (args.out_dir / f"room-2-{mode}.svg").write_text(
            render_room_two(state, mode, tempo, moon), encoding="utf-8"
        )
        (args.out_dir / f"room-3-{mode}.svg").write_text(
            render_room_three(state, mode, tempo), encoding="utf-8"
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
        f"Rendered palette={state['palette']} moon={moon:.3f} tempo={tempo:.2f} "
        f"rev={state['rev']} changed={changed} palette_changed={palette_changed}"
    )


if __name__ == "__main__":
    main()
