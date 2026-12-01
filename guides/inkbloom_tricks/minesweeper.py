"""Minesweeper: website captions for the app's lesson, and the tricks.

The walkthrough is the app's own lesson (guides/lessons.json["minesweeper"], a 5x5 with
three mines), drawn unchanged. The tricks are small boards of their own, each laid from a
real mine layout so every number in a picture is the true count around it.

Pictures follow the lesson: a covered square is kind "covered", a flag is a covered square
with mark "flag", an opened square shows its count (blank for 0) in the app's tones:
1 indigo, 2 sage, 3 clay, 4 ink (apps/mobile/src/features/minesweeper/MinesweeperBoard.tsx).

check() proves every caption by brute force: it lists every placement of mines under the
covered squares that agrees with the numbers shown, and asserts that a square called a mine
is a mine in all of them and a square called safe is safe in all of them. Every flag in
every picture is proved the same way, from the numbers alone.
"""

import itertools
import json
import os
import re
import traceback

from guides.lesson import board_from_art, merge

LESSON = "minesweeper"

WALKTHROUGH = {
    "heading": "Solve one with us",
    "intro": "This five-by-five with three mines is the board from Inkbloom's own lesson. Every move comes from reading a number.",
    "steps": [
        {
            "title": "A covered field",
            "caption": "Mines hide under a few of these squares, and every other square is safe. Tap any square to uncover it: your first tap is always safe.",
            "alt": "A five by five board with every square covered.",
        },
        {
            "title": "The first tap",
            "caption": "The first tap landed on a square with no mines around it, so the game opened all its neighbours for you, and theirs, until numbers fenced the open area in.",
            "alt": "Most of the board is open, edged by 1s and a 3; five squares at the bottom right are still covered.",
        },
        {
            "title": "A 1 with one choice",
            "caption": "Each number counts the mines in the eight squares around it, corners included. This 1 on the right edge touches only one covered square, so that square must be its mine.",
            "alt": "A 1 on the right edge and the one covered square below it are highlighted.",
        },
        {
            "title": "Flag it",
            "caption": "Long-press to plant a flag on a mine, as here. Down at the bottom, this 1 also touches just one covered square, so that square is a mine too.",
            "alt": "A flag on the right edge. A 1 in the bottom row and the covered square beside it are highlighted.",
        },
        {
            "title": "A satisfied 1",
            "caption": "With both flags down, look at this 1: it already touches a flag, its one mine. So its other covered neighbour is safe. Tap the 1 to open every unflagged square around it.",
            "alt": "Two flags. A 1 beside the top flag and the covered square below that flag are highlighted.",
        },
        {
            "title": "Another safe square",
            "caption": "That opened a 2. This 1 also touches a flag already, the one below it, so its last covered neighbour, down to the right, is safe too.",
            "alt": "A new 2 on the right edge. A 1 above the bottom flag and a covered square in the bottom row are highlighted.",
        },
        {
            "title": "The last mine",
            "caption": "It opened another 2. This 2 touches one flag and one covered square, and it needs two mines, so the covered square is the last mine.",
            "alt": "A 2 in the bottom row and the covered corner square beside it are highlighted.",
        },
        {
            "title": "Cleared",
            "caption": "Three flags, and every safe square is open: the field is clear. Every move came from a number, never a guess, and every Inkbloom board can be solved that way.",
            "alt": "The finished board: three flags, every other square open.",
        },
    ],
}


# --- drawing -----------------------------------------------------------------------------

TONES = {1: "indigo", 2: "sage", 3: "clay", 4: "ink"}


def _neighbours(rows, cols, i):
    r, c = divmod(i, cols)
    out = []
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if (dr or dc) and 0 <= r + dr < rows and 0 <= c + dc < cols:
                out.append((r + dr) * cols + c + dc)
    return out


