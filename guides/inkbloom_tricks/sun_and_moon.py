"""Sun & Moon: website captions for the app's lesson, and the tricks.

The walkthrough is the app's own lesson (guides/lessons.json["sunmoon"], a 4x4), drawn
unchanged. The tricks use single rows of six and one 6x6 board, the game's tutorial size.

The game has exactly two rules (inkbloom packages/engines/src/sunmoon/rules.ts):
  1. never three of the same symbol side by side in a row or column;
  2. every row and column ends up with as many suns as moons.
Classic Binairo's third rule (no two rows alike) is deliberately absent from Inkbloom, so
nothing here teaches it.

check() proves every caption: a symbol called forced is the only one that keeps its line
legal, a trial called a failure really makes three in a row, and every board can still be
finished by the two rules.
"""

import itertools
import json
import os
import re
import traceback

from guides.lesson import board_from_art, merge, row_of, col_of

LESSON = "sunmoon"

WALKTHROUGH = {
    "heading": "Solve one with us",
    "intro": "This four-by-four is the puzzle from Inkbloom's own lesson. In a line of four, half means two suns and two moons.",
    "steps": [
        {
            "title": "Two rules",
            "caption": "Fill every square with a sun or a moon. Two rules decide them all: never three alike side by side in a row or column, and every row and column ends half suns, half moons. Tap a square to cycle it: empty, sun, moon.",
            "alt": "A four by four board with seven symbols placed and nine empty squares.",
        },
        {
            "title": "Two together",
            "caption": "In the top row, two suns sit side by side. A sun after them would make three in a row, so the square after them must be a moon.",
            "alt": "The top row is highlighted: sun, sun, then a new moon.",
        },
        {
            "title": "Count to half",
            "caption": "A row of four holds two suns and two moons. The top row already has both its suns, so its last square can only be a moon.",
            "alt": "The top row is highlighted and complete: sun, sun, moon, moon.",
        },
        {
            "title": "Columns too",
            "caption": "Columns follow the same rules. The first column reads sun, moon, sun: it already has both its suns, so the bottom square is a moon.",
            "alt": "The first column is highlighted: sun, moon, sun, and a new moon at the bottom.",
        },
        {
            "title": "Fill the gap",
            "caption": "In the third row, two suns have one empty square between them. A sun there would join them into three in a row, so the gap is a moon.",
            "alt": "The third row is highlighted: sun, a new moon, sun, and one empty square.",
        },
        {
            "title": "Half again",
            "caption": "That row now has both its suns, so its last square is a moon. It reads sun, moon, sun, moon: two of each, and never three alike.",
            "alt": "The third row is highlighted and complete: sun, moon, sun, moon.",
        },
        {
            "title": "Two moons, then count",
            "caption": "The second row starts with two moons, so the square after them must be a sun. The row then has its two moons, so its last square is the second sun.",
            "alt": "The second row is highlighted and complete: moon, moon, sun, sun.",
        },
        {
            "title": "Finish the columns",
            "caption": "The last column reads moon, sun, moon, so it needs a sun at the bottom. The third column has two suns together, so its bottom square is a moon. Every line now has two of each.",
            "alt": "The finished board. Every row and column has two suns and two moons.",
        },
    ],
}



def _ghost(board, indices):
    """Mark trial entries, so a 'try it' picture doesn't look like a move."""
    b = dict(board)
    b["cells"] = [dict(c, ghost=True) if i in indices else c for i, c in enumerate(board["cells"])]
    return b

# --- drawing -----------------------------------------------------------------------------

def _cell(ch, r, c):
    return {"S": {"symbol": "sun"}, "M": {"symbol": "moon"}, ".": {}}[ch]


def _board(art, sel=(), echo=(), bad=()):
    """art: one string per row; 'S' sun, 'M' moon, '.' empty."""
    b = board_from_art(art, _cell)
    b = merge(b, echo, {"wash": "echo"})
    b = merge(b, sel, {"wash": "selection"})
    b = merge(b, bad, {"wash": "violation"})
    return b


