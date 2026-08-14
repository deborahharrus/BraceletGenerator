#! /usr/bin/python3
# -*- coding:Utf-8 -*-
"""
Bracelet Generator - An easy way to design friendship bracelet patterns
Copyright 2014-2017 Juliette Monsel <j_4321@protonmail.com>

Turn a colored diamond motif into knot instructions.

Two-color motifs use the original alternating-string method. Three or more
colors are solved by searching knot types so that each diamond matches
the painted color. Not every motif is knottable.
"""

from time import perf_counter
import random


MIN_COLORS = 2
MAX_COLORS = 8
SUGGESTED_COLORS = [
    "#2563eb",
    "#eab308",
    "#16a34a",
    "#9333ea",
    "#ea580c",
    "#0891b2",
    "#f43f5e",
    "#78716c",
]


def default_motif_colors(bg, fg, n=3):
    """Return n distinct colors starting with background and foreground."""
    colors = [bg, fg]
    for color in SUGGESTED_COLORS:
        if len(colors) >= n:
            break
        if color.lower() not in (bg.lower(), fg.lower()):
            colors.append(color)
    while len(colors) < n:
        colors.append("#808080")
    return colors[:n]


def next_suggested_color(existing):
    """Pick a default hex color that is not already in the palette."""
    used = {c.lower() for c in existing}
    for color in SUGGESTED_COLORS:
        if color.lower() not in used:
            return color
    return "#808080"