def _board(layout, state, sel=(), echo=(), bad=()):
    """layout: '*' mine, '.' safe. state: 'o' opened, 'c' covered, 'f' flagged.
    Opened squares show their true count around the layout's mines."""
    rows, cols = len(layout), len(layout[0])
    mines = {r * cols + c for r, line in enumerate(layout) for c, ch in enumerate(line) if ch == "*"}

    def read(ch, r, c):
        i = r * cols + c
        if ch == "o":
            assert i not in mines, f"opened a mine at {r + 1},{c + 1}"
            n = sum(j in mines for j in _neighbours(rows, cols, i))
            return {"value": str(n), "tone": TONES[n]} if n else {}
        if ch == "f":
            return {"kind": "covered", "mark": "flag"}
        assert ch == "c", ch
        return {"kind": "covered"}

    b = board_from_art(state, read)
    b = merge(b, echo, {"wash": "echo"})
    b = merge(b, sel, {"wash": "selection"})
    b = merge(b, bad, {"wash": "violation"})
    return b


def _i(cols):
    return lambda r, c: r * cols + c


# Lonely 1, then satisfied numbers: one board, five mines.
FIELD_A = [".....", ".....", ".*...", "...**", "..*.*"]
a = _i(5)
A_OPEN = ["ooooo", "ooooo", "ccooo", "ccccc", "ccccc"]
A_FLAG1 = ["ooooo", "ooooo", "cfooo", "ccccc", "ccccc"]
A_FLAG3 = ["ooooo", "ooooo", "cfooo", "cccff", "ccccc"]
A_CHORD = ["ooooo", "ooooo", "cfooo", "cooff", "ccccc"]
A_LEFT = ["ooooo", "ooooo", "ofooo", "cooff", "ccccc"]

# Compare neighbours: a 4 at the corner of the open ground, a 1 above it.
FIELD_B = [".....", "...*.", ".....", ".***.", "....."]
B_OPEN = ["ooocc", "ooocc", "ooocc", "ccccc", "ccccc"]
B_FLAGS = ["ooocc", "ooocc", "ooocc", "cfffc", "ccccc"]
B_SAFE = ["ooooc", "ooocc", "ooocc", "cfffc", "ccccc"]

# The 1-2 pattern: a straight wall of numbers, 1 1 2 1 1.
FIELD_C = [".....", ".*.*.", ".....", ".....", "....."]
C_OPEN = ["ccccc", "ccccc", "ooooo", "ooooo", "ooooo"]
C_FLAG = ["ccccc", "cccfc", "ooooo", "ooooo", "ooooo"]
C_SAFE = ["ccccc", "occfc", "ooooo", "ooooo", "ooooo"]

# The 1-1 pattern: a wall of six 1s from edge to edge.
FIELD_D = ["......", ".*..*.", "......", "......", "......"]
d = _i(6)
D_OPEN = ["cccccc", "cccccc", "oooooo", "oooooo", "oooooo"]
D_LEFT = ["cccccc", "ccoccc", "oooooo", "oooooo", "oooooo"]
D_RIGHT = ["cccccc", "ccoocc", "oooooo", "oooooo", "oooooo"]

