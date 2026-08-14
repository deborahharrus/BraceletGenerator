#! /usr/bin/python3
# -*- coding:Utf-8 -*-
"""
Bracelet Generator - An easy way to design friendship bracelet patterns
Copyright 2014-2017 Juliette Monsel <j_4321@protonmail.com>

Library of classic knotting patterns and hand-drawn 2-color diamond motifs.
"""

from tkinter import Toplevel, Canvas, Listbox, PhotoImage, IntVar, StringVar, END
from tkinter.ttk import Button, Label, Frame, Spinbox, Entry, Combobox

import BraceletGenerator.constantes as cst
from BraceletGenerator.motif_solver import (
    MIN_COLORS, MAX_COLORS, next_suggested_color, row_pairs, simulate,
    two_color_solution)


# kind "knots": traditional multi-color knotting sequences
# kind "picture": hand-drawn 2-color diamond grids (always solvable)
MOTIFS = [
    ("stripes", "Stripes", "knots",
     "Diagonal stripes (rayures). All forward knots, one color per string."),
    ("s", "S", "knots",
     "Diagonal stripes that reverse, so a thick band draws an S."),
    ("zigzag", "Zigzag", "knots",
     "A thin dark line that zigzags across a background color."),
    ("trapeze", "Trapeze", "picture",
     "Hollow slanted boxes (parallelograms) outlined on a background."),
    ("eye", "Eye", "knots",
     "Nested diamonds that look like eyes, with a small pupil in the center."),
    ("fish", "Fish", "knots",
     "Nested diamonds with a small white eye in a colored body, like a row of fish."),
    ("forest", "Forest", "knots",
     "Nested green diamonds on a dark background, from forest green to lime."),
    ("tapestry", "Tapestry", "knots",
     "A black lattice of diamonds with red centers and pink arches between them."),
    ("manolo", "Manolo", "knots",
     "A nested zigzag (orange–yellow–orange) on a dark background."),
    ("flower", "Flower", "picture",
     "A 4-petal flower. Two colors; looks best at 16 strings."),
    ("heart", "Heart", "picture",
     "A heart. Two colors; looks best at 16 strings."),
    ("hearts", "Hearts", "picture",
     "Diagonal stripes with a small heart in each band. Two colors; looks best at 16 strings."),
    ("star", "Star", "picture",
     "A star. Two colors; looks best at 16 strings."),
    ("moon", "Moon", "picture",
     "A crescent moon. Two colors; looks best at 16 strings."),
    ("butterfly", "Butterfly", "picture",
     "A butterfly. Two colors; looks best at 16 strings."),
    ("cross", "Cross", "picture",
     "A plus-shaped cross. Two colors; looks best at 16 strings."),
    ("dots", "Dots", "picture",
     "Small yellow diamonds down the center of a dark band. Two colors."),
    ("wave", "Wave", "knots",
     "Zigzag candy stripes: colors travel across, then reverse."),
    ("chevron", "Chevron", "knots",
     "Repeating V shapes, the classic friendship-bracelet pattern."),
    ("inverse_chevron", "Inverse Chevron", "knots",
     "Chevrons that flip after a while, meeting in an X."),
    ("diamonds", "Diamonds", "knots",
     "Argyle diamonds: chevron in, then chevron out."),
    ("arrow", "Arrow", "knots",
     "A chevron point, then a candy-stripe shaft."),
]
MOTIFS.sort(key=lambda item: item[1].lower())

_MOTIF_INFO = {mid: (name, kind, blurb) for mid, name, kind, blurb in MOTIFS}

# Size that makes each motif readable when first selected.
RECOMMENDED = {
    "stripes": {
        "strings": 8,
        "rows": 24,
        "colors": [
            "#7cb518",
            "#f5c400",
            "#e85d04",
            "#c1121f",
            "#6b2d5b",
            "#e91e8c",
            "#00b4d8",
            "#2d6a4f",
        ],
    },
    "s": {
        "strings": 12,
        "rows": 36,
        "colors": [
            "#4a90c4",
            "#f3eee4",
            "#f4b6c4",
        ],
    },
    "zigzag": {
        "strings": 12,
        "rows": 48,
        "colors": [
            "#f5c400",
            "#3d2b1f",
            "#c5e4ef",
        ],
    },
    "trapeze": {
        "strings": 16,
        "rows": 48,
        "colors": [
            "#1a1a1a",
            "#3ec6e0",
        ],
    },
    "eye": {
        "strings": 16,
        "rows": 48,
        "colors": [
            "#78c42d",
            "#7a2152",
            "#f09bb8",
            "#f6f2eb",
        ],
    },
    "fish": {
        "strings": 16,
        "rows": 48,
        "colors": [
            "#1f4a38",
            "#6ebfd4",
            "#f3f0e8",
        ],
    },
    "forest": {
        "strings": 16,
        "rows": 32,
        "colors": [
            "#1c1c1c",
            "#1e4d32",
            "#4f8f3a",
            "#9fd63a",
        ],
    },
    "tapestry": {
        "strings": 20,
        "rows": 40,
        "colors": [
            "#dc3c2a",
            "#1a1a1a",
            "#e8b09a",
        ],
    },
    "manolo": {
        "strings": 12,
        "rows": 48,
        "colors": [
            "#2a1810",
            "#e07020",
            "#f5d031",
        ],
    },
    "flower": {"strings": 16, "rows": 16},
    "heart": {"strings": 16, "rows": 16},
    "hearts": {
        "strings": 16,
        "rows": 32,
        "colors": [
            "#7a2048",
            "#d5c2dc",
        ],
    },
    "dots": {
        "strings": 16,
        "rows": 36,
        "colors": [
            "#1a1a1a",
            "#d4ff00",
        ],
    },
    "star": {"strings": 16, "rows": 16},
    "moon": {"strings": 16, "rows": 16},
    "butterfly": {"strings": 16, "rows": 16},
    "cross": {"strings": 16, "rows": 16},
    "wave": {"rows_factor": 2},
    "diamonds": {"rows_factor": 1},
    "inverse_chevron": {
        "strings": 12,
        "rows": 48,
        "colors": [
            "#f4c430",
            "#1e3d2f",
            "#e8a317",
            "#e85d04",
        ],
    },
    "arrow": {"rows_factor": 1.5},
}