# The busiest-line board (trick 5), on this 6x6 solution:
#     S M M S M S
#     M S S M S M
#     M S M M S S
#     S M S S M M
#     S M M S S M
#     M S S M M S
BUSY_SOLUTION = ["SMMSMS", "MSSMSM", "MSMMSS", "SMSSMM", "SMMSSM", "MSSMMS"]
BUSY_GIVENS = ["S...M.", ".S....", "......", "SMSS..", "......", "....M."]
BUSY_AFTER_ROW = ["S...M.", ".S....", "......", "SMSSMM", "......", "....M."]
BUSY_AFTER_COL = ["S...M.", ".S..S.", "....S.", "SMSSMM", "....S.", "....M."]


def _at6(r, c):
    return r * 6 + c


TRICKS = [
    {
        "id": "two-together",
        "heading": "Trick: Two together? Block both ends",
        "intro": "Two matching symbols side by side fence themselves in with the other symbol.",
        "steps": [
            {
                "title": "Spot the pair",
                "caption": "Two suns sit side by side in this row. Look at the squares on either side of them.",
                "alt": "A row of six with two suns side by side in the middle.",
                "board": _board(["..SS.."], sel=[2, 3]),
            },
            {
                "title": "Try a sun",
                "caption": "A sun just to the left would make three suns in a row, which is never allowed. A sun just to the right would do the same.",
                "alt": "A trial sun left of the pair: the three suns are highlighted in clay.",
                "board": _ghost(_board([".SSS.."], bad=[1, 2, 3]), [1]),
            },
            {
                "title": "Moons at both ends",
                "caption": "So both neighbours must be moons. It works the other way round too: two moons together get a sun on each side.",
                "alt": "The row now reads empty, moon, sun, sun, moon, empty.",
                "board": _board([".MSSM."], sel=[1, 4]),
            },
        ],
    },
    {
        "id": "fill-the-gap",
        "heading": "Trick: Fill the gap",
        "intro": "Two matching symbols with one empty square between them settle that square.",
        "steps": [
            {
                "title": "Sun, gap, sun",
                "caption": "In this row a sun, an empty square and another sun sit in a line.",
                "alt": "A row of six: empty, sun, empty, sun, empty, empty. The middle three are highlighted.",
                "board": _board([".S.S.."], sel=[1, 2, 3]),
            },
            {
                "title": "Try a sun",
                "caption": "A sun in the gap would join the two suns into three in a row.",
                "alt": "A trial sun in the gap: three suns in a row, highlighted in clay.",
                "board": _ghost(_board([".SSS.."], bad=[1, 2, 3]), [2]),
            },
            {
                "title": "So it is a moon",
                "caption": "So the gap must be a moon. Moon, gap, moon works the same way: the gap is a sun.",
                "alt": "The row now reads empty, sun, moon, sun, empty, empty.",
                "board": _board([".SMS.."], sel=[2]),
            },
        ],
    },
    {
        "id": "count-to-half",
        "heading": "Trick: Count to half",
        "intro": "A line of six holds three suns and three moons, so once one symbol has its three, the rest of the line is the other.",
        "steps": [
            {
                "title": "Count the suns",
                "caption": "This row already has three suns, its half. Neither empty square can be settled by its neighbours alone, but the count can settle both.",
                "alt": "A row of six: sun, empty, empty, sun, moon, sun. The three suns are highlighted.",
                "board": _board(["S..SMS"], sel=[0, 3, 5]),
            },
            {
                "title": "The rest are moons",
                "caption": "There is no room for a fourth sun, so every empty square left in the row is a moon.",
                "alt": "The row is complete: sun, moon, moon, sun, moon, sun.",
                "board": _board(["SMMSMS"], sel=[1, 2]),
            },
        ],
    },
    {
        "id": "test-the-last-few",
        "heading": "Trick: Test the last few",
        "intro": "When a line has only a few empty squares left, try each way of filling them and keep the one that breaks no rule.",
        "steps": [
            {
                "title": "Three squares left",
                "caption": "This row has three empty squares and needs two more suns and one more moon. No square is settled by its neighbours, so try the moon in each place.",
                "alt": "A row of six: moon, empty, empty, sun, empty, moon. The three empty squares are highlighted.",
                "board": _board(["M..S.M"], sel=[1, 2, 4]),
            },
            {
                "title": "Moon in the second",
                "caption": "Moon in the second square: the other two become suns, and with the sun already there that makes three suns in a row. That can't be it.",
                "alt": "A trial: moon, moon, sun, sun, sun, moon. The three suns are highlighted in clay.",
                "board": _ghost(_board(["MMSSSM"], bad=[2, 3, 4]), [1, 2, 4]),
            },
            {
                "title": "Moon in the fifth",
                "caption": "Moon in the fifth square: again three suns in a row, this time in the second to fourth squares.",
                "alt": "A trial: moon, sun, sun, sun, moon, moon. The three suns are highlighted in clay.",
                "board": _ghost(_board(["MSSSMM"], bad=[1, 2, 3]), [1, 2, 4]),
            },
            {
                "title": "Only one fits",
                "caption": "Only the moon in the third square avoids three in a row, so that is the answer: sun, moon, then sun.",
                "alt": "The row is complete: moon, sun, moon, sun, sun, moon.",
                "board": _board(["MSMSSM"], sel=[1, 2, 4]),
            },
        ],
    },
    {
        "id": "busiest-lines",
        "heading": "Trick: Busiest lines first",
        "intro": "The rows and columns with the most symbols placed have the fewest choices left, so they give up their answers soonest.",
        "steps": [
            {
                "title": "Find the busiest line",
                "caption": "Scan the board for the line with the most symbols. The fourth row has four of its six squares filled; every other row and column has two or fewer.",
                "alt": "A six by six board with eight symbols. The fourth row, with four of them, is highlighted.",
                "board": _board(BUSY_GIVENS, sel=row_of({"cols": 6}, 3)),
            },
            {
                "title": "It gives way first",
                "caption": "It already has three suns, its half, so both of its empty squares are moons.",
                "alt": "The fourth row is complete: sun, moon, sun, sun, moon, moon.",
                "board": _board(BUSY_AFTER_ROW, sel=row_of({"cols": 6}, 3)),
            },
            {
                "title": "Then the next busiest",
                "caption": "That new moon makes the fifth column the busiest unfinished line, with three moons: its half. So its other three squares are suns.",
                "alt": "The fifth column is highlighted: moon, sun, sun, moon, sun, moon.",
                "board": _board(BUSY_AFTER_COL, sel=col_of({"rows": 6, "cols": 6}, 4)),
            },
        ],
    },
]