def row_pairs(row_idx, string_nb):
    """Return (left, right) string indices for each knot on a row."""
    if row_idx % 2 == 0:
        return [(2 * j, 2 * j + 1) for j in range(string_nb // 2)]
    n_knots = string_nb // 2 - 1 + string_nb % 2
    return [(2 * j + 1, 2 * j + 2) for j in range(n_knots)]


def knot_options(left_color, right_color, desired):
    """
    Knot types that make the diamond `desired`.

    Each option is (g_out, fil_noeud):
        g_out 0 = strings stay, 1 = strings swap
        fil_noeud 0 = left string knots, 1 = right string knots
    No-swap options are listed first (matches the two-color method).
    """
    options = []
    if left_color == desired:
        options.append((0, 0))
    if right_color == desired:
        options.append((0, 1))
    if left_color == desired:
        options.append((1, 0))
    if right_color == desired:
        options.append((1, 1))
    return options


def pair_color_choices(left_fixed, right_fixed, desired, n_colors):
    """Candidate (left, right) colors for a knot, in a search-friendly order."""
    if left_fixed is not None and right_fixed is not None:
        if left_fixed == desired or right_fixed == desired:
            return [(left_fixed, right_fixed)]
        return []

    candidates = []

    def add(left, right):
        if left != desired and right != desired:
            return
        if left_fixed is not None and left != left_fixed:
            return
        if right_fixed is not None and right != right_fixed:
            return
        pair = (left, right)
        if pair not in candidates:
            candidates.append(pair)

    for delta in range(1, n_colors):
        add(desired, (desired + delta) % n_colors)
        add((desired + delta) % n_colors, desired)
    add(desired, desired)
    for left in range(n_colors):
        for right in range(n_colors):
            add(left, right)
    return candidates


def simulate(strings, g_out, fil_noeud):
    """Return the diamond color indices produced by a knotting sequence."""
    current = list(strings)
    motif = []
    for i, row_g in enumerate(g_out):
        row = []
        nxt = current[:]
        pairs = row_pairs(i, len(current))
        for k, (left, right) in enumerate(pairs):
            fil = fil_noeud[i][k]
            row.append(current[left] if fil == 0 else current[right])
            if row_g[k] == 1:
                nxt[left], nxt[right] = current[right], current[left]
        current = nxt
        motif.append(row)
    return motif


def two_color_solution(motif, string_nb):
    """Original two-color method: ABAB strings and no-swap knots."""
    g_out = [[0] * len(row) for row in motif]
    fil_noeud = []
    for i, row in enumerate(motif):
        if i % 2:
            fil_noeud.append([int(not cell) for cell in row])
        else:
            fil_noeud.append([int(cell) for cell in row])
    strings = [i % 2 for i in range(string_nb)]
    return strings, g_out, fil_noeud


def _remap_used_colors(motif):
    used = sorted({cell for row in motif for cell in row})
    index = {old: new for new, old in enumerate(used)}
    mapped = [[index[cell] for cell in row] for row in motif]
    return used, mapped


def _heuristic_strings(n_colors, string_nb):
    """Likely starting string colorings (repeating palettes, doubles, ...)."""
    from itertools import permutations
    patterns = []
    seq = list(range(n_colors))
    for offset in range(n_colors):
        rot = seq[offset:] + seq[:offset]
        patterns.append([rot[i % n_colors] for i in range(string_nb)])
        rev = list(reversed(rot))
        patterns.append([rev[i % n_colors] for i in range(string_nb)])
        patterns.append([rot[(i // 2) % n_colors] for i in range(string_nb)])
    doubled = []
    for color in seq:
        doubled.extend([color, color])
    patterns.append([doubled[i % len(doubled)] for i in range(string_nb)])
    if n_colors <= 4:
        for perm in permutations(seq):
            patterns.append([perm[i % n_colors] for i in range(string_nb)])
    seen = set()
    unique = []
    for pattern in patterns:
        key = tuple(pattern)
        if key not in seen:
            seen.add(key)
            unique.append(pattern)
    return unique


def _first_row_strings(motif, n_colors, string_nb, limit=2500):
    """Initial colorings compatible with the first row of diamonds."""
    from itertools import product
    pairs = row_pairs(0, string_nb)
    pair_choices = []
    for k, _pair in enumerate(pairs):
        desired = motif[0][k]
        pair_choices.append([
            (left, right)
            for left in range(n_colors)
            for right in range(n_colors)
            if left == desired or right == desired
        ])
    used_positions = {i for pair in pairs for i in pair}
    leftovers = [i for i in range(string_nb) if i not in used_positions]
    count = 0
    for combo in product(*pair_choices):
        strings = [0] * string_nb
        for (left_i, right_i), (left, right) in zip(pairs, combo):
            strings[left_i] = left
            strings[right_i] = right
        extras = product(range(n_colors), repeat=len(leftovers)) if leftovers else [()]
        for extra in extras:
            if leftovers:
                for index, color in zip(leftovers, extra):
                    strings[index] = color
            yield strings[:]
            count += 1
            if count >= limit:
                return


def _dfs_knots(motif, strings, pairs_per_row, g_grid, f_grid, nodes,
               max_nodes, deadline, try_limit=None):
    """Search knot types for a fully assigned starting string coloring."""
    n_rows = len(motif)
    start_nodes = nodes[0]

    def dfs(row, knot_idx, current):
        nodes[0] += 1
        if nodes[0] > max_nodes or perf_counter() > deadline:
            return False
        if try_limit is not None and nodes[0] - start_nodes > try_limit:
            return False
        if row == n_rows:
            return True
        pairs = pairs_per_row[row]
        if knot_idx == len(pairs):
            return dfs(row + 1, 0, current)

        left_i, right_i = pairs[knot_idx]
        desired = motif[row][knot_idx]
        left, right = current[left_i], current[right_i]
        options = knot_options(left, right, desired)
        if not options:
            return False
        for g_out, fil_noeud in options:
            if g_out == 1:
                current[left_i], current[right_i] = right, left
            g_grid[row][knot_idx] = g_out
            f_grid[row][knot_idx] = fil_noeud
            if dfs(row, knot_idx + 1, current):
                return True
            current[left_i], current[right_i] = left, right
        return False

    return dfs(0, 0, strings[:])


def _solve_search(motif, n_colors, string_nb, time_limit=6.0, max_nodes=2500000):
    n_rows = len(motif)
    pairs_per_row = [row_pairs(i, string_nb) for i in range(n_rows)]
    g_grid = [[0] * len(pairs_per_row[i]) for i in range(n_rows)]
    f_grid = [[0] * len(pairs_per_row[i]) for i in range(n_rows)]
    deadline = perf_counter() + time_limit
    nodes = [0]

    def try_strings(initial, try_limit=20000):
        if _dfs_knots(motif, initial, pairs_per_row, g_grid, f_grid,
                      nodes, max_nodes, deadline, try_limit=try_limit):
            return (initial[:], [row[:] for row in g_grid],
                    [row[:] for row in f_grid])
        return None

    tried = set()
    for initial in _heuristic_strings(n_colors, string_nb):
        key = tuple(initial)
        if key in tried:
            continue
        tried.add(key)
        found = try_strings(initial)
        if found:
            return found
        if nodes[0] > max_nodes or perf_counter() > deadline:
            return None

    # Cheap extra starts from the first row, then a complete color+knot search.
    for initial in _first_row_strings(motif, n_colors, string_nb, limit=400):
        key = tuple(initial)
        if key in tried:
            continue
        tried.add(key)
        found = try_strings(initial, try_limit=8000)
        if found:
            return found
        if nodes[0] > max_nodes or perf_counter() > deadline:
            return None

    current = [None] * string_nb
    initial = [None] * string_nb
    found = []

    def dfs_assign(row, knot_idx, current, initial):
        nodes[0] += 1
        if nodes[0] > max_nodes or perf_counter() > deadline:
            return False
        if row == n_rows:
            filled = [0 if value is None else value for value in initial]
            found.append((filled, [row[:] for row in g_grid],
                          [row[:] for row in f_grid]))
            return True
        pairs = pairs_per_row[row]
        if knot_idx == len(pairs):
            return dfs_assign(row + 1, 0, current, initial)

        left_i, right_i = pairs[knot_idx]
        desired = motif[row][knot_idx]
        choices = pair_color_choices(current[left_i], current[right_i],
                                     desired, n_colors)
        old_cur_l, old_cur_r = current[left_i], current[right_i]
        old_ini_l, old_ini_r = initial[left_i], initial[right_i]
        for left, right in choices:
            for g_out, fil_noeud in knot_options(left, right, desired):
                current[left_i], current[right_i] = left, right
                if initial[left_i] is None:
                    initial[left_i] = left
                if initial[right_i] is None:
                    initial[right_i] = right
                if g_out == 1:
                    current[left_i], current[right_i] = right, left
                g_grid[row][knot_idx] = g_out
                f_grid[row][knot_idx] = fil_noeud
                if dfs_assign(row, knot_idx + 1, current, initial):
                    return True
                current[left_i], current[right_i] = old_cur_l, old_cur_r
                initial[left_i], initial[right_i] = old_ini_l, old_ini_r
        return False

    if dfs_assign(0, 0, current, initial) and found:
        return found[0]
    return None
    n_rows = len(motif)
    pairs_per_row = [row_pairs(i, string_nb) for i in range(n_rows)]
    g_grid = [[0] * len(pairs_per_row[i]) for i in range(n_rows)]
    f_grid = [[0] * len(pairs_per_row[i]) for i in range(n_rows)]
    deadline = perf_counter() + time_limit
    nodes = [0]

    def try_strings(initial):
        if _dfs_knots(motif, initial, pairs_per_row, g_grid, f_grid,
                      nodes, max_nodes, deadline):
            return (initial[:], [row[:] for row in g_grid],
                    [row[:] for row in f_grid])
        return None

    tried = set()
    for initial in _heuristic_strings(n_colors, string_nb):
        key = tuple(initial)
        if key in tried:
            continue
        tried.add(key)
        found = try_strings(initial)
        if found:
            return found
        if nodes[0] > max_nodes or perf_counter() > deadline:
            return None

    for initial in _first_row_strings(motif, n_colors, string_nb):
        key = tuple(initial)
        if key in tried:
            continue
        tried.add(key)
        found = try_strings(initial)
        if found:
            return found
        if nodes[0] > max_nodes or perf_counter() > deadline:
            return None

    current = [None] * string_nb
    initial = [None] * string_nb
    found = []

    def dfs_assign(row, knot_idx, current, initial):
        nodes[0] += 1
        if nodes[0] > max_nodes or perf_counter() > deadline:
            return False
        if row == n_rows:
            filled = [0 if value is None else value for value in initial]
            found.append((filled, [row[:] for row in g_grid],
                          [row[:] for row in f_grid]))
            return True
        pairs = pairs_per_row[row]
        if knot_idx == len(pairs):
            return dfs_assign(row + 1, 0, current, initial)

        left_i, right_i = pairs[knot_idx]
        desired = motif[row][knot_idx]
        choices = pair_color_choices(current[left_i], current[right_i],
                                     desired, n_colors)
        old_cur_l, old_cur_r = current[left_i], current[right_i]
        old_ini_l, old_ini_r = initial[left_i], initial[right_i]
        for left, right in choices:
            for g_out, fil_noeud in knot_options(left, right, desired):
                current[left_i], current[right_i] = left, right
                if initial[left_i] is None:
                    initial[left_i] = left
                if initial[right_i] is None:
                    initial[right_i] = right
                if g_out == 1:
                    current[left_i], current[right_i] = right, left
                g_grid[row][knot_idx] = g_out
                f_grid[row][knot_idx] = fil_noeud
                if dfs_assign(row, knot_idx + 1, current, initial):
                    return True
                current[left_i], current[right_i] = old_cur_l, old_cur_r
                initial[left_i], initial[right_i] = old_ini_l, old_ini_r
        return False

    if dfs_assign(0, 0, current, initial) and found:
        return found[0]
    return None


def solve_motif(motif, n_palette, string_nb, time_limit=6.0):
    """
    Find initial string colors and knot types for a painted motif.

    motif: rows of color indices into the palette
    n_palette: number of colors in the editor palette
    string_nb: number of bracelet strings

    Returns (string_colors, g_out, fil_noeud) using palette indices,
    or None if no solution is found in time.
    """
    if not motif or string_nb < 3:
        return None

    used, mapped = _remap_used_colors(motif)
    n_used = len(used)

    if n_used == 1:
        color = used[0]
        strings = [color] * string_nb
        g_out = [[0] * len(row) for row in motif]
        fil_noeud = [[0] * len(row) for row in motif]
        return strings, g_out, fil_noeud

    if n_used == 2:
        strings01, g_out, fil_noeud = two_color_solution(mapped, string_nb)
        strings = [used[c] for c in strings01]
        return strings, g_out, fil_noeud

    search_n = min(n_used, n_palette)
    result = _solve_search(mapped, search_n, string_nb, time_limit=time_limit)
    if result is None:
        return None
    strings_m, g_out, fil_noeud = result
    strings = [used[c] for c in strings_m]
    return strings, g_out, fil_noeud


def random_feasible_pattern(n_colors, string_nb, row_nb, rng=None):
    """
    Build a random bracelet that is always knottable.

    String colors and knot types are chosen first; the diamond motif is
    whatever those knots produce, so a solution is known by construction.
    """
    if rng is None:
        rng = random.Random()
    n_colors = max(MIN_COLORS, min(MAX_COLORS, int(n_colors)))
    string_nb = max(3, int(string_nb))
    row_nb = max(2, (int(row_nb) // 2) * 2)

    strings = [i % n_colors for i in range(string_nb)]
    rng.shuffle(strings)

    g_out = []
    fil_noeud = []
    motif = []
    current = strings[:]
    for i in range(row_nb):
        grow = []
        frow = []
        mrow = []
        nxt = current[:]
        for left, right in row_pairs(i, string_nb):
            g = rng.randrange(2)
            fil = rng.randrange(2)
            grow.append(g)
            frow.append(fil)
            mrow.append(current[left] if fil == 0 else current[right])
            if g == 1:
                nxt[left], nxt[right] = current[right], current[left]
        current = nxt
        g_out.append(grow)
        fil_noeud.append(frow)
        motif.append(mrow)
    return strings, g_out, fil_noeud, motif


def solution_to_import(solution, colors, string_nb):
    """Convert a solver result into the (fils, g_out, fil_noeud) import format."""
    strings, g_out, fil_noeud = solution
    fils = []
    for j in range(string_nb // 2):
        fils.append([colors[strings[2 * j]], colors[strings[2 * j + 1]]])
    if string_nb % 2:
        fils.append([colors[strings[-1]]])
    return fils, g_out, fil_noeud