TRICKS = [
    {
        "id": "lonely-one",
        "heading": "Trick: A lonely 1",
        "intro": "A number that touches exactly as many covered squares as it shows is pointing straight at its mines.",
        "steps": [
            {
                "title": "Count its covered squares",
                "caption": "Count the covered squares around this 1. Of its eight neighbours, only one is still covered, down to the left. The 1's mine has nowhere else to be.",
                "alt": "A 1 in the second row and the single covered square touching it are highlighted.",
                "board": _board(FIELD_A, A_OPEN, sel=[a(1, 2), a(2, 1)]),
            },
            {
                "title": "Flag it",
                "caption": "Long-press that square to plant a flag. A flag marks a mine you have proved, and a flagged square can't be opened by a stray tap.",
                "alt": "A flag now stands on that square.",
                "board": _board(FIELD_A, A_FLAG1, sel=[a(2, 1)]),
            },
            {
                "title": "Bigger numbers too",
                "caption": "The same count works for any number. This 2 on the right edge touches just two covered squares, so both are mines: flag them both.",
                "alt": "A 2 on the right edge and the two flagged squares below it are highlighted.",
                "board": _board(FIELD_A, A_FLAG3, sel=[a(2, 4), a(3, 3), a(3, 4)]),
            },
        ],
    },
    {
        "id": "satisfied",
        "heading": "Trick: Satisfied numbers open the rest",
        "intro": "When a number already touches as many flags as it shows, every other square around it is safe.",
        "steps": [
            {
                "title": "Two flags for a 2",
                "caption": "This 2 already touches two flags, so it has all its mines. Its other covered neighbours, the two squares below it, must be safe.",
                "alt": "A 2 is highlighted, its two flags lightly, and the two covered squares below it.",
                "board": _board(FIELD_A, A_FLAG3, sel=[a(2, 2), a(3, 1), a(3, 2)], echo=[a(2, 1), a(3, 3)]),
            },
            {
                "title": "Tap the number",
                "caption": "Tap the 2 itself and every unflagged square around it opens at once. It trusts your flags, so a wrong flag would open a mine: flag only what you have proved.",
                "alt": "The two squares below the 2 are open, showing a 2 and a 3.",
                "board": _board(FIELD_A, A_CHORD, sel=[a(2, 2), a(3, 1), a(3, 2)]),
            },
            {
                "title": "One flag, two 1s",
                "caption": "The two 1s on the left both touch the first flag, so they are satisfied too. Tap either one and the last covered square beside them opens.",
                "alt": "Two 1s on the left edge and the newly opened square below them are highlighted.",
                "board": _board(FIELD_A, A_LEFT, sel=[a(1, 0), a(1, 1), a(2, 0)]),
            },
        ],
    },
    {
        "id": "compare",
        "heading": "Trick: Compare neighbours",
        "intro": "Two numbers side by side share most of their squares, and the difference between them tells you where the extra mines are.",
        "steps": [
            {
                "title": "Nothing works alone",
                "caption": "No number here can be read on its own: each still needs mines, and touches more covered squares than that. So compare two neighbours, like this 4 and the 1 above it.",
                "alt": "A 4 at the corner of the open area and the 1 above it are highlighted.",
                "board": _board(FIELD_B, B_OPEN, sel=[a(1, 2), a(2, 2)]),
            },
            {
                "title": "What they share",
                "caption": "They share two covered squares, and the 1 allows at most one mine there. The 4 needs four, so its three squares below must all be mines.",
                "alt": "The two shared covered squares are lightly highlighted; the three squares below the 4 are highlighted.",
                "board": _board(FIELD_B, B_OPEN, sel=[a(3, 1), a(3, 2), a(3, 3)], echo=[a(1, 3), a(2, 3)]),
            },
            {
                "title": "Flag the three",
                "caption": "Flag all three. The 4 then needs one more mine, and it can only be in the shared pair. That mine is the 1's only one.",
                "alt": "Three flags below the 4; the shared pair is lightly highlighted.",
                "board": _board(FIELD_B, B_FLAGS, sel=[a(3, 1), a(3, 2), a(3, 3)], echo=[a(1, 3), a(2, 3)]),
            },
            {
                "title": "The 1's other square",
                "caption": "So the 1's last covered square, above and to the right of it, is safe. Tap it open.",
                "alt": "The square above and right of the 1 is now open, showing a 1.",
                "board": _board(FIELD_B, B_SAFE, sel=[a(0, 3)]),
            },
        ],
    },
    {
        "id": "one-two",
        "heading": "Trick: The 1-2 pattern",
        "intro": "Along a wall, a 1 beside a 2 means the square past the 2 holds a mine.",
        "steps": [
            {
                "title": "A 1 beside a 2",
                "caption": "These numbers line a straight wall: covered squares above, open ground below. Look at the 1 beside the 2. Each touches three covered squares, and two of those are shared.",
                "alt": "A row of numbers, 1 1 2 1 1, under two covered rows. The second 1 and the 2 are highlighted.",
                "board": _board(FIELD_C, C_OPEN, sel=[a(2, 1), a(2, 2)]),
            },
            {
                "title": "The 2's extra mine",
                "caption": "The 1 allows at most one mine in the shared pair. The 2 needs two, so its other mine must be in the square past it, above and to the right.",
                "alt": "The shared pair above the 1 and 2 is lightly highlighted; the square above and right of the 2 is highlighted.",
                "board": _board(FIELD_C, C_OPEN, sel=[a(1, 3)], echo=[a(1, 1), a(1, 2)]),
            },
            {
                "title": "Flag it",
                "caption": "Long-press to flag it. Now the 2 needs one more mine, and only the shared pair is left for it, so that pair holds exactly one: the 1's only mine.",
                "alt": "A flag above and right of the 2; the shared pair is lightly highlighted.",
                "board": _board(FIELD_C, C_FLAG, sel=[a(1, 3)], echo=[a(1, 1), a(1, 2)]),
            },
            {
                "title": "And one safe square",
                "caption": "That leaves the 1's third covered square, on the far side, with no mine. Tap it open.",
                "alt": "The square above and left of the 1 is now open, showing a 1.",
                "board": _board(FIELD_C, C_SAFE, sel=[a(1, 0)]),
            },
        ],
    },
    {
        "id": "one-one",
        "heading": "Trick: The 1-1 pattern",
        "intro": "Starting from the end of a wall, two 1s side by side mean the square past the second 1 is safe.",
        "steps": [
            {
                "title": "Two 1s at the end",
                "caption": "This wall of 1s starts at the board's left edge. The 1 at the end touches only two covered squares; the 1 beside it touches those two and one more.",
                "alt": "A row of six 1s under two covered rows. The two 1s at the left end are highlighted.",
                "board": _board(FIELD_D, D_OPEN, sel=[d(2, 0), d(2, 1)]),
            },
            {
                "title": "One mine for both",
                "caption": "The end 1's mine is in one of its two squares, and both of those touch the second 1 too. That is the second 1's only mine, so its third square can't hold one.",
                "alt": "The two covered squares above the end 1 are lightly highlighted; the third square along is highlighted.",
                "board": _board(FIELD_D, D_OPEN, sel=[d(1, 2)], echo=[d(1, 0), d(1, 1)]),
            },
            {
                "title": "Open it",
                "caption": "Tap that square open. It is safe, and its number is one more clue to work with.",
                "alt": "The third square along is open, showing a 1.",
                "board": _board(FIELD_D, D_LEFT, sel=[d(1, 2)]),
            },
            {
                "title": "From the other end",
                "caption": "The wall's right end works the same way. Its last two 1s make the third square from that end safe as well.",
                "alt": "The two 1s at the right end are lightly highlighted, and the square opened above them is highlighted.",
                "board": _board(FIELD_D, D_RIGHT, sel=[d(1, 3)], echo=[d(2, 4), d(2, 5)]),
            },
        ],
    },
]


