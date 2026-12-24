#!/usr/bin/env python3
"""
Zero-text, interactive sci-fi GitHub Profile generator for FeoEarth/FeoEarth.

Handles:
- Interactive actions from GitHub Issues:
    core:<solar|cyber|matrix|void>
    orbit:launch
    c4:<0..6>
    c4:reset
- Connect-4 minimax AI opponent
- Dynamic animated SVG generation (zero <text> elements):
    hero.svg, divider.svg, connect4.svg,
    btn-core-*.svg, btn-launch.svg, btn-drop-*.svg, btn-reset.svg,
    portal-trigger.svg, portal-wormhole.svg
- Cache-busted zero-text README.md generation
"""

from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path
from typing import Any

REPO = "FeoEarth/FeoEarth"
ROWS = 6
COLS = 7
MAX_SATELLITES = 24

THEMES: dict[str, dict[str, str]] = {
    "cyber": {
        "bg0": "#050712",
        "bg1": "#0b1126",
        "bg2": "#130b24",
        "rim": "#1f2e52",
        "primary": "#00f0ff",
        "secondary": "#ff2a85",
        "tertiary": "#8b5cf6",
        "planet0": "#7cf7ff",
        "planet1": "#0ea5e9",
        "planet2": "#4338ca",
        "planet3": "#1e1b4b",
        "ring1": "#00f0ff",
        "ring2": "#ff2a85",
        "grid": "#00f0ff",
        "p1": "#00f0ff",
        "p1_hi": "#c8fbff",
        "p1_dark": "#0284c7",
        "p2": "#ff2a85",
        "p2_hi": "#ffc4dd",
        "p2_dark": "#9d174d",
        "snake_light": "#0284c7",
        "snake_dark": "#00f0ff",
        "dots_light": "#ebedf0,#bae6fd,#38bdf8,#0284c7,#0369a1",
        "dots_dark": "#161b22,#0c2d48,#0e5a8a,#00a8e8,#00f0ff",
    },
    "solar": {
        "bg0": "#0c0608",
        "bg1": "#1c0b0e",
        "bg2": "#140914",
        "rim": "#4a1f1d",
        "primary": "#ff7849",
        "secondary": "#ffd166",
        "tertiary": "#ff3d5a",
        "planet0": "#ffe0b2",
        "planet1": "#ff6b35",
        "planet2": "#c81d25",
        "planet3": "#4a0e17",
        "ring1": "#ff9e64",
        "ring2": "#ffd166",
        "grid": "#ff6b35",
        "p1": "#ff7849",
        "p1_hi": "#ffe4d6",
        "p1_dark": "#b91c1c",
        "p2": "#ffd166",
        "p2_hi": "#fff8db",
        "p2_dark": "#b45309",
        "snake_light": "#ea580c",
        "snake_dark": "#ff7849",
        "dots_light": "#ebedf0,#fed7aa,#fb923c,#ea580c,#9a3412",
        "dots_dark": "#161b22,#431407,#9a3412,#ea580c,#ff7849",
    },
    "matrix": {
        "bg0": "#030b07",
        "bg1": "#071a11",
        "bg2": "#05141a",
        "rim": "#16402b",
        "primary": "#00ff88",
        "secondary": "#00e5ff",
        "tertiary": "#a3e635",
        "planet0": "#bbf7d0",
        "planet1": "#10b981",
        "planet2": "#047857",
        "planet3": "#052e16",
        "ring1": "#00ff88",
        "ring2": "#00e5ff",
        "grid": "#00ff88",
        "p1": "#00ff88",
        "p1_hi": "#d1fae5",
        "p1_dark": "#047857",
        "p2": "#00e5ff",
        "p2_hi": "#cffafe",
        "p2_dark": "#0369a1",
        "snake_light": "#16a34a",
        "snake_dark": "#00ff88",
        "dots_light": "#ebedf0,#9be9a8,#40c463,#30a14e,#216e39",
        "dots_dark": "#161b22,#0e4429,#006d32,#26a641,#39d353",
    },
    "void": {
        "bg0": "#070512",
        "bg1": "#150b29",
        "bg2": "#0c1026",
        "rim": "#3b2266",
        "primary": "#c084fc",
        "secondary": "#f59e0b",
        "tertiary": "#38bdf8",
        "planet0": "#f3e8ff",
        "planet1": "#a855f7",
        "planet2": "#581c87",
        "planet3": "#1e0b36",
        "ring1": "#c084fc",
        "ring2": "#f59e0b",
        "grid": "#a855f7",
        "p1": "#c084fc",
        "p1_hi": "#f3e8ff",
        "p1_dark": "#6b21a8",
        "p2": "#f59e0b",
        "p2_hi": "#fef3c7",
        "p2_dark": "#b45309",
        "snake_light": "#9333ea",
        "snake_dark": "#c084fc",
        "dots_light": "#ebedf0,#e9d5ff,#c084fc,#9333ea,#6b21a8",
        "dots_dark": "#161b22,#2e1065,#581c87,#9333ea,#c084fc",
    },
}

THEME_ORDER = ["cyber", "solar", "matrix", "void"]


# ---------------------------------------------------------------------------
# Connect-4 Game Logic + Minimax AI
# ---------------------------------------------------------------------------

def empty_board() -> list[list[int]]:
    return [[0 for _ in range(COLS)] for _ in range(ROWS)]


def valid_cols(board: list[list[int]]) -> list[int]:
    return [c for c in range(COLS) if board[0][c] == 0]


def drop_piece(board: list[list[int]], col: int, player: int) -> int | None:
    if col < 0 or col >= COLS or board[0][col] != 0:
        return None
    for r in range(ROWS - 1, -1, -1):
        if board[r][col] == 0:
            board[r][col] = player
            return r
    return None


def find_winner(board: list[list[int]]) -> tuple[int, list[list[int]]]:
    directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
    for r in range(ROWS):
        for c in range(COLS):
            p = board[r][c]
            if p == 0:
                continue
            for dr, dc in directions:
                cells = [[r + i * dr, c + i * dc] for i in range(4)]
                if all(0 <= nr < ROWS and 0 <= nc < COLS and board[nr][nc] == p for nr, nc in cells):
                    return p, cells
    if not valid_cols(board):
        return 3, []
    return 0, []


def _score_window(win: list[int], ai: int, opp: int) -> int:
    ai_cnt = win.count(ai)
    opp_cnt = win.count(opp)
    emp_cnt = win.count(0)
    if ai_cnt == 4:
        return 1000
    if ai_cnt == 3 and emp_cnt == 1:
        return 12
    if ai_cnt == 2 and emp_cnt == 2:
        return 3
    if opp_cnt == 3 and emp_cnt == 1:
        return -15
    if opp_cnt == 2 and emp_cnt == 2:
        return -2
    return 0


