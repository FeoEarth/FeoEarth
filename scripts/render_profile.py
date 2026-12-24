#!/usr/bin/env python3
"""
Zero-text, pure-flat Bauhaus / Kinetic Physics Toy GitHub Profile engine for FeoEarth/FeoEarth.

Strict aesthetic constraints:
- ZERO <text> elements anywhere
- ZERO gradients, ZERO blurs, ZERO glows — pure architectural flat pigments & crisp strokes
- True Light (warm museum paper) & Dark (matte architectural charcoal) adaptive SVGs
- Real interactive controls via GitHub Issues:
    toy:<cradle|wave|ripples|gears>
    pal:<bauhaus|monolith|botanical|cobalt>
    block:add
    c4:<0..6|reset>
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
MAX_BLOCKS = 12

TOY_ORDER = ["cradle", "wave", "ripples", "gears"]
PALETTE_ORDER = ["bauhaus", "monolith", "botanical", "cobalt"]

PALETTES: dict[str, dict[str, dict[str, str]]] = {
    "bauhaus": {
        "light": {
            "paper": "#F6F3EC",
            "surface": "#EFEAE0",
            "ink": "#141414",
            "muted": "#C9C3B6",
            "c1": "#E6392E",  # Vermilion
            "c2": "#1F4EE8",  # Ultramarine
            "c3": "#F2C12E",  # Cadmium Yellow
            "c4": "#141414",
            "snake": "#E6392E",
            "dots": "#E8E3D8,#F6D776,#6C8EF5,#1F4EE8,#141414",
        },
        "dark": {
            "paper": "#131417",
            "surface": "#1C1E23",
            "ink": "#EAE6DD",
            "muted": "#343740",
            "c1": "#EF4B3F",
            "c2": "#3B6EFF",
            "c3": "#F5CA3D",
            "c4": "#EAE6DD",
            "snake": "#EF4B3F",
            "dots": "#1E2026,#3B3522,#1E336E,#3B6EFF,#F5CA3D",
        },
    },
    "monolith": {
        "light": {
            "paper": "#F4F4F0",
            "surface": "#E8E8E2",
            "ink": "#121212",
            "muted": "#C4C4BC",
            "c1": "#E1251B",  # Signal Red
            "c2": "#121212",  # Carbon Ink
            "c3": "#8A8A82",  # Concrete
            "c4": "#D4D4CC",
            "snake": "#E1251B",
            "dots": "#E4E4DE,#BDBDB5,#7C7C75,#3C3C39,#121212",
        },
        "dark": {
            "paper": "#111112",
            "surface": "#1A1A1D",
            "ink": "#EDEDEA",
            "muted": "#323236",
            "c1": "#F0362B",
            "c2": "#EDEDEA",
            "c3": "#7A7A76",
            "c4": "#424246",
            "snake": "#F0362B",
            "dots": "#1C1C1F,#36363A,#626268,#A6A6AA,#EDEDEA",
        },
    },
    "botanical": {
        "light": {
            "paper": "#F3EFE6",
            "surface": "#E8E1D3",
            "ink": "#1B241E",
            "muted": "#C7BFA9",
            "c1": "#D95D39",  # Terracotta
            "c2": "#1E6B52",  # Deep Pine
            "c3": "#E6AC38",  # Ochre
            "c4": "#1B241E",
            "snake": "#D95D39",
            "dots": "#E5DEC9,#B7D4C5,#69A88D,#1E6B52,#134535",
        },
        "dark": {
            "paper": "#121614",
            "surface": "#1A201D",
            "ink": "#E9E4D8",
            "muted": "#313B35",
            "c1": "#E46D4A",
            "c2": "#2FA17B",
            "c3": "#EEB848",
            "c4": "#E9E4D8",
            "snake": "#E46D4A",
            "dots": "#1B221E,#193D30,#236950,#2FA17B,#8ADBBF",
        },
    },
    "cobalt": {
        "light": {
            "paper": "#F2F4F8",
            "surface": "#E4E9F2",
            "ink": "#0E162B",
            "muted": "#BDC6D8",
            "c1": "#0035C5",  # Klein Blue
            "c2": "#FF5630",  # Vermilion Orange
            "c3": "#BFE03B",  # Acid Chartreuse
            "c4": "#0E162B",
            "snake": "#FF5630",
            "dots": "#E2E7F0,#B3C6FA,#5C85F6,#0035C5,#001F78",
        },
        "dark": {
            "paper": "#0E121C",
            "surface": "#161C2B",
            "ink": "#EDF1FA",
            "muted": "#2D374F",
            "c1": "#3366FF",
            "c2": "#FF6847",
            "c3": "#CBEB47",
            "c4": "#EDF1FA",
            "snake": "#FF6847",
            "dots": "#171E2E,#182D66,#2248B3,#3366FF,#8AA8FF",
        },
    },
}


# ---------------------------------------------------------------------------
# Connect-4 Logic + Minimax AI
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
    for r in range(ROWS):
        for c in range(COLS):
            p = board[r][c]
            if p == 0:
                continue
            for dr, dc in [(0, 1), (1, 0), (1, 1), (1, -1)]:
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
    score = [board[r][COLS // 2] for r in range(ROWS)].count(ai) * 4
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
                value, best_col = score, col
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
                value, best_col = score, col
            beta = min(beta, value)
            if alpha >= beta:
                break
        return best_col, value


def apply_action(state: dict[str, Any], raw_action: str) -> tuple[bool, bool]:
    action = raw_action.strip().lower()
    changed = False
    palette_changed = False

    if action.startswith("toy:"):
        toy = action.split(":", 1)[1].strip()
        if toy in TOY_ORDER:
            state["toy"] = toy
            changed = True
    elif action.startswith("pal:"):
        pal = action.split(":", 1)[1].strip()
        if pal in PALETTES:
            if state["palette"] != pal:
                state["palette"] = pal
                palette_changed = True
            changed = True
    elif action == "block:add":
        b = int(state.get("blocks", 6))
        state["blocks"] = 1 if b >= MAX_BLOCKS else b + 1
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
        state["rev"] = int(state.get("rev", 10)) + 1
    return changed, palette_changed


# ---------------------------------------------------------------------------
# Panel 1 Sub-Sculptures (Pure Flat Geometry, True Physics Curves!)
# ---------------------------------------------------------------------------

def _toy_cradle(p: dict[str, str], x0: int, y0: int, w: int, h: int) -> str:
    """Authentic Newton's Cradle with realistic gravity splines & geometric impact rings."""
    cx = x0 + w // 2
    bar_y = y0 + 58
    rod_len = 152
    r = 22
    spacing = r * 2  # touching spheres!
    ball_y = bar_y + rod_len

    xs = [cx + (i - 2) * spacing for i in range(5)]
    # Top mounting bar + architectural frame posts
    frame = (
        f'<line x1="{cx-156}" y1="{bar_y}" x2="{cx+156}" y2="{bar_y}" stroke="{p["ink"]}" stroke-width="4" stroke-linecap="square"/>'
        f'<line x1="{cx-144}" y1="{bar_y}" x2="{cx-162}" y2="{y0+h-26}" stroke="{p["ink"]}" stroke-width="2"/>'
        f'<line x1="{cx+144}" y1="{bar_y}" x2="{cx+162}" y2="{y0+h-26}" stroke="{p["ink"]}" stroke-width="2"/>'
        f'<line x1="{cx-176}" y1="{y0+h-26}" x2="{cx+176}" y2="{y0+h-26}" stroke="{p["ink"]}" stroke-width="3"/>'
        # Subtle dashed pendulum arc guide
        f'<path d="M {xs[0]-115} {ball_y-48} A {rod_len} {rod_len} 0 0 0 {xs[0]} {ball_y}" fill="none" stroke="{p["muted"]}" stroke-width="1.4" stroke-dasharray="4 6"/>'
        f'<path d="M {xs[4]} {ball_y} A {rod_len} {rod_len} 0 0 0 {xs[4]+115} {ball_y-48}" fill="none" stroke="{p["muted"]}" stroke-width="1.4" stroke-dasharray="4 6"/>'
    )

    # 3 center balls (subtle micro-tremor on impact)
    center_colors = [p["c3"], p["surface"], p["c3"]]
    centers = []
    for idx, bx in enumerate(xs[1:4]):
        fill = center_colors[idx]
        centers.append(
            f'<g>'
            f'<line x1="{bx}" y1="{bar_y}" x2="{bx}" y2="{ball_y-r}" stroke="{p["ink"]}" stroke-width="1.8"/>'
            f'<circle cx="{bx}" cy="{bar_y}" r="3.5" fill="{p["ink"]}"/>'
            f'<circle cx="{bx}" cy="{ball_y}" r="{r}" fill="{fill}" stroke="{p["ink"]}" stroke-width="2.4"/>'
            f'<circle cx="{bx}" cy="{ball_y}" r="5" fill="{p["ink"]}"/>'
            f'</g>'
        )

    # Left ball (c1) swings out 0..0.5, rests 0.5..1.0
    # Gravity spline: decelerate going out (0.2, 0.85, 0.4, 1), accelerate falling in (0.6, 0, 0.8, 0.15)
    left_ball = (
        f'<g>'
        f'<animateTransform attributeName="transform" type="rotate" '
        f'values="0 {xs[0]} {bar_y}; 44 {xs[0]} {bar_y}; 0 {xs[0]} {bar_y}; 0 {xs[0]} {bar_y}" '
        f'keyTimes="0; 0.25; 0.5; 1" '
        f'calcMode="spline" keySplines="0.22 0.88 0.36 1; 0.64 0 0.78 0.12; 0 0 1 1" '
        f'dur="2.8s" begin="-0.35s" repeatCount="indefinite"/>'
        f'<line x1="{xs[0]}" y1="{bar_y}" x2="{xs[0]}" y2="{ball_y-r}" stroke="{p["ink"]}" stroke-width="1.8"/>'
        f'<circle cx="{xs[0]}" cy="{bar_y}" r="3.5" fill="{p["ink"]}"/>'
        f'<circle cx="{xs[0]}" cy="{ball_y}" r="{r}" fill="{p["c1"]}" stroke="{p["ink"]}" stroke-width="2.4"/>'
        f'<path d="M {xs[0]-r} {ball_y} A {r} {r} 0 0 1 {xs[0]} {ball_y-r} L {xs[0]} {ball_y} Z" fill="{p["paper"]}" opacity="0.25"/>'
        f'</g>'
    )

    # Right ball (c2) rests 0..0.5, swings out 0.5..1.0
    right_ball = (
        f'<g>'
        f'<animateTransform attributeName="transform" type="rotate" '
        f'values="0 {xs[4]} {bar_y}; 0 {xs[4]} {bar_y}; -44 {xs[4]} {bar_y}; 0 {xs[4]} {bar_y}" '
        f'keyTimes="0; 0.5; 0.75; 1" '
        f'calcMode="spline" keySplines="0 0 1 1; 0.22 0.88 0.36 1; 0.64 0 0.78 0.12" '
        f'dur="2.8s" begin="-0.35s" repeatCount="indefinite"/>'
        f'<line x1="{xs[4]}" y1="{bar_y}" x2="{xs[4]}" y2="{ball_y-r}" stroke="{p["ink"]}" stroke-width="1.8"/>'
        f'<circle cx="{xs[4]}" cy="{bar_y}" r="3.5" fill="{p["ink"]}"/>'
        f'<circle cx="{xs[4]}" cy="{ball_y}" r="{r}" fill="{p["c2"]}" stroke="{p["ink"]}" stroke-width="2.4"/>'
        f'<rect x="{xs[4]-6}" y="{ball_y-6}" width="12" height="12" fill="{p["paper"]}"/>'
        f'</g>'
    )

    # Crisp geometric impact rings flashing at t=0.5 (left hit) and t=0.0 (right hit)
    impacts = (
        f'<circle cx="{xs[0]+r}" cy="{ball_y}" r="4" fill="none" stroke="{p["c1"]}" stroke-width="2" opacity="0">'
        f'<animate attributeName="r" values="4;4;38;4" keyTimes="0;0.49;0.66;1" dur="2.8s" begin="-0.35s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0;0;0.9;0;0" keyTimes="0;0.49;0.51;0.66;1" dur="2.8s" begin="-0.35s" repeatCount="indefinite"/>'
        f'</circle>'
        f'<circle cx="{xs[4]-r}" cy="{ball_y}" r="4" fill="none" stroke="{p["c2"]}" stroke-width="2" opacity="0">'
        f'<animate attributeName="r" values="4;38;4;4" keyTimes="0;0.17;0.18;1" dur="2.8s" begin="-0.35s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0.9;0;0;0" keyTimes="0;0.17;0.18;1" dur="2.8s" begin="-0.35s" repeatCount="indefinite"/>'
        f'</circle>'
    )

    return frame + impacts + "".join(centers) + left_ball + right_ball