# --- reading a board ---------------------------------------------------------------------

def _covered(b, i):
    return b["cells"][i].get("kind") == "covered"


def _flag(b, i):
    return b["cells"][i].get("mark") == "flag"


def _count(b, i):
    """The number on an opened square (0 when blank)."""
    assert not _covered(b, i), f"square {i} is covered"
    return int(b["cells"][i].get("value") or 0)


def _around(b, i):
    return _neighbours(b["rows"], b["cols"], i)


def _cov_around(b, i, flags=True):
    return [j for j in _around(b, i) if _covered(b, j) and (flags or not _flag(b, j))]


def _flags_around(b, i):
    return [j for j in _around(b, i) if _flag(b, j)]


def _configs(b, numbers=None, flags_are_mines=False):
    """Every set of mined covered squares that agrees with these numbers (all of them by default).
    Only squares touching one of the numbers are free; flags are mines only when asked."""
    n = len(b["cells"])
    if numbers is None:
        numbers = [i for i in range(n) if not _covered(b, i)]
    free = sorted({j for i in numbers for j in _around(b, i) if _covered(b, j) and not (flags_are_mines and _flag(b, j))})
    fixed = {j for j in range(n) if flags_are_mines and _flag(b, j)}
    assert len(free) <= 16, "too many squares to enumerate"
    out = []
    for bits in itertools.product((0, 1), repeat=len(free)):
        mines = fixed | {j for j, x in zip(free, bits) if x}
        if all(sum(j in mines for j in _around(b, i)) == _count(b, i) for i in numbers):
            out.append(mines)
    assert out, "no mine layout agrees with these numbers"
    return out


