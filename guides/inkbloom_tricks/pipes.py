"""Pipes: website captions for the app's lesson, and the tricks.

The walkthrough is the app's own lesson (guides/lessons.json["pipes"], a 4x4 with three
pairs), drawn unchanged. The tricks use two 5x5 boards with four pairs, the size and pair
count the engine ships at 5x5 (inkbloom packages/engines/src/pipes/types.ts). Both have
exactly one answer, as every Inkbloom board does.

The rules (the engine's solver.ts): a pipe joins a pair's two markers through orthogonally
neighbouring squares, pipes never cross or pass through a marker, and every square ends up
under a pipe.

check() proves every caption with a small solver: a step called forced has exactly one
legal next square; a route called wrong leaves the board with no solution (and the
stranded squares or the stuck pair the caption names really are stranded or stuck); a
route called right is the board's one solution; finished boards cover every square.
"""

import json
import os
import re
import traceback

from guides.lesson import empty_board, put

LESSON = "pipes"

WALKTHROUGH = {
    "heading": "Solve one with us",
    "intro": "This four-by-four with three pairs is the puzzle from Inkbloom's own lesson. Each pipe's route follows from where the markers sit.",
    "steps": [
        {
            "title": "Pairs of markers",
            "caption": "Each marker has a twin of the same colour and shape: two circles, two triangles and two squares. Drag from a marker to its twin to lay a pipe. Pipes can't cross, and every square must end up under one.",
            "alt": "A four by four board with three pairs of markers and no pipes yet.",
        },
        {
            "title": "The circles",
            "caption": "With a triangle below it, the top-left circle can only head right, and the square marker under the next square keeps it on the top row. It turns down at the corner: turning sooner would strand the corner square.",
            "alt": "The circles' pipe runs along the top row and down into its twin.",
        },
        {
            "title": "The triangles",
            "caption": "A circle above and a square marker beside it leave the left triangle one way out: down. From there each square has one free way on, down the side and along the bottom. Turning up before the corner would strand the bottom-right square.",
            "alt": "The triangles' pipe runs down the left side, along the bottom and up into its twin.",
        },
        {
            "title": "The squares",
            "caption": "The square markers sit side by side, but joining them directly would leave the two squares beside them empty, and no other pipe can reach those. So their pipe loops through both, and now every square is covered.",
            "alt": "The squares' pipe loops through the middle of the board. Every square is covered.",
        },
        {
            "title": "Solved",
            "caption": "The counter reads 3 of 3 pipes connected and no square is left empty, so the puzzle is solved. To try a different route, tap a marker to clear its pipe.",
            "alt": "The solved board, with the counter reading 3 of 3 pipes connected.",
        },
    ],
}


# --- drawing -----------------------------------------------------------------------------