def _toy_wave(p: dict[str, str], x0: int, y0: int, w: int, h: int) -> str:
    """Harmonic Pendulum Wave: 11 flat discs with detuned periods forming morphing sine & helix patterns."""
    cx = x0 + w // 2
    cy = y0 + h // 2
    n = 11
    cols = [p["c1"], p["c2"], p["c3"], p["ink"]]
    elems = [
        f'<line x1="{x0+42}" y1="{cy}" x2="{x0+w-42}" y2="{cy}" stroke="{p["muted"]}" stroke-width="1.4" stroke-dasharray="4 6"/>',
        f'<line x1="{x0+42}" y1="{y0+46}" x2="{x0+w-42}" y2="{y0+46}" stroke="{p["ink"]}" stroke-width="2.5"/>',
        f'<line x1="{x0+42}" y1="{y0+h-46}" x2="{x0+w-42}" y2="{y0+h-46}" stroke="{p["ink"]}" stroke-width="2.5"/>',
    ]
    amp = 84
    for i in range(n):
        px = x0 + 68 + i * ((w - 136) / (n - 1))
        # Detuned harmonic period so waves continuously morph between unison, sine, and double-helix
        dur = 18.0 / (5 + i * 0.45)
        col = cols[i % len(cols)]
        r = 12 if i % 2 == 0 else 10
        elems.append(
            f'<line x1="{px:.1f}" y1="{y0+46}" x2="{px:.1f}" y2="{y0+h-46}" stroke="{p["muted"]}" stroke-width="1.1"/>'
            f'<g>'
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="0 {-amp}; 0 {amp}; 0 {-amp}" '
            f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" '
            f'dur="{dur:.3f}s" begin="-3.2s" repeatCount="indefinite"/>'
            f'<circle cx="{px:.1f}" cy="{cy}" r="{r}" fill="{col}" stroke="{p["ink"]}" stroke-width="2"/>'
            f'</g>'
        )
    return "".join(elems)