# --- the rules -----------------------------------------------------------------------------

def _grid(b):
    """The board as rows of 'S', 'M' or None."""
    sym = [{"sun": "S", "moon": "M"}.get(c.get("symbol")) for c in b["cells"]]
    return [sym[r * b["cols"]:(r + 1) * b["cols"]] for r in range(b["rows"])]


def _lines(g):
    rows = [list(r) for r in g]
    cols = [[g[r][c] for r in range(len(g))] for c in range(len(g[0]))]
    return rows + cols


def _triple(line):
    """Start indices of every three-alike run."""
    return [i for i in range(len(line) - 2) if line[i] and line[i] == line[i + 1] == line[i + 2]]


def _over_half(line, n):
    return any(line.count(s) > n // 2 for s in "SM")


def _line_ok(line, full_length):
    """Legal so far: no three alike, no symbol past its half."""
    return not _triple(line) and not _over_half(line, full_length)


def _completions(line):
    """Every legal way to fill this line's empty squares."""
    blanks = [i for i, v in enumerate(line) if v is None]
    out = []
    for combo in itertools.product("SM", repeat=len(blanks)):
        full = list(line)
        for i, s in zip(blanks, combo):
            full[i] = s
        if full.count("S") == len(full) // 2 and not _triple(full):
            out.append(tuple(full))
    return out


def _forced_by_neighbours(line, i):
    """The symbol square i must take because the other would make three in a row (or None)."""
    bad = []
    for s in "SM":
        trial = list(line)
        trial[i] = s
        if _triple(trial):
            bad.append(s)
    assert len(bad) < 2, f"square {i} can't take either symbol"
    return ({"S": "M", "M": "S"}[bad[0]]) if bad else None


def _forced_by_count(line, i):
    for s in "SM":
        if line.count(s) == len(line) // 2:
            return {"S": "M", "M": "S"}[s]
    return None


def _solvable(g):
    """True if the board can be finished by the two rules (a small backtracking search)."""
    n = len(g)
    cells = [list(r) for r in g]
    blanks = [(r, c) for r in range(n) for c in range(len(cells[0])) if cells[r][c] is None]

    def ok(r, c):
        row = cells[r]
        col = [cells[k][c] for k in range(n)]
        return _line_ok(row, len(row)) and _line_ok(col, len(col))

    def go(k):
        if k == len(blanks):
            return all(not _triple(l) and l.count("S") == len(l) // 2 for l in _lines(cells))
        r, c = blanks[k]
        for s in "SM":
            cells[r][c] = s
            if ok(r, c) and go(k + 1):
                return True
        cells[r][c] = None
        return False

    return go(0)


# --- checks ------------------------------------------------------------------------------

def _style(where, text, limit=50):
    assert "—" not in text and "–" not in text, f"{where}: has a dash"
    assert len(text.split()) <= limit, f"{where}: {len(text.split())} words"
    low = text.lower()
    for word in ("color", "center", " cell", "click"):
        assert word not in low, f"{where}: says {word.strip()!r}"


def _well_formed(where, b):
    assert len(b["cells"]) == b["rows"] * b["cols"], f"{where}: {len(b['cells'])} cells for {b['rows']}x{b['cols']}"
    assert b["cols"] % 2 == 0, f"{where}: a line must be even to share evenly"
    for i, c in enumerate(b["cells"]):
        assert set(c) <= {"symbol", "wash", "ghost"}, f"{where}: square {i} has {sorted(c)}"
        assert not c.get("ghost") or c.get("symbol"), f"{where}: square {i} is a trial with nothing in it"
        assert c.get("symbol") in (None, "sun", "moon"), where
        assert c.get("wash") in (None, "selection", "echo", "violation"), where


def _washed(b, tone="selection"):
    return sorted(i for i, c in enumerate(b["cells"]) if c.get("wash") == tone)


def _new(prev, nxt):
    """{index: symbol} for squares empty in prev and filled in nxt; nothing else may change."""
    a = [s for row in _grid(prev) for s in row]
    z = [s for row in _grid(nxt) for s in row]
    out = {}
    for i, (x, y) in enumerate(zip(a, z)):
        if x != y:
            assert x is None, f"square {i} changed from {x} to {y}"
            out[i] = y
    return out


def _row_line(b, r):
    return _grid(b)[r]


def _col_line(b, c):
    return [row[c] for row in _grid(b)]


def _check_walkthrough(steps):
    assert len(WALKTHROUGH["steps"]) == len(steps), "one caption per lesson step"
    B = [s["board"] for s in steps]
    for k, b in enumerate(B):
        _well_formed(f"walkthrough {k + 1}", b)
    n = B[0]["cols"]
    assert B[0]["rows"] == n == 4 and n // 2 == 2, "a four by four: two of each"
    assert _solvable(_grid(B[0])), "the givens can be finished"
    assert not _washed(B[0]), "step 1 highlights nothing"

    # 2: top row S S _ _: the square after the pair is forced by three-in-a-row
    new = _new(B[0], B[1])
    assert new == {2: "M"}, new
    assert _row_line(B[0], 0)[:2] == ["S", "S"]
    assert _forced_by_neighbours(_row_line(B[0], 0), 2) == "M"
    assert _washed(B[1]) == row_of(B[1], 0)

    # 3: top row has its two suns: the last square by count (not by neighbours)
    new = _new(B[1], B[2])
    assert new == {3: "M"}, new
    line = _row_line(B[1], 0)
    assert line.count("S") == 2 and _forced_by_count(line, 3) == "M"
    assert _washed(B[2]) == row_of(B[2], 0)

    # 4: first column reads sun, moon, sun: the bottom by count
    new = _new(B[2], B[3])
    assert new == {12: "M"}, new
    line = _col_line(B[2], 0)
    assert line[:3] == ["S", "M", "S"] and _forced_by_count(line, 3) == "M"
    assert _washed(B[3]) == col_of(B[3], 0)

    # 5: third row S _ S _: the gap by three-in-a-row
    new = _new(B[3], B[4])
    assert new == {9: "M"}, new
    line = _row_line(B[3], 2)
    assert line[0] == "S" and line[1] is None and line[2] == "S"
    assert _forced_by_neighbours(line, 1) == "M"
    assert _washed(B[4]) == row_of(B[4], 2)

    # 6: third row has both its suns: last square by count
    new = _new(B[4], B[5])
    assert new == {11: "M"}, new
    line = _row_line(B[4], 2)
    assert line.count("S") == 2 and _forced_by_count(line, 3) == "M"
    assert _washed(B[5]) == row_of(B[5], 2)
    assert _row_line(B[5], 2) == ["S", "M", "S", "M"], "it reads sun, moon, sun, moon"

    # 7: second row M M _ _: the next square by the pair, then the last by count
    new = _new(B[5], B[6])
    assert new == {6: "S", 7: "S"}, new
    line = _row_line(B[5], 1)
    assert line[:2] == ["M", "M"] and line[2:] == [None, None]
    assert _forced_by_neighbours(line, 2) == "S"
    line = line[:2] + ["S", None]
    assert line.count("M") == 2 and _forced_by_count(line, 3) == "S"
    assert _washed(B[6]) == row_of(B[6], 1)

    # 8: last column M S M _ needs a sun (count); third column M S S _ ends in a moon (the pair)
    new = _new(B[6], B[7])
    assert new == {15: "S", 14: "M"}, new
    line = _col_line(B[6], 3)
    assert line[:3] == ["M", "S", "M"] and _forced_by_count(line, 3) == "S"
    line = _col_line(B[6], 2)
    assert line[1:3] == ["S", "S"] and _forced_by_neighbours(line, 3) == "M"
    assert not _washed(B[7])
    final = _grid(B[7])
    for l in _lines(final):
        assert None not in l and l.count("S") == l.count("M") == 2 and not _triple(l), f"final line {l}"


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
            # a picture that shows a clash shows a real one; every other picture is legal and finishable
            g = _grid(s["board"])
            bad = _washed(s["board"], "violation")
            if bad:
                assert len(g) == 1, "trials are single rows"
                starts = _triple(g[0])
                assert len(starts) == 1 and bad == [starts[0], starts[0] + 1, starts[0] + 2], f"{t['id']} {k + 1}: the clay squares are the three in a row"
            else:
                assert _solvable(g) if len(g) > 1 else _completions(g[0]), f"{t['id']} {k + 1} can't be finished"
    T = {t["id"]: [s["board"] for s in t["steps"]] for t in TRICKS}

    # two together: each neighbour of the pair can't be a sun, can be a moon
    b = T["two-together"]
    line = _grid(b[0])[0]
    assert line[2:4] == ["S", "S"] and _washed(b[0]) == [2, 3]
    for i in (1, 4):
        assert _forced_by_neighbours(line, i) == "M", f"square {i + 1} must be a moon"
    assert _grid(b[1])[0] == ["S" if i == 1 else v for i, v in enumerate(line)], "the trial adds one sun to the left"
    assert _new(b[0], b[2]) == {1: "M", 4: "M"}
    # the same rule, mirrored for moons
    assert _forced_by_neighbours([None, None, "M", "M", None, None], 1) == "S"

    # fill the gap
    b = T["fill-the-gap"]
    line = _grid(b[0])[0]
    assert line[1] == "S" and line[2] is None and line[3] == "S"
    assert _forced_by_neighbours(line, 2) == "M"
    assert _grid(b[1])[0] == [v if i != 2 else "S" for i, v in enumerate(line)]
    assert _new(b[0], b[2]) == {2: "M"}
    assert _forced_by_neighbours([None, "M", None, "M", None, None], 2) == "S"

    # count to half: three suns; neither blank is settled by neighbours; the count settles both
    b = T["count-to-half"]
    line = _grid(b[0])[0]
    assert line.count("S") == 3 == len(line) // 2 and _washed(b[0]) == [i for i, v in enumerate(line) if v == "S"]
    blanks = [i for i, v in enumerate(line) if v is None]
    assert blanks == [1, 2]
    for i in blanks:
        assert _forced_by_neighbours(line, i) is None, f"square {i + 1} is settled by its neighbours after all"
        assert _forced_by_count(line, i) == "M"
    assert _new(b[0], b[1]) == {1: "M", 2: "M"}

    # test the last few: two suns and a moon to place; nothing settled by neighbours or count;
    # of the three places for the moon, two make three suns in a row and one works
    b = T["test-the-last-few"]
    line = _grid(b[0])[0]
    blanks = [i for i, v in enumerate(line) if v is None]
    assert blanks == [1, 2, 4] and _washed(b[0]) == blanks
    assert 3 - line.count("S") == 2 and 3 - line.count("M") == 1
    for i in blanks:
        assert _forced_by_neighbours(line, i) is None and _forced_by_count(line, i) is None, f"square {i + 1} isn't a test"
    trials = {}
    for moon in blanks:
        full = [("M" if i == moon else "S") if v is None else v for i, v in enumerate(line)]
        trials[moon] = full
    assert _grid(b[1])[0] == trials[1] and _triple(trials[1]) == [2]
    assert _grid(b[2])[0] == trials[4] and _triple(trials[4]) == [1]
    assert not _triple(trials[2]) and _grid(b[3])[0] == trials[2]
    assert _completions(line) == [tuple(trials[2])], "exactly one way to finish the row"

    # busiest lines: the fourth row has four, every other line two or fewer; count finishes it;
    # then the fifth column is the busiest unfinished line, with three moons
    b = T["busiest-lines"]
    sol = [list(r) for r in BUSY_SOLUTION]
    for l in _lines(sol):
        assert l.count("S") == 3 and not _triple(l), "the busy board's solution is legal"
    for bb in b:
        for r, row in enumerate(_grid(bb)):
            for c, v in enumerate(row):
                assert v is None or v == sol[r][c], f"busy square {r + 1},{c + 1} disagrees with the solution"
    g = _grid(b[0])
    counts = [sum(v is not None for v in l) for l in _lines(g)]
    assert counts[3] == 4 and max(counts[:3] + counts[4:]) <= 2, counts
    assert _washed(b[0]) == row_of(b[0], 3)
    row = g[3]
    assert row.count("S") == 3
    new = _new(b[0], b[1])
    assert new == {_at6(3, 4): "M", _at6(3, 5): "M"}, new
    for i in (4, 5):
        assert _forced_by_count(row, i) == "M"
    g = _grid(b[1])
    lines = _lines(g)
    unfinished = [(sum(v is not None for v in l), k) for k, l in enumerate(lines) if None in l]
    top = max(unfinished)[0]
    assert [k for n, k in unfinished if n == top] == [6 + 4], "the fifth column is the single busiest unfinished line"
    col = _col_line(b[1], 4)
    assert col.count("M") == 3 and col.count("S") == 0
    new = _new(b[1], b[2])
    assert new == {_at6(1, 4): "S", _at6(2, 4): "S", _at6(4, 4): "S"}, new
    for r in (1, 2, 4):
        assert _forced_by_count(col, r) == "S"
    assert _washed(b[2]) == col_of(b[2], 4)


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