def _always_mine(b, squares, **kw):
    cfg = _configs(b, **kw)
    return all(all(s in m for m in cfg) for s in squares)


def _always_safe(b, squares, **kw):
    cfg = _configs(b, **kw)
    return all(all(s not in m for m in cfg) for s in squares)


def _single_moves(b):
    """Squares settled by one number on its own (with flags counted as mines)."""
    out = []
    for i in range(len(b["cells"])):
        if _covered(b, i):
            continue
        cov = _cov_around(b, i, flags=False)
        if not cov:
            continue
        need = _count(b, i) - len(_flags_around(b, i))
        if need == 0 or need == len(cov):
            out.append(i)
    return out


# --- checks ------------------------------------------------------------------------------

def _style(where, text, limit=50):
    assert "—" not in text and "–" not in text, f"{where}: has a dash"
    assert len(text.split()) <= limit, f"{where}: {len(text.split())} words"
    low = text.lower()
    for word in ("color", "center", " cell", "click", "right-click"):
        assert word not in low, f"{where}: says {word.strip()!r}"


def _well_formed(where, b, layout=None):
    rows, cols = b["rows"], b["cols"]
    assert len(b["cells"]) == rows * cols, f"{where}: {len(b['cells'])} cells for {rows}x{cols}"
    for i, c in enumerate(b["cells"]):
        assert set(c) <= {"kind", "mark", "value", "tone", "wash"}, f"{where}: square {i} has {sorted(c)}"
        assert c.get("wash") in (None, "selection", "echo", "violation"), where
        if c.get("kind") == "covered":
            assert "value" not in c and c.get("mark") in (None, "flag"), f"{where}: square {i}"
        else:
            assert "kind" not in c and "mark" not in c, f"{where}: square {i}"
            n = int(c.get("value") or 0)
            assert (n == 0) == ("value" not in c), f"{where}: a 0 is drawn blank"
            if n:
                assert c.get("tone") == TONES[n], f"{where}: square {i}'s {n} is in the wrong tone"
            if n == 0:
                # a 0 opens all its neighbours: an open 0 never touches a covered square
                assert not _cov_around(b, i), f"{where}: an open 0 at {i} touches a covered square"
    # every flag is proved by the numbers alone
    flags = [i for i in range(rows * cols) if _flag(b, i)]
    if flags:
        assert _always_mine(b, flags), f"{where}: a flag the numbers don't prove"
    # the picture agrees with its layout
    if layout:
        mines = {r * cols + c for r, line in enumerate(layout) for c, ch in enumerate(line) if ch == "*"}
        for i in range(rows * cols):
            if not _covered(b, i):
                assert i not in mines and _count(b, i) == sum(j in mines for j in _around(b, i)), f"{where}: square {i}"
            if _flag(b, i):
                assert i in mines, f"{where}: flag on a safe square {i}"


def _washed(b, tone="selection"):
    return sorted(i for i, c in enumerate(b["cells"]) if c.get("wash") == tone)


def _diff(prev, nxt):
    """(newly flagged, newly opened) between two pictures; nothing else may change but washes."""
    flagged, opened = [], []
    for i, (x, y) in enumerate(zip(prev["cells"], nxt["cells"])):
        x = {k: v for k, v in x.items() if k != "wash"}
        y = {k: v for k, v in y.items() if k != "wash"}
        if x == y:
            continue
        assert x.get("kind") == "covered" and not x.get("mark"), f"square {i} changed after it was settled"
        if y.get("mark") == "flag":
            flagged.append(i)
        else:
            assert y.get("kind") is None, f"square {i}"
            opened.append(i)
    return flagged, opened