def _evaluate(board: list[list[int]], ai: int = 2) -> int:
    opp = 1 if ai == 2 else 2
    score = 0
    center = [board[r][COLS // 2] for r in range(ROWS)]
    score += center.count(ai) * 4

    for r in range(ROWS):
        for c in range(COLS - 3):
            score += _score_window([board[r][c + i] for i in range(4)], ai, opp)
    for c in range(COLS):
        for r in range(ROWS - 3):
            score += _score_window([board[r + i][c] for i in range(4)], ai, opp)
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            score += _score_window([board[r + i][c + i] for i in range(4)], ai, opp)
            score += _score_window([board[r + 3 - i][c + i] for i in range(4)], ai, opp)
    return score


def _minimax(board: list[list[int]], depth: int, alpha: int, beta: int, maximizing: bool) -> tuple[int | None, int]:
    winner, _ = find_winner(board)
    if winner == 2:
        return None, 100000 + depth
    if winner == 1:
        return None, -100000 - depth
    if winner == 3:
        return None, 0
    if depth == 0:
        return None, _evaluate(board, 2)

    cols = sorted(valid_cols(board), key=lambda c: abs(c - COLS // 2))
    best_col = cols[0]
    if maximizing:
        value = -10**9
        for col in cols:
            r = drop_piece(board, col, 2)
            assert r is not None
            _, score = _minimax(board, depth - 1, alpha, beta, False)
            board[r][col] = 0
            if score > value:
                value = score
                best_col = col
            alpha = max(alpha, value)
            if alpha >= beta:
                break
        return best_col, value
    else:
        value = 10**9
        for col in cols:
            r = drop_piece(board, col, 1)
            assert r is not None
            _, score = _minimax(board, depth - 1, alpha, beta, True)
            board[r][col] = 0
            if score < value:
                value = score
                best_col = col
            beta = min(beta, value)
            if alpha >= beta:
                break
        return best_col, value


def apply_action(state: dict[str, Any], raw_action: str) -> tuple[bool, bool]:
    """Apply an allowlisted interaction action. Returns (changed, theme_changed)."""
    action = raw_action.strip().lower()
    changed = False
    theme_changed = False

    if action.startswith("core:"):
        target = action.split(":", 1)[1].strip()
        if target in THEMES:
            if state["theme"] != target:
                state["theme"] = target
                theme_changed = True
            changed = True
    elif action == "orbit:launch":
        sats = int(state.get("satellites", 5))
        state["satellites"] = 1 if sats >= MAX_SATELLITES else sats + 1
        changed = True
    elif action == "c4:reset":
        state["board"] = empty_board()
        state["last_move"] = None
        state["winner"] = 0
        state["win_cells"] = []
        changed = True
    elif action.startswith("c4:"):
        arg = action.split(":", 1)[1].strip()
        if arg.isdigit():
            col = int(arg)
            if 0 <= col < COLS:
                # Auto-reset if game already finished so clicking a column starts a fresh match seamlessly
                if state.get("winner", 0) != 0:
                    state["board"] = empty_board()
                    state["winner"] = 0
                    state["win_cells"] = []
                    state["last_move"] = None
                board = state["board"]
                row = drop_piece(board, col, 1)
                if row is not None:
                    state["last_move"] = [row, col]
                    w, cells = find_winner(board)
                    state["winner"] = w
                    state["win_cells"] = cells
                    if w == 0:
                        ai_col, _ = _minimax(board, 4, -10**9, 10**9, True)
                        if ai_col is not None:
                            ai_row = drop_piece(board, ai_col, 2)
                            if ai_row is not None:
                                state["last_move"] = [ai_row, ai_col]
                                w2, cells2 = find_winner(board)
                                state["winner"] = w2
                                state["win_cells"] = cells2
                    changed = True

    if changed:
        state["rev"] = int(state.get("rev", 1)) + 1
    return changed, theme_changed


# ---------------------------------------------------------------------------
# SVG Helpers (ZERO <text> elements anywhere!)
# ---------------------------------------------------------------------------

def twinkle_star(cx: float, cy: float, r: float, color: str, peak: float, dur: float, begin: float) -> str:
    inner = r * 0.22
    pts = [
        (0, -r), (inner, -inner), (r, 0), (inner, inner),
        (0, r), (-inner, inner), (-r, 0), (-inner, -inner),
    ]
    d = "M " + " L ".join(f"{x:.2f} {y:.2f}" for x, y in pts) + " Z"
    low = max(0.12, peak * 0.2)
    return (
        f'<g transform="translate({cx:.1f} {cy:.1f})">'
        f'<path d="{d}" fill="{color}" opacity="{peak:.2f}">'
        f'<animate attributeName="opacity" values="{low:.2f};{peak:.2f};{low:.2f}" dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
        f'<animateTransform attributeName="transform" type="scale" values="0.68;1.15;0.68" dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
        f'</path></g>'
    )


def shooting_star(x1: float, y1: float, x2: float, y2: float, color: str, grad_id: str, dur: float, begin: float) -> str:
    dx, dy = x2 - x1, y2 - y1
    dist = math.hypot(dx, dy)
    tx, ty = -dx / dist * 110, -dy / dist * 110
    return (
        f'<defs><linearGradient id="{grad_id}" x1="{tx:.1f}" y1="{ty:.1f}" x2="0" y2="0" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0%" stop-color="{color}" stop-opacity="0"/>'
        f'<stop offset="100%" stop-color="{color}" stop-opacity="0.95"/>'
        f'</linearGradient></defs>'
        f'<g opacity="0">'
        f'<animate attributeName="opacity" values="0;0;0.95;0;0" keyTimes="0;0.76;0.79;0.87;1" dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/>'
        f'<animateTransform attributeName="transform" type="translate" '
        f'values="{x1:.1f} {y1:.1f};{x1:.1f} {y1:.1f};{x2:.1f} {y2:.1f};{x2:.1f} {y2:.1f}" '
        f'keyTimes="0;0.76;0.88;1" dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/>'
        f'<line x1="{tx:.1f}" y1="{ty:.1f}" x2="0" y2="0" stroke="url(#{grad_id})" stroke-width="2.2" stroke-linecap="round"/>'
        f'<circle cx="0" cy="0" r="2.6" fill="#ffffff"/>'
        f'<circle cx="0" cy="0" r="6" fill="{color}" opacity="0.45"/>'
        f'</g>'
    )


def orbit_satellite(
    cx: float, cy: float, rx: float, ry: float, angle_deg: float,
    color: str, size: float, dur: float, phase: float, front: bool, shape: str = "diamond"
) -> str:
    steps = 44
    coords = []
    ops = []
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    for i in range(steps + 1):
        t = (i / steps + phase) * 2 * math.pi
        lx = rx * math.cos(t)
        ly = ry * math.sin(t)
        gx = cx + lx * ca - ly * sa
        gy = cy + lx * sa + ly * ca
        coords.append(f"{gx:.1f} {gy:.1f}")
        is_front = math.sin(t) >= 0
        ops.append("1" if is_front == front else "0")

    if shape == "cube":
        s2 = size / 2
        body = (
            f'<g><animateTransform attributeName="transform" type="rotate" values="0;360" dur="7s" repeatCount="indefinite"/>'
            f'<rect x="{-s2:.1f}" y="{-s2:.1f}" width="{size:.1f}" height="{size:.1f}" rx="{size*0.28:.1f}" fill="{color}"/>'
            f'<rect x="{-s2*0.5:.1f}" y="{-s2*0.5:.1f}" width="{size*0.35:.1f}" height="{size*0.35:.1f}" rx="1" fill="#ffffff" opacity="0.55"/>'
            f'</g>'
        )
    elif shape == "orb":
        body = (
            f'<circle cx="0" cy="0" r="{size*0.52:.1f}" fill="{color}"/>'
            f'<circle cx="{-size*0.16:.1f}" cy="{-size*0.16:.1f}" r="{size*0.18:.1f}" fill="#ffffff" opacity="0.7"/>'
        )
    else:
        s = size * 0.65
        body = (
            f'<polygon points="0,{-s:.1f} {s*0.75:.1f},0 0,{s:.1f} {-s*0.75:.1f},0" fill="{color}"/>'
            f'<circle cx="0" cy="0" r="{size*0.2:.1f}" fill="#ffffff" opacity="0.85"/>'
        )

    return (
        f'<g opacity="{ops[0]}">'
        f'<animate attributeName="opacity" values="{";".join(ops)}" dur="{dur:.1f}s" repeatCount="indefinite" calcMode="discrete"/>'
        f'<animateTransform attributeName="transform" type="translate" values="{";".join(coords)}" dur="{dur:.1f}s" repeatCount="indefinite"/>'
        f'<circle cx="0" cy="0" r="{size*1.25:.1f}" fill="{color}" opacity="0.26"/>'
        f'{body}'
        f'</g>'
    )


# ---------------------------------------------------------------------------
# 1. Giant Sci-Fi Cosmic Planet Core Hero SVG (900 x 440)
# ---------------------------------------------------------------------------

def render_hero(state: dict[str, Any]) -> str:
    t = THEMES[state["theme"]]
    sats = max(1, min(MAX_SATELLITES, int(state.get("satellites", 5))))
    w, h = 900, 440
    cx, cy, pr = 450, 212, 86

    # Perspective wireframe grid near bottom horizon
    grid_lines = []
    hy = 328
    # Horizontal perspective lines
    for i, frac in enumerate([0.0, 0.14, 0.31, 0.52, 0.77, 1.0]):
        y = hy + frac * (h - hy - 14)
        op = 0.08 + frac * 0.18
        grid_lines.append(f'<line x1="20" y1="{y:.1f}" x2="{w-20}" y2="{y:.1f}" stroke="{t["grid"]}" stroke-width="1" opacity="{op:.2f}"/>')
    # Converging radial lines
    for i in range(-8, 9):
        x_top = cx + i * 34
        x_bot = cx + i * 112
        grid_lines.append(f'<line x1="{x_top:.1f}" y1="{hy}" x2="{x_bot:.1f}" y2="{h-10}" stroke="{t["grid"]}" stroke-width="1" opacity="0.14"/>')

    # Stars & dust
    stars = [
        (78, 66, 6.5, t["primary"], 0.92, 3.2, 0.1),
        (134, 174, 4.5, "#ffffff", 0.78, 4.1, 1.2),
        (188, 98, 8.0, t["secondary"], 0.90, 3.6, 0.5),
        (246, 266, 5.0, t["tertiary"], 0.80, 3.9, 1.8),
        (286, 58, 4.2, "#ffffff", 0.75, 2.8, 0.4),
        (618, 62, 7.2, t["primary"], 0.92, 3.4, 0.9),
        (668, 256, 5.2, t["secondary"], 0.82, 4.0, 1.6),
        (718, 114, 8.2, "#ffffff", 0.95, 3.1, 2.1),
        (784, 194, 4.8, t["tertiary"], 0.85, 3.7, 0.3),
        (828, 76, 6.0, t["primary"], 0.88, 4.3, 1.4),
        (96, 286, 5.2, t["secondary"], 0.72, 3.5, 2.3),
        (806, 286, 5.5, t["primary"], 0.75, 3.8, 0.7),
    ]
    stars_svg = "".join(twinkle_star(*s) for s in stars)

    dust_pts = [
        (54, 128, 1.4), (112, 42, 1.2), (164, 232, 1.5), (218, 148, 1.3),
        (268, 304, 1.2), (334, 44, 1.4), (566, 46, 1.3), (642, 144, 1.5),
        (694, 294, 1.2), (754, 62, 1.4), (846, 148, 1.6), (854, 246, 1.3),
        (388, 36, 1.1), (518, 38, 1.2), (312, 118, 1.3), (596, 122, 1.2),
    ]
    dust_svg = "".join(
        f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffffff" opacity="0.38"/>'
        for x, y, r in dust_pts
    )

    # Radar / Sonar Concentric Rings + Rotating Sweep behind planet
    radar_svg = (
        f'<g opacity="0.45">'
        f'<circle cx="{cx}" cy="{cy}" r="134" fill="none" stroke="{t["primary"]}" stroke-width="1" stroke-dasharray="4 8" opacity="0.45"/>'
        f'<circle cx="{cx}" cy="{cy}" r="176" fill="none" stroke="{t["primary"]}" stroke-width="1" stroke-dasharray="2 10" opacity="0.30">'
        f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="60s" repeatCount="indefinite"/>'
        f'</circle>'
        f'<circle cx="{cx}" cy="{cy}" r="110" fill="none" stroke="{t["primary"]}" stroke-width="1.5" opacity="0">'
        f'<animate attributeName="r" values="88;195" dur="4.2s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0.55;0" dur="4.2s" repeatCount="indefinite"/>'
        f'</circle>'
        f'<circle cx="{cx}" cy="{cy}" r="110" fill="none" stroke="{t["secondary"]}" stroke-width="1.2" opacity="0">'
        f'<animate attributeName="r" values="88;195" dur="4.2s" begin="2.1s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0.45;0" dur="4.2s" begin="2.1s" repeatCount="indefinite"/>'
        f'</circle>'
        # Sweeping radar wedge
        f'<g>'
        f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="9s" repeatCount="indefinite"/>'
        f'<path d="M {cx} {cy} L {cx} {cy-174} A 174 174 0 0 1 {cx+123} {cy-123} Z" fill="url(#radarSweep)" opacity="0.42"/>'
        f'<line x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy-174}" stroke="{t["primary"]}" stroke-width="1.4" opacity="0.65"/>'
        f'</g>'
        f'</g>'
    )

    # Dual Tilted Gyroscopic Rings (back halves & front halves)
    r1x, r1y, a1 = 178, 38, -16
    r2x, r2y, a2 = 148, 30, 22
    back_rings = (
        f'<g transform="rotate({a1} {cx} {cy})">'
        f'<path d="M {cx+r1x} {cy} A {r1x} {r1y} 0 0 0 {cx-r1x} {cy}" fill="none" stroke="{t["ring1"]}" stroke-width="6" stroke-linecap="round" opacity="0.34"/>'
        f'<path d="M {cx+r1x+14} {cy} A {r1x+14} {r1y+5} 0 0 0 {cx-r1x-14} {cy}" fill="none" stroke="{t["ring1"]}" stroke-width="1.6" stroke-dasharray="8 12" opacity="0.40"/>'
        f'</g>'
        f'<g transform="rotate({a2} {cx} {cy})">'
        f'<path d="M {cx+r2x} {cy} A {r2x} {r2y} 0 0 0 {cx-r2x} {cy}" fill="none" stroke="{t["ring2"]}" stroke-width="3.5" stroke-linecap="round" opacity="0.32"/>'
        f'</g>'
    )
    front_rings = (
        f'<g transform="rotate({a1} {cx} {cy})">'
        f'<path d="M {cx+r1x} {cy} A {r1x} {r1y} 0 0 1 {cx-r1x} {cy}" fill="none" stroke="url(#ringGlow1)" stroke-width="6.5" stroke-linecap="round" opacity="0.88"/>'
        f'<path d="M {cx+r1x+14} {cy} A {r1x+14} {r1y+5} 0 0 1 {cx-r1x-14} {cy}" fill="none" stroke="{t["ring1"]}" stroke-width="1.8" stroke-dasharray="8 12" opacity="0.72"/>'
        f'</g>'
        f'<g transform="rotate({a2} {cx} {cy})">'
        f'<path d="M {cx+r2x} {cy} A {r2x} {r2y} 0 0 1 {cx-r2x} {cy}" fill="none" stroke="url(#ringGlow2)" stroke-width="4" stroke-linecap="round" opacity="0.82"/>'
        f'</g>'
    )

    # Dynamic visitor-launched satellites across 3 nested orbital tracks
    orbit_tracks = [
        (222, 54, -14, 13.0, t["primary"], 13, "cube"),
        (194, 44, 22, 10.5, t["secondary"], 11, "diamond"),
        (252, 66, -5, 16.5, t["tertiary"], 12, "orb"),
    ]
    per_track_counts = [0] * len(orbit_tracks)
    for i in range(sats):
        per_track_counts[i % len(orbit_tracks)] += 1
    per_track_seen = [0] * len(orbit_tracks)
    sat_backs, sat_fronts = [], []
    for i in range(sats):
        ti = i % len(orbit_tracks)
        rx, ry, ang, dur, col, sz, shp = orbit_tracks[ti]
        slot = per_track_seen[ti]
        per_track_seen[ti] += 1
        total_on_track = max(1, per_track_counts[ti])
        phase = (slot / total_on_track + ti * 0.21) % 1.0
        ring_idx = slot // 6
        rx_i = rx + ring_idx * 16
        ry_i = ry + ring_idx * 5
        sat_backs.append(orbit_satellite(cx, cy, rx_i, ry_i, ang, col, sz, dur + ring_idx * 1.6, phase, front=False, shape=shp))
        sat_fronts.append(orbit_satellite(cx, cy, rx_i, ry_i, ang, col, sz, dur + ring_idx * 1.6, phase, front=True, shape=shp))

    # Planet surface details (holographic latitude grid + drifting plasma ribbons + specular glow)
    planet_surface = (
        f'<g clip-path="url(#planetClip)">'
        # Drifting atmospheric energy bands
        f'<g opacity="0.24">'
        f'<animateTransform attributeName="transform" type="translate" values="-46 0;46 0;-46 0" dur="16s" repeatCount="indefinite"/>'
        f'<rect x="{cx-108}" y="{cy-52}" width="92" height="14" rx="7" fill="#ffffff"/>'
        f'<rect x="{cx+12}" y="{cy-34}" width="76" height="11" rx="5.5" fill="{t["primary"]}"/>'
        f'<rect x="{cx-86}" y="{cy+16}" width="112" height="12" rx="6" fill="{t["secondary"]}"/>'
        f'<rect x="{cx-20}" y="{cy+44}" width="84" height="10" rx="5" fill="#ffffff"/>'
        f'</g>'
        # Subtle latitude wireframe arcs
        f'<ellipse cx="{cx}" cy="{cy-36}" rx="78" ry="12" fill="none" stroke="#ffffff" stroke-width="0.9" opacity="0.18"/>'
        f'<ellipse cx="{cx}" cy="{cy}" rx="86" ry="16" fill="none" stroke="#ffffff" stroke-width="1.1" opacity="0.22"/>'
        f'<ellipse cx="{cx}" cy="{cy+36}" rx="78" ry="12" fill="none" stroke="#ffffff" stroke-width="0.9" opacity="0.18"/>'
        # Terminator shadow crescent
        f'<path d="M {cx+18} {cy-90} A {pr} {pr} 0 0 1 {cx-70} {cy+58} A {pr+18} {pr+18} 0 0 0 {cx+18} {cy-90} Z" fill="#04050e" opacity="0.46"/>'
        # Rim light along upper-left edge
        f'<ellipse cx="{cx-34}" cy="{cy-40}" rx="26" ry="13" transform="rotate(-34 {cx-34} {cy-40})" fill="#ffffff" opacity="0.28"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{pr-1}" fill="none" stroke="{t["primary"]}" stroke-width="2" opacity="0.45"/>'
        f'</g>'
    )

    # Side minimalist animated HUD audio/telemetry bars (purely visual, ZERO text!)
    left_bars = []
    right_bars = []
    heights_l = [18, 34, 24, 46, 28, 38, 16]
    heights_r = [22, 40, 26, 48, 30, 36, 20]
    for i, bh in enumerate(heights_l):
        bx = 44 + i * 12
        bmin = max(8, bh // 3)
        dur = 1.6 + (i % 4) * 0.35
        col = t["primary"] if i % 2 == 0 else t["secondary"]
        left_bars.append(
            f'<rect x="{bx}" y="{390-bh}" width="5" height="{bh}" rx="2.5" fill="{col}" opacity="0.72">'
            f'<animate attributeName="height" values="{bmin};{bh};{bmin}" dur="{dur:.2f}s" begin="{i*0.18:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{390-bmin};{390-bh};{390-bmin}" dur="{dur:.2f}s" begin="{i*0.18:.2f}s" repeatCount="indefinite"/>'
            f'</rect>'
        )
    for i, bh in enumerate(heights_r):
        bx = w - 44 - (len(heights_r) - i) * 12 + 7
        bmin = max(8, bh // 3)
        dur = 1.5 + ((i + 2) % 4) * 0.38
        col = t["secondary"] if i % 2 == 0 else t["primary"]
        right_bars.append(
            f'<rect x="{bx}" y="{390-bh}" width="5" height="{bh}" rx="2.5" fill="{col}" opacity="0.72">'
            f'<animate attributeName="height" values="{bmin};{bh};{bmin}" dur="{dur:.2f}s" begin="{i*0.21:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{390-bmin};{390-bh};{390-bmin}" dur="{dur:.2f}s" begin="{i*0.21:.2f}s" repeatCount="indefinite"/>'
            f'</rect>'
        )

    # Top-left & top-right satellite-count visual pips (shows real count visually with zero numbers!)
    pip_svg = []
    for i in range(MAX_SATELLITES):
        px = 46 + (i % 12) * 12
        py = 36 + (i // 12) * 12
        active = i < sats
        col = t["primary"] if active else t["rim"]
        op = "0.95" if active else "0.35"
        pip_svg.append(f'<rect x="{px}" y="{py}" width="6" height="6" rx="1.8" fill="{col}" opacity="{op}"/>')

    # Futuristic corner HUD brackets (zero text)
    brackets = (
        f'<g fill="none" stroke="{t["primary"]}" stroke-width="2" stroke-linecap="round" opacity="0.65">'
        f'<path d="M 22 48 L 22 22 L 48 22"/>'
        f'<path d="M {w-48} 22 L {w-22} 22 L {w-22} 48"/>'
        f'<path d="M 22 {h-48} L 22 {h-22} L 48 {h-22}"/>'
        f'<path d="M {w-48} {h-22} L {w-22} {h-22} L {w-22} {h-48}"/>'
        f'</g>'
    )

    # Distant mini planet on upper right
    mini_planet = (
        f'<g transform="translate(768 128)">'
        f'<animateTransform attributeName="transform" type="translate" additive="sum" values="0 0;0 -7;0 0" dur="7.5s" repeatCount="indefinite"/>'
        f'<ellipse cx="0" cy="0" rx="34" ry="8" fill="none" stroke="{t["secondary"]}" stroke-width="1.8" opacity="0.55" transform="rotate(-18)"/>'
        f'<circle cx="0" cy="0" r="16" fill="url(#miniPlanetGrad)"/>'
        f'<circle cx="-5" cy="-5" r="4" fill="#ffffff" opacity="0.35"/>'
        f'</g>'
    )

    # Vertical scanning light beam slowly crossing the viewport
    scan_beam = (
        f'<rect x="-120" y="0" width="120" height="{h}" fill="url(#scanGrad)" opacity="0.16">'
        f'<animate attributeName="x" values="-140;{w+140}" dur="9.5s" repeatCount="indefinite"/>'
        f'</rect>'
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="">
  <defs>
    <clipPath id="frameClip">
      <rect x="2" y="2" width="{w-4}" height="{h-4}" rx="22"/>
    </clipPath>
    <clipPath id="planetClip">
      <circle cx="{cx}" cy="{cy}" r="{pr}"/>
    </clipPath>
    <linearGradient id="spaceBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['bg0']}"/>
      <stop offset="52%" stop-color="{t['bg1']}"/>
      <stop offset="100%" stop-color="{t['bg2']}"/>
    </linearGradient>
    <radialGradient id="nebulaLeft" cx="22%" cy="32%" r="42%">
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="0.22"/>
      <stop offset="60%" stop-color="{t['tertiary']}" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="{t['bg0']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="nebulaRight" cx="80%" cy="68%" r="44%">
      <stop offset="0%" stop-color="{t['secondary']}" stop-opacity="0.22"/>
      <stop offset="55%" stop-color="{t['tertiary']}" stop-opacity="0.07"/>
      <stop offset="100%" stop-color="{t['bg0']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="coreHalo" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="0.42"/>
      <stop offset="48%" stop-color="{t['secondary']}" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="{t['primary']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="planetGrad" cx="32%" cy="28%" r="74%">
      <stop offset="0%" stop-color="{t['planet0']}"/>
      <stop offset="38%" stop-color="{t['planet1']}"/>
      <stop offset="78%" stop-color="{t['planet2']}"/>
      <stop offset="100%" stop-color="{t['planet3']}"/>
    </radialGradient>
    <radialGradient id="miniPlanetGrad" cx="30%" cy="30%" r="70%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="35%" stop-color="{t['secondary']}"/>
      <stop offset="100%" stop-color="{t['bg2']}"/>
    </radialGradient>
    <linearGradient id="radarSweep" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="{t['primary']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="ringGlow1" x1="{cx-r1x}" y1="0" x2="{cx+r1x}" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['ring1']}" stop-opacity="0.5"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="{t['ring1']}" stop-opacity="0.5"/>
    </linearGradient>
    <linearGradient id="ringGlow2" x1="{cx-r2x}" y1="0" x2="{cx+r2x}" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['ring2']}" stop-opacity="0.45"/>
      <stop offset="50%" stop-color="{t['secondary']}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{t['ring2']}" stop-opacity="0.45"/>
    </linearGradient>
    <linearGradient id="scanGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t['primary']}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{t['primary']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="horizonFade" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="{t['bg0']}" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <g clip-path="url(#frameClip)">
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#spaceBg)"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#nebulaLeft)"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#nebulaRight)"/>
    <rect x="0" y="{hy}" width="{w}" height="{h-hy}" fill="url(#horizonFade)"/>
    {''.join(grid_lines)}
    {dust_svg}
    {stars_svg}
    {shooting_star(120, 38, 370, 148, t['primary'], 'sh1', 8.0, 0.4)}
    {shooting_star(560, 28, 830, 142, t['secondary'], 'sh2', 10.5, 4.1)}
    {mini_planet}
    {radar_svg}

    <!-- Floating Planet Assembly -->
    <g>
      <animateTransform attributeName="transform" type="translate" values="0 0;0 -9;0 0" dur="6.4s" repeatCount="indefinite" calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1" keyTimes="0;0.5;1"/>
      <circle cx="{cx}" cy="{cy}" r="158" fill="url(#coreHalo)"/>
      {''.join(sat_backs)}
      {back_rings}
      <circle cx="{cx}" cy="{cy}" r="{pr}" fill="url(#planetGrad)"/>
      {planet_surface}
      {front_rings}
      {''.join(sat_fronts)}
    </g>

    {scan_beam}
    {''.join(left_bars)}
    {''.join(right_bars)}
    {''.join(pip_svg)}
    {brackets}
  </g>

  <rect x="2" y="2" width="{w-4}" height="{h-4}" rx="22" fill="none" stroke="{t['rim']}" stroke-width="2"/>
  <rect x="3" y="3" width="{w-6}" height="{h-6}" rx="21" fill="none" stroke="{t['primary']}" stroke-width="0.9" opacity="0.35"/>
</svg>
'''


# ---------------------------------------------------------------------------
# 2. Interactive Energy Core Dock Buttons (Zero text!)
# ---------------------------------------------------------------------------

def render_core_button(name: str, active: bool) -> str:
    t = THEMES[name]
    w, h = 84, 56
    cx, cy = w // 2, h // 2
    border_col = t["primary"] if active else t["rim"]
    border_w = "2.4" if active else "1.4"
    ring_anim = (
        f'<circle cx="{cx}" cy="{cy}" r="20" fill="none" stroke="{t["primary"]}" stroke-width="1.6" stroke-dasharray="6 6" opacity="0.9">'
        f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="8s" repeatCount="indefinite"/>'
        f'</circle>'
        f'<circle cx="{cx}" cy="{cy}" r="24" fill="none" stroke="{t["secondary"]}" stroke-width="1" opacity="0.45">'
        f'<animate attributeName="r" values="20;26;20" dur="2.4s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0.65;0.1;0.65" dur="2.4s" repeatCount="indefinite"/>'
        f'</circle>'
    ) if active else ""

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="">
  <defs>
    <radialGradient id="orb_{name}" cx="35%" cy="30%" r="70%">
      <stop offset="0%" stop-color="{t['planet0']}"/>
      <stop offset="45%" stop-color="{t['primary']}"/>
      <stop offset="100%" stop-color="{t['secondary']}"/>
    </radialGradient>
    <radialGradient id="aura_{name}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="0.5"/>
      <stop offset="100%" stop-color="{t['primary']}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect x="2" y="2" width="{w-4}" height="{h-4}" rx="14" fill="{t['bg1']}" stroke="{border_col}" stroke-width="{border_w}"/>
  <circle cx="{cx}" cy="{cy}" r="22" fill="url(#aura_{name})"/>
  {ring_anim}
  <ellipse cx="{cx}" cy="{cy}" rx="22" ry="6" fill="none" stroke="{t['secondary']}" stroke-width="1.6" opacity="0.72" transform="rotate(-16 {cx} {cy})"/>
  <circle cx="{cx}" cy="{cy}" r="12.5" fill="url(#orb_{name})"/>
  <circle cx="{cx-4}" cy="{cy-4}" r="3.2" fill="#ffffff" opacity="0.6"/>
</svg>
'''


def render_launch_button(state: dict[str, Any]) -> str:
    t = THEMES[state["theme"]]
    w, h = 104, 56
    cx, cy = w // 2, h // 2
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="">
  <defs>
    <radialGradient id="launchAura" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="0.42"/>
      <stop offset="100%" stop-color="{t['primary']}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect x="2" y="2" width="{w-4}" height="{h-4}" rx="14" fill="{t['bg1']}" stroke="{t['primary']}" stroke-width="1.8"/>
  <circle cx="{cx}" cy="{cy}" r="24" fill="url(#launchAura)"/>
  <ellipse cx="{cx}" cy="{cy}" rx="34" ry="12" fill="none" stroke="{t['primary']}" stroke-width="1.3" stroke-dasharray="4 5" opacity="0.6" transform="rotate(-12 {cx} {cy})"/>
  <!-- Pulsing 4-point star + plus badge -->
  <g transform="translate({cx-6} {cy})">
    <path d="M 0 -13 L 3.4 -3.4 L 13 0 L 3.4 3.4 L 0 13 L -3.4 3.4 L -13 0 L -3.4 -3.4 Z" fill="{t['primary']}">
      <animateTransform attributeName="transform" type="scale" values="0.88;1.12;0.88" dur="2.2s" repeatCount="indefinite"/>
    </path>
    <circle cx="0" cy="0" r="3" fill="#ffffff"/>
  </g>
  <g transform="translate({cx+18} {cy-8})" stroke="{t['secondary']}" stroke-width="2.4" stroke-linecap="round">
    <line x1="-5" y1="0" x2="5" y2="0"/>
    <line x1="0" y1="-5" x2="0" y2="5"/>
  </g>
</svg>
'''


# ---------------------------------------------------------------------------
# 3. Animated Neon Energy Divider (900 x 18)
# ---------------------------------------------------------------------------

def render_divider(state: dict[str, Any]) -> str:
    t = THEMES[state["theme"]]
    w, h = 900, 18
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="">
  <defs>
    <linearGradient id="divLine" x1="30" y1="0" x2="870" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="0"/>
      <stop offset="25%" stop-color="{t['primary']}" stop-opacity="0.55"/>
      <stop offset="50%" stop-color="{t['secondary']}" stop-opacity="0.9"/>
      <stop offset="75%" stop-color="{t['primary']}" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="{t['primary']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="divPulse" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="{t['primary']}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="divClip">
      <rect x="40" y="0" width="820" height="{h}"/>
    </clipPath>
  </defs>
  <line x1="30" y1="9" x2="870" y2="9" stroke="url(#divLine)" stroke-width="1.6"/>
  <g clip-path="url(#divClip)">
    <rect x="-120" y="7.5" width="120" height="3" rx="1.5" fill="url(#divPulse)">
      <animate attributeName="x" values="-120;920" dur="4.2s" repeatCount="indefinite"/>
    </rect>
  </g>
  <polygon points="450,3 456,9 450,15 444,9" fill="{t['secondary']}"/>
  <circle cx="450" cy="9" r="2" fill="#ffffff"/>
</svg>
'''


# ---------------------------------------------------------------------------
# 4. Interactive Holographic Neon Connect-4 Board (880 x 360) + Drop Buttons
# ---------------------------------------------------------------------------

def render_connect4(state: dict[str, Any]) -> str:
    t = THEMES[state["theme"]]
    board = state["board"]
    last_move = state.get("last_move")
    winner = int(state.get("winner", 0))
    win_cells = [tuple(p) for p in state.get("win_cells", [])]

    w, h = 880, 360
    pad_x = 148
    pad_y = 26
    cell_w = (w - 2 * pad_x) / COLS  # 83.43 -> aligns with 7 x 79px buttons + gaps
    cell_h = (h - 2 * pad_y) / ROWS  # 51.33
    orb_r = 18.5

    cells_svg = []
    # Vertical guide rails for the 7 columns
    for c in range(COLS):
        cx = pad_x + (c + 0.5) * cell_w
        cells_svg.append(
            f'<rect x="{cx-28:.1f}" y="{pad_y-6}" width="56" height="{h-2*pad_y+12}" rx="12" '
            f'fill="{t["bg0"]}" opacity="0.32" stroke="{t["rim"]}" stroke-width="1"/>'
        )

    for r in range(ROWS):
        for c in range(COLS):
            cx = pad_x + (c + 0.5) * cell_w
            cy = pad_y + (r + 0.5) * cell_h
            val = board[r][c]
            # Socket ring
            cells_svg.append(
                f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{orb_r+2.2:.1f}" fill="#050712" stroke="{t["rim"]}" stroke-width="1.3"/>'
            )
            if val in (1, 2):
                grad = "orbP1" if val == 1 else "orbP2"
                glow = t["p1"] if val == 1 else t["p2"]
                is_win = (r, c) in win_cells
                is_last = last_move is not None and last_move[0] == r and last_move[1] == c
                cells_svg.append(
                    f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{orb_r+7:.1f}" fill="{glow}" opacity="0.22"/>'
                )
                if is_last and winner == 0:
                    cells_svg.append(
                        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{orb_r+2:.1f}" fill="none" stroke="{glow}" stroke-width="2" opacity="0.9">'
                        f'<animate attributeName="r" values="{orb_r+1:.1f};{orb_r+13:.1f}" dur="1.8s" repeatCount="indefinite"/>'
                        f'<animate attributeName="opacity" values="0.85;0" dur="1.8s" repeatCount="indefinite"/>'
                        f'</circle>'
                    )
                if is_win:
                    cells_svg.append(
                        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{orb_r+5:.1f}" fill="none" stroke="#ffffff" stroke-width="2.6">'
                        f'<animate attributeName="opacity" values="1;0.25;1" dur="0.9s" repeatCount="indefinite"/>'
                        f'</circle>'
                    )
                cells_svg.append(
                    f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{orb_r:.1f}" fill="url(#{grad})"/>'
                    f'<circle cx="{cx-5.5:.1f}" cy="{cy-5.5:.1f}" r="4.5" fill="#ffffff" opacity="0.65"/>'
                )
            else:
                # Subtle empty recessed dot
                cells_svg.append(
                    f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3.2" fill="{t["rim"]}" opacity="0.45"/>'
                )

    # Winning laser beam across the 4 connected cells
    win_beam = ""
    if len(win_cells) >= 4:
        r0, c0 = win_cells[0]
        r3, c3 = win_cells[-1]
        x0, y0 = pad_x + (c0 + 0.5) * cell_w, pad_y + (r0 + 0.5) * cell_h
        x3, y3 = pad_x + (c3 + 0.5) * cell_w, pad_y + (r3 + 0.5) * cell_h
        beam_col = t["p1"] if winner == 1 else t["p2"]
        win_beam = (
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x3:.1f}" y2="{y3:.1f}" stroke="{beam_col}" stroke-width="10" stroke-linecap="round" opacity="0.35"/>'
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x3:.1f}" y2="{y3:.1f}" stroke="#ffffff" stroke-width="3.2" stroke-linecap="round" opacity="0.95">'
            f'<animate attributeName="opacity" values="1;0.4;1" dur="0.9s" repeatCount="indefinite"/>'
            f'</line>'
        )

    # Left/Right glowing team emblem orbs (pure visual legend — player on left, AI on right, ZERO text)
    side_orbs = (
        f'<g transform="translate(64 {h//2})">'
        f'<circle cx="0" cy="0" r="28" fill="{t["p1"]}" opacity="0.16"/>'
        f'<circle cx="0" cy="0" r="22" fill="none" stroke="{t["p1"]}" stroke-width="1.4" stroke-dasharray="5 5" opacity="0.65">'
        f'<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="12s" repeatCount="indefinite"/>'
        f'</circle>'
        f'<circle cx="0" cy="0" r="13" fill="url(#orbP1)"/>'
        f'<circle cx="-4" cy="-4" r="3.4" fill="#ffffff" opacity="0.7"/>'
        f'</g>'
        f'<g transform="translate({w-64} {h//2})">'
        f'<circle cx="0" cy="0" r="28" fill="{t["p2"]}" opacity="0.16"/>'
        f'<circle cx="0" cy="0" r="22" fill="none" stroke="{t["p2"]}" stroke-width="1.4" stroke-dasharray="5 5" opacity="0.65">'
        f'<animateTransform attributeName="transform" type="rotate" from="360" to="0" dur="12s" repeatCount="indefinite"/>'
        f'</circle>'
        f'<circle cx="0" cy="0" r="13" fill="url(#orbP2)"/>'
        f'<circle cx="-4" cy="-4" r="3.4" fill="#ffffff" opacity="0.7"/>'
        f'</g>'
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="">
  <defs>
    <linearGradient id="c4Bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['bg0']}"/>
      <stop offset="50%" stop-color="{t['bg1']}"/>
      <stop offset="100%" stop-color="{t['bg2']}"/>
    </linearGradient>
    <radialGradient id="orbP1" cx="32%" cy="28%" r="72%">
      <stop offset="0%" stop-color="{t['p1_hi']}"/>
      <stop offset="42%" stop-color="{t['p1']}"/>
      <stop offset="100%" stop-color="{t['p1_dark']}"/>
    </radialGradient>
    <radialGradient id="orbP2" cx="32%" cy="28%" r="72%">
      <stop offset="0%" stop-color="{t['p2_hi']}"/>
      <stop offset="42%" stop-color="{t['p2']}"/>
      <stop offset="100%" stop-color="{t['p2_dark']}"/>
    </radialGradient>
  </defs>

  <rect x="2" y="2" width="{w-4}" height="{h-4}" rx="20" fill="url(#c4Bg)" stroke="{t['rim']}" stroke-width="2"/>
  <rect x="3" y="3" width="{w-6}" height="{h-6}" rx="19" fill="none" stroke="{t['primary']}" stroke-width="0.9" opacity="0.32"/>

  {side_orbs}
  {''.join(cells_svg)}
  {win_beam}

  <!-- Corner brackets -->
  <g fill="none" stroke="{t['primary']}" stroke-width="1.8" stroke-linecap="round" opacity="0.55">
    <path d="M 18 40 L 18 18 L 40 18"/>
    <path d="M {w-40} 18 L {w-18} 18 L {w-18} 40"/>
    <path d="M 18 {h-40} L 18 {h-18} L 40 {h-18}"/>
    <path d="M {w-40} {h-18} L {w-18} {h-18} L {w-18} {h-40}"/>
  </g>
</svg>
'''


def render_drop_button(state: dict[str, Any], col: int) -> str:
    t = THEMES[state["theme"]]
    playable = state["board"][0][col] == 0 or int(state.get("winner", 0)) != 0
    w, h = 78, 42
    cx, cy = w // 2, h // 2
    col_stroke = t["p1"] if playable else t["rim"]
    op = "0.95" if playable else "0.28"
    anim = (
        f'<animateTransform attributeName="transform" type="translate" values="0 -2;0 3;0 -2" '
        f'dur="1.8s" begin="-{col*0.18:.2f}s" repeatCount="indefinite"/>'
    ) if playable else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="">
  <rect x="2" y="2" width="{w-4}" height="{h-4}" rx="12" fill="{t['bg1']}" stroke="{col_stroke}" stroke-width="1.6" opacity="{op}"/>
  <g opacity="{op}">
    {anim}
    <path d="M {cx-11} {cy-6} L {cx} {cy+4} L {cx+11} {cy-6}" fill="none" stroke="{col_stroke}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M {cx-6.5} {cy-1} L {cx} {cy+5.5} L {cx+6.5} {cy-1}" fill="none" stroke="#ffffff" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" opacity="0.72"/>
  </g>
</svg>
'''


def render_reset_button(state: dict[str, Any]) -> str:
    t = THEMES[state["theme"]]
    finished = int(state.get("winner", 0)) != 0
    w, h = 112, 40
    cx, cy = w // 2, h // 2
    stroke = t["secondary"] if finished else t["primary"]
    pulse = (
        f'<rect x="2" y="2" width="{w-4}" height="{h-4}" rx="12" fill="none" stroke="{stroke}" stroke-width="2.2">'
        f'<animate attributeName="opacity" values="1;0.25;1" dur="1.3s" repeatCount="indefinite"/>'
        f'</rect>'
    ) if finished else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="">
  <rect x="2" y="2" width="{w-4}" height="{h-4}" rx="12" fill="{t['bg1']}" stroke="{stroke}" stroke-width="1.5"/>
  {pulse}
  <line x1="16" y1="{cy}" x2="{cx-20}" y2="{cy}" stroke="{stroke}" stroke-width="1.2" opacity="0.4"/>
  <line x1="{cx+20}" y1="{cy}" x2="{w-16}" y2="{cy}" stroke="{stroke}" stroke-width="1.2" opacity="0.4"/>
  <g transform="translate({cx} {cy})" fill="none" stroke="{stroke}" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round">
    <path d="M 9 -3 A 9.5 9.5 0 1 0 8.5 5"/>
    <polyline points="5,-7 10,-3 5.5,1"/>
  </g>
</svg>
'''


# ---------------------------------------------------------------------------
# 5. Instant In-Page Clickable Portal (<details><summary>) + Wormhole Scene
# ---------------------------------------------------------------------------

def render_portal_trigger(state: dict[str, Any]) -> str:
    t = THEMES[state["theme"]]
    w, h = 860, 56
    cx, cy = w // 2, h // 2
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="">
  <defs>
    <linearGradient id="ptBg" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['bg0']}"/>
      <stop offset="50%" stop-color="{t['bg1']}"/>
      <stop offset="100%" stop-color="{t['bg0']}"/>
    </linearGradient>
    <linearGradient id="ptLine" x1="40" y1="0" x2="820" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="0"/>
      <stop offset="30%" stop-color="{t['primary']}" stop-opacity="0.7"/>
      <stop offset="50%" stop-color="{t['secondary']}" stop-opacity="1"/>
      <stop offset="70%" stop-color="{t['primary']}" stop-opacity="0.7"/>
      <stop offset="100%" stop-color="{t['primary']}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect x="2" y="2" width="{w-4}" height="{h-4}" rx="16" fill="url(#ptBg)" stroke="{t['rim']}" stroke-width="1.5"/>
  <line x1="40" y1="{cy}" x2="{cx-56}" y2="{cy}" stroke="url(#ptLine)" stroke-width="1.5"/>
  <line x1="{cx+56}" y1="{cy}" x2="{w-40}" y2="{cy}" stroke="url(#ptLine)" stroke-width="1.5"/>

  <!-- Central spinning vortex emblem -->
  <g transform="translate({cx} {cy})">
    <circle cx="0" cy="0" r="20" fill="none" stroke="{t['primary']}" stroke-width="1.6" stroke-dasharray="7 5">
      <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="7s" repeatCount="indefinite"/>
    </circle>
    <circle cx="0" cy="0" r="13" fill="none" stroke="{t['secondary']}" stroke-width="1.8" stroke-dasharray="5 5">
      <animateTransform attributeName="transform" type="rotate" from="360" to="0" dur="5s" repeatCount="indefinite"/>
    </circle>
    <circle cx="0" cy="0" r="5.5" fill="{t['primary']}">
      <animate attributeName="r" values="4.5;7;4.5" dur="2s" repeatCount="indefinite"/>
    </circle>
    <circle cx="0" cy="0" r="2.2" fill="#ffffff"/>
  </g>

  <!-- Subtle beckoning chevrons flanking center -->
  <g fill="none" stroke="{t['primary']}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" opacity="0.75">
    <path d="M {cx-42} {cy-5} L {cx-36} {cy} L {cx-42} {cy+5}">
      <animate attributeName="opacity" values="0.2;0.95;0.2" dur="1.8s" repeatCount="indefinite"/>
    </path>
    <path d="M {cx+42} {cy-5} L {cx+36} {cy} L {cx+42} {cy+5}">
      <animate attributeName="opacity" values="0.2;0.95;0.2" dur="1.8s" repeatCount="indefinite"/>
    </path>
  </g>
</svg>
'''


def render_portal_wormhole(state: dict[str, Any]) -> str:
    t = THEMES[state["theme"]]
    w, h = 900, 340
    cx, cy = w // 2, h // 2

    # Infinite expanding warp rings (negative begin so already in full motion at t=0!)
    rings = []
    for i in range(9):
        begin = -(i * 0.45)
        col = t["primary"] if i % 2 == 0 else t["secondary"]
        rings.append(
            f'<ellipse cx="{cx}" cy="{cy}" rx="20" ry="12" fill="none" stroke="{col}" stroke-width="2.2" opacity="0">'
            f'<animate attributeName="rx" values="18;480" dur="4.05s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="ry" values="10;220" dur="4.05s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.82;0" keyTimes="0;0.35;1" dur="4.05s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'</ellipse>'
        )

    # Hyperspace star streaks radiating out from center (negative begin for instant warp field!)
    streaks = []
    for i in range(32):
        ang = (i / 32) * 2 * math.pi + 0.08
        ca, sa = math.cos(ang), math.sin(ang)
        x0, y0 = cx + ca * 26, cy + sa * 18
        x1, y1 = cx + ca * 480, cy + sa * 260
        col = "#ffffff" if i % 3 == 0 else (t["primary"] if i % 3 == 1 else t["secondary"])
        dur = 1.6 + (i % 5) * 0.30
        begin = -((i * 0.23) % dur)
        streaks.append(
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x0:.1f}" y2="{y0:.1f}" stroke="{col}" stroke-width="2.0" stroke-linecap="round" opacity="0">'
            f'<animate attributeName="x1" values="{x0:.1f};{x1:.1f}" dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y1" values="{y0:.1f};{y1:.1f}" dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="x2" values="{cx+ca*58:.1f};{cx+ca*550:.1f}" dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y2" values="{cy+sa*36:.1f};{cy+sa*310:.1f}" dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.92;0" keyTimes="0;0.42;1" dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'</line>'
        )

    # Symmetrical neon plasma wave visualizer across the bottom
    eq_bars = []
    n_bars = 41
    for i in range(n_bars):
        bx = 78 + i * 18.5
        dist_center = abs(i - (n_bars - 1) / 2) / ((n_bars - 1) / 2)
        max_h = int(54 * (1.0 - 0.62 * dist_center))
        min_h = max(6, max_h // 4)
        dur = 1.15 + (i % 6) * 0.22
        begin = -(abs(i - 20) * 0.08)
        col = t["primary"] if i % 2 == 0 else t["secondary"]
        eq_bars.append(
            f'<rect x="{bx:.1f}" y="{h-24-max_h}" width="6" height="{max_h}" rx="3" fill="{col}" opacity="0.76">'
            f'<animate attributeName="height" values="{min_h};{max_h};{min_h}" dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{h-24-min_h};{h-24-max_h};{h-24-min_h}" dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'</rect>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="">
  <defs>
    <clipPath id="whClip">
      <rect x="2" y="2" width="{w-4}" height="{h-4}" rx="20"/>
    </clipPath>
    <radialGradient id="whBg" cx="50%" cy="50%" r="65%">
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="0.35"/>
      <stop offset="32%" stop-color="{t['bg1']}" stop-opacity="0.96"/>
      <stop offset="100%" stop-color="{t['bg0']}"/>
    </radialGradient>
    <radialGradient id="whCore" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="35%" stop-color="{t['primary']}"/>
      <stop offset="75%" stop-color="{t['secondary']}" stop-opacity="0.5"/>
      <stop offset="100%" stop-color="{t['bg0']}" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <g clip-path="url(#whClip)">
    <rect x="0" y="0" width="{w}" height="{h}" fill="{t['bg0']}"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#whBg)"/>
    {''.join(rings)}
    {''.join(streaks)}
    <!-- Spinning Singularity Core -->
    <circle cx="{cx}" cy="{cy}" r="54" fill="url(#whCore)"/>
    <g transform="translate({cx} {cy})">
      <polygon points="0,-32 28,0 0,32 -28,0" fill="none" stroke="#ffffff" stroke-width="1.8" opacity="0.88">
        <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="6s" repeatCount="indefinite"/>
      </polygon>
      <polygon points="0,-22 19,0 0,22 -19,0" fill="none" stroke="{t['secondary']}" stroke-width="2" opacity="0.92">
        <animateTransform attributeName="transform" type="rotate" from="360" to="0" dur="4s" repeatCount="indefinite"/>
      </polygon>
      <circle cx="0" cy="0" r="8" fill="#ffffff"/>
    </g>
    {''.join(eq_bars)}
  </g>

  <rect x="2" y="2" width="{w-4}" height="{h-4}" rx="20" fill="none" stroke="{t['rim']}" stroke-width="2"/>
  <rect x="3" y="3" width="{w-6}" height="{h-6}" rx="19" fill="none" stroke="{t['secondary']}" stroke-width="0.9" opacity="0.4"/>
</svg>
'''


# ---------------------------------------------------------------------------
# README.md Renderer (ZERO visible text!)
# ---------------------------------------------------------------------------

def render_readme(state: dict[str, Any]) -> str:
    rev = int(state.get("rev", 1))
    base_raw = f"https://raw.githubusercontent.com/{REPO}/output"
    issue_base = f"https://github.com/{REPO}/issues/new"

    core_links = []
    for name in THEME_ORDER:
        core_links.append(
            f'  <a href="{issue_base}?title=core:{name}&body=%E2%9C%A8">'
            f'<img src="{base_raw}/btn-core-{name}.svg?v={rev}" width="84" alt=""/></a>'
        )
    core_links.append(
        f'  <a href="{issue_base}?title=orbit:launch&body=%F0%9F%9B%B0%EF%B8%8F">'
        f'<img src="{base_raw}/btn-launch.svg?v={rev}" width="104" alt=""/></a>'
    )

    drop_links = []
    for c in range(COLS):
        drop_links.append(
            f'  <a href="{issue_base}?title=c4:{c}&body=%F0%9F%8E%AE">'
            f'<img src="{base_raw}/btn-drop-{c}.svg?v={rev}" width="78" alt=""/></a>'
        )

    return f'''<p align="center">
  <img src="{base_raw}/hero.svg?v={rev}" width="900" alt=""/>
</p>

<p align="center">
{"&nbsp;\n".join(core_links)}
</p>

<p align="center">
  <img src="{base_raw}/divider.svg?v={rev}" width="900" alt=""/>
</p>

<p align="center">
  <picture>
    <source
      media="(prefers-color-scheme: dark)"
      srcset="{base_raw}/github-contribution-grid-snake-dark.svg?v={rev}"
    />
    <source
      media="(prefers-color-scheme: light)"
      srcset="{base_raw}/github-contribution-grid-snake.svg?v={rev}"
    />
    <img
      alt=""
      width="880"
      src="{base_raw}/github-contribution-grid-snake.svg?v={rev}"
    />
  </picture>
</p>

<p align="center">
  <img src="{base_raw}/divider.svg?v={rev}" width="900" alt=""/>
</p>

<p align="center">
{"&nbsp;\n".join(drop_links)}
</p>

<p align="center">
  <img src="{base_raw}/connect4.svg?v={rev}" width="880" alt=""/>
</p>

<p align="center">
  <a href="{issue_base}?title=c4:reset&body=%F0%9F%94%84"><img src="{base_raw}/btn-reset.svg?v={rev}" width="112" alt=""/></a>
</p>

<p align="center">
  <img src="{base_raw}/divider.svg?v={rev}" width="900" alt=""/>
</p>

<details align="center">
  <summary><img src="{base_raw}/portal-trigger.svg?v={rev}" width="860" alt=""/></summary>
  <p align="center">
    <img src="{base_raw}/portal-wormhole.svg?v={rev}" width="900" alt=""/>
  </p>
</details>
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
    if state.get("theme") not in THEMES:
        state["theme"] = "cyber"

    changed = False
    theme_changed = False
    if args.action:
        changed, theme_changed = apply_action(state, args.action)
        if changed:
            args.state.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "hero.svg").write_text(render_hero(state), encoding="utf-8")
    (args.out_dir / "divider.svg").write_text(render_divider(state), encoding="utf-8")
    (args.out_dir / "connect4.svg").write_text(render_connect4(state), encoding="utf-8")
    (args.out_dir / "btn-launch.svg").write_text(render_launch_button(state), encoding="utf-8")
    (args.out_dir / "btn-reset.svg").write_text(render_reset_button(state), encoding="utf-8")
    (args.out_dir / "portal-trigger.svg").write_text(render_portal_trigger(state), encoding="utf-8")
    (args.out_dir / "portal-wormhole.svg").write_text(render_portal_wormhole(state), encoding="utf-8")

    for name in THEME_ORDER:
        (args.out_dir / f"btn-core-{name}.svg").write_text(
            render_core_button(name, active=(state["theme"] == name)),
            encoding="utf-8",
        )
    for c in range(COLS):
        (args.out_dir / f"btn-drop-{c}.svg").write_text(
            render_drop_button(state, c),
            encoding="utf-8",
        )

    if args.write_readme:
        args.readme.write_text(render_readme(state), encoding="utf-8")

    t = THEMES[state["theme"]]
    gh_out = os.environ.get("GITHUB_OUTPUT")
    if gh_out:
        with open(gh_out, "a", encoding="utf-8") as f:
            f.write(f"changed={'true' if changed else 'false'}\n")
            f.write(f"theme_changed={'true' if theme_changed else 'false'}\n")
            f.write(f"theme={state['theme']}\n")
            f.write(f"snake_light={t['snake_light']}\n")
            f.write(f"snake_dark={t['snake_dark']}\n")
            f.write(f"dots_light={t['dots_light']}\n")
            f.write(f"dots_dark={t['dots_dark']}\n")
            f.write(f"rev={state['rev']}\n")

    print(
        f"Rendered theme={state['theme']} sats={state['satellites']} "
        f"winner={state['winner']} rev={state['rev']} changed={changed} theme_changed={theme_changed}"
    )


if __name__ == "__main__":
    main()