def _toy_ripples(p: dict[str, str], x0: int, y0: int, w: int, h: int) -> str:
    """Bauhaus Dual-Source Interference Ripple Pool — pure crisp flat geometric wave fronts."""
    f1x, f1y = x0 + int(w * 0.36), y0 + int(h * 0.50)
    f2x, f2y = x0 + int(w * 0.64), y0 + int(h * 0.50)
    elems = []
    # Subtle architectural crosshairs at focal points
    elems.append(f'<line x1="{x0+24}" y1="{f1y}" x2="{x0+w-24}" y2="{f1y}" stroke="{p["muted"]}" stroke-width="1.2"/>')
    elems.append(f'<line x1="{f1x}" y1="{y0+24}" x2="{f1x}" y2="{y0+h-24}" stroke="{p["muted"]}" stroke-width="1.2"/>')
    elems.append(f'<line x1="{f2x}" y1="{y0+24}" x2="{f2x}" y2="{y0+h-24}" stroke="{p["muted"]}" stroke-width="1.2"/>')

    # Expanding crisp circular waves from left focus (c1)
    for i in range(6):
        begin = -(i * 0.7)
        elems.append(
            f'<circle cx="{f1x}" cy="{f1y}" r="10" fill="none" stroke="{p["c1"]}" stroke-width="2.2" opacity="0">'
            f'<animate attributeName="r" values="10;185" dur="4.2s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0.95;0.95;0" keyTimes="0;0.75;1" dur="4.2s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'</circle>'
        )
    # Expanding crisp circular waves from right focus (c2)
    for i in range(6):
        begin = -(i * 0.7 + 0.35)
        elems.append(
            f'<circle cx="{f2x}" cy="{f2y}" r="10" fill="none" stroke="{p["c2"]}" stroke-width="2.2" opacity="0">'
            f'<animate attributeName="r" values="10;185" dur="4.2s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0.95;0.95;0" keyTimes="0;0.75;1" dur="4.2s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'</circle>'
        )
    # Center focal medallions
    elems.append(f'<circle cx="{f1x}" cy="{f1y}" r="12" fill="{p["c1"]}" stroke="{p["ink"]}" stroke-width="2.2"/>')
    elems.append(f'<rect x="{f2x-10}" y="{f2y-10}" width="20" height="20" fill="{p["c2"]}" stroke="{p["ink"]}" stroke-width="2.2"/>')
    # Central resonance diamond pulsing between the two sources
    mx = (f1x + f2x) // 2
    elems.append(
        f'<g transform="translate({mx} {f1y})">'
        f'<polygon points="0,-16 16,0 0,16 -16,0" fill="{p["c3"]}" stroke="{p["ink"]}" stroke-width="2.2">'
        f'<animateTransform attributeName="transform" type="rotate" values="0;90;180;270;360" dur="8.4s" repeatCount="indefinite"/>'
        f'</polygon></g>'
    )
    return f'<g clip-path="url(#toyClip)">{"".join(elems)}</g>'


def _gear_path(teeth: int, r_out: float, r_in: float) -> str:
    pts = []
    step = 2 * math.pi / teeth
    for i in range(teeth):
        a0 = i * step
        a1 = a0 + step * 0.22
        a2 = a0 + step * 0.32
        a3 = a0 + step * 0.68
        a4 = a0 + step * 0.78
        for ang, rad in [(a0, r_in), (a1, r_in), (a2, r_out), (a3, r_out), (a4, r_in)]:
            pts.append(f"{rad * math.cos(ang):.1f},{rad * math.sin(ang):.1f}")
    return "M " + " L ".join(pts) + " Z"


def _toy_gears(p: dict[str, str], x0: int, y0: int, w: int, h: int) -> str:
    """Bauhaus Precision Clockwork: interlocking flat geometric wheels + Scotch-yoke linear slide."""
    g1x, g1y = x0 + 185, y0 + 158
    g2x, g2y = x0 + 313, y0 + 158  # exact pitch distance for 12-tooth (r=72) & 8-tooth (r=52)
    g3x, g3y = x0 + 394, y0 + 106

    wheel1 = (
        f'<g transform="translate({g1x} {g1y})">'
        f'<g><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="9s" repeatCount="indefinite"/>'
        f'<path d="{_gear_path(12, 74, 60)}" fill="{p["c1"]}" stroke="{p["ink"]}" stroke-width="2.2"/>'
        f'<circle cx="0" cy="0" r="38" fill="{p["paper"]}" stroke="{p["ink"]}" stroke-width="2.2"/>'
        f'<line x1="-38" y1="0" x2="38" y2="0" stroke="{p["ink"]}" stroke-width="2.2"/>'
        f'<line x1="0" y1="-38" x2="0" y2="38" stroke="{p["ink"]}" stroke-width="2.2"/>'
        f'<circle cx="0" cy="0" r="12" fill="{p["ink"]}"/>'
        f'<circle cx="24" cy="0" r="6" fill="{p["c3"]}" stroke="{p["ink"]}" stroke-width="1.8"/>'
        f'</g></g>'
    )
    # 8 teeth rotates 12/8 = 1.5x faster in opposite direction -> dur = 6s!
    wheel2 = (
        f'<g transform="translate({g2x} {g2y})">'
        f'<g><animateTransform attributeName="transform" type="rotate" from="360" to="0" dur="6s" repeatCount="indefinite"/>'
        f'<path d="{_gear_path(8, 54, 41)}" fill="{p["c2"]}" stroke="{p["ink"]}" stroke-width="2.2"/>'
        f'<circle cx="0" cy="0" r="24" fill="{p["c3"]}" stroke="{p["ink"]}" stroke-width="2.2"/>'
        f'<rect x="-8" y="-8" width="16" height="16" fill="{p["paper"]}" stroke="{p["ink"]}" stroke-width="2"/>'
        f'</g></g>'
    )
    # Upper satellite escapement disc
    wheel3 = (
        f'<g transform="translate({g3x} {g3y})">'
        f'<g><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="4.5s" repeatCount="indefinite"/>'
        f'<circle cx="0" cy="0" r="36" fill="{p["surface"]}" stroke="{p["ink"]}" stroke-width="2.2"/>'
        f'<path d="M 0 0 L 36 0 A 36 36 0 0 1 0 36 Z" fill="{p["ink"]}"/>'
        f'<path d="M 0 0 L -36 0 A 36 36 0 0 1 0 -36 Z" fill="{p["c3"]}"/>'
        f'<circle cx="0" cy="0" r="8" fill="{p["paper"]}" stroke="{p["ink"]}" stroke-width="2"/>'
        f'</g></g>'
    )
    # Horizontal Scotch-yoke slider synchronized to wheel1's 9s period
    slider = (
        f'<line x1="{x0+78}" y1="{y0+258}" x2="{x0+w-78}" y2="{y0+258}" stroke="{p["ink"]}" stroke-width="2.5"/>'
        f'<rect x="{x0+74}" y="{y0+248}" width="8" height="20" fill="{p["ink"]}"/>'
        f'<rect x="{x0+w-82}" y="{y0+248}" width="8" height="20" fill="{p["ink"]}"/>'
        f'<g><animateTransform attributeName="transform" type="translate" values="-88 0;88 0;-88 0" '
        f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" dur="4.5s" repeatCount="indefinite"/>'
        f'<rect x="{x0+w//2-22}" y="{y0+244}" width="44" height="28" fill="{p["c3"]}" stroke="{p["ink"]}" stroke-width="2.2"/>'
        f'<circle cx="{x0+w//2}" cy="{y0+258}" r="5" fill="{p["ink"]}"/>'
        f'</g>'
    )
    return wheel1 + wheel2 + wheel3 + slider