def motif_kind(motif_id):
    return _MOTIF_INFO[motif_id][1]


def _default_color_count(motif_id):
    """Recommended color count, or None if the motif works with any palette."""
    if motif_kind(motif_id) == "picture":
        return 2
    rec = RECOMMENDED.get(motif_id) or {}
    colors = rec.get("colors")
    if colors:
        return len(colors)
    if rec.get("n_colors"):
        return rec["n_colors"]
    return None


def _default_string_count(motif_id):
    rec = RECOMMENDED.get(motif_id) or {}
    return rec.get("strings")


def _finish(strings, g_out, fil_noeud):
    return strings, g_out, fil_noeud, simulate(strings, g_out, fil_noeud)


def _mirrored_strings(n_colors, string_nb):
    half = max(1, string_nb // 2)
    left = [i % n_colors for i in range(half)]
    if string_nb % 2:
        return left + [left[-1]] + list(reversed(left))
    return left + list(reversed(left))


def _repeating_strings(n_colors, string_nb):
    return [i % n_colors for i in range(string_nb)]


def _knot_rows(row_nb, string_nb, choose):
    g_out = []
    fil_noeud = []
    for i in range(row_nb):
        grow = []
        frow = []
        for k, (left, right) in enumerate(row_pairs(i, string_nb)):
            g, fil = choose(i, k, left, right)
            grow.append(g)
            frow.append(fil)
        g_out.append(grow)
        fil_noeud.append(frow)
    return g_out, fil_noeud


def _towards_center(left, right, string_nb):
    mid = (string_nb - 1) / 2.0
    center = (left + right) / 2.0
    if center < mid:
        return (1, 0)
    return (1, 1)


def _away_from_center(left, right, string_nb):
    mid = (string_nb - 1) / 2.0
    center = (left + right) / 2.0
    if center < mid:
        return (1, 1)
    return (1, 0)


def _candy_stripe(n_colors, string_nb, row_nb):
    strings = _repeating_strings(n_colors, string_nb)
    g_out, fil_noeud = _knot_rows(
        row_nb, string_nb, lambda i, k, left, right: (1, 0))
    return _finish(strings, g_out, fil_noeud)


def _s_strings(n_colors, string_nb):
    """Thick first color, then the other colors as thin alternating stripes."""
    n_colors = max(2, n_colors)
    band = max(2, string_nb // 3)
    strings = [0] * band
    others = list(range(1, n_colors)) or [1]
    for i in range(string_nb - band):
        strings.append(others[i % len(others)])
    return strings


def _s_motif(n_colors, string_nb, row_nb):
    """Candy stripe that reverses after crossing, forming an S."""
    strings = _s_strings(n_colors, string_nb)
    period = max(4, (string_nb // 2) * 2)

    def choose(i, k, left, right):
        return (1, 0 if (i // period) % 2 == 0 else 1)

    g_out, fil_noeud = _knot_rows(row_nb, string_nb, choose)
    return _finish(strings, g_out, fil_noeud)


def _zigzag_strings(n_colors, string_nb):
    """Thin contrast line (and optional accent) on a background color."""
    n_colors = max(2, n_colors)
    line = max(2, min(string_nb - 2, string_nb // 4))
    strings = [0] * string_nb
    n_dark = max(2, line - (1 if n_colors > 2 else 0))
    for i in range(min(n_dark, string_nb)):
        strings[i] = 1
    if n_colors > 2 and n_dark < string_nb:
        strings[n_dark] = 2
    return strings


def _zigzag(n_colors, string_nb, row_nb):
    """A thin stripe that crosses, then reverses, forming a zigzag."""
    strings = _zigzag_strings(n_colors, string_nb)
    period = max(4, (string_nb // 2) * 2)

    def choose(i, k, left, right):
        return (1, 0 if (i // period) % 2 == 0 else 1)

    g_out, fil_noeud = _knot_rows(row_nb, string_nb, choose)
    return _finish(strings, g_out, fil_noeud)


def _manolo_strings(n_colors, string_nb):
    """Nested stripe on a background: 1, 2, 3, 2, 1, then fill with 0."""
    n_colors = max(2, n_colors)
    strings = [0] * string_nb
    inner = list(range(1, n_colors)) + list(range(n_colors - 2, 0, -1))
    if n_colors == 2:
        inner = [1]
    if len(inner) > string_nb - 1:
        inner = inner[:string_nb - 1]
    for i, color in enumerate(inner):
        strings[i] = color
    return strings


def _manolo(n_colors, string_nb, row_nb):
    """A nested zigzag that crosses, then reverses, on a background color."""
    strings = _manolo_strings(n_colors, string_nb)
    period = max(4, (string_nb // 2) * 2)

    def choose(i, k, left, right):
        return (1, 0 if (i // period) % 2 == 0 else 1)

    g_out, fil_noeud = _knot_rows(row_nb, string_nb, choose)
    return _finish(strings, g_out, fil_noeud)


def _even(n):
    n = max(2, int(n))
    return n if n % 2 == 0 else n + 1


def _trapeze_motif(string_nb, row_nb):
    """Hollow parallelograms that span the bracelet, with a gap between repeats."""
    width = max(3, string_nb // 2)
    slant = _even(max(4, (width * 2) // 3))
    length = _even(max(6, width + 2))
    gap = _even(max(6, width))
    period = length + slant + gap
    motif = []
    for i in range(row_nb):
        n_knots = len(row_pairs(i, string_nb))
        row = [0] * n_knots
        if n_knots:
            local = i % period
            thick = min(2, max(1, n_knots // 3))
            if 0 <= local < length:
                for col in range(thick):
                    row[col] = 1
            if slant <= local < slant + length:
                for col in range(n_knots - thick, n_knots):
                    row[col] = 1
            if slant and 0 <= local <= slant:
                start = int(round((n_knots - thick) * local / float(slant)))
                for d in range(thick):
                    col = min(n_knots - 1, max(0, start + d))
                    row[col] = 1
            if slant and length <= local <= length + slant:
                start = int(round(
                    (n_knots - thick) * (local - length) / float(slant)))
                for d in range(thick):
                    col = min(n_knots - 1, max(0, start + d))
                    row[col] = 1
        motif.append(row)
    return motif


def _trapeze(n_colors, string_nb, row_nb):
    """Outlined trapezoids / parallelograms (trapèze)."""
    motif = _trapeze_motif(string_nb, row_nb)
    strings, g_out, fil_noeud = two_color_solution(motif, string_nb)
    return strings, g_out, fil_noeud, motif


def _can_mini_heart(motif, row, col):
    """True if a 3-diamond heart fits at an even row, inside one stripe."""
    if row % 2 or row + 1 >= len(motif):
        return False
    if col < 0 or col + 1 >= len(motif[row]) or col >= len(motif[row + 1]):
        return False
    color = motif[row][col]
    if motif[row][col + 1] != color or motif[row + 1][col] != color:
        return False
    if col - 1 >= 0 and motif[row][col - 1] != color:
        return False
    if col + 2 < len(motif[row]) and motif[row][col + 2] != color:
        return False
    return True


def _stamp_mini_heart(motif, row, col):
    opposite = 1 - motif[row][col]
    motif[row][col] = opposite
    motif[row][col + 1] = opposite
    motif[row + 1][col] = opposite


def _hearts_motif(string_nb, row_nb):
    """Diagonal 2-color stripes with a small contrasting heart in each band."""
    stripe = max(6, string_nb // 2)
    if stripe % 2:
        stripe += 1
    motif = []
    for i in range(row_nb):
        n_knots = len(row_pairs(i, string_nb))
        row = []
        for j in range(n_knots):
            x = 2 * j + (i % 2)
            color = 0 if ((x - i) // stripe) % 2 == 0 else 1
            row.append(color)
        motif.append(row)
    if not motif or not motif[0]:
        return motif
    mid = max(0, len(motif[0]) // 2 - 1)
    row = 0
    while row < row_nb:
        if _can_mini_heart(motif, row, mid):
            _stamp_mini_heart(motif, row, mid)
            row += stripe
        else:
            row += 2
    return motif


def _hearts(n_colors, string_nb, row_nb):
    """Diagonal stripes with a tiny heart in each band."""
    motif = _hearts_motif(string_nb, row_nb)
    strings, g_out, fil_noeud = two_color_solution(motif, string_nb)
    return strings, g_out, fil_noeud, motif


def _dots_motif(string_nb, row_nb):
    """Centered 4-cell diamonds with a 4-row gap between repeats."""
    motif = []
    for i in range(row_nb):
        motif.append([0] * len(row_pairs(i, string_nb)))
    row = 0
    period = 6
    while row + 1 < row_nb:
        if row % 2:
            row += 1
            continue
        n_even = len(motif[row])
        n_odd = len(motif[row + 1])
        col = max(0, n_even // 2 - 1)
        for j in (col, col + 1):
            if j < n_even:
                motif[row][j] = 1
            if j < n_odd:
                motif[row + 1][j] = 1
        row += period
    return motif


def _dots(n_colors, string_nb, row_nb):
    """A dotted line of small diamonds down the middle of the bracelet."""
    motif = _dots_motif(string_nb, row_nb)
    strings, g_out, fil_noeud = two_color_solution(motif, string_nb)
    return strings, g_out, fil_noeud, motif


def _wave(n_colors, string_nb, row_nb):
    """Zigzag: all-forward until colors cross, then all-backward."""
    strings = _repeating_strings(n_colors, string_nb)
    band = max(4, (string_nb // 2) * 2)

    def choose(i, k, left, right):
        return (1, 0 if (i // band) % 2 == 0 else 1)

    g_out, fil_noeud = _knot_rows(row_nb, string_nb, choose)
    return _finish(strings, g_out, fil_noeud)


def _chevron(n_colors, string_nb, row_nb):
    strings = _mirrored_strings(n_colors, string_nb)

    def choose(i, k, left, right):
        return _towards_center(left, right, string_nb)

    g_out, fil_noeud = _knot_rows(row_nb, string_nb, choose)
    return _finish(strings, g_out, fil_noeud)


def _inverse_chevron(n_colors, string_nb, row_nb):
    """Chevron one way, then the other, so the V's meet in an X."""
    strings = _mirrored_strings(n_colors, string_nb)
    hold = max(8, string_nb)

    def choose(i, k, left, right):
        if (i // hold) % 2 == 0:
            return _towards_center(left, right, string_nb)
        return _away_from_center(left, right, string_nb)

    g_out, fil_noeud = _knot_rows(row_nb, string_nb, choose)
    return _finish(strings, g_out, fil_noeud)


def _arrow(n_colors, string_nb, row_nb):
    strings = _mirrored_strings(n_colors, string_nb)
    point = min(max(2, (string_nb // 2) * 2), max(2, row_nb - 2))

    def choose(i, k, left, right):
        if i < point:
            return _towards_center(left, right, string_nb)
        return (1, 0)

    g_out, fil_noeud = _knot_rows(row_nb, string_nb, choose)
    return _finish(strings, g_out, fil_noeud)


def _nested_diamonds(strings, row_nb):
    """Chevron in, then out, so mirrored colors form nested diamonds."""
    string_nb = len(strings)
    span = max(2, string_nb // 2)

    def choose(i, k, left, right):
        if (i // span) % 2 == 0:
            return _towards_center(left, right, string_nb)
        return _away_from_center(left, right, string_nb)

    g_out, fil_noeud = _knot_rows(row_nb, string_nb, choose)
    return _finish(strings, g_out, fil_noeud)


def _diamonds(n_colors, string_nb, row_nb):
    return _nested_diamonds(_mirrored_strings(n_colors, string_nb), row_nb)


def _eye_strings(n_colors, string_nb):
    """Outside-to-center rings: thin border, thicker iris, small pupil."""
    n_colors = max(2, n_colors)
    half = max(1, string_nb // 2)
    n_use = min(n_colors, half)
    thick = [0] * n_colors
    for i in range(n_use):
        thick[i] = 1
    remaining = half - n_use
    if n_use <= 2:
        middles = [n_use - 1]
    else:
        middles = list(range(1, n_use - 1)) + [n_use - 1]
    extra = 0
    while remaining > 0:
        thick[middles[extra % len(middles)]] += 1
        remaining -= 1
        extra += 1
    left = []
    for color, count in enumerate(thick):
        left.extend([color] * count)
    if string_nb % 2:
        return left + [left[-1]] + list(reversed(left))
    return left + list(reversed(left))


def _eye(n_colors, string_nb, row_nb):
    """Nested diamonds with a small center, like a row of eyes."""
    return _nested_diamonds(_eye_strings(n_colors, string_nb), row_nb)


def _fish_strings(n_colors, string_nb):
    """Thin outline, thick body, small eye so nested diamonds read as fish."""
    n_colors = max(2, n_colors)
    half = max(1, string_nb // 2)
    n_use = min(n_colors, half)
    thick = [0] * n_colors
    for i in range(n_use):
        thick[i] = 1
    remaining = half - n_use
    if n_use >= 3 and remaining >= 2:
        thick[n_use - 1] += 1
        remaining -= 1
    body = 1 if n_use > 2 else max(0, n_use - 1)
    thick[body] += remaining
    left = []
    for color, count in enumerate(thick):
        left.extend([color] * count)
    if string_nb % 2:
        return left + [left[-1]] + list(reversed(left))
    return left + list(reversed(left))


def _fish(n_colors, string_nb, row_nb):
    """Nested diamonds with a small center on a thick body, like a row of fish."""
    return _nested_diamonds(_fish_strings(n_colors, string_nb), row_nb)


def _forest_strings(n_colors, string_nb):
    """Even rings from the outside in, so nested diamonds form a color gradient."""
    n_colors = max(2, n_colors)
    half = max(1, string_nb // 2)
    n_use = min(n_colors, half)
    thick = [0] * n_colors
    for i in range(n_use):
        thick[i] = 1
    remaining = half - n_use
    extra = 0
    while remaining > 0:
        thick[extra % n_use] += 1
        remaining -= 1
        extra += 1
    left = []
    for color, count in enumerate(thick):
        left.extend([color] * count)
    if string_nb % 2:
        return left + [left[-1]] + list(reversed(left))
    return left + list(reversed(left))


def _forest(n_colors, string_nb, row_nb):
    """Nested diamonds with even color rings, like a forest-green gradient."""
    return _nested_diamonds(_forest_strings(n_colors, string_nb), row_nb)


def _tapestry_strings(n_colors, string_nb):
    """Fill color on the edges and center, lattice color as two rings around an accent."""
    n_colors = max(2, n_colors)
    half = max(1, string_nb // 2)
    rings = list(range(n_colors)) + list(range(n_colors - 2, -1, -1))
    if len(rings) > half:
        rings = rings[:half]
    thick = [1] * len(rings)
    remaining = half - len(rings)
    extra = 0
    while remaining > 0:
        thick[extra % len(thick)] += 1
        remaining -= 1
        extra += 1
    left = []
    for color, count in zip(rings, thick):
        left.extend([color] * count)
    if string_nb % 2:
        return left + [left[-1]] + list(reversed(left))
    return left + list(reversed(left))


def _tapestry(n_colors, string_nb, row_nb):
    """Nested diamonds that form a lattice with alternating cell fills."""
    return _nested_diamonds(_tapestry_strings(n_colors, string_nb), row_nb)


def _place_row(src, n_knots):
    if len(src) == n_knots:
        return list(src)
    row = [0] * n_knots
    if len(src) < n_knots:
        off = (n_knots - len(src)) // 2
        for j, value in enumerate(src):
            row[off + j] = value
        return row
    start = (len(src) - n_knots) // 2
    return src[start:start + n_knots]


def _tile_sprite(sprite, string_nb, row_nb):
    motif = []
    n_sprite = len(sprite)
    for i in range(row_nb):
        n_knots = len(row_pairs(i, string_nb))
        src = sprite[i % n_sprite]
        motif.append(_place_row(src, n_knots))
    return motif


def _parse_sprite(lines):
    rows = []
    for i, line in enumerate(lines):
        want = 8 if i % 2 == 0 else 7
        if len(line) != want:
            raise ValueError("Sprite row %d has length %d, expected %d: %r"
                             % (i, len(line), want, line))
        rows.append([1 if ch == "#" else 0 for ch in line])
    if len(rows) % 2:
        raise ValueError("Sprite must have an even number of rows")
    return rows


def _picture_sprite(lines):
    sprite = _parse_sprite(lines)

    def builder(n_colors, string_nb, row_nb):
        motif = _tile_sprite(sprite, string_nb, row_nb)
        strings, g_out, fil_noeud = two_color_solution(motif, string_nb)
        return strings, g_out, fil_noeud, motif
    return builder


# Original 2-color drawings for a 16-string diamond grid
# (8 even knots, 7 odd). '#' = motif, '.' = background.
# Even rows are 8 characters, odd rows 7. Period must be even
# so tiling keeps even/odd rows aligned.
_HEART = [
    "###..###",
    "###.###",
    "########",
    "#######",
    "########",
    "#######",
    ".######.",
    ".#####.",
    "..####..",
    "..###..",
    "...##...",
    "...#...",
    "........",
    ".......",
    "........",
    ".......",
]

_FLOWER = [
    "...##...",
    "..###..",
    ".##..##.",
    "##.#.##",
    "##.##.##",
    "##.#.##",
    ".##..##.",
    "..###..",
    "...##...",
    ".......",
    "........",
    ".......",
]

_STAR = [
    "...##...",
    "..###..",
    "..####..",
    "#######",
    "########",
    "#######",
    "..####..",
    "..###..",
    "...##...",
    ".......",
    "........",
    ".......",
]

_MOON = [
    "..#####.",
    ".####..",
    "####....",
    "###....",
    "###.....",
    "####...",
    ".#####..",
    "..###..",
    "........",
    ".......",
    "........",
    ".......",
]

_BUTTERFLY = [
    ".##..##.",
    "##.#.##",
    "##.##.##",
    "#.#.#.#",
    "..####..",
    ".##.##.",
    "##....##",
    "#.#.#.#",
    ".##..##.",
    ".......",
    "........",
    ".......",
]

_CROSS = [
    "...##...",
    "...##..",
    "...##...",
    "...##..",
    "########",
    "#######",
    "########",
    "...##..",
    "...##...",
    "...##..",
    "...##...",
    ".......",
    "........",
    ".......",
]


_BUILDERS = {
    "stripes": _candy_stripe,
    "s": _s_motif,
    "zigzag": _zigzag,
    "trapeze": _trapeze,
    "eye": _eye,
    "fish": _fish,
    "forest": _forest,
    "tapestry": _tapestry,
    "manolo": _manolo,
    "candy_stripe": _candy_stripe,
    "wave": _wave,
    "chevron": _chevron,
    "inverse_chevron": _inverse_chevron,
    "arrow": _arrow,
    "diamonds": _diamonds,
    "flower": _picture_sprite(_FLOWER),
    "heart": _picture_sprite(_HEART),
    "hearts": _hearts,
    "dots": _dots,
    "star": _picture_sprite(_STAR),
    "moon": _picture_sprite(_MOON),
    "butterfly": _picture_sprite(_BUTTERFLY),
    "cross": _picture_sprite(_CROSS),
}


def build_motif(motif_id, n_colors, string_nb, row_nb):
    """
    Return (strings, g_out, fil_noeud, motif) for a library pattern.

    Picture motifs always use two colors (indices 0 and 1).
    """
    if motif_id not in _BUILDERS:
        raise KeyError("Unknown motif: %s" % motif_id)
    kind = motif_kind(motif_id)
    n_colors = 2 if kind == "picture" else max(MIN_COLORS, min(MAX_COLORS, int(n_colors)))
    string_nb = max(3, int(string_nb))
    row_nb = max(2, (int(row_nb) // 2) * 2)
    return _BUILDERS[motif_id](n_colors, string_nb, row_nb)


class LibraryDialog(Toplevel):
    """Pick a known motif, colors, and size, then load it."""

    def __init__(self, master, row_nb, string_nb, colors, **options):
        Toplevel.__init__(self, master, class_="BraceletGenerator", **options)
        self.title(_("Motif Library"))
        self.resizable(0, 0)
        self.transient(master)
        self.grab_set()
        self.configure(bg=cst.BG_COLOR)
        cst.set_icon(self)
        g, x, y = self.master.geometry().split("+")
        self.geometry("+%s+%s" % (x, y))
        self.protocol("WM_DELETE_WINDOW", self._cancel)
        self.result = None

        self.colors = list(colors) if colors else ["#ffffff", "#e11d48"]
        if len(self.colors) < MIN_COLORS:
            self.colors.append(next_suggested_color(self.colors))
        self._knot_n = max(MIN_COLORS, min(MAX_COLORS, len(self.colors)))
        self._knot_colors = list(self.colors)
        self._current_kind = None

        n_default = self._knot_n
        self.n_colors = IntVar(self, n_default)
        self.string_nb = IntVar(self, max(3, string_nb))
        self.row_nb = IntVar(self, max(2, (row_nb // 2) * 2))

        left = Frame(self)
        left.grid(row=0, column=0, sticky="nsw", padx=(8, 4), pady=8)
        Label(left, text=_("Motifs")).pack(anchor="w")
        self.search_var = StringVar(self)
        self.search_entry = Entry(left, textvariable=self.search_var, width=20)
        self.search_entry.pack(fill="x", pady=(2, 4))
        self.search_entry.bind("<KeyRelease>", lambda e: self._rebuild_list())
        self.search_entry.bind("<Return>", self._on_search_return)

        filt = Frame(left)
        filt.pack(fill="x", pady=(0, 4))
        Label(filt, text=_("Colors")).grid(row=0, column=0, sticky="w")
        Label(filt, text=_("Strings")).grid(row=0, column=1, sticky="w", padx=(6, 0))
        self._color_choices = [
            (_("All"), "all"),
            ("2", "2"),
            ("3", "3"),
            ("4+", "4+"),
        ]
        self._string_choices = [
            (_("All"), "all"),
            ("8", 8),
            ("12", 12),
            ("16", 16),
            ("20", 20),
        ]
        self.color_filter = Combobox(
            filt, values=[label for label, _key in self._color_choices],
            state="readonly", width=6)
        self.color_filter.current(0)
        self.color_filter.grid(row=1, column=0, sticky="ew")
        self.color_filter.bind("<<ComboboxSelected>>", lambda e: self._rebuild_list())
        self.string_filter = Combobox(
            filt, values=[label for label, _key in self._string_choices],
            state="readonly", width=6)
        self.string_filter.current(0)
        self.string_filter.grid(row=1, column=1, sticky="ew", padx=(6, 0))
        self.string_filter.bind("<<ComboboxSelected>>", lambda e: self._rebuild_list())
        filt.columnconfigure(0, weight=1)
        filt.columnconfigure(1, weight=1)

        self.listbox = Listbox(left, height=12, width=20, exportselection=0,
                               activestyle="dotbox")
        self.listbox.pack(fill="both", expand=True)
        self._visible = []
        self._ignore_select = False
        self.listbox.bind("<<ListboxSelect>>", lambda e: self._on_select())
        self.listbox.bind("<Double-1>", lambda e: self._ok())

        right = Frame(self)
        right.grid(row=0, column=1, sticky="nsew", padx=(4, 8), pady=8)
        Label(right, text=_("Preview")).pack(anchor="w")
        self.preview = Canvas(right, width=260, height=260,
                              bg=cst.CANVAS_COLOR, highlightthickness=1,
                              highlightbackground="#888888")
        self.preview.pack()
        self.blurb = Label(right, text="", wraplength=260)
        self.blurb.pack(anchor="w", pady=(6, 0))

        opts = Frame(self)
        opts.grid(row=1, column=0, columnspan=2, sticky="ew", padx=8)
        pad = dict(padx=6, pady=3)

        Label(opts, text=_("Colors:")).grid(row=0, column=0, sticky="e", **pad)
        self.color_spin = Spinbox(opts, from_=MIN_COLORS, to=MAX_COLORS, width=4,
                                  textvariable=self.n_colors,
                                  command=self._on_n_colors, justify="center")
        self.color_spin.grid(row=0, column=1, sticky="w", **pad)
        self.color_spin.bind("<Return>", lambda e: self._on_n_colors())
        self.color_spin.bind("<FocusOut>", lambda e: self._on_n_colors())

        self.palette = Frame(opts)
        self.palette.grid(row=0, column=2, columnspan=3, sticky="w", padx=8)
        self.color_icons = []
        self._rebuild_palette()

        Label(opts, text=_("Strings:")).grid(row=1, column=0, sticky="e", **pad)
        sp_s = Spinbox(opts, from_=3, to=40, width=4, textvariable=self.string_nb,
                       command=self._refresh_preview, justify="center")
        sp_s.grid(row=1, column=1, sticky="w", **pad)
        sp_s.bind("<Return>", lambda e: self._refresh_preview())
        sp_s.bind("<FocusOut>", lambda e: self._refresh_preview())

        Label(opts, text=_("Rows:")).grid(row=1, column=2, sticky="e", **pad)
        sp_r = Spinbox(opts, from_=2, to=80, increment=2, width=4,
                       textvariable=self.row_nb, command=self._refresh_preview,
                       justify="center")
        sp_r.grid(row=1, column=3, sticky="w", **pad)
        sp_r.bind("<Return>", lambda e: self._refresh_preview())
        sp_r.bind("<FocusOut>", lambda e: self._refresh_preview())

        btns = Frame(self)
        btns.grid(row=2, column=0, columnspan=2, pady=10)
        Button(btns, text=_("Load"), command=self._ok).pack(side="left", padx=6)
        Button(btns, text=_("Cancel"), command=self._cancel).pack(side="left", padx=6)

        self.bind("<Return>", lambda e: self._ok())
        self.bind("<Escape>", lambda e: self._cancel())

        self._rebuild_list()

    def _on_search_return(self, event):
        self._rebuild_list()
        return "break"

    def _color_filter_key(self):
        idx = self.color_filter.current()
        if idx < 0:
            return "all"
        return self._color_choices[idx][1]

    def _string_filter_key(self):
        idx = self.string_filter.current()
        if idx < 0:
            return "all"
        return self._string_choices[idx][1]

    def _matches_filters(self, motif_id, name, blurb):
        query = self.search_var.get().strip().lower()
        if query:
            haystack = " ".join((_(name), _(blurb), motif_id)).lower()
            if query not in haystack:
                return False
        color_key = self._color_filter_key()
        if color_key != "all":
            n_colors = _default_color_count(motif_id)
            if n_colors is None:
                return False
            if color_key == "4+":
                if n_colors < 4:
                    return False
            elif n_colors != int(color_key):
                return False
        string_key = self._string_filter_key()
        if string_key != "all":
            n_strings = _default_string_count(motif_id)
            if n_strings != string_key:
                return False
        return True

    def _rebuild_list(self):
        previous = None
        if self._visible:
            previous = self._selected_id()
        self._ignore_select = True
        try:
            self._visible = []
            self.listbox.delete(0, END)
            for mid, name, _kind, blurb in MOTIFS:
                if not self._matches_filters(mid, name, blurb):
                    continue
                self._visible.append(mid)
                self.listbox.insert(END, _(name))
            if not self._visible:
                self.blurb.configure(text=_("No motifs match."))
                self.preview.delete("all")
                return
            idx = 0
            if previous in self._visible:
                idx = self._visible.index(previous)
            self.listbox.selection_clear(0, END)
            self.listbox.selection_set(idx)
            self.listbox.activate(idx)
            self.listbox.see(idx)
        finally:
            self._ignore_select = False
        if previous != self._visible[idx]:
            self._on_select()

    def _selected_id(self):
        if not self._visible:
            return None
        sel = self.listbox.curselection()
        if not sel:
            return self._visible[0]
        idx = int(sel[0])
        if idx < 0 or idx >= len(self._visible):
            return self._visible[0]
        return self._visible[idx]

    def _apply_recommended(self, motif_id):
        rec = RECOMMENDED.get(motif_id) or {}
        if "strings" in rec:
            self.string_nb.set(rec["strings"])
        if "rows" in rec:
            self.row_nb.set(rec["rows"])
        elif rec.get("rows_factor"):
            try:
                strings = max(3, int(self.string_nb.get()))
            except (ValueError, TypeError):
                strings = 8
            rows = int(strings * rec["rows_factor"])
            self.row_nb.set(max(4, (rows // 2) * 2))
        if "colors" in rec:
            self.colors = list(rec["colors"])[:MAX_COLORS]
            n = max(MIN_COLORS, len(self.colors))
            self.n_colors.set(n)
            self._knot_n = n
            self._knot_colors = list(self.colors)
        elif "n_colors" in rec:
            n = max(MIN_COLORS, min(MAX_COLORS, rec["n_colors"]))
            self.n_colors.set(n)
            while len(self.colors) < n:
                self.colors.append(next_suggested_color(self.colors))
            self.colors = self.colors[:n]
            self._knot_n = n
            self._knot_colors = list(self.colors)

    def _on_select(self):
        if self._ignore_select:
            return
        motif_id = self._selected_id()
        if not motif_id:
            self.blurb.configure(text=_("No motifs match."))
            self.preview.delete("all")
            return
        name, kind, blurb = _MOTIF_INFO[motif_id]
        self.blurb.configure(text=_(blurb))
        if kind == "picture":
            if self._current_kind != "picture":
                try:
                    self._knot_n = int(self.n_colors.get())
                except (ValueError, TypeError):
                    pass
                self._knot_colors = list(self.colors)
            self.n_colors.set(2)
            self.colors = self.colors[:2]
            while len(self.colors) < 2:
                self.colors.append(next_suggested_color(self.colors))
            self.color_spin.state(["disabled"])
        else:
            self.color_spin.state(["!disabled"])
            if self._current_kind == "picture":
                self.n_colors.set(self._knot_n)
                self.colors = list(self._knot_colors)
            self._on_n_colors()
        self._current_kind = kind
        self._apply_recommended(motif_id)
        self._rebuild_palette()
        self._refresh_preview()

    def _rebuild_palette(self):
        for child in self.palette.winfo_children():
            child.destroy()
        self.color_icons = []
        for i, col in enumerate(self.colors):
            img = PhotoImage(width=16, height=16, master=self)
            cst.fill(img, col)
            self.color_icons.append(img)
            b = Button(self.palette, image=img, style="pm.TButton",
                       command=lambda idx=i: self._edit_color(idx))
            b.grid(row=0, column=i, padx=2)

    def _on_n_colors(self):
        motif_id = self._selected_id()
        if not motif_id:
            return
        if motif_kind(motif_id) == "picture":
            self.n_colors.set(2)
            self._rebuild_palette()
            self._refresh_preview()
            return
        try:
            n = int(self.n_colors.get())
        except (ValueError, TypeError):
            return
        n = max(MIN_COLORS, min(MAX_COLORS, n))
        self.n_colors.set(n)
        while len(self.colors) < n:
            self.colors.append(next_suggested_color(self.colors))
        self.colors = self.colors[:n]
        self._knot_n = n
        self._knot_colors = list(self.colors)
        self._rebuild_palette()
        self._refresh_preview()

    def _edit_color(self, idx):
        color = cst.askcolor(self.colors[idx], parent=self,
                             title=_("Color %d") % (idx + 1))
        if color:
            self.colors[idx] = color
            if motif_kind(self._selected_id()) != "picture":
                self._knot_colors = list(self.colors)
            self._rebuild_palette()
            self._refresh_preview()

    def _read_size(self):
        try:
            n_colors = max(MIN_COLORS, min(MAX_COLORS, int(self.n_colors.get())))
            string_nb = max(3, int(self.string_nb.get()))
            row_nb = max(2, (int(self.row_nb.get()) // 2) * 2)
        except (ValueError, TypeError):
            return None
        return n_colors, string_nb, row_nb

    def _refresh_preview(self, event=None):
        size = self._read_size()
        if size is None:
            return
        n_colors, string_nb, row_nb = size
        motif_id = self._selected_id()
        if not motif_id:
            return
        strings, g_out, fil_noeud, motif = build_motif(
            motif_id, n_colors, string_nb, row_nb)
        colors = list(self.colors)
        while len(colors) < 2:
            colors.append("#141414")
        self.preview.delete("all")
        even_n = max(1, string_nb // 2)
        width_units = even_n + 0.5
        height_units = row_nb * 0.5 + 0.5
        max_w, max_h = 260, 260
        pad = 8
        r = min(12, (max_w - 2 * pad) / (2 * width_units),
                (max_h - 2 * pad) / (2 * height_units))
        r = max(3, r)
        for i, row in enumerate(motif):
            for j, cell in enumerate(row):
                fill = colors[cell] if cell < len(colors) else colors[0]
                if i % 2:
                    x = pad + 2 * r + j * 2 * r
                    y = pad + 2 * r + (i // 2) * 2 * r
                else:
                    x = pad + r + j * 2 * r
                    y = pad + r + (i // 2) * 2 * r
                self.preview.create_polygon(
                    x, y - r, x + r, y, x, y + r, x - r, y,
                    fill=fill, outline="#222222")
        bbox = self.preview.bbox("all")
        if bbox:
            self.preview.configure(scrollregion=[bbox[0] - 4, bbox[1] - 4,
                                                 bbox[2] + 4, bbox[3] + 4])

    def _ok(self):
        size = self._read_size()
        if size is None:
            return
        n_colors, string_nb, row_nb = size
        motif_id = self._selected_id()
        if not motif_id:
            return
        if motif_kind(motif_id) == "picture":
            n_colors = 2
            self.colors = self.colors[:2]
            while len(self.colors) < 2:
                self.colors.append(next_suggested_color(self.colors))
        else:
            self.colors = self.colors[:n_colors]
            while len(self.colors) < n_colors:
                self.colors.append(next_suggested_color(self.colors))
        strings, g_out, fil_noeud, motif = build_motif(
            motif_id, n_colors, string_nb, row_nb)
        self.result = (list(self.colors), string_nb, row_nb,
                       strings, g_out, fil_noeud, motif)
        self.destroy()

    def _cancel(self):
        self.result = None
        self.destroy()