def _check_walkthrough(steps):
    assert len(WALKTHROUGH["steps"]) == len(steps), "one caption per lesson step"
    B = [s["board"] for s in steps]
    mines = {2 * 5 + 4, 4 * 5 + 2, 4 * 5 + 4}  # the lesson's MINESWEEPER_MINES
    layout = ["".join("*" if r * 5 + c in mines else "." for c in range(5)) for r in range(5)]
    for k, b in enumerate(B):
        _well_formed(f"walkthrough {k + 1}", b, layout)
    w = _i(5)

    # 1: everything covered
    assert all(_covered(B[0], i) for i in range(25)) and not _washed(B[0])

    # 2: the first tap opened a 0, and the flood stops exactly at the numbers
    opened = {i for i in range(25) if not _covered(B[1], i)}
    start = w(0, 0)
    assert _count(B[1], start) == 0
    flood, todo = set(), [start]
    while todo:
        i = todo.pop()
        if i in flood:
            continue
        flood.add(i)
        if sum(j in mines for j in _around(B[1], i)) == 0:
            todo += _around(B[1], i)
    assert opened == flood, "the opened area is the flood from one 0"
    assert 25 - len(opened) == 5 and all(i % 5 >= 2 and i // 5 >= 2 for i in set(range(25)) - opened), "five covered, bottom right"

    # 3: the 1 on the right edge touches one covered square: a mine
    assert _washed(B[2]) == [w(1, 4), w(2, 4)]
    assert _count(B[2], w(1, 4)) == 1 and _cov_around(B[2], w(1, 4)) == [w(2, 4)]
    assert _always_mine(B[2], [w(2, 4)])

    # 4: that square is flagged; the 1 at the bottom touches one covered square
    assert _diff(B[2], B[3]) == ([w(2, 4)], [])
    assert _washed(B[3]) == [w(4, 1), w(4, 2)]
    assert _count(B[3], w(4, 1)) == 1 and _cov_around(B[3], w(4, 1)) == [w(4, 2)]
    assert _always_mine(B[3], [w(4, 2)])

    # 5: this 1 touches a flag already, so its other covered neighbour is safe
    assert _diff(B[3], B[4]) == ([w(4, 2)], [])
    assert _washed(B[4]) == [w(2, 3), w(3, 4)]
    assert _count(B[4], w(2, 3)) == 1 and _flags_around(B[4], w(2, 3)) == [w(2, 4)]
    assert _cov_around(B[4], w(2, 3), flags=False) == [w(3, 4)]
    assert _always_safe(B[4], [w(3, 4)])

    # 6: it opened a 2; the 1 above the bottom flag is satisfied, its last covered neighbour safe
    assert _diff(B[4], B[5]) == ([], [w(3, 4)]) and _count(B[5], w(3, 4)) == 2
    assert _washed(B[5]) == [w(3, 2), w(4, 3)]
    assert _count(B[5], w(3, 2)) == 1 and _flags_around(B[5], w(3, 2)) == [w(4, 2)]
    assert _cov_around(B[5], w(3, 2), flags=False) == [w(4, 3)]
    assert _always_safe(B[5], [w(4, 3)])

    # 7: another 2, one flag and one covered square: the last mine
    assert _diff(B[5], B[6]) == ([], [w(4, 3)]) and _count(B[6], w(4, 3)) == 2
    assert _washed(B[6]) == [w(4, 3), w(4, 4)]
    assert len(_flags_around(B[6], w(4, 3))) == 1 and _cov_around(B[6], w(4, 3), flags=False) == [w(4, 4)]
    assert _always_mine(B[6], [w(4, 4)])

    # 8: three flags on the three mines, everything else open
    assert _diff(B[6], B[7]) == ([w(4, 4)], [])
    assert not _washed(B[7])
    assert {i for i in range(25) if _flag(B[7], i)} == mines
    assert all(not _covered(B[7], i) for i in range(25) if i not in mines)


def _check_tricks():
    assert 3 <= len(TRICKS) <= 5
    ids = [t["id"] for t in TRICKS]
    assert len(set(ids)) == len(ids)
    layouts = {"lonely-one": FIELD_A, "satisfied": FIELD_A, "compare": FIELD_B, "one-two": FIELD_C, "one-one": FIELD_D}
    for t in TRICKS:
        assert 2 <= len(t["steps"]) <= 4, t["id"]
        _style(t["id"] + " intro", t["intro"], 30)
        assert len(re.findall(r"[.!?](?:\s|$)", t["intro"])) == 1, f"{t['id']}: the intro is one sentence"
        for k, s in enumerate(t["steps"]):
            _well_formed(f"{t['id']} {k + 1}", s["board"], layouts[t["id"]])
            _style(f"{t['id']} {k + 1}", s["caption"])
            assert s["title"] and s["alt"], f"{t['id']} {k + 1}"
    T = {t["id"]: [s["board"] for s in t["steps"]] for t in TRICKS}

    # lonely 1: of its eight neighbours one is covered (down-left); then a 2 with two covered squares
    b = T["lonely-one"]
    one = a(1, 2)
    assert _count(b[0], one) == 1 and len(_around(b[0], one)) == 8
    assert _cov_around(b[0], one) == [a(2, 1)] and a(2, 1) == one + 5 - 1, "down and to the left"
    assert _always_mine(b[0], [a(2, 1)], numbers=[one]), "the 1 alone proves it"
    assert _diff(b[0], b[1]) == ([a(2, 1)], [])
    two = a(2, 4)
    assert _count(b[1], two) == 2 and two % 5 == 4, "a 2 on the right edge"
    assert _cov_around(b[1], two) == [a(3, 3), a(3, 4)]
    assert _always_mine(b[1], [a(3, 3), a(3, 4)], numbers=[two])
    assert sorted(_diff(b[1], b[2])[0]) == [a(3, 3), a(3, 4)]

    # satisfied: the 2 touches two flags, so the two squares below it are safe; tapping it opens them
    b = T["satisfied"]
    two = a(2, 2)
    assert b[0]["cells"] == T["lonely-one"][2]["cells"] or all(
        {k: v for k, v in x.items() if k != "wash"} == {k: v for k, v in y.items() if k != "wash"}
        for x, y in zip(b[0]["cells"], T["lonely-one"][2]["cells"])), "picks up where the lonely 1 left off"
    assert _count(b[0], two) == 2 and sorted(_flags_around(b[0], two)) == _washed(b[0], "echo") == [a(2, 1), a(3, 3)]
    assert _cov_around(b[0], two, flags=False) == [a(3, 1), a(3, 2)], "the two squares below it"
    assert _always_safe(b[0], [a(3, 1), a(3, 2)], numbers=[two], flags_are_mines=True)
    assert _diff(b[0], b[1]) == ([], [a(3, 1), a(3, 2)])
    assert [_count(b[1], i) for i in (a(3, 1), a(3, 2))] == [2, 3]
    for one in (a(1, 0), a(1, 1)):
        assert _count(b[1], one) == 1 and _flags_around(b[1], one) == [a(2, 1)]
        assert _cov_around(b[1], one, flags=False) == [a(2, 0)]
        assert _always_safe(b[1], [a(2, 0)], numbers=[one], flags_are_mines=True)
    assert _diff(b[1], b[2]) == ([], [a(2, 0)])

    # compare: nothing single; the 4 and the 1 share two; the 4's other three are mines; then the 1's last is safe
    b = T["compare"]
    one, four = a(1, 2), a(2, 2)
    assert not _single_moves(b[0]), "some number can be read alone"
    assert _count(b[0], one) == 1 and _count(b[0], four) == 4 and four == one + 5, "the 1 is above the 4"
    c1, c4 = set(_cov_around(b[0], one)), set(_cov_around(b[0], four))
    shared = sorted(c1 & c4)
    assert shared == [a(1, 3), a(2, 3)] == _washed(b[1], "echo")
    below = sorted(c4 - c1)
    assert below == [a(3, 1), a(3, 2), a(3, 3)] == _washed(b[1]), "the 4's own squares, below it"
    assert all(i // 5 == 3 for i in below)
    assert _always_mine(b[0], below, numbers=[one, four]), "the pair alone proves the three"
    assert sorted(_diff(b[1], b[2])[0]) == below
    # with the three flagged, the 4 needs one more, in the shared pair, and the 1's last square is safe
    assert _count(b[2], four) - len(_flags_around(b[2], four)) == 1
    for m in _configs(b[2], numbers=[one, four], flags_are_mines=True):
        assert len(m & set(shared)) == 1
    rest = sorted(c1 - c4)
    assert rest == [a(0, 3)] and rest[0] == one - 5 + 1, "above and to the right of the 1"
    assert _always_safe(b[2], rest, numbers=[one, four], flags_are_mines=True)
    assert _always_safe(b[0], rest, numbers=[one, four])
    assert _diff(b[2], b[3]) == ([], rest)

    # 1-2: a straight wall; the 1 and 2 each touch three covered squares, two shared
    b = T["one-two"]
    one, two = a(2, 1), a(2, 2)
    wall = [a(2, c) for c in range(5)]
    for i in wall:
        assert all(j // 5 == 1 for j in _cov_around(b[0], i)), "covered squares only above the wall"
    assert all(not _covered(b[0], i) for i in range(10, 25)), "open ground below"
    assert _count(b[0], one) == 1 and _count(b[0], two) == 2
    c1, c2 = set(_cov_around(b[0], one)), set(_cov_around(b[0], two))
    assert len(c1) == len(c2) == 3 and sorted(c1 & c2) == [a(1, 1), a(1, 2)] == _washed(b[1], "echo")
    past = sorted(c2 - c1)
    assert past == [a(1, 3)] == _washed(b[1]) and past[0] == two - 5 + 1, "above and to the right of the 2"
    assert _always_mine(b[0], past, numbers=[one, two]), "the pair alone proves it"
    assert _diff(b[1], b[2]) == (past, [])
    for m in _configs(b[2], numbers=[one, two], flags_are_mines=True):
        assert len(m & (c1 & c2)) == 1, "the shared pair holds exactly one"
    far = sorted(c1 - c2)
    assert far == [a(1, 0)]
    assert _always_safe(b[0], far, numbers=[one, two])
    assert _diff(b[2], b[3]) == ([], far)

    # 1-1: the wall starts at the left edge; the end 1 touches two, the next one those two and one more
    b = T["one-one"]
    end, nxt = d(2, 0), d(2, 1)
    assert end % 6 == 0, "at the board's edge"
    assert all(_count(b[0], d(2, c)) == 1 for c in range(6)), "a wall of 1s"
    ce, cn = set(_cov_around(b[0], end)), set(_cov_around(b[0], nxt))
    assert sorted(ce) == [d(1, 0), d(1, 1)] == _washed(b[1], "echo") and ce < cn and len(cn) == 3
    third = sorted(cn - ce)
    assert third == [d(1, 2)] == _washed(b[1])
    assert _always_safe(b[0], third, numbers=[end, nxt]), "the two 1s alone prove it"
    assert _diff(b[1], b[2]) == ([], third)
    assert not _single_moves(b[0]), "no 1 here can be read alone"
    # the right end, mirrored
    rend, rnxt = d(2, 5), d(2, 4)
    assert _washed(b[3], "echo") == [rnxt, rend]
    cre, crn = set(_cov_around(b[2], rend)), set(_cov_around(b[2], rnxt))
    assert len(cre) == 2 and cre < crn and len(crn) == 3
    assert sorted(crn - cre) == [d(1, 3)] == _washed(b[3]), "the third square from the right end"
    assert _always_safe(b[2], [d(1, 3)], numbers=[rend, rnxt])
    assert _diff(b[2], b[3]) == ([], [d(1, 3)])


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