# ---------------------------------------------------------------------------
# 1. Giant Bauhaus Mondrian Kinetic Sculpture Panel (900 x 460)
# ---------------------------------------------------------------------------

def render_sculpture(state: dict[str, Any], mode: str) -> str:
    p = PALETTES[state["palette"]][mode]
    toy = state.get("toy", "cradle")
    blocks = max(1, min(MAX_BLOCKS, int(state.get("blocks", 6))))

    w, h = 900, 460
    split_x = 540
    split_y = 310

    # Left-top main kinetic toy chamber (0..540, 0..310)
    if toy == "wave":
        main_toy = _toy_wave(p, 0, 0, split_x, split_y)
    elif toy == "ripples":
        main_toy = _toy_ripples(p, 0, 0, split_x, split_y)
    elif toy == "gears":
        main_toy = _toy_gears(p, 0, 0, split_x, split_y)
    else:
        main_toy = _toy_cradle(p, 0, 0, split_x, split_y)

    # Right-top chamber (540..900, 0..310): Alexander Calder Kinetic Mobile + Visitor-Stacked Shapes
    mx = split_x + (w - split_x) // 2  # 720
    # 12 curated Bauhaus geometric slots hung on a gently swaying two-tier Calder mobile
    slot_specs = [
        # (dx, dy, kind, color_key, size)
        (-96, 128, "circle", "c1", 22),
        (88, 120, "square", "c2", 34),
        (0, 174, "triangle", "c3", 28),
        (-52, 214, "half", "ink", 22),
        (56, 206, "circle", "c1", 17),
        (-116, 238, "square", "c3", 24),
        (114, 232, "diamond", "c2", 20),
        (0, 248, "ring", "ink", 19),
        (-68, 86, "dot", "c2", 12),
        (64, 78, "dot", "c1", 12),
        (-118, 180, "pill", "ink", 22),
        (116, 172, "triangle", "c3", 20),
    ]
    mobile_shapes = []
    # Main hanging stem + upper balance beam + lower balance beam
    mobile_arm = (
        f'<line x1="{mx}" y1="0" x2="{mx}" y2="54" stroke="{p["ink"]}" stroke-width="2.2"/>'
        f'<g>'
        f'<animateTransform attributeName="transform" type="rotate" values="-5 {mx} 54; 5 {mx} 54; -5 {mx} 54" '
        f'calcMode="spline" keySplines="0.45 0 0.55 1; 0.45 0 0.55 1" keyTimes="0;0.5;1" dur="7.2s" repeatCount="indefinite"/>'
        f'<line x1="{mx-120}" y1="54" x2="{mx+120}" y2="54" stroke="{p["ink"]}" stroke-width="2.6"/>'
        f'<circle cx="{mx}" cy="54" r="5" fill="{p["c1"]}" stroke="{p["ink"]}" stroke-width="2"/>'
        # Lower counter-pivoting crossbar
        f'<line x1="{mx}" y1="54" x2="{mx}" y2="146" stroke="{p["ink"]}" stroke-width="1.6"/>'
        f'<line x1="{mx-96}" y1="146" x2="{mx+96}" y2="146" stroke="{p["ink"]}" stroke-width="2"/>'
        f'<circle cx="{mx}" cy="146" r="4" fill="{p["c3"]}" stroke="{p["ink"]}" stroke-width="1.8"/>'
    )
    for i in range(blocks):
        dx, dy, kind, ck, sz = slot_specs[i]
        sx, sy = mx + dx, dy
        col = p[ck]
        anchor_y = 54 if (dy < 150 or abs(dx) > 96) else 146
        mobile_shapes.append(f'<line x1="{sx}" y1="{anchor_y}" x2="{sx}" y2="{sy}" stroke="{p["ink"]}" stroke-width="1.4"/>')
        if kind == "circle":
            mobile_shapes.append(f'<circle cx="{sx}" cy="{sy}" r="{sz}" fill="{col}" stroke="{p["ink"]}" stroke-width="2.2"/>')
        elif kind == "square":
            s2 = sz // 2
            mobile_shapes.append(f'<rect x="{sx-s2}" y="{sy-s2}" width="{sz}" height="{sz}" fill="{col}" stroke="{p["ink"]}" stroke-width="2.2"/>')
        elif kind == "triangle":
            mobile_shapes.append(
                f'<polygon points="{sx},{sy-sz} {sx+sz},{sy+sz*0.75:.1f} {sx-sz},{sy+sz*0.75:.1f}" '
                f'fill="{col}" stroke="{p["ink"]}" stroke-width="2.2" stroke-linejoin="miter"/>'
            )
        elif kind == "half":
            mobile_shapes.append(
                f'<path d="M {sx-sz} {sy} A {sz} {sz} 0 0 1 {sx+sz} {sy} Z" fill="{col}" stroke="{p["ink"]}" stroke-width="2.2"/>'
            )
        elif kind == "diamond":
            mobile_shapes.append(
                f'<polygon points="{sx},{sy-sz} {sx+sz},{sy} {sx},{sy+sz} {sx-sz},{sy}" fill="{col}" stroke="{p["ink"]}" stroke-width="2.2"/>'
            )
        elif kind == "ring":
            mobile_shapes.append(
                f'<circle cx="{sx}" cy="{sy}" r="{sz}" fill="{p["paper"]}" stroke="{col}" stroke-width="6"/>'
            )
        elif kind == "pill":
            mobile_shapes.append(
                f'<rect x="{sx-sz}" y="{sy-7}" width="{sz*2}" height="14" rx="7" fill="{col}"/>'
            )
        else:
            mobile_shapes.append(f'<circle cx="{sx}" cy="{sy}" r="{sz}" fill="{col}" stroke="{p["ink"]}" stroke-width="2"/>')

    mobile_svg = mobile_arm + "".join(mobile_shapes) + "</g>"

    # Visual count bar along bottom of mobile chamber (12 crisp Bauhaus ticks, ZERO numbers!)
    block_pips = []
    for i in range(MAX_BLOCKS):
        px = split_x + 36 + i * 24
        py = split_y - 22
        fill = p["c1"] if (i < blocks and i % 3 == 0) else (p["c2"] if (i < blocks and i % 3 == 1) else (p["c3"] if i < blocks else p["surface"]))
        block_pips.append(f'<rect x="{px}" y="{py}" width="14" height="8" fill="{fill}" stroke="{p["ink"]}" stroke-width="1.4"/>')

    # Bottom-Left chamber (0..540, 310..460): Minimalist Bauhaus Cycloid Marble Track & Bumper Flag
    track_y = 398
    marble_track = (
        f'<rect x="0" y="{split_y}" width="{split_x}" height="{h-split_y}" fill="{p["surface"]}"/>'
        # Bold yellow Bauhaus accent block on far left
        f'<rect x="0" y="{split_y}" width="64" height="{h-split_y}" fill="{p["c3"]}"/>'
        f'<line x1="64" y1="{split_y}" x2="64" y2="{h}" stroke="{p["ink"]}" stroke-width="2.5"/>'
        # Track rail + spring stops
        f'<line x1="102" y1="{track_y}" x2="{split_x-38}" y2="{track_y}" stroke="{p["ink"]}" stroke-width="3"/>'
        f'<rect x="94" y="{track_y-22}" width="8" height="44" fill="{p["c1"]}" stroke="{p["ink"]}" stroke-width="2"/>'
        f'<rect x="{split_x-38}" y="{track_y-22}" width="8" height="44" fill="{p["c2"]}" stroke="{p["ink"]}" stroke-width="2"/>'
        # Rolling flat marble with internal rotation mark so you visually see it rolling!
        f'<g>'
        f'<animateTransform attributeName="transform" type="translate" '
        f'values="124 {track_y-19}; {split_x-60} {track_y-19}; 124 {track_y-19}" '
        f'calcMode="spline" keySplines="0.42 0 0.58 1; 0.42 0 0.58 1" keyTimes="0;0.5;1" dur="4.4s" repeatCount="indefinite"/>'
        f'<g><animateTransform attributeName="transform" type="rotate" values="0;720;0" '
        f'calcMode="spline" keySplines="0.42 0 0.58 1; 0.42 0 0.58 1" keyTimes="0;0.5;1" dur="4.4s" repeatCount="indefinite"/>'
        f'<circle cx="0" cy="0" r="18" fill="{p["c1"]}" stroke="{p["ink"]}" stroke-width="2.4"/>'
        f'<path d="M 0 -18 A 18 18 0 0 1 18 0 L 0 0 Z" fill="{p["paper"]}"/>'
        f'<circle cx="0" cy="0" r="4" fill="{p["ink"]}"/>'
        f'</g></g>'
        # Decorative Bauhaus vertical rhythm stripes on yellow block
        f'<line x1="22" y1="{split_y+24}" x2="22" y2="{h-24}" stroke="#141414" stroke-width="2.4"/>'
        f'<line x1="34" y1="{split_y+24}" x2="34" y2="{h-24}" stroke="#141414" stroke-width="2.4"/>'
        f'<line x1="46" y1="{split_y+24}" x2="46" y2="{h-24}" stroke="#141414" stroke-width="2.4"/>'
    )

    # Bottom-Right chamber (540..900, 310..460): Mondrian Composition + Rotating Bauhaus Quarter-Dial
    dial_cx, dial_cy = 720, 385
    mondrian_br = (
        f'<rect x="{split_x}" y="{split_y}" width="110" height="{h-split_y}" fill="{p["c2"]}"/>'
        f'<rect x="{split_x+110}" y="{split_y}" width="140" height="{h-split_y}" fill="{p["paper"]}"/>'
        f'<rect x="{split_x+250}" y="{split_y}" width="110" height="75" fill="{p["c1"]}"/>'
        f'<rect x="{split_x+250}" y="{split_y+75}" width="110" height="{h-split_y-75}" fill="{p["surface"]}"/>'
        # Rotating Bauhaus geometric dial in center cell
        f'<g transform="translate({dial_cx} {dial_cy})">'
        f'<circle cx="0" cy="0" r="44" fill="{p["surface"]}" stroke="{p["ink"]}" stroke-width="2.4"/>'
        f'<g><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="12s" repeatCount="indefinite"/>'
        f'<path d="M 0 0 L 44 0 A 44 44 0 0 1 0 44 Z" fill="{p["c1"]}"/>'
        f'<path d="M 0 0 L -44 0 A 44 44 0 0 1 0 -44 Z" fill="{p["c3"]}"/>'
        f'</g>'
        f'<circle cx="0" cy="0" r="10" fill="{p["ink"]}"/>'
        f'</g>'
        # Crisp circle inside red corner block
        f'<circle cx="{split_x+305}" cy="{split_y+38}" r="18" fill="{p["paper"]}" stroke="{p["ink"]}" stroke-width="2"/>'
        # Grid mullions
        f'<line x1="{split_x+110}" y1="{split_y}" x2="{split_x+110}" y2="{h}" stroke="{p["ink"]}" stroke-width="2.5"/>'
        f'<line x1="{split_x+250}" y1="{split_y}" x2="{split_x+250}" y2="{h}" stroke="{p["ink"]}" stroke-width="2.5"/>'
        f'<line x1="{split_x+250}" y1="{split_y+75}" x2="{w}" y2="{split_y+75}" stroke="{p["ink"]}" stroke-width="2.5"/>'
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="">
  <defs>
    <clipPath id="toyClip">
      <rect x="3" y="3" width="{split_x-3}" height="{split_y-3}"/>
    </clipPath>
    <clipPath id="mobileClip">
      <rect x="{split_x}" y="3" width="{w-split_x-3}" height="{split_y-3}"/>
    </clipPath>
  </defs>

  <!-- Museum Paper Background -->
  <rect x="0" y="0" width="{w}" height="{h}" fill="{p['paper']}"/>

  <!-- 4 Kinetic Mondrian Chambers -->
  {main_toy}
  <g clip-path="url(#mobileClip)">
    {mobile_svg}
    {''.join(block_pips)}
  </g>
  {marble_track}
  {mondrian_br}

  <!-- Crisp Architectural Mondrian Structural Mullions -->
  <line x1="{split_x}" y1="0" x2="{split_x}" y2="{h}" stroke="{p['ink']}" stroke-width="3"/>
  <line x1="0" y1="{split_y}" x2="{w}" y2="{split_y}" stroke="{p['ink']}" stroke-width="3"/>
  <rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" fill="none" stroke="{p['ink']}" stroke-width="3"/>
</svg>
'''


# ---------------------------------------------------------------------------
# 2. Pure Flat Bauhaus Interactive Tile Buttons (Zero text, Zero gradients!)
# ---------------------------------------------------------------------------

def render_toy_button(state: dict[str, Any], toy: str, mode: str) -> str:
    p = PALETTES[state["palette"]][mode]
    active = state.get("toy") == toy
    w, h = 84, 58
    bg = p["surface"] if active else p["paper"]
    bar = f'<rect x="0" y="{h-7}" width="{w}" height="7" fill="{p["c1"]}"/>' if active else ""

    if toy == "cradle":
        icon = (
            f'<line x1="20" y1="14" x2="64" y2="14" stroke="{p["ink"]}" stroke-width="2.4"/>'
            f'<line x1="28" y1="14" x2="22" y2="34" stroke="{p["ink"]}" stroke-width="1.6"/>'
            f'<line x1="42" y1="14" x2="42" y2="36" stroke="{p["ink"]}" stroke-width="1.6"/>'
            f'<line x1="56" y1="14" x2="56" y2="36" stroke="{p["ink"]}" stroke-width="1.6"/>'
            f'<circle cx="22" cy="37" r="6" fill="{p["c1"]}" stroke="{p["ink"]}" stroke-width="1.8"/>'
            f'<circle cx="42" cy="39" r="6" fill="{p["c3"]}" stroke="{p["ink"]}" stroke-width="1.8"/>'
            f'<circle cx="56" cy="39" r="6" fill="{p["c2"]}" stroke="{p["ink"]}" stroke-width="1.8"/>'
        )
    elif toy == "wave":
        pts = [(20, 32, p["c1"]), (31, 21, p["c2"]), (42, 27, p["c3"]), (53, 37, p["c1"]), (64, 24, p["c2"])]
        icon = (
            f'<line x1="16" y1="29" x2="68" y2="29" stroke="{p["muted"]}" stroke-width="1.4"/>'
            + "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="{c}" stroke="{p["ink"]}" stroke-width="1.6"/>' for x, y, c in pts)
        )
    elif toy == "ripples":
        icon = (
            f'<circle cx="34" cy="28" r="15" fill="none" stroke="{p["c1"]}" stroke-width="2"/>'
            f'<circle cx="50" cy="28" r="15" fill="none" stroke="{p["c2"]}" stroke-width="2"/>'
            f'<circle cx="34" cy="28" r="4.5" fill="{p["c1"]}"/>'
            f'<circle cx="50" cy="28" r="4.5" fill="{p["c2"]}"/>'
        )
    else:  # gears
        icon = (
            f'<g transform="translate(33 30)"><path d="{_gear_path(8, 13, 9.5)}" fill="{p["c1"]}" stroke="{p["ink"]}" stroke-width="1.6"/><circle r="4" fill="{p["paper"]}"/></g>'
            f'<g transform="translate(53 24)"><path d="{_gear_path(6, 10, 7)}" fill="{p["c2"]}" stroke="{p["ink"]}" stroke-width="1.6"/><circle r="3" fill="{p["c3"]}"/></g>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="">
  <rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" fill="{bg}" stroke="{p['ink']}" stroke-width="2.4"/>
  {icon}
  {bar}
</svg>
'''


def render_palette_button(state: dict[str, Any], pal: str, mode: str) -> str:
    p = PALETTES[pal][mode]
    cur_p = PALETTES[state["palette"]][mode]
    active = state.get("palette") == pal
    w, h = 84, 58
    bar = f'<rect x="0" y="{h-7}" width="{w}" height="7" fill="{cur_p["ink"]}"/>' if active else ""
    # Crisp 3-block Mondrian pigment swatch
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="">
  <rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" fill="{p['paper']}" stroke="{cur_p['ink']}" stroke-width="2.4"/>
  <rect x="12" y="11" width="24" height="31" fill="{p['c1']}" stroke="{p['ink']}" stroke-width="1.8"/>
  <rect x="36" y="11" width="36" height="16" fill="{p['c2']}" stroke="{p['ink']}" stroke-width="1.8"/>
  <rect x="36" y="27" width="36" height="15" fill="{p['c3']}" stroke="{p['ink']}" stroke-width="1.8"/>
  {bar}
</svg>
'''


def render_add_block_button(state: dict[str, Any], mode: str) -> str:
    p = PALETTES[state["palette"]][mode]
    w, h = 84, 58
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="">
  <rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" fill="{p['c3']}" stroke="{p['ink']}" stroke-width="2.4"/>
  <circle cx="42" cy="29" r="16" fill="{p['paper']}" stroke="{p['ink']}" stroke-width="2.2"/>
  <line x1="33" y1="29" x2="51" y2="29" stroke="{p['ink']}" stroke-width="3"/>
  <line x1="42" y1="20" x2="42" y2="38" stroke="{p['ink']}" stroke-width="3"/>
</svg>
'''


# ---------------------------------------------------------------------------
# 3. Minimalist Architectural Hairline Rule (900 x 14)
# ---------------------------------------------------------------------------

def render_rule(state: dict[str, Any], mode: str) -> str:
    p = PALETTES[state["palette"]][mode]
    w, h = 900, 14
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="">
  <line x1="0" y1="7" x2="{w}" y2="7" stroke="{p['ink']}" stroke-width="1.5" opacity="0.28"/>
  <rect x="424" y="3" width="16" height="8" fill="{p['c1']}"/>
  <rect x="442" y="3" width="16" height="8" fill="{p['c2']}"/>
  <rect x="460" y="3" width="16" height="8" fill="{p['c3']}"/>
</svg>
'''


# ---------------------------------------------------------------------------
# 4. Flat Bauhaus Enamel Connect-4 Board (880 x 370) + Drop/Reset Tiles
# ---------------------------------------------------------------------------

def render_connect4(state: dict[str, Any], mode: str) -> str:
    p = PALETTES[state["palette"]][mode]
    board = state["board"]
    last_move = state.get("last_move")
    winner = int(state.get("winner", 0))
    win_cells = [tuple(x) for x in state.get("win_cells", [])]

    w, h = 880, 370
    pad_x = 148
    pad_y = 26
    cell_w = (w - 2 * pad_x) / COLS
    cell_h = (h - 2 * pad_y) / ROWS
    disc_r = 19

    elems = []
    # Side Bauhaus color panels (Player 1 on left, AI Player 2 on right — zero text!)
    elems.append(f'<rect x="0" y="0" width="114" height="{h}" fill="{p["surface"]}"/>')
    elems.append(f'<rect x="{w-114}" y="0" width="114" height="{h}" fill="{p["surface"]}"/>')
    elems.append(f'<line x1="114" y1="0" x2="114" y2="{h}" stroke="{p["ink"]}" stroke-width="2.6"/>')
    elems.append(f'<line x1="{w-114}" y1="0" x2="{w-114}" y2="{h}" stroke="{p["ink"]}" stroke-width="2.6"/>')

    # Left player totem (circle) & right AI totem (square-in-circle)
    elems.append(
        f'<circle cx="57" cy="{h//2}" r="24" fill="{p["c1"]}" stroke="{p["ink"]}" stroke-width="2.6"/>'
        f'<circle cx="57" cy="{h//2}" r="7" fill="{p["paper"]}"/>'
        f'<rect x="{w-81}" y="{h//2-24}" width="48" height="48" fill="{p["c2"]}" stroke="{p["ink"]}" stroke-width="2.6"/>'
        f'<circle cx="{w-57}" cy="{h//2}" r="9" fill="{p["paper"]}"/>'
    )

    # Subtle vertical column dividers
    for c in range(1, COLS):
        lx = pad_x + c * cell_w
        elems.append(f'<line x1="{lx:.1f}" y1="14" x2="{lx:.1f}" y2="{h-14}" stroke="{p["muted"]}" stroke-width="1.2"/>')

    for r in range(ROWS):
        for c in range(COLS):
            cx = pad_x + (c + 0.5) * cell_w
            cy = pad_y + (r + 0.5) * cell_h
            val = board[r][c]
            is_last = last_move is not None and last_move[0] == r and last_move[1] == c
            is_win = (r, c) in win_cells

            if val == 0:
                elems.append(
                    f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{disc_r}" fill="{p["surface"]}" stroke="{p["ink"]}" stroke-width="1.6" opacity="0.72"/>'
                )
            elif val == 1:
                elems.append(
                    f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{disc_r}" fill="{p["c1"]}" stroke="{p["ink"]}" stroke-width="2.4"/>'
                )
                if is_last and winner == 0:
                    elems.append(
                        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="7" fill="{p["paper"]}">'
                        f'<animate attributeName="r" values="5;9;5" dur="1.6s" repeatCount="indefinite"/>'
                        f'</circle>'
                    )
            else:
                elems.append(
                    f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{disc_r}" fill="{p["c2"]}" stroke="{p["ink"]}" stroke-width="2.4"/>'
                    f'<rect x="{cx-6:.1f}" y="{cy-6:.1f}" width="12" height="12" fill="{p["paper"]}"/>'
                )
                if is_last and winner == 0:
                    elems.append(
                        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{disc_r+4}" fill="none" stroke="{p["c2"]}" stroke-width="2">'
                        f'<animate attributeName="opacity" values="1;0.15;1" dur="1.5s" repeatCount="indefinite"/>'
                        f'</circle>'
                    )
            if is_win:
                elems.append(
                    f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{disc_r+5}" fill="none" stroke="{p["c3"]}" stroke-width="3.5"/>'
                )

    # Crisp flat Bauhaus bar connecting 4 winning discs
    if len(win_cells) >= 4:
        r0, c0 = win_cells[0]
        r3, c3 = win_cells[-1]
        x0, y0 = pad_x + (c0 + 0.5) * cell_w, pad_y + (r0 + 0.5) * cell_h
        x3, y3 = pad_x + (c3 + 0.5) * cell_w, pad_y + (r3 + 0.5) * cell_h
        elems.append(
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x3:.1f}" y2="{y3:.1f}" stroke="{p["ink"]}" stroke-width="10" stroke-linecap="round"/>'
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x3:.1f}" y2="{y3:.1f}" stroke="{p["c3"]}" stroke-width="5" stroke-linecap="round"/>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="">
  <rect x="0" y="0" width="{w}" height="{h}" fill="{p['paper']}"/>
  {''.join(elems)}
  <rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" fill="none" stroke="{p['ink']}" stroke-width="3"/>
</svg>
'''


def render_drop_button(state: dict[str, Any], col: int, mode: str) -> str:
    p = PALETTES[state["palette"]][mode]
    playable = state["board"][0][col] == 0 or int(state.get("winner", 0)) != 0
    w, h = 78, 40
    bg = p["paper"] if playable else p["surface"]
    tri_fill = p["c1"] if playable else p["muted"]
    anim = (
        f'<animateTransform attributeName="transform" type="translate" values="0 -2;0 3;0 -2" '
        f'dur="2.0s" begin="-{col*0.2:.2f}s" repeatCount="indefinite"/>'
    ) if playable else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="">
  <rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" fill="{bg}" stroke="{p['ink']}" stroke-width="2.2"/>
  <g>
    {anim}
    <polygon points="27,13 51,13 39,28" fill="{tri_fill}" stroke="{p['ink']}" stroke-width="2" stroke-linejoin="miter"/>
  </g>
</svg>
'''


def render_reset_button(state: dict[str, Any], mode: str) -> str:
    p = PALETTES[state["palette"]][mode]
    finished = int(state.get("winner", 0)) != 0
    w, h = 112, 40
    bg = p["c3"] if finished else p["paper"]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="">
  <rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" fill="{bg}" stroke="{p['ink']}" stroke-width="2.2"/>
  <g transform="translate(56 20)" fill="none" stroke="{p['ink']}" stroke-width="2.6" stroke-linecap="square" stroke-linejoin="miter">
    <path d="M 9 -3 A 9.5 9.5 0 1 0 8 6"/>
    <polyline points="4,-8 10,-3 5,2"/>
  </g>
</svg>
'''


# ---------------------------------------------------------------------------
# 5. Instant In-Page Kinetic Drawer (<details><summary>): Optical Moiré Wall!
# ---------------------------------------------------------------------------

def render_drawer_trigger(state: dict[str, Any], mode: str) -> str:
    p = PALETTES[state["palette"]][mode]
    w, h = 860, 52
    cx, cy = w // 2, h // 2
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="">
  <rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" fill="{p['surface']}" stroke="{p['ink']}" stroke-width="2.4"/>
  <line x1="28" y1="{cy}" x2="{cx-56}" y2="{cy}" stroke="{p['ink']}" stroke-width="1.8"/>
  <line x1="{cx+56}" y1="{cy}" x2="{w-28}" y2="{cy}" stroke="{p['ink']}" stroke-width="1.8"/>
  <circle cx="{cx-26}" cy="{cy}" r="11" fill="{p['c1']}" stroke="{p['ink']}" stroke-width="2"/>
  <rect x="{cx-10}" y="{cy-10}" width="20" height="20" fill="{p['c3']}" stroke="{p['ink']}" stroke-width="2">
    <animateTransform attributeName="transform" type="rotate" values="0 {cx} {cy}; 90 {cx} {cy}; 180 {cx} {cy}; 270 {cx} {cy}; 360 {cx} {cy}" dur="8s" repeatCount="indefinite"/>
  </rect>
  <polygon points="{cx+26},{cy-11} {cx+38},{cy+10} {cx+14},{cy+10}" fill="{p['c2']}" stroke="{p['ink']}" stroke-width="2"/>
</svg>
'''


def render_drawer_kinetic(state: dict[str, Any], mode: str) -> str:
    """Pure flat Op-Art / Moiré Kinetic Installation revealed immediately on click!"""
    p = PALETTES[state["palette"]][mode]
    w, h = 900, 340
    cx, cy = w // 2, h // 2

    # Static radial burst + counter-rotating concentric grid -> pure geometric moiré illusion!
    static_rings = "".join(
        f'<circle cx="{cx-90}" cy="{cy}" r="{r}" fill="none" stroke="{p["ink"]}" stroke-width="2" opacity="0.82"/>'
        for r in range(18, 280, 16)
    )
    moving_rings = "".join(
        f'<circle cx="{cx+90}" cy="{cy}" r="{r}" fill="none" stroke="{p["c1"]}" stroke-width="2" opacity="0.88"/>'
        for r in range(18, 280, 16)
    )
    moving_squares = "".join(
        f'<rect x="{cx-s}" y="{cy-s}" width="{s*2}" height="{s*2}" fill="none" stroke="{p["c2"]}" stroke-width="2" opacity="0.72"/>'
        for s in range(28, 210, 22)
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="">
  <defs>
    <clipPath id="opClip">
      <rect x="3" y="3" width="{w-6}" height="{h-6}"/>
    </clipPath>
  </defs>
  <rect x="0" y="0" width="{w}" height="{h}" fill="{p['paper']}"/>
  <g clip-path="url(#opClip)">
    <!-- Bold Bauhaus framing corner blocks -->
    <rect x="0" y="0" width="90" height="90" fill="{p['c3']}"/>
    <rect x="{w-90}" y="{h-90}" width="90" height="90" fill="{p['c2']}"/>
    <line x1="90" y1="0" x2="90" y2="{h}" stroke="{p['ink']}" stroke-width="2"/>
    <line x1="{w-90}" y1="0" x2="{w-90}" y2="{h}" stroke="{p['ink']}" stroke-width="2"/>

    <!-- Moiré Layer 1 (left oscillating) -->
    <g>
      <animateTransform attributeName="transform" type="translate" values="-45 0; 45 0; -45 0"
        calcMode="spline" keySplines="0.45 0 0.55 1; 0.45 0 0.55 1" keyTimes="0;0.5;1" dur="9s" repeatCount="indefinite"/>
      {static_rings}
    </g>

    <!-- Moiré Layer 2 (right counter-oscillating) -->
    <g>
      <animateTransform attributeName="transform" type="translate" values="45 0; -45 0; 45 0"
        calcMode="spline" keySplines="0.45 0 0.55 1; 0.45 0 0.55 1" keyTimes="0;0.5;1" dur="9s" repeatCount="indefinite"/>
      {moving_rings}
    </g>

    <!-- Rotating Bauhaus Square Nest -->
    <g>
      <animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="24s" repeatCount="indefinite"/>
      {moving_squares}
    </g>

    <!-- Crisp Solid Center Pivot -->
    <circle cx="{cx}" cy="{cy}" r="18" fill="{p['c3']}" stroke="{p['ink']}" stroke-width="2.6"/>
    <circle cx="{cx}" cy="{cy}" r="6" fill="{p['ink']}"/>
  </g>
  <rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" fill="none" stroke="{p['ink']}" stroke-width="3"/>
</svg>
'''


# ---------------------------------------------------------------------------
# README.md Renderer (ZERO visible text, True Light/Dark <picture>, Mobile-Safe!)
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
    rev = int(state.get("rev", 10))
    base_raw = f"https://raw.githubusercontent.com/{REPO}/output"
    issue_base = f"https://github.com/{REPO}/issues/new"

    # Row 1: 4 Kinetic Toys + 1 Add-Block (5 crisp tiles, mobile-friendly %)
    toy_row = []
    for toy in TOY_ORDER:
        toy_row.append(
            f'  <a href="{issue_base}?title=toy:{toy}&body=%E2%97%BB%EF%B8%8F">'
            f'{_pic(base_raw, f"btn-toy-{toy}", rev, "11%")}</a>'
        )
    toy_row.append(
        f'  <a href="{issue_base}?title=block:add&body=%E2%9E%95">'
        f'{_pic(base_raw, "btn-block-add", rev, "11%")}</a>'
    )

    # Row 2: 4 Bauhaus Pigment Palettes (4 crisp tiles, mobile-friendly %)
    pal_row = []
    for pal in PALETTE_ORDER:
        pal_row.append(
            f'  <a href="{issue_base}?title=pal:{pal}&body=%F0%9F%8E%A8">'
            f'{_pic(base_raw, f"btn-pal-{pal}", rev, "11%")}</a>'
        )

    # Connect-4 overhead drop tiles: 7 tiles @ 9.4% align pixel-cleanly with board columns on both desktop & mobile!
    drop_row = []
    for c in range(COLS):
        drop_row.append(
            f'  <a href="{issue_base}?title=c4:{c}&body=%E2%96%BC">'
            f'{_pic(base_raw, f"btn-drop-{c}", rev, "9.4%")}</a>'
        )

    return f'''<p align="center">
  {_pic(base_raw, "sculpture", rev, "900")}
</p>

<p align="center">
{"&nbsp;\n".join(toy_row)}
</p>

<p align="center">
{"&nbsp;\n".join(pal_row)}
</p>

<p align="center">
  {_pic(base_raw, "rule", rev, "900")}
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="{base_raw}/github-contribution-grid-snake-dark.svg?v={rev}"/>
    <source media="(prefers-color-scheme: light)" srcset="{base_raw}/github-contribution-grid-snake.svg?v={rev}"/>
    <img alt="" width="880" src="{base_raw}/github-contribution-grid-snake.svg?v={rev}"/>
  </picture>
</p>

<p align="center">
  {_pic(base_raw, "rule", rev, "900")}
</p>

<p align="center">
{"&nbsp;\n".join(drop_row)}
</p>

<p align="center">
  {_pic(base_raw, "connect4", rev, "880")}
</p>

<p align="center">
  <a href="{issue_base}?title=c4:reset&body=%E2%86%BB">{_pic(base_raw, "btn-reset", rev, "112")}</a>
</p>

<p align="center">
  {_pic(base_raw, "rule", rev, "900")}
</p>

<details align="center">
  <summary>{_pic(base_raw, "drawer-trigger", rev, "860")}</summary>
  <p align="center">
    {_pic(base_raw, "drawer-kinetic", rev, "900")}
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
    if state.get("palette") not in PALETTES:
        state["palette"] = "bauhaus"
    if state.get("toy") not in TOY_ORDER:
        state["toy"] = "cradle"

    changed = False
    palette_changed = False
    if args.action:
        changed, palette_changed = apply_action(state, args.action)
        if changed:
            args.state.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    for mode in ("light", "dark"):
        (args.out_dir / f"sculpture-{mode}.svg").write_text(render_sculpture(state, mode), encoding="utf-8")
        (args.out_dir / f"rule-{mode}.svg").write_text(render_rule(state, mode), encoding="utf-8")
        (args.out_dir / f"connect4-{mode}.svg").write_text(render_connect4(state, mode), encoding="utf-8")
        (args.out_dir / f"btn-block-add-{mode}.svg").write_text(render_add_block_button(state, mode), encoding="utf-8")
        (args.out_dir / f"btn-reset-{mode}.svg").write_text(render_reset_button(state, mode), encoding="utf-8")
        (args.out_dir / f"drawer-trigger-{mode}.svg").write_text(render_drawer_trigger(state, mode), encoding="utf-8")
        (args.out_dir / f"drawer-kinetic-{mode}.svg").write_text(render_drawer_kinetic(state, mode), encoding="utf-8")
        for toy in TOY_ORDER:
            (args.out_dir / f"btn-toy-{toy}-{mode}.svg").write_text(render_toy_button(state, toy, mode), encoding="utf-8")
        for pal in PALETTE_ORDER:
            (args.out_dir / f"btn-pal-{pal}-{mode}.svg").write_text(render_palette_button(state, pal, mode), encoding="utf-8")
        for c in range(COLS):
            (args.out_dir / f"btn-drop-{c}-{mode}.svg").write_text(render_drop_button(state, c, mode), encoding="utf-8")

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
        f"Rendered palette={state['palette']} toy={state['toy']} blocks={state['blocks']} "
        f"winner={state['winner']} rev={state['rev']} changed={changed} palette_changed={palette_changed}"
    )


if __name__ == "__main__":
    main()
