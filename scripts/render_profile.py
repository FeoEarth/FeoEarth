#!/usr/bin/env python3
"""
Zero-text, zero-toolbar, direct-click Bauhaus Kinetic Exhibition for FeoEarth/FeoEarth.

Every artwork tile IS the interactive surface — no button bars, no divider lines,
no arrow rows, no reset buttons, zero gradients, zero glow, zero text.

Layout (4 breathing gallery plates, works seamlessly on Desktop & Mobile):
  Plate 1A (59% + 39% seamless diptych):
    - Left  (tile-toy):    Click directly -> cycles Newton's Cradle / Pendulum Wave / Ripples / Gears
    - Right (tile-mobile): Click directly -> hangs another geometric weight on the Calder mobile
  Plate 1B (28% + 44% + 26% seamless triptych):
    - Left   (tile-palette): Click directly -> cycles Bauhaus / Monolith / Botanical / Cobalt palette
    - Center (tile-track):   Click directly -> cycles 1 / 2 / 3 rolling geometric marbles on the track
    - Right  (tile-dial):    Click directly -> cycles Bauhaus kinetic optical sculpture patterns
  Plate 2:
    - Floating palette-matched GitHub Contribution Snake (no box, pure whitespace)
  Plate 3 (14% x 7 seamless direct-click columns):
    - Click directly on ANY column of the Connect-4 sculpture to drop a disc vs Minimax AI!
  Plate 4:
    - Quiet tiny centered Bauhaus glyph (● ■ ▲) -> zero-reload instant unfold of Giant Moiré Wall!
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
            "surface": "#EDE8DC",
            "ink": "#141414",
            "muted": "#C8C1B2",
            "c1": "#E6392E",  # Vermilion
            "c2": "#1F4EE8",  # Ultramarine
            "c3": "#F2C12E",  # Cadmium Yellow
            "snake": "#E6392E",
            "dots": "#E8E3D8,#F6D776,#6C8EF5,#1F4EE8,#141414",
        },
        "dark": {
            "paper": "#131417",
            "surface": "#1C1E24",
            "ink": "#EAE6DD",
            "muted": "#343740",
            "c1": "#EF4B3F",
            "c2": "#3B6EFF",
            "c3": "#F5CA3D",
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
            "c1": "#E1251B",
            "c2": "#121212",
            "c3": "#8A8A82",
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
            "c1": "#D95D39",
            "c2": "#1E6B52",
            "c3": "#E6AC38",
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
            "c1": "#0035C5",
            "c2": "#FF5630",
            "c3": "#BFE03B",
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
            "snake": "#FF6847",
            "dots": "#171E2E,#182D66,#2248B3,#3366FF,#8AA8FF",
        },
    },
}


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

    if action == "toy:next":
        cur = state.get("toy", "cradle")
        idx = TOY_ORDER.index(cur) if cur in TOY_ORDER else 0
        state["toy"] = TOY_ORDER[(idx + 1) % len(TOY_ORDER)]
        changed = True
    elif action.startswith("toy:"):
        toy = action.split(":", 1)[1].strip()
        if toy in TOY_ORDER:
            state["toy"] = toy
            changed = True
    elif action == "pal:next":
        cur = state.get("palette", "bauhaus")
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
    elif action == "block:add":
        b = int(state.get("blocks", 6))
        state["blocks"] = 1 if b >= MAX_BLOCKS else b + 1
        changed = True
    elif action == "marble:flip":
        m = int(state.get("marbles", 2))
        state["marbles"] = 1 if m >= 3 else m + 1
        changed = True
    elif action == "dial:step":
        d = int(state.get("dial", 0))
        state["dial"] = (d + 1) % 4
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
        state["rev"] = int(state.get("rev", 20)) + 1
    return changed, palette_changed


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _gear_path(teeth: int, r_out: float, r_in: float) -> str:
    pts = []
    step = 2 * math.pi / teeth
    for i in range(teeth):
        a0 = i * step
        for frac, rad in [(0.0, r_in), (0.22, r_in), (0.32, r_out), (0.68, r_out), (0.78, r_in)]:
            ang = a0 + step * frac
            pts.append(f"{rad * math.cos(ang):.1f},{rad * math.sin(ang):.1f}")
    return "M " + " L ".join(pts) + " Z"


# ---------------------------------------------------------------------------
# Plate 1A Left (531 x 380, width="59%") — Direct-Click Kinetic Physics Sculpture
# ---------------------------------------------------------------------------

def render_tile_toy(state: dict[str, Any], mode: str) -> str:
    p = PALETTES[state["palette"]][mode]
    toy = state.get("toy", "cradle")
    w, h = 531, 380
    cx, cy = w // 2, h // 2

    if toy == "wave":
        n = 11
        cols = [p["c1"], p["c2"], p["c3"], p["ink"]]
        amp = 104
        parts = [
            f'<line x1="40" y1="{cy}" x2="{w-40}" y2="{cy}" stroke="{p["muted"]}" stroke-width="1.5" stroke-dasharray="4 6"/>',
            f'<line x1="40" y1="54" x2="{w-40}" y2="54" stroke="{p["ink"]}" stroke-width="2.6"/>',
            f'<line x1="40" y1="{h-54}" x2="{w-40}" y2="{h-54}" stroke="{p["ink"]}" stroke-width="2.6"/>',
        ]
        for i in range(n):
            px = 66 + i * ((w - 132) / (n - 1))
            dur = 18.0 / (5 + i * 0.45)
            col = cols[i % len(cols)]
            r = 13 if i % 2 == 0 else 10.5
            parts.append(
                f'<line x1="{px:.1f}" y1="54" x2="{px:.1f}" y2="{h-54}" stroke="{p["muted"]}" stroke-width="1.1"/>'
                f'<g><animateTransform attributeName="transform" type="translate" '
                f'values="0 {-amp}; 0 {amp}; 0 {-amp}" '
                f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" '
                f'dur="{dur:.3f}s" begin="-3.2s" repeatCount="indefinite"/>'
                f'<circle cx="{px:.1f}" cy="{cy}" r="{r}" fill="{col}" stroke="{p["ink"]}" stroke-width="2.2"/>'
                f'</g>'
            )
        content = "".join(parts)
    elif toy == "ripples":
        f1x, f1y = int(w * 0.35), cy
        f2x, f2y = int(w * 0.65), cy
        parts = [
            f'<line x1="24" y1="{cy}" x2="{w-24}" y2="{cy}" stroke="{p["muted"]}" stroke-width="1.2"/>',
            f'<line x1="{f1x}" y1="24" x2="{f1x}" y2="{h-24}" stroke="{p["muted"]}" stroke-width="1.2"/>',
            f'<line x1="{f2x}" y1="24" x2="{f2x}" y2="{h-24}" stroke="{p["muted"]}" stroke-width="1.2"/>',
        ]
        for i in range(7):
            b1 = -(i * 0.65)
            b2 = -(i * 0.65 + 0.32)
            parts.append(
                f'<circle cx="{f1x}" cy="{f1y}" r="12" fill="none" stroke="{p["c1"]}" stroke-width="2.2" opacity="0">'
                f'<animate attributeName="r" values="12;220" dur="4.55s" begin="{b1:.2f}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="0.95;0.95;0" keyTimes="0;0.75;1" dur="4.55s" begin="{b1:.2f}s" repeatCount="indefinite"/>'
                f'</circle>'
                f'<circle cx="{f2x}" cy="{f2y}" r="12" fill="none" stroke="{p["c2"]}" stroke-width="2.2" opacity="0">'
                f'<animate attributeName="r" values="12;220" dur="4.55s" begin="{b2:.2f}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="0.95;0.95;0" keyTimes="0;0.75;1" dur="4.55s" begin="{b2:.2f}s" repeatCount="indefinite"/>'
                f'</circle>'
            )
        parts.append(f'<circle cx="{f1x}" cy="{f1y}" r="13" fill="{p["c1"]}" stroke="{p["ink"]}" stroke-width="2.4"/>')
        parts.append(f'<rect x="{f2x-11}" y="{f2y-11}" width="22" height="22" fill="{p["c2"]}" stroke="{p["ink"]}" stroke-width="2.4"/>')
        parts.append(
            f'<g transform="translate({cx} {cy})">'
            f'<polygon points="0,-18 18,0 0,18 -18,0" fill="{p["c3"]}" stroke="{p["ink"]}" stroke-width="2.4">'
            f'<animateTransform attributeName="transform" type="rotate" values="0;90;180;270;360" dur="8.4s" repeatCount="indefinite"/>'
            f'</polygon></g>'
        )
        content = f'<g clip-path="url(#innerClip)">{"".join(parts)}</g>'
    elif toy == "gears":
        g1x, g1y = 178, 178
        g2x, g2y = 312, 178
        g3x, g3y = 402, 114
        content = (
            f'<g transform="translate({g1x} {g1y})"><g>'
            f'<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="9s" repeatCount="indefinite"/>'
            f'<path d="{_gear_path(12, 82, 66)}" fill="{p["c1"]}" stroke="{p["ink"]}" stroke-width="2.4"/>'
            f'<circle cx="0" cy="0" r="42" fill="{p["paper"]}" stroke="{p["ink"]}" stroke-width="2.4"/>'
            f'<line x1="-42" y1="0" x2="42" y2="0" stroke="{p["ink"]}" stroke-width="2.4"/>'
            f'<line x1="0" y1="-42" x2="0" y2="42" stroke="{p["ink"]}" stroke-width="2.4"/>'
            f'<circle cx="0" cy="0" r="13" fill="{p["ink"]}"/>'
            f'<circle cx="26" cy="0" r="6.5" fill="{p["c3"]}" stroke="{p["ink"]}" stroke-width="2"/>'
            f'</g></g>'
            f'<g transform="translate({g2x} {g2y})"><g>'
            f'<animateTransform attributeName="transform" type="rotate" from="360" to="0" dur="6s" repeatCount="indefinite"/>'
            f'<path d="{_gear_path(8, 58, 44)}" fill="{p["c2"]}" stroke="{p["ink"]}" stroke-width="2.4"/>'
            f'<circle cx="0" cy="0" r="26" fill="{p["c3"]}" stroke="{p["ink"]}" stroke-width="2.4"/>'
            f'<rect x="-9" y="-9" width="18" height="18" fill="{p["paper"]}" stroke="{p["ink"]}" stroke-width="2.2"/>'
            f'</g></g>'
            f'<g transform="translate({g3x} {g3y})"><g>'
            f'<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="4.5s" repeatCount="indefinite"/>'
            f'<circle cx="0" cy="0" r="40" fill="{p["surface"]}" stroke="{p["ink"]}" stroke-width="2.4"/>'
            f'<path d="M 0 0 L 40 0 A 40 40 0 0 1 0 40 Z" fill="{p["ink"]}"/>'
            f'<path d="M 0 0 L -40 0 A 40 40 0 0 1 0 -40 Z" fill="{p["c3"]}"/>'
            f'<circle cx="0" cy="0" r="9" fill="{p["paper"]}" stroke="{p["ink"]}" stroke-width="2.2"/>'
            f'</g></g>'
            f'<line x1="74" y1="312" x2="{w-74}" y2="312" stroke="{p["ink"]}" stroke-width="2.8"/>'
            f'<rect x="68" y="300" width="9" height="24" fill="{p["ink"]}"/>'
            f'<rect x="{w-77}" y="300" width="9" height="24" fill="{p["ink"]}"/>'
            f'<g><animateTransform attributeName="transform" type="translate" values="-98 0;98 0;-98 0" '
            f'calcMode="spline" keySplines="0.45 0.05 0.55 0.95; 0.45 0.05 0.55 0.95" keyTimes="0;0.5;1" dur="4.5s" repeatCount="indefinite"/>'
            f'<rect x="{cx-25}" y="296" width="50" height="32" fill="{p["c3"]}" stroke="{p["ink"]}" stroke-width="2.4"/>'
            f'<circle cx="{cx}" cy="312" r="5.5" fill="{p["ink"]}"/>'
            f'</g>'
        )
    else:  # Newton's Cradle
        bar_y = 66
        rod_len = 192
        r = 25
        spacing = r * 2
        ball_y = bar_y + rod_len
        xs = [cx + (i - 2) * spacing for i in range(5)]
        frame = (
            f'<line x1="{cx-172}" y1="{bar_y}" x2="{cx+172}" y2="{bar_y}" stroke="{p["ink"]}" stroke-width="4.2"/>'
            f'<line x1="{cx-158}" y1="{bar_y}" x2="{cx-178}" y2="{h-44}" stroke="{p["ink"]}" stroke-width="2.2"/>'
            f'<line x1="{cx+158}" y1="{bar_y}" x2="{cx+178}" y2="{h-44}" stroke="{p["ink"]}" stroke-width="2.2"/>'
            f'<line x1="{cx-194}" y1="{h-44}" x2="{cx+194}" y2="{h-44}" stroke="{p["ink"]}" stroke-width="3.2"/>'
            f'<path d="M {xs[0]-134} {ball_y-54} A {rod_len} {rod_len} 0 0 0 {xs[0]} {ball_y}" fill="none" stroke="{p["muted"]}" stroke-width="1.5" stroke-dasharray="4 6"/>'
            f'<path d="M {xs[4]} {ball_y} A {rod_len} {rod_len} 0 0 0 {xs[4]+134} {ball_y-54}" fill="none" stroke="{p["muted"]}" stroke-width="1.5" stroke-dasharray="4 6"/>'
        )
        centers = []
        for idx, bx in enumerate(xs[1:4]):
            fill = [p["c3"], p["surface"], p["c3"]][idx]
            centers.append(
                f'<line x1="{bx}" y1="{bar_y}" x2="{bx}" y2="{ball_y-r}" stroke="{p["ink"]}" stroke-width="2"/>'
                f'<circle cx="{bx}" cy="{bar_y}" r="3.8" fill="{p["ink"]}"/>'
                f'<circle cx="{bx}" cy="{ball_y}" r="{r}" fill="{fill}" stroke="{p["ink"]}" stroke-width="2.5"/>'
                f'<circle cx="{bx}" cy="{ball_y}" r="5.5" fill="{p["ink"]}"/>'
            )
        left_ball = (
            f'<g><animateTransform attributeName="transform" type="rotate" '
            f'values="0 {xs[0]} {bar_y}; 42 {xs[0]} {bar_y}; 0 {xs[0]} {bar_y}; 0 {xs[0]} {bar_y}" '
            f'keyTimes="0; 0.25; 0.5; 1" calcMode="spline" keySplines="0.22 0.88 0.36 1; 0.64 0 0.78 0.12; 0 0 1 1" '
            f'dur="2.8s" begin="-0.35s" repeatCount="indefinite"/>'
            f'<line x1="{xs[0]}" y1="{bar_y}" x2="{xs[0]}" y2="{ball_y-r}" stroke="{p["ink"]}" stroke-width="2"/>'
            f'<circle cx="{xs[0]}" cy="{bar_y}" r="3.8" fill="{p["ink"]}"/>'
            f'<circle cx="{xs[0]}" cy="{ball_y}" r="{r}" fill="{p["c1"]}" stroke="{p["ink"]}" stroke-width="2.5"/>'
            f'<path d="M {xs[0]-r} {ball_y} A {r} {r} 0 0 1 {xs[0]} {ball_y-r} L {xs[0]} {ball_y} Z" fill="{p["paper"]}" opacity="0.26"/>'
            f'</g>'
        )
        right_ball = (
            f'<g><animateTransform attributeName="transform" type="rotate" '
            f'values="0 {xs[4]} {bar_y}; 0 {xs[4]} {bar_y}; -42 {xs[4]} {bar_y}; 0 {xs[4]} {bar_y}" '
            f'keyTimes="0; 0.5; 0.75; 1" calcMode="spline" keySplines="0 0 1 1; 0.22 0.88 0.36 1; 0.64 0 0.78 0.12" '
            f'dur="2.8s" begin="-0.35s" repeatCount="indefinite"/>'
            f'<line x1="{xs[4]}" y1="{bar_y}" x2="{xs[4]}" y2="{ball_y-r}" stroke="{p["ink"]}" stroke-width="2"/>'
            f'<circle cx="{xs[4]}" cy="{bar_y}" r="3.8" fill="{p["ink"]}"/>'
            f'<circle cx="{xs[4]}" cy="{ball_y}" r="{r}" fill="{p["c2"]}" stroke="{p["ink"]}" stroke-width="2.5"/>'
            f'<rect x="{xs[4]-6.5}" y="{ball_y-6.5}" width="13" height="13" fill="{p["paper"]}"/>'
            f'</g>'
        )
        impacts = (
            f'<circle cx="{xs[0]+r}" cy="{ball_y}" r="4" fill="none" stroke="{p["c1"]}" stroke-width="2.2" opacity="0">'
            f'<animate attributeName="r" values="4;4;42;4" keyTimes="0;0.49;0.66;1" dur="2.8s" begin="-0.35s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0;0.9;0;0" keyTimes="0;0.49;0.51;0.66;1" dur="2.8s" begin="-0.35s" repeatCount="indefinite"/>'
            f'</circle>'
            f'<circle cx="{xs[4]-r}" cy="{ball_y}" r="4" fill="none" stroke="{p["c2"]}" stroke-width="2.2" opacity="0">'
            f'<animate attributeName="r" values="4;42;4;4" keyTimes="0;0.17;0.18;1" dur="2.8s" begin="-0.35s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0.9;0;0;0" keyTimes="0;0.17;0.18;1" dur="2.8s" begin="-0.35s" repeatCount="indefinite"/>'
            f'</circle>'
        )
        content = frame + impacts + "".join(centers) + left_ball + right_ball

    # Subtle 4-dot mode indicator tucked into bottom-left corner (zero words, purely architectural)
    cur_idx = TOY_ORDER.index(toy)
    mode_dots = "".join(
        f'<rect x="{22 + i*16}" y="{h-22}" width="9" height="9" fill="{p["c1"] if i == cur_idx else p["surface"]}" stroke="{p["ink"]}" stroke-width="1.6"/>'
        for i in range(4)
    )

    # Outer border: 3px top/left/bottom, 1.5px right (joins seamlessly with 1.5px left of right tile = 3px!)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="">
  <defs><clipPath id="innerClip"><rect x="3" y="3" width="{w-4.5}" height="{h-6}"/></clipPath></defs>
  <rect x="0" y="0" width="{w}" height="{h}" fill="{p['paper']}"/>
  {content}
  {mode_dots}
  <path d="M {w-0.75} 1.5 L 1.5 1.5 L 1.5 {h-1.5} L {w-0.75} {h-1.5}" fill="none" stroke="{p['ink']}" stroke-width="3"/>
  <line x1="{w-0.75}" y1="0" x2="{w-0.75}" y2="{h}" stroke="{p['ink']}" stroke-width="1.5"/>
</svg>
'''


# ---------------------------------------------------------------------------
# Plate 1A Right (351 x 380, width="39%") — Direct-Click Calder Hanging Mobile
# ---------------------------------------------------------------------------

def render_tile_mobile(state: dict[str, Any], mode: str) -> str:
    p = PALETTES[state["palette"]][mode]
    blocks = max(1, min(MAX_BLOCKS, int(state.get("blocks", 6))))
    w, h = 351, 380
    mx = w // 2  # 175

    slot_specs = [
        (-92, 146, "circle", "c1", 23),
        (86, 138, "square", "c2", 34),
        (0, 202, "triangle", "c3", 30),
        (-52, 248, "half", "ink", 23),
        (56, 240, "circle", "c1", 18),
        (-112, 276, "square", "c3", 25),
        (110, 272, "diamond", "c2", 21),
        (0, 294, "ring", "ink", 20),
        (-66, 98, "dot", "c2", 12),
        (62, 90, "dot", "c1", 12),
        (-112, 210, "pill", "ink", 21),
        (110, 200, "triangle", "c3", 21),
    ]

    shapes = []
    for i in range(blocks):
        dx, dy, kind, ck, sz = slot_specs[i]
        sx, sy = mx + dx, dy
        col = p[ck]
        anchor_y = 60 if (dy < 168 or abs(dx) > 92) else 166
        shapes.append(f'<line x1="{sx}" y1="{anchor_y}" x2="{sx}" y2="{sy}" stroke="{p["ink"]}" stroke-width="1.5"/>')
        if kind == "circle":
            shapes.append(f'<circle cx="{sx}" cy="{sy}" r="{sz}" fill="{col}" stroke="{p["ink"]}" stroke-width="2.3"/>')
        elif kind == "square":
            s2 = sz // 2
            shapes.append(f'<rect x="{sx-s2}" y="{sy-s2}" width="{sz}" height="{sz}" fill="{col}" stroke="{p["ink"]}" stroke-width="2.3"/>')
        elif kind == "triangle":
            shapes.append(
                f'<polygon points="{sx},{sy-sz} {sx+sz},{sy+sz*0.75:.1f} {sx-sz},{sy+sz*0.75:.1f}" '
                f'fill="{col}" stroke="{p["ink"]}" stroke-width="2.3"/>'
            )
        elif kind == "half":
            shapes.append(f'<path d="M {sx-sz} {sy} A {sz} {sz} 0 0 1 {sx+sz} {sy} Z" fill="{col}" stroke="{p["ink"]}" stroke-width="2.3"/>')
        elif kind == "diamond":
            shapes.append(f'<polygon points="{sx},{sy-sz} {sx+sz},{sy} {sx},{sy+sz} {sx-sz},{sy}" fill="{col}" stroke="{p["ink"]}" stroke-width="2.3"/>')
        elif kind == "ring":
            shapes.append(f'<circle cx="{sx}" cy="{sy}" r="{sz}" fill="{p["paper"]}" stroke="{col}" stroke-width="6"/>')
        elif kind == "pill":
            shapes.append(f'<rect x="{sx-sz}" y="{sy-7}" width="{sz*2}" height="14" rx="7" fill="{col}"/>')
        else:
            shapes.append(f'<circle cx="{sx}" cy="{sy}" r="{sz}" fill="{col}" stroke="{p["ink"]}" stroke-width="2"/>')

    mobile = (
        f'<line x1="{mx}" y1="0" x2="{mx}" y2="60" stroke="{p["ink"]}" stroke-width="2.4"/>'
        f'<g><animateTransform attributeName="transform" type="rotate" values="-5 {mx} 60; 5 {mx} 60; -5 {mx} 60" '
        f'calcMode="spline" keySplines="0.45 0 0.55 1; 0.45 0 0.55 1" keyTimes="0;0.5;1" dur="7.2s" repeatCount="indefinite"/>'
        f'<line x1="{mx-118}" y1="60" x2="{mx+118}" y2="60" stroke="{p["ink"]}" stroke-width="2.8"/>'
        f'<circle cx="{mx}" cy="60" r="5.5" fill="{p["c1"]}" stroke="{p["ink"]}" stroke-width="2"/>'
        f'<line x1="{mx}" y1="60" x2="{mx}" y2="166" stroke="{p["ink"]}" stroke-width="1.8"/>'
        f'<line x1="{mx-92}" y1="166" x2="{mx+92}" y2="166" stroke="{p["ink"]}" stroke-width="2.2"/>'
        f'<circle cx="{mx}" cy="166" r="4.5" fill="{p["c3"]}" stroke="{p["ink"]}" stroke-width="1.8"/>'
        f'{"".join(shapes)}'
        f'</g>'
    )

    pips = "".join(
        f'<rect x="{34 + i*24}" y="{h-22}" width="13" height="8" '
        f'fill="{p["c1"] if (i < blocks and i % 3 == 0) else (p["c2"] if (i < blocks and i % 3 == 1) else (p["c3"] if i < blocks else p["surface"]))}" '
        f'stroke="{p["ink"]}" stroke-width="1.5"/>'
        for i in range(MAX_BLOCKS)
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="">
  <defs><clipPath id="mClip"><rect x="1.5" y="3" width="{w-4.5}" height="{h-6}"/></clipPath></defs>
  <rect x="0" y="0" width="{w}" height="{h}" fill="{p['paper']}"/>
  <g clip-path="url(#mClip)">
    {mobile}
    {pips}
  </g>
  <path d="M 0.75 1.5 L {w-1.5} 1.5 L {w-1.5} {h-1.5} L 0.75 {h-1.5}" fill="none" stroke="{p['ink']}" stroke-width="3"/>
  <line x1="0.75" y1="0" x2="0.75" y2="{h}" stroke="{p['ink']}" stroke-width="1.5"/>
</svg>
'''


# ---------------------------------------------------------------------------
# Plate 1B (28% + 44% + 26% seamless triptych, all height=176!)
# ---------------------------------------------------------------------------

def render_tile_palette(state: dict[str, Any], mode: str) -> str:
    """252 x 176 (28%) — Bold Mondrian pigment block; clicking cycles the entire exhibition palette."""
    p = PALETTES[state["palette"]][mode]
    w, h = 252, 176
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="">
  <rect x="0" y="0" width="{w}" height="{h}" fill="{p['paper']}"/>
  <rect x="0" y="0" width="114" height="114" fill="{p['c1']}"/>
  <rect x="114" y="0" width="{w-114}" height="74" fill="{p['c2']}"/>
  <rect x="0" y="114" width="114" height="{h-114}" fill="{p['c3']}"/>
  <rect x="114" y="74" width="{w-114}" height="{h-74}" fill="{p['paper']}"/>
  <!-- Crisp geometric circle resting inside white corner -->
  <circle cx="183" cy="125" r="24" fill="{p['ink']}"/>
  <circle cx="183" cy="125" r="9" fill="{p['paper']}"/>
  <!-- High-contrast stripes on yellow bottom-left -->
  <line x1="22" y1="130" x2="22" y2="160" stroke="#141414" stroke-width="2.4"/>
  <line x1="34" y1="130" x2="34" y2="160" stroke="#141414" stroke-width="2.4"/>
  <line x1="46" y1="130" x2="46" y2="160" stroke="#141414" stroke-width="2.4"/>
  <!-- Internal Mondrian mullions -->
  <line x1="114" y1="0" x2="114" y2="{h}" stroke="{p['ink']}" stroke-width="2.8"/>
  <line x1="0" y1="114" x2="114" y2="114" stroke="{p['ink']}" stroke-width="2.8"/>
  <line x1="114" y1="74" x2="{w}" y2="74" stroke="{p['ink']}" stroke-width="2.8"/>
  <!-- Outer frame (1.5px right seam) -->
  <path d="M {w-0.75} 1.5 L 1.5 1.5 L 1.5 {h-1.5} L {w-0.75} {h-1.5}" fill="none" stroke="{p['ink']}" stroke-width="3"/>
  <line x1="{w-0.75}" y1="0" x2="{w-0.75}" y2="{h}" stroke="{p['ink']}" stroke-width="1.5"/>
</svg>
'''


def render_tile_track(state: dict[str, Any], mode: str) -> str:
    """396 x 176 (44%) — Kinetic Rolling Marbles Track; clicking cycles 1 / 2 / 3 rolling marbles."""
    p = PALETTES[state["palette"]][mode]
    marbles = max(1, min(3, int(state.get("marbles", 2))))
    w, h = 396, 176
    y_rail = 112
    cols = [p["c1"], p["c2"], p["c3"]]
    durs = [4.0, 5.2, 3.4]
    begins = [0.0, -1.7, -2.5]

    marble_svgs = []
    for i in range(marbles):
        r = 18 - i * 2
        ry = y_rail - r - 1.5
        col = cols[i]
        dur = durs[i]
        beg = begins[i]
        marble_svgs.append(
            f'<g><animateTransform attributeName="transform" type="translate" '
            f'values="54 {ry:.1f}; {w-54} {ry:.1f}; 54 {ry:.1f}" '
            f'calcMode="spline" keySplines="0.42 0 0.58 1; 0.42 0 0.58 1" keyTimes="0;0.5;1" '
            f'dur="{dur:.1f}s" begin="{beg:.1f}s" repeatCount="indefinite"/>'
            f'<g><animateTransform attributeName="transform" type="rotate" values="0;720;0" '
            f'calcMode="spline" keySplines="0.42 0 0.58 1; 0.42 0 0.58 1" keyTimes="0;0.5;1" '
            f'dur="{dur:.1f}s" begin="{beg:.1f}s" repeatCount="indefinite"/>'
            f'<circle cx="0" cy="0" r="{r}" fill="{col}" stroke="{p["ink"]}" stroke-width="2.4"/>'
            f'<path d="M 0 {-r} A {r} {r} 0 0 1 {r} 0 L 0 0 Z" fill="{p["paper"]}"/>'
            f'<circle cx="0" cy="0" r="3.5" fill="{p["ink"]}"/>'
            f'</g></g>'
        )

    # Architectural ceiling ticks
    ticks = "".join(
        f'<line x1="{48 + i*30}" y1="24" x2="{48 + i*30}" y2="38" stroke="{p["muted"]}" stroke-width="1.8"/>'
        for i in range(11)
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="">
  <rect x="0" y="0" width="{w}" height="{h}" fill="{p['surface']}"/>
  {ticks}
  <line x1="34" y1="{y_rail}" x2="{w-34}" y2="{y_rail}" stroke="{p['ink']}" stroke-width="3.2"/>
  <rect x="26" y="{y_rail-24}" width="8" height="48" fill="{p['c1']}" stroke="{p['ink']}" stroke-width="2"/>
  <rect x="{w-34}" y="{y_rail-24}" width="8" height="48" fill="{p['c2']}" stroke="{p['ink']}" stroke-width="2"/>
  {''.join(marble_svgs)}
  <!-- Outer frame (1.5px left & right seams) -->
  <line x1="0" y1="1.5" x2="{w}" y2="1.5" stroke="{p['ink']}" stroke-width="3"/>
  <line x1="0" y1="{h-1.5}" x2="{w}" y2="{h-1.5}" stroke="{p['ink']}" stroke-width="3"/>
  <line x1="0.75" y1="0" x2="0.75" y2="{h}" stroke="{p['ink']}" stroke-width="1.5"/>
  <line x1="{w-0.75}" y1="0" x2="{w-0.75}" y2="{h}" stroke="{p['ink']}" stroke-width="1.5"/>
</svg>
'''


def render_tile_dial(state: dict[str, Any], mode: str) -> str:
    """234 x 176 (26%) — Rotating Bauhaus Optical Sculpture; clicking cycles 4 geometric patterns."""
    p = PALETTES[state["palette"]][mode]
    dial = int(state.get("dial", 0)) % 4
    w, h = 234, 176
    cx, cy = w // 2, h // 2

    if dial == 0:
        inner = (
            f'<circle cx="0" cy="0" r="54" fill="{p["surface"]}" stroke="{p["ink"]}" stroke-width="2.6"/>'
            f'<g><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="11s" repeatCount="indefinite"/>'
            f'<path d="M 0 0 L 54 0 A 54 54 0 0 1 0 54 Z" fill="{p["c1"]}"/>'
            f'<path d="M 0 0 L -54 0 A 54 54 0 0 1 0 -54 Z" fill="{p["c3"]}"/>'
            f'<line x1="-54" y1="0" x2="54" y2="0" stroke="{p["ink"]}" stroke-width="2"/>'
            f'<line x1="0" y1="-54" x2="0" y2="54" stroke="{p["ink"]}" stroke-width="2"/>'
            f'</g><circle cx="0" cy="0" r="11" fill="{p["ink"]}"/>'
        )
    elif dial == 1:
        inner = (
            f'<g><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="14s" repeatCount="indefinite"/>'
            f'<rect x="-46" y="-46" width="92" height="92" fill="{p["c2"]}" stroke="{p["ink"]}" stroke-width="2.4"/>'
            f'</g>'
            f'<g><animateTransform attributeName="transform" type="rotate" from="360" to="0" dur="10s" repeatCount="indefinite"/>'
            f'<rect x="-32" y="-32" width="64" height="64" fill="{p["c3"]}" stroke="{p["ink"]}" stroke-width="2.4"/>'
            f'</g>'
            f'<circle cx="0" cy="0" r="16" fill="{p["c1"]}" stroke="{p["ink"]}" stroke-width="2.4"/>'
        )
    elif dial == 2:
        inner = (
            f'<circle cx="0" cy="0" r="54" fill="{p["c1"]}" stroke="{p["ink"]}" stroke-width="2.4"/>'
            f'<circle cx="0" cy="0" r="38" fill="{p["paper"]}" stroke="{p["ink"]}" stroke-width="2.2"/>'
            f'<circle cx="0" cy="0" r="24" fill="{p["c2"]}" stroke="{p["ink"]}" stroke-width="2.2"/>'
            f'<g><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="6s" repeatCount="indefinite"/>'
            f'<circle cx="38" cy="0" r="8" fill="{p["c3"]}" stroke="{p["ink"]}" stroke-width="2"/>'
            f'<circle cx="-24" cy="0" r="6" fill="{p["ink"]}"/>'
            f'</g>'
        )
    else:
        inner = (
            f'<g><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="12s" repeatCount="indefinite"/>'
            f'<polygon points="0,-54 47,27 -47,27" fill="{p["c3"]}" stroke="{p["ink"]}" stroke-width="2.4"/>'
            f'</g>'
            f'<g><animateTransform attributeName="transform" type="rotate" from="360" to="0" dur="12s" repeatCount="indefinite"/>'
            f'<polygon points="0,54 47,-27 -47,-27" fill="{p["c1"]}" stroke="{p["ink"]}" stroke-width="2.4" opacity="0.9"/>'
            f'</g>'
            f'<circle cx="0" cy="0" r="12" fill="{p["paper"]}" stroke="{p["ink"]}" stroke-width="2.4"/>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="">
  <rect x="0" y="0" width="{w}" height="{h}" fill="{p['paper']}"/>
  <g transform="translate({cx} {cy})">
    {inner}
  </g>
  <path d="M 0.75 1.5 L {w-1.5} 1.5 L {w-1.5} {h-1.5} L 0.75 {h-1.5}" fill="none" stroke="{p['ink']}" stroke-width="3"/>
  <line x1="0.75" y1="0" x2="0.75" y2="{h}" stroke="{p['ink']}" stroke-width="1.5"/>
</svg>
'''


# ---------------------------------------------------------------------------
# Plate 3: Direct-Click Seamless 7-Column Connect-4 Sculpture (126 x 370 each, 14% x 7 = 98%)
# Click ANY column directly to drop a disc — ZERO arrow bars, ZERO reset bars!
# ---------------------------------------------------------------------------

def render_c4_col(state: dict[str, Any], col: int, mode: str) -> str:
    p = PALETTES[state["palette"]][mode]
    board = state["board"]
    last_move = state.get("last_move")
    winner = int(state.get("winner", 0))
    win_cells = [tuple(x) for x in state.get("win_cells", [])]

    w, h = 126, 370
    cx = w / 2
    pad_top = 34
    pad_bot = 22
    cell_h = (h - pad_top - pad_bot) / ROWS  # 52.33
    disc_r = 20

    # Subtle column tint alternation (Bauhaus architectural stripes)
    col_bg = p["paper"] if col % 2 == 0 else p["surface"]

    # Tiny minimalist drop-slot notch at top rim (replaces ugly arrow buttons!)
    playable = board[0][col] == 0 or winner != 0
    notch = (
        f'<polygon points="{cx-6},10 {cx+6},10 {cx},18" fill="{p["c1"] if playable else p["muted"]}"/>'
    )

    cells = []
    for r in range(ROWS):
        cy = pad_top + (r + 0.5) * cell_h
        val = board[r][c] if (c := col) is not None else 0
        is_last = last_move is not None and last_move[0] == r and last_move[1] == col
        is_win = (r, col) in win_cells

        if val == 0:
            socket_fill = p["surface"] if col % 2 == 0 else p["paper"]
            cells.append(
                f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{disc_r}" fill="{socket_fill}" stroke="{p["ink"]}" stroke-width="1.6" opacity="0.78"/>'
            )
        elif val == 1:
            cells.append(
                f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{disc_r}" fill="{p["c1"]}" stroke="{p["ink"]}" stroke-width="2.5"/>'
            )
            if is_last and winner == 0:
                cells.append(
                    f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="7" fill="{p["paper"]}">'
                    f'<animate attributeName="r" values="5;9;5" dur="1.6s" repeatCount="indefinite"/>'
                    f'</circle>'
                )
        else:
            cells.append(
                f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{disc_r}" fill="{p["c2"]}" stroke="{p["ink"]}" stroke-width="2.5"/>'
                f'<rect x="{cx-6.5:.1f}" y="{cy-6.5:.1f}" width="13" height="13" fill="{p["paper"]}"/>'
            )
            if is_last and winner == 0:
                cells.append(
                    f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{disc_r+4.5}" fill="none" stroke="{p["c2"]}" stroke-width="2.2">'
                    f'<animate attributeName="opacity" values="1;0.15;1" dur="1.5s" repeatCount="indefinite"/>'
                    f'</circle>'
                )
        if is_win:
            cells.append(
                f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{disc_r+5.5}" fill="none" stroke="{p["c3"]}" stroke-width="4">'
                f'<animate attributeName="opacity" values="1;0.35;1" dur="1.0s" repeatCount="indefinite"/>'
                f'</circle>'
            )

    # Seamless structural border: outer 3px on top/bottom + far-left/far-right, hairline 1px between columns
    left_stroke = (
        f'<line x1="1.5" y1="0" x2="1.5" y2="{h}" stroke="{p["ink"]}" stroke-width="3"/>'
        if col == 0 else
        f'<line x1="0.5" y1="0" x2="0.5" y2="{h}" stroke="{p["muted"]}" stroke-width="1"/>'
    )
    right_stroke = (
        f'<line x1="{w-1.5}" y1="0" x2="{w-1.5}" y2="{h}" stroke="{p["ink"]}" stroke-width="3"/>'
        if col == COLS - 1 else
        f'<line x1="{w-0.5}" y1="0" x2="{w-0.5}" y2="{h}" stroke="{p["muted"]}" stroke-width="1"/>'
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="">
  <rect x="0" y="0" width="{w}" height="{h}" fill="{col_bg}"/>
  {notch}
  {''.join(cells)}
  <line x1="0" y1="1.5" x2="{w}" y2="1.5" stroke="{p['ink']}" stroke-width="3"/>
  <line x1="0" y1="{h-1.5}" x2="{w}" y2="{h-1.5}" stroke="{p['ink']}" stroke-width="3"/>
  {left_stroke}
  {right_stroke}
</svg>
'''


# ---------------------------------------------------------------------------
# Plate 4: Quiet Tiny Bauhaus Glyph (● ■ ▲) -> Instant In-Page Op-Art Moiré Wall
# ---------------------------------------------------------------------------

def render_glyph_trigger(state: dict[str, Any], mode: str) -> str:
    """Tiny minimalist floating glyph (132 x 34) — no wide ugly bar!"""
    p = PALETTES[state["palette"]][mode]
    w, h = 132, 34
    cy = h // 2
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="">
  <circle cx="32" cy="{cy}" r="10" fill="{p['c1']}" stroke="{p['ink']}" stroke-width="2"/>
  <rect x="56" y="{cy-10}" width="20" height="20" fill="{p['c3']}" stroke="{p['ink']}" stroke-width="2">
    <animateTransform attributeName="transform" type="rotate" values="0 66 {cy}; 90 66 {cy}; 180 66 {cy}; 270 66 {cy}; 360 66 {cy}" dur="8s" repeatCount="indefinite"/>
  </rect>
  <polygon points="100,{cy-11} 112,{cy+10} 88,{cy+10}" fill="{p['c2']}" stroke="{p['ink']}" stroke-width="2"/>
</svg>
'''


def render_moire_wall(state: dict[str, Any], mode: str) -> str:
    """Giant 882 x 360 Op-Art Moiré Kinetic Wall revealed instantly in-page."""
    p = PALETTES[state["palette"]][mode]
    w, h = 882, 360
    cx, cy = w // 2, h // 2

    rings_a = "".join(
        f'<circle cx="{cx-92}" cy="{cy}" r="{r}" fill="none" stroke="{p["ink"]}" stroke-width="2" opacity="0.82"/>'
        for r in range(18, 290, 16)
    )
    rings_b = "".join(
        f'<circle cx="{cx+92}" cy="{cy}" r="{r}" fill="none" stroke="{p["c1"]}" stroke-width="2" opacity="0.88"/>'
        for r in range(18, 290, 16)
    )
    squares = "".join(
        f'<rect x="{cx-s}" y="{cy-s}" width="{s*2}" height="{s*2}" fill="none" stroke="{p["c2"]}" stroke-width="2" opacity="0.72"/>'
        for s in range(28, 220, 22)
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="">
  <defs><clipPath id="opClip"><rect x="3" y="3" width="{w-6}" height="{h-6}"/></clipPath></defs>
  <rect x="0" y="0" width="{w}" height="{h}" fill="{p['paper']}"/>
  <g clip-path="url(#opClip)">
    <rect x="0" y="0" width="90" height="90" fill="{p['c3']}"/>
    <rect x="{w-90}" y="{h-90}" width="90" height="90" fill="{p['c2']}"/>
    <line x1="90" y1="0" x2="90" y2="{h}" stroke="{p['ink']}" stroke-width="2"/>
    <line x1="{w-90}" y1="0" x2="{w-90}" y2="{h}" stroke="{p['ink']}" stroke-width="2"/>
    <g>
      <animateTransform attributeName="transform" type="translate" values="-48 0; 48 0; -48 0"
        calcMode="spline" keySplines="0.45 0 0.55 1; 0.45 0 0.55 1" keyTimes="0;0.5;1" dur="9s" repeatCount="indefinite"/>
      {rings_a}
    </g>
    <g>
      <animateTransform attributeName="transform" type="translate" values="48 0; -48 0; 48 0"
        calcMode="spline" keySplines="0.45 0 0.55 1; 0.45 0 0.55 1" keyTimes="0;0.5;1" dur="9s" repeatCount="indefinite"/>
      {rings_b}
    </g>
    <g>
      <animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="24s" repeatCount="indefinite"/>
      {squares}
    </g>
    <circle cx="{cx}" cy="{cy}" r="18" fill="{p['c3']}" stroke="{p['ink']}" stroke-width="2.6"/>
    <circle cx="{cx}" cy="{cy}" r="6" fill="{p['ink']}"/>
  </g>
  <rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" fill="none" stroke="{p['ink']}" stroke-width="3"/>
</svg>
'''


# ---------------------------------------------------------------------------
# README.md Renderer — ZERO button bars, ZERO dividers, direct-click art!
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
    rev = int(state.get("rev", 20))
    base_raw = f"https://raw.githubusercontent.com/{REPO}/output"
    issue_base = f"https://github.com/{REPO}/issues/new"

    # Notice: NO whitespace/newlines between adjacent <a> tags so sliced tiles sit FLUSH!
    row1 = (
        f'<a href="{issue_base}?title=toy:next&body=%E2%97%BB%EF%B8%8F">{_pic(base_raw, "tile-toy", rev, "59%")}</a>'
        f'<a href="{issue_base}?title=block:add&body=%E2%9E%95">{_pic(base_raw, "tile-mobile", rev, "39%")}</a>'
    )
    row2 = (
        f'<a href="{issue_base}?title=pal:next&body=%F0%9F%8E%A8">{_pic(base_raw, "tile-palette", rev, "28%")}</a>'
        f'<a href="{issue_base}?title=marble:flip&body=%E2%9A%AA">{_pic(base_raw, "tile-track", rev, "44%")}</a>'
        f'<a href="{issue_base}?title=dial:step&body=%E2%97%94">{_pic(base_raw, "tile-dial", rev, "26%")}</a>'
    )
    c4_row = "".join(
        f'<a href="{issue_base}?title=c4:{c}&body=%E2%97%8F">{_pic(base_raw, f"c4-col-{c}", rev, "14%")}</a>'
        for c in range(COLS)
    )

    return f'''<p align="center">
{row1}
</p>

<p align="center">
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

<br/>

<p align="center">
{c4_row}
</p>

<br/>

<details align="center">
  <summary>{_pic(base_raw, "glyph-trigger", rev, "132")}</summary>
  <br/>
  <p align="center">
    {_pic(base_raw, "moire-wall", rev, "98%")}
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
        (args.out_dir / f"tile-toy-{mode}.svg").write_text(render_tile_toy(state, mode), encoding="utf-8")
        (args.out_dir / f"tile-mobile-{mode}.svg").write_text(render_tile_mobile(state, mode), encoding="utf-8")
        (args.out_dir / f"tile-palette-{mode}.svg").write_text(render_tile_palette(state, mode), encoding="utf-8")
        (args.out_dir / f"tile-track-{mode}.svg").write_text(render_tile_track(state, mode), encoding="utf-8")
        (args.out_dir / f"tile-dial-{mode}.svg").write_text(render_tile_dial(state, mode), encoding="utf-8")
        (args.out_dir / f"glyph-trigger-{mode}.svg").write_text(render_glyph_trigger(state, mode), encoding="utf-8")
        (args.out_dir / f"moire-wall-{mode}.svg").write_text(render_moire_wall(state, mode), encoding="utf-8")
        for c in range(COLS):
            (args.out_dir / f"c4-col-{c}-{mode}.svg").write_text(render_c4_col(state, c, mode), encoding="utf-8")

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
        f"marbles={state.get('marbles', 2)} dial={state.get('dial', 0)} rev={state['rev']} "
        f"changed={changed} palette_changed={palette_changed}"
    )


if __name__ == "__main__":
    main()