def _board(size, pairs, paths=(), sel=(), echo=(), bad=(), arrows=()):
    """pairs: [(a, b)] marker squares for pair 0, 1, ... paths: [(pair, [cells])]."""
    b = empty_board(size, size)
    marks = []
    for p, ends in enumerate(pairs):
        for i in ends:
            marks.append((i // size, i % size, {"marker": p}))
    b = put(b, marks)
    for tone, idx in (("echo", echo), ("selection", sel), ("violation", bad)):
        for i in idx:
            b["cells"][i]["wash"] = tone
    b["paths"] = [{"pair": p, "cells": list(cells)} for p, cells in paths]
    done = sum(1 for p, cells in paths if len(cells) > 1 and {cells[0], cells[-1]} == set(pairs[p]))
    b["chips"] = [{"label": f"{done} of {len(pairs)} pipes connected", "done": done == len(pairs)}]
    if arrows:
        b["arrows"] = [{"from": f, "to": t} for f, t in arrows]
    return b


def _i(size):
    return lambda r, c: r * size + c


at = _i(5)

# Board P, used for the first three tricks:
#     .  .  .  ◆  .
#     ●  ▲  ●  .  .
#     ▲  .  .  .  .
#     .  .  .  ◆  .
#     ■  .  .  .  ■
P_PAIRS = [(at(1, 0), at(1, 2)), (at(1, 1), at(2, 0)), (at(4, 0), at(4, 4)), (at(0, 3), at(3, 3))]
P_CIRCLE = [at(1, 0), at(0, 0), at(0, 1), at(0, 2), at(1, 2)]
P_TRIANGLE = [at(1, 1), at(2, 1), at(2, 2), at(3, 2), at(3, 1), at(3, 0), at(2, 0)]
P_TRIANGLE_SHORT = [at(1, 1), at(2, 1), at(2, 0)]
P_SQUARE = [at(4, 0), at(4, 1), at(4, 2), at(4, 3), at(4, 4)]
P_SQUARE_MIDDLE = [at(4, 0), at(3, 0), at(3, 1), at(3, 2), at(2, 2), at(2, 3), at(2, 4), at(3, 4), at(4, 4)]
P_DIAMOND = [at(0, 3), at(0, 4), at(1, 4), at(1, 3), at(2, 3), at(2, 4), at(3, 4), at(3, 3)]
P_SOLUTION = [P_CIRCLE, P_TRIANGLE, P_SQUARE, P_DIAMOND]

# Board Q, for the dead end:
#     .  .  .  ◆  .
#     ●  ●  .  .  .
#     .  ▲  .  .  ■
#     .  ◆  .  .  .
#     .  .  ▲  .  ■
Q_PAIRS = [(at(1, 0), at(1, 1)), (at(4, 2), at(2, 1)), (at(2, 4), at(4, 4)), (at(0, 3), at(3, 1))]
Q_CIRCLE = [at(1, 0), at(0, 0), at(0, 1), at(0, 2), at(1, 2), at(1, 1)]
Q_TRIANGLE_SHORT = [at(4, 2), at(3, 2), at(2, 2), at(2, 1)]
Q_TRIANGLE = [at(4, 2), at(4, 1), at(4, 0), at(3, 0), at(2, 0), at(2, 1)]
Q_SQUARE = [at(2, 4), at(3, 4), at(3, 3), at(4, 3), at(4, 4)]
Q_DIAMOND = [at(0, 3), at(0, 4), at(1, 4), at(1, 3), at(2, 3), at(2, 2), at(3, 2), at(3, 1)]
Q_SOLUTION = [Q_CIRCLE, Q_TRIANGLE, Q_SQUARE, Q_DIAMOND]
Q_SHUT_IN = [at(2, 0), at(3, 0), at(4, 0), at(4, 1)]

TRICKS = [
    {
        "id": "only-step",
        "heading": "Trick: Take the only step",
        "intro": "If a marker, or the end of a pipe you are drawing, has just one free neighbour, the pipe must go there.",
        "steps": [
            {
                "title": "One way out",
                "caption": "Look at the circle on the left edge. A triangle marker sits below it and another beside it, and pipes can't run through markers. That leaves one free neighbour, the square above, so the pipe must start there.",
                "alt": "The circle on the left edge and the square above it are highlighted, with an arrow pointing up.",
                "board": _board(5, P_PAIRS, sel=[at(1, 0), at(0, 0)], arrows=[(at(1, 0), at(0, 0))]),
            },
            {
                "title": "Ask again",
                "caption": "Ask the same question at the pipe's new end. The corner square leads only right, and the next square has a triangle under it, so the pipe carries on along the top.",
                "alt": "The circles' pipe has climbed into the corner and run two squares along the top row.",
                "board": _board(5, P_PAIRS, paths=[(0, P_CIRCLE[:4])], sel=[at(0, 1), at(0, 2)]),
            },
            {
                "title": "Home",
                "caption": "Now a diamond blocks the way ahead, so the pipe drops into its twin. Five squares, and not one of them was a choice.",
                "alt": "The circles' pipe is complete, dropping from the top row into its twin.",
                "board": _board(5, P_PAIRS, paths=[(0, P_CIRCLE)], sel=[at(1, 2)]),
            },
        ],
    },
    {
        "id": "hug-the-walls",
        "heading": "Trick: Hug the walls",
        "intro": "Pipes that run along the border and round its corners leave the middle open for everyone else.",
        "steps": [
            {
                "title": "Along the same edge",
                "caption": "The two square markers sit in the bottom corners, on the same edge, with three empty squares between them along the wall.",
                "alt": "The two square markers in the bottom corners are highlighted, and the bottom row between them lightly.",
                "board": _board(5, P_PAIRS, paths=[(0, P_CIRCLE)], sel=[at(4, 0), at(4, 4)], echo=[at(4, 1), at(4, 2), at(4, 3)]),
            },
            {
                "title": "Through the middle?",
                "caption": "Send their pipe up through the middle and the diamond is boxed in with the three bottom squares, cut off from its twin. This route can't be right.",
                "alt": "The squares' pipe loops through the middle; the three bottom squares it cuts off are highlighted in clay.",
                "board": _board(5, P_PAIRS, paths=[(0, P_CIRCLE), (2, P_SQUARE_MIDDLE)], bad=[at(4, 1), at(4, 2), at(4, 3)]),
            },
            {
                "title": "Along the wall",
                "caption": "Run it along the edge instead. Hugging the wall covers the bottom row and leaves the whole middle open for the triangles and diamonds.",
                "alt": "The squares' pipe runs straight along the bottom row.",
                "board": _board(5, P_PAIRS, paths=[(0, P_CIRCLE), (2, P_SQUARE)], sel=P_SQUARE),
            },
        ],
    },
    {
        "id": "pockets",
        "heading": "Trick: Don't wall off a pocket",
        "intro": "Every square must be filled, so a pocket only one pair can reach has to be wound through by that pair.",
        "steps": [
            {
                "title": "A tight corner",
                "caption": "Every empty square needs a pipe through it, in one side and out another. This one, wedged under the triangle, has only two open sides: the triangle marker above it and the square to its right.",
                "alt": "The empty square between the lower triangle and the bottom-left square marker is highlighted.",
                "board": _board(5, P_PAIRS, paths=[(0, P_CIRCLE), (2, P_SQUARE)], sel=[at(3, 0)], echo=[at(2, 0), at(3, 1)]),
            },
            {
                "title": "The short way strands it",
                "caption": "Join the triangles the short way and that square loses its triangle side. A pipe could come in from the right but never get out again, so it would stay empty.",
                "alt": "The triangles joined in two steps; the stranded square below them is highlighted in clay.",
                "board": _board(5, P_PAIRS, paths=[(0, P_CIRCLE), (2, P_SQUARE), (1, P_TRIANGLE_SHORT)], bad=[at(3, 0)]),
            },
            {
                "title": "Wind through it",
                "caption": "So the triangles take the long way home, winding through the pocket and into that corner square from the right.",
                "alt": "The triangles' pipe winds down through the pocket and into its twin from below.",
                "board": _board(5, P_PAIRS, paths=[(0, P_CIRCLE), (2, P_SQUARE), (1, P_TRIANGLE)], sel=[at(3, 0)]),
            },
            {
                "title": "Every square covered",
                "caption": "The diamonds take everything left, snaking down the right side, and every square is covered.",
                "alt": "The solved board: four pipes and no empty square.",
                "board": _board(5, P_PAIRS, paths=[(0, P_CIRCLE), (2, P_SQUARE), (1, P_TRIANGLE), (3, P_DIAMOND)]),
            },
        ],
    },
    {
        "id": "dead-ends",
        "heading": "Trick: A dead end means back up",
        "intro": "Every board has exactly one answer, so when a pipe can't get home, an earlier pipe took the wrong route.",
        "steps": [
            {
                "title": "A tidy shortcut",
                "caption": "Say you join the triangles the short way, up through the middle and left into the twin. It looks like a neat pipe.",
                "alt": "A new board. The triangles' pipe runs up the middle and left into its twin.",
                "board": _board(5, Q_PAIRS, paths=[(1, Q_TRIANGLE_SHORT)]),
            },
            {
                "title": "A dead end",
                "caption": "Now look at the lower diamond. It is shut in the bottom-left corner with four empty squares, and no route leads from there to its twin. The diamonds can never join.",
                "alt": "The lower diamond and the four empty squares shut in with it are highlighted in clay.",
                "board": _board(5, Q_PAIRS, paths=[(1, Q_TRIANGLE_SHORT)], bad=[at(3, 1)] + Q_SHUT_IN),
            },
            {
                "title": "Back up",
                "caption": "A dead end means an earlier pipe went wrong. Tap a triangle to clear its pipe, and send it round the corner instead, along the bottom and up the left side.",
                "alt": "The triangles' pipe now runs along the bottom and up the left edge.",
                "board": _board(5, Q_PAIRS, paths=[(1, Q_TRIANGLE)], sel=Q_TRIANGLE),
            },
            {
                "title": "The way through",
                "caption": "Now the diamonds have a way through the middle, and the rest falls into place with every square covered.",
                "alt": "The solved board: four pipes and no empty square.",
                "board": _board(5, Q_PAIRS, paths=[(0, Q_CIRCLE), (1, Q_TRIANGLE), (2, Q_SQUARE), (3, Q_DIAMOND)]),
            },
        ],
    },
]


# --- the rules -----------------------------------------------------------------------------

def _nbrs(rows, cols, i):
    r, c = divmod(i, cols)
    out = []
    if r > 0:
        out.append(i - cols)
    if r < rows - 1:
        out.append(i + cols)
    if c > 0:
        out.append(i - 1)
    if c < cols - 1:
        out.append(i + 1)
    return out


def _pairs_of(b):
    """[(a, b)] marker squares per pair index, in board order."""
    found = {}
    for i, c in enumerate(b["cells"]):
        if c.get("marker") is not None:
            found.setdefault(c["marker"], []).append(i)
    assert sorted(found) == list(range(len(found))), "pair indices run 0, 1, ..."
    for p, ends in found.items():
        assert len(ends) == 2, f"pair {p} has {len(ends)} markers"
    return [tuple(found[p]) for p in range(len(found))]


def _oriented(b):
    """{pair: (start, target, path cells from start)} for every pair; a pair without a pipe has [start]."""
    pairs = _pairs_of(b)
    out = {p: (a_, z, [a_]) for p, (a_, z) in enumerate(pairs)}
    for path in b.get("paths") or []:
        p, cells = path["pair"], path["cells"]
        a_, z = pairs[p]
        if cells[0] == z:
            a_, z = z, a_
        out[p] = (a_, z, list(cells))
    return out


def _done(state, p):
    a_, z, cells = state[p]
    return len(cells) > 1 and cells[-1] == z


def _occupied(b):
    state = _oriented(b)
    occ = {}
    for p, (a_, z, cells) in state.items():
        for i in cells + [z]:
            occ[i] = p
    return occ


def _free_steps(b, p):
    """Where pair p's pipe can go next from its head: empty squares, or its own twin."""
    state = _oriented(b)
    a_, z, cells = state[p]
    assert not _done(state, p)
    occ = _occupied(b)
    head = cells[-1]
    return [j for j in _nbrs(b["rows"], b["cols"], head) if j not in occ or j == z]


def _regions(b):
    occ = _occupied(b)
    n = b["rows"] * b["cols"]
    seen, out = set(), []
    for s in range(n):
        if s in occ or s in seen:
            continue
        reg, todo = set(), [s]
        while todo:
            x = todo.pop()
            if x in reg:
                continue
            reg.add(x)
            todo += [y for y in _nbrs(b["rows"], b["cols"], x) if y not in occ and y not in reg]
        seen |= reg
        out.append(reg)
    return out


def _stranded(b):
    """Empty regions no unfinished pipe can pass through: none touches both its head and its twin."""
    state = _oriented(b)
    out = []
    for reg in _regions(b):
        touch = {y for x in reg for y in _nbrs(b["rows"], b["cols"], x)} - reg
        if not any(not _done(state, p) and state[p][2][-1] in touch and state[p][1] in touch for p in state):
            out.append(reg)
    return out


def _dead_squares(b):
    """Empty squares with fewer than two usable sides (empty squares, or a live head or twin)."""
    state = _oriented(b)
    ends = set()
    for p in state:
        if not _done(state, p):
            ends |= {state[p][2][-1], state[p][1]}
    occ = _occupied(b)
    out = []
    for i in range(b["rows"] * b["cols"]):
        if i in occ:
            continue
        usable = [j for j in _nbrs(b["rows"], b["cols"], i) if j not in occ or j in ends]
        if len(usable) < 2:
            out.append(i)
    return out


def _can_reach(b, p):
    """Can pair p's head still reach its twin through empty squares?"""
    state = _oriented(b)
    a_, z, cells = state[p]
    occ = _occupied(b)
    seen, todo = set(), [cells[-1]]
    while todo:
        x = todo.pop()
        for y in _nbrs(b["rows"], b["cols"], x):
            if y == z:
                return True
            if y not in occ and y not in seen:
                seen.add(y)
                todo.append(y)
    return False


def _solutions(b, cap=3):
    """Every way to finish the board (up to cap), as {pair: path from its start}."""
    rows, cols = b["rows"], b["cols"]
    state = _oriented(b)
    owner = dict(_occupied(b))
    paths = {p: list(cells) for p, (a_, z, cells) in state.items()}
    target = {p: z for p, (a_, z, cells) in state.items()}
    done = {p: _done(state, p) for p in state}
    n = rows * cols
    found = []

    def usable_ok():
        for i in range(n):
            if i in owner:
                continue
            u = 0
            for j in _nbrs(rows, cols, i):
                if j not in owner:
                    u += 1
                else:
                    q = owner[j]
                    if not done[q] and (j == paths[q][-1] or j == target[q]):
                        u += 1
            if u < 2:
                return False
        return True

    def go():
        if len(found) >= cap:
            return
        best = None
        for p in paths:
            if done[p]:
                continue
            h = paths[p][-1]
            moves = [j for j in _nbrs(rows, cols, h) if j not in owner or j == target[p]]
            if best is None or len(moves) < len(best[1]):
                best = (p, moves)
        if best is None:
            if len(owner) == n:
                found.append({p: list(c) for p, c in paths.items()})
            return
        p, moves = best
        for j in moves:
            if j == target[p]:
                paths[p].append(j)
                done[p] = True
                if usable_ok():
                    go()
                done[p] = False
                paths[p].pop()
            else:
                owner[j] = p
                paths[p].append(j)
                if usable_ok():
                    go()
                paths[p].pop()
                del owner[j]

    go()
    return found


# --- checks ------------------------------------------------------------------------------

def _style(where, text, limit=50):
    assert "—" not in text and "–" not in text, f"{where}: has a dash"
    assert len(text.split()) <= limit, f"{where}: {len(text.split())} words"
    low = text.lower()
    for word in ("color", "center", " cell", "click"):
        assert word not in low, f"{where}: says {word.strip()!r}"


def _well_formed(where, b):
    rows, cols = b["rows"], b["cols"]
    assert len(b["cells"]) == rows * cols, f"{where}: {len(b['cells'])} cells for {rows}x{cols}"
    for i, c in enumerate(b["cells"]):
        assert set(c) <= {"marker", "wash"}, f"{where}: square {i} has {sorted(c)}"
        assert c.get("wash") in (None, "selection", "echo", "violation"), where
    pairs = _pairs_of(b)
    markers = {i for ab in pairs for i in ab}
    used = {}
    for path in b.get("paths") or []:
        p, cells = path["pair"], path["cells"]
        assert 0 <= p < len(pairs), f"{where}: a pipe for a missing pair"
        assert cells and cells[0] in pairs[p], f"{where}: pair {p}'s pipe doesn't start at its marker"
        assert len(set(cells)) == len(cells), f"{where}: pair {p}'s pipe visits a square twice"
        for x, y in zip(cells, cells[1:]):
            assert y in _nbrs(rows, cols, x), f"{where}: pair {p}'s pipe jumps from {x} to {y}"
        for k, x in enumerate(cells):
            assert 0 <= x < rows * cols, where
            if k and x in markers:
                assert x in pairs[p] and k == len(cells) - 1, f"{where}: pair {p}'s pipe runs through a marker at {x}"
            assert x not in used, f"{where}: pipes {used.get(x)} and {p} cross at {x}"
            used[x] = p
    complete = sum(_done(_oriented(b), p) for p in range(len(pairs)))
    chips = b.get("chips")
    assert chips and chips[0]["label"] == f"{complete} of {len(pairs)} pipes connected", f"{where}: the counter"
    assert chips[0]["done"] == (complete == len(pairs)), where
    for a_ in b.get("arrows") or []:
        assert a_["to"] in _nbrs(rows, cols, a_["from"]), f"{where}: an arrow between squares that don't touch"


def _solved(b):
    state = _oriented(b)
    return all(_done(state, p) for p in state) and len(_occupied(b)) == b["rows"] * b["cols"]


def _paths(b):
    return {p["pair"]: p["cells"] for p in b.get("paths") or []}


def _washed(b, tone="selection"):
    return sorted(i for i, c in enumerate(b["cells"]) if c.get("wash") == tone)


def _with_paths(b, extra):
    """The same board with these pipes added (or replaced): {pair: cells}."""
    nb = dict(b)
    mine = {p["pair"]: p["cells"] for p in b.get("paths") or []}
    mine.update(extra)
    nb["paths"] = [{"pair": p, "cells": c} for p, c in sorted(mine.items())]
    return nb


def _same(x, y):
    """The same pipe, drawn from either end."""
    return list(x) == list(y) or list(x) == list(y)[::-1]


def _the_answer(b):
    sols = _solutions(b)
    assert len(sols) == 1, f"{len(sols)} solutions"
    return sols[0]


def _check_walkthrough(steps):
    assert len(WALKTHROUGH["steps"]) == len(steps), "one caption per lesson step"
    B = [s["board"] for s in steps]
    for k, b in enumerate(B):
        _well_formed(f"walkthrough {k + 1}", b)
    w = _i(4)
    pairs = _pairs_of(B[0])
    assert len(pairs) == 3 and not B[0]["paths"], "three pairs, no pipes yet"
    answer = _the_answer(B[0])
    assert _solved(B[3]) and _solved(B[4]) and B[3]["paths"] == B[4]["paths"], "steps 4 and 5 are the solved board"
    for p, cells in _paths(B[4]).items():
        assert answer[p] == cells, f"pair {p} differs from the one answer"

    # 2: the circle (pair 0, top left): one free neighbour, then one again; turning down early strands the corner
    circle = _paths(B[1])[0]
    assert list(_paths(B[1])) == [0] and circle[0] == w(0, 0)
    assert w(1, 0) in pairs[1], "a triangle below the circle"
    assert _free_steps(B[0], 0) == [w(0, 1)]
    step = _with_paths(B[0], {0: circle[:2]})
    assert w(1, 1) in pairs[2] and _free_steps(step, 0) == [w(0, 2)], "a square marker under the next square"
    early = _with_paths(B[0], {0: [w(0, 0), w(0, 1), w(0, 2), w(1, 2), w(1, 3)]})
    assert {w(0, 3)} in _stranded(early) and not _solutions(early), "turning down early strands the corner"
    assert circle == [w(0, 0), w(0, 1), w(0, 2), w(0, 3), w(1, 3)], "it turns down at the corner"

    # 3: the triangle (pair 1): out only downwards, one way on each square to the bottom row's third square
    tri = _paths(B[2])[1]
    assert tri[0] == w(1, 0)
    assert w(0, 0) in pairs[0] and w(1, 1) in pairs[2], "a circle above, a square marker beside"
    for k in range(1, 5):
        assert _free_steps(_with_paths(B[1], {1: tri[:k]}), 1) == [tri[k]], f"the triangle's step {k} is its only one"
    assert len(_free_steps(_with_paths(B[1], {1: tri[:5]}), 1)) == 2, "the one real choice, before the corner"
    up_early = _with_paths(B[1], {1: tri[:5] + [w(2, 2), w(2, 3)]})
    assert {w(3, 3)} in _stranded(up_early) and not _solutions(up_early), "turning up early strands the corner"

    # 4: the squares (pair 2) side by side; joining directly leaves the two squares beside them unreachable
    assert w(2, 1) in _nbrs(4, 4, w(1, 1)) and set(pairs[2]) == {w(1, 1), w(2, 1)}
    direct = _with_paths(B[2], {2: [w(1, 1), w(2, 1)]})
    assert {w(1, 2), w(2, 2)} in _stranded(direct) and not _solutions(direct)
    assert set(_paths(B[3])[2]) >= {w(1, 2), w(2, 2)}

    # 5: the counter
    assert B[4]["chips"] == [{"label": "3 of 3 pipes connected", "done": True}]


def _check_tricks():
    assert 3 <= len(TRICKS) <= 5
    ids = [t["id"] for t in TRICKS]
    assert len(set(ids)) == len(ids)
    for t in TRICKS:
        assert 2 <= len(t["steps"]) <= 4, t["id"]
        _style(t["id"] + " intro", t["intro"], 30)
        assert len(re.findall(r"[.!?](?:\s|$)", t["intro"])) == 1, f"{t['id']}: the intro is one sentence"
        for k, s in enumerate(t["steps"]):
            _well_formed(f"{t['id']} {k + 1}", s["board"])
            _style(f"{t['id']} {k + 1}", s["caption"])
            assert s["title"] and s["alt"], f"{t['id']} {k + 1}"
    T = {t["id"]: [s["board"] for s in t["steps"]] for t in TRICKS}

    # both boards: four pairs on a 5x5, exactly one answer, and the solved pictures are it
    empty_p = _board(5, P_PAIRS)
    empty_q = _board(5, Q_PAIRS)
    for name, empty, sol in (("P", empty_p, P_SOLUTION), ("Q", empty_q, Q_SOLUTION)):
        assert len(_pairs_of(empty)) == 4
        ans = _the_answer(empty)
        assert all(_same(ans[p], sol[p]) for p in range(4)), f"board {name}'s answer"
    for b in (T["pockets"][3], T["dead-ends"][3]):
        assert _solved(b)
    # every pipe drawn as right is part of its board's answer
    for tid in ("only-step", "hug-the-walls", "pockets"):
        for k, b in enumerate(T[tid]):
            if _washed(b, "violation"):
                continue
            for p, cells in _paths(b).items():
                assert P_SOLUTION[p][:len(cells)] == cells, f"{tid} {k + 1}: pair {p} strays from the answer"

    # take the only step: the circle's first step, then the corner and the top row, then home
    b = T["only-step"]
    circle_start = P_PAIRS[0][0]
    assert circle_start == at(1, 0) and circle_start % 5 == 0, "the circle on the left edge"
    assert at(2, 0) in P_PAIRS[1] and at(1, 1) in P_PAIRS[1], "a triangle below it and one beside it"
    assert _free_steps(empty_p, 0) == [at(0, 0)] == [b[0]["arrows"][0]["to"]]
    assert _washed(b[0]) == sorted([at(1, 0), at(0, 0)])
    for k in range(1, len(P_CIRCLE) - 1):
        assert _free_steps(_with_paths(empty_p, {0: P_CIRCLE[:k + 1]}), 0) == [P_CIRCLE[k + 1]], f"circle step {k + 1}"
    assert _paths(b[1])[0] == P_CIRCLE[:4] and at(1, 1) in P_PAIRS[1], "a triangle under the second top square"
    assert at(0, 3) in P_PAIRS[3], "a diamond ahead"
    assert _paths(b[2])[0] == P_CIRCLE and len(P_CIRCLE) == 5

    # hug the walls: the squares share the bottom edge; the middle route seals the bottom row
    b = T["hug-the-walls"]
    assert set(P_PAIRS[2]) == {at(4, 0), at(4, 4)} and _washed(b[0]) == [at(4, 0), at(4, 4)]
    sealed = {at(4, 1), at(4, 2), at(4, 3)}
    assert set(_washed(b[0], "echo")) == sealed == set(_washed(b[1], "violation"))
    assert sealed in _stranded(b[1]), "no pipe can pass through the bottom row"
    assert not _solutions(b[1]), "the middle route has no answer"
    assert _paths(b[2])[2] == P_SQUARE and all(i // 5 == 4 for i in P_SQUARE)
    assert len(_solutions(b[2])) == 1

    # pockets: the square under the lower triangle has two usable sides; the short way kills it
    b = T["pockets"]
    corner = at(3, 0)
    state = _with_paths(empty_p, {0: P_CIRCLE, 2: P_SQUARE})
    assert _paths(b[0]) == _paths(state)
    occ = _occupied(b[0])
    sides = [j for j in _nbrs(5, 5, corner) if j not in occ or j in P_PAIRS[1]]
    assert sides == [at(2, 0), at(3, 1)], "the triangle marker above it and the square to its right"
    assert corner - 5 in P_PAIRS[1], "wedged under the triangle"
    assert corner in _dead_squares(b[1]) and not _solutions(b[1]), "the short way strands it"
    assert P_TRIANGLE[-2:] == [corner, at(2, 0)] and P_TRIANGLE[-3] == at(3, 1), "into the corner from the right"
    assert len(_solutions(b[2])) == 1
    assert all(i % 5 >= 3 for i in P_DIAMOND), "the diamonds keep to the right side"

    # dead ends: the triangles' short route shuts the lower diamond in with four squares
    b = T["dead-ends"]
    assert _paths(b[0]) == {1: Q_TRIANGLE_SHORT} and not _solutions(b[0])
    steps = [y - x for x, y in zip(Q_TRIANGLE_SHORT, Q_TRIANGLE_SHORT[1:])]
    assert steps == [-5, -5, -1] and Q_TRIANGLE_SHORT[-1] in Q_PAIRS[1], "up, up, then left into the twin"
    assert not _can_reach(b[0], 3), "the diamonds can't join"
    lower = at(3, 1)
    assert lower in Q_PAIRS[3] and _washed(b[1], "violation") == sorted([lower] + Q_SHUT_IN)
    # the diamond's whole reachable area is that corner
    occ = _occupied(b[0])
    reach, todo = set(), [lower]
    while todo:
        x = todo.pop()
        for y in _nbrs(5, 5, x):
            if y not in occ and y not in reach:
                reach.add(y)
                todo.append(y)
    assert reach == set(Q_SHUT_IN) and Q_PAIRS[3][0] not in {y for x in reach for y in _nbrs(5, 5, x)}
    assert _paths(b[2]) == {1: Q_TRIANGLE} and len(_solutions(b[2])) == 1, "the corner route leads to the answer"
    assert Q_TRIANGLE[1:3] == [at(4, 1), at(4, 0)] and all(i % 5 == 0 for i in Q_TRIANGLE[2:5]), "along the bottom and up the left"
    assert _solved(b[3]) and _paths(b[3]) == dict(enumerate(Q_SOLUTION))
    assert at(2, 2) in Q_DIAMOND and at(3, 2) in Q_DIAMOND, "the diamonds go through the middle"


def _lesson_steps():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(here, "lessons.json"), encoding="utf-8") as f:
        return json.load(f)[LESSON]["steps"]


def _check():
    for k, s in enumerate(WALKTHROUGH["steps"]):
        _style(f"walkthrough {k + 1}", s["caption"])
        assert s["title"] and s["alt"], f"walkthrough {k + 1}"
    _style("walkthrough intro", WALKTHROUGH["intro"], 30)
    _check_walkthrough(_lesson_steps())
    _check_tricks()


def check():
    """Raise AssertionError, naming the game and the claim, if any picture teaches something false."""
    try:
        _check()
    except AssertionError as err:
        where = traceback.extract_tb(err.__traceback__)[-1]
        raise AssertionError(f"{LESSON}: {str(err) or where.line} (line {where.lineno})") from None
