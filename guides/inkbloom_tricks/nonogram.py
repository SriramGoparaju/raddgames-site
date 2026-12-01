"""Nonogram: website captions for the app's lesson, and the tricks.

The walkthrough is the app's own lesson (guides/lessons.json["nonogram"], a 5x5 heart),
drawn unchanged; only the captions are the website's. The tricks are drawn here, on
single rows of ten (the length of a real line) and on one small 5x5 grid.

Colours in the trick pictures: every filled square is sage, the way the app draws a player's
fill (ink is only the finished picture). A square the trick fills also wears a ring, so the
new squares stand out from the ones filled before. A cross is a square marked empty.

check() proves every caption with a line solver: it lists every way a line's clue can sit,
given the squares already known, and asserts that what a picture fills is filled in every
one of them and what it crosses is empty in every one.
"""

import json
import os
import re
import traceback

from guides.lesson import board_from_art, merge, row_of, col_of

LESSON = "nonogram"

WALKTHROUGH = {
    "heading": "Solve one with us",
    "intro": "This is the five-by-five puzzle from Inkbloom's own lesson. Every square follows from a clue, so nothing is guessed.",
    "steps": [
        {
            "title": "Read the clues",
            "caption": "The numbers beside each row and above each column are its clues: the lengths of its filled runs, in order. Row two's clue, 5, means five filled squares in one unbroken run.",
            "alt": "An empty five by five grid with its clues. Row two's clue, 5, is highlighted.",
        },
        {
            "title": "Full rows first",
            "caption": "A row here is five squares long, so a clue of 5 leaves no choice: every square is filled. Rows two and three both say 5, so tap to fill all ten squares.",
            "alt": "Rows two and three are filled from edge to edge.",
        },
        {
            "title": "A column already done",
            "caption": "The first column's clue is 2, and rows two and three already give it a run of two. That is its whole clue, so long-press its other three squares to mark them ✕. The last column works the same way.",
            "alt": "The first and last columns have crosses in rows one, four and five.",
        },
        {
            "title": "The overlap of a 4",
            "caption": "Columns two, three and four each say 4. In five squares, a run of 4 starts either at the top or one square down, and both ways cover the middle three. Two of those are filled already, so fill the third, in row four.",
            "alt": "The middle three squares of row four are now filled.",
        },
        {
            "title": "The top row's singles",
            "caption": "The top row says 1 1: two single squares with a gap between. Its corners are ✕, leaving three squares side by side, and the only fit is filled, empty, filled. Fill the second and fourth squares and mark the middle ✕.",
            "alt": "Row one has its second and fourth squares filled and a cross in the middle.",
        },
        {
            "title": "Finish the columns",
            "caption": "Columns two and four now hold a run of four, their whole clue, so their bottom squares are ✕. Column three's top square is ✕, so its 4 must reach the bottom instead: fill that last square.",
            "alt": "Row five has crosses in columns two and four and a filled square in the middle.",
        },
        {
            "title": "A heart",
            "caption": "Every row and column now matches its clue, and the filled squares draw a heart. Nothing was guessed: each square followed from a clue and the squares already settled.",
            "alt": "The finished grid: the filled squares make a heart.",
        },
    ],
}


# --- drawing -----------------------------------------------------------------------------

def _cell(ch, r, c):
    return {"#": {"fill": "sage"}, "s": {"fill": "sage", "wash": "selection"}, "x": {"mark": "cross"}, ".": {}}[ch]


def _grid(art, rows=None, cols=None, focus=(), sel=(), echo=(), bad=()):
    """art: one string per row; '#' filled before, 's' filled now, 'x' crossed, '.' open."""
    b = board_from_art(art, _cell)
    if rows is not None:
        b["rowClues"] = [list(c) for c in rows]
    if cols is not None:
        b["colClues"] = [list(c) for c in cols]
    if focus:
        b["clueFocus"] = [{"axis": a, "index": i} for a, i in focus]
    b = merge(b, echo, {"wash": "echo"})
    b = merge(b, sel, {"wash": "selection"})
    b = merge(b, bad, {"wash": "violation"})
    return b


def _row(art, clue, **washes):
    """A single row of squares with its clue, the clue in focus."""
    return _grid([art], rows=[clue], focus=[("row", 0)], **washes)


R10 = list(range(10))

# The close-and-switch grid (trick 5). Its picture:
#     # . . . #   1 1
#     . . . . .   0
#     . # # # .   3
#     # # # # #   5
#     . # . # .   1 1
#     1 3 2 3 1
#     1       1
SWITCH_ROWS = [[1, 1], [0], [3], [5], [1, 1]]
SWITCH_COLS = [[1, 1], [3], [2], [3], [1, 1]]
SWITCH_PICTURE = ["#...#", ".....", ".###.", "#####", ".#.#."]


def _sw(r, c):
    return r * 5 + c


TRICKS = [
    {
        "id": "overlap",
        "heading": "Trick: Start with the big clues",
        "intro": "A run longer than half its line can't slide far, so some squares are filled wherever it sits.",
        "steps": [
            {
                "title": "A long clue",
                "caption": "This row is ten squares long and its clue is 8. That leaves only two spare squares, so the run can't move far.",
                "alt": "An empty row of ten squares with the clue 8.",
                "board": _row("..........", [8]),
            },
            {
                "title": "Push it left",
                "caption": "Picture the run pushed as far left as it goes. It covers the first eight squares.",
                "alt": "The first eight squares of the row are lightly highlighted.",
                "board": _row("..........", [8], echo=R10[0:8]),
            },
            {
                "title": "Push it right",
                "caption": "Now push it fully right: it covers the last eight. Every other place the run could sit lies between these two.",
                "alt": "The last eight squares of the row are lightly highlighted.",
                "board": _row("..........", [8], echo=R10[2:10]),
            },
            {
                "title": "Fill the overlap",
                "caption": "The middle six squares are inside the run both times, so they are filled wherever it sits. Fill them. The two squares at each end stay open for now.",
                "alt": "Squares three to eight are filled; the two squares at each end are still open.",
                "board": _row("..ssssss..", [8], sel=R10[2:8]),
            },
        ],
    },
    {
        "id": "add-it-up",
        "heading": "Trick: Add it up",
        "intro": "Add a line's clue numbers, plus one empty square between each pair of runs, and compare the total with the line's length.",
        "steps": [
            {
                "title": "Count the clue",
                "caption": "This row's clue is 4 1 3. The runs need 4 + 1 + 3 = 8 squares, and the two gaps between them need one each. That makes 10, the whole row.",
                "alt": "An empty row of ten squares with the clue 4 1 3.",
                "board": _row("..........", [4, 1, 3]),
            },
            {
                "title": "No room to spare",
                "caption": "With no square to spare, every run has exactly one place. Fill them in order, with a ✕ in each gap.",
                "alt": "The row is filled: four squares, a cross, one square, a cross, three squares.",
                "board": _row("ssssxsxsss", [4, 1, 3], sel=R10),
            },
            {
                "title": "One square short",
                "caption": "Here 3 + 1 + 3 is 7, and the two gaps make 9: one short of the row, so each run can slide by one square. A run of 3 then still covers its middle two squares wherever it sits.",
                "alt": "A row of ten with the clue 3 1 3. Squares two, three, eight and nine are filled.",
                "board": _row(".ss....ss.", [3, 1, 3], sel=[1, 2, 7, 8]),
            },
        ],
    },
    {
        "id": "crosses",
        "heading": "Trick: Mark what's empty",
        "intro": "A ✕ is information: marked squares fence the runs in, and a stretch too short for any run must be empty.",
        "steps": [
            {
                "title": "Two marks already",
                "caption": "This row's clue is 3, and two squares are already marked ✕. They split the row into stretches of two, two and four open squares.",
                "alt": "A row of ten with the clue 3. Squares three and six are crossed.",
                "board": _row("..x..x....", [3], sel=[2, 5]),
            },
            {
                "title": "Too short to hold it",
                "caption": "A run of 3 can't fit in a stretch of two, and the row has no other run, so none of these four squares can be filled.",
                "alt": "The two short stretches, squares one, two, four and five, are highlighted in clay.",
                "board": _row("..x..x....", [3], bad=[0, 1, 3, 4]),
            },
            {
                "title": "Then the overlap",
                "caption": "Long-press to mark all four ✕. The 3 now has only the last four squares to sit in, and a 3 in four squares always covers the middle two: fill them.",
                "alt": "The first six squares are crossed and squares eight and nine are filled.",
                "board": _row("xxxxxx.ss.", [3], sel=[6, 7, 8, 9]),
            },
        ],
    },
    {
        "id": "edges",
        "heading": "Trick: Work from the edges",
        "intro": "A filled square touching the border belongs to that end's run, so you can grow it to its full length.",
        "steps": [
            {
                "title": "Touching the border",
                "caption": "This row's clue is 4 2, and both its end squares are filled. Nothing sits beyond the border, so the left one must start the first run and the right one must end the last.",
                "alt": "A row of ten with the clue 4 2. The first and last squares are filled.",
                "board": _row("#........#", [4, 2], sel=[0, 9]),
            },
            {
                "title": "Grow the first run",
                "caption": "The first run is 4 long, so it covers the first four squares. The square right after it must be empty, or the run would be 5: mark it ✕.",
                "alt": "The first four squares are filled and the fifth is crossed.",
                "board": _row("#sssx....#", [4, 2], sel=[1, 2, 3, 4]),
            },
            {
                "title": "And the last",
                "caption": "From the right edge, the last run is 2: fill the square beside the end one, and mark the square before them ✕.",
                "alt": "The last two squares are filled and the square before them is crossed.",
                "board": _row("#sssx..xs#", [4, 2], sel=[7, 8]),
            },
        ],
    },
    {
        "id": "close-and-switch",
        "heading": "Trick: Close lines, then switch",
        "intro": "Once a line's clues are all placed the rest of it is empty, and every square you settle is news for the line that crosses it.",
        "steps": [
            {
                "title": "A 0 means nothing",
                "caption": "Row four's 5 is already filled. Row two's clue is 0: none of its squares are filled. Long-press to mark all five ✕ straight away.",
                "alt": "A five by five grid. Row four is filled and every square of row two is crossed.",
                "board": _grid([".....", "xxxxx", ".....", "#####", "....."], SWITCH_ROWS, SWITCH_COLS,
                               focus=[("row", 1)], sel=row_of({"cols": 5}, 1)),
            },
            {
                "title": "Switch to the columns",
                "caption": "Those ✕ marks are news for every column. Column two's 3 can't fit in the one square above the ✕, so it must run from row three to the bottom. Column four is the same. Fill them, and mark their top squares ✕.",
                "alt": "Columns two and four are filled in rows three to five and crossed in row one.",
                "board": _grid([".x.x.", "xxxxx", ".s.s.", "#####", ".s.s."], SWITCH_ROWS, SWITCH_COLS,
                               focus=[("col", 1), ("col", 3)], sel=[_sw(0, 1), _sw(2, 1), _sw(4, 1), _sw(0, 3), _sw(2, 3), _sw(4, 3)]),
            },
            {
                "title": "Close a finished line",
                "caption": "Back to the rows. The bottom row's clue is 1 1, and it now has two single squares with a gap between: both its runs. The line is finished, so mark its other three squares ✕.",
                "alt": "The bottom row has crosses in columns one, three and five.",
                "board": _grid([".x.x.", "xxxxx", ".s.s.", "#####", "xsxsx"], SWITCH_ROWS, SWITCH_COLS,
                               focus=[("row", 4)], sel=[_sw(4, 0), _sw(4, 2), _sw(4, 4)]),
            },
        ],
    },
]


# --- the line solver -----------------------------------------------------------------------

def _runs(clue):
    clue = list(clue)
    return [] if clue == [0] else clue


def _placements(clue, n):
    """Every way to lay the clue's runs, in order, in a line of n squares (tuples of booleans)."""
    runs = _runs(clue)
    out = []

    def go(k, line):
        if k == len(runs):
            out.append(tuple(line + [False] * (n - len(line))))
            return
        rest = sum(runs[k + 1:]) + (len(runs) - k - 1)
        for start in range(len(line), n - runs[k] - rest + 1):
            seg = line + [False] * (start - len(line)) + [True] * runs[k]
            if k < len(runs) - 1:
                seg.append(False)
            go(k + 1, seg)

    go(0, [])
    return out


def _line(board, axis, index):
    idx = row_of(board, index) if axis == "row" else col_of(board, index)
    return [board["cells"][i] for i in idx], idx


def _known(board, axis, index):
    """True for filled, False for crossed, None for open."""
    cells, _ = _line(board, axis, index)
    return [True if c.get("fill") else False if c.get("mark") == "cross" else None for c in cells]


def _clue(board, axis, index):
    return board["rowClues" if axis == "row" else "colClues"][index]


def _fits(clue, known):
    return [p for p in _placements(clue, len(known)) if all(k is None or k == v for k, v in zip(known, p))]


def _forced(clue, known):
    """(squares filled in every fit, squares empty in every fit)."""
    fits = _fits(clue, known)
    assert fits, f"clue {clue} can't fit {known}"
    n = len(known)
    return ({i for i in range(n) if all(p[i] for p in fits)},
            {i for i in range(n) if not any(p[i] for p in fits)})


def _run_lengths(bits):
    out, k = [], 0
    for b in list(bits) + [False]:
        if b:
            k += 1
        elif k:
            out.append(k)
            k = 0
    return out


def _lines(board):
    out = []
    if board.get("rowClues") is not None:
        out += [("row", r) for r in range(board["rows"])]
    if board.get("colClues") is not None:
        out += [("col", c) for c in range(board["cols"])]
    return out


def _state(board):
    return [True if c.get("fill") else False if c.get("mark") == "cross" else None for c in board["cells"]]


# --- checks ------------------------------------------------------------------------------

def _style(where, text, limit=50):
    assert "—" not in text and "–" not in text, f"{where}: has a dash"
    assert len(text.split()) <= limit, f"{where}: {len(text.split())} words"
    low = text.lower()
    for word in ("color", "center", " cell", "click"):
        assert word not in low, f"{where}: says {word.strip()!r}"


def _well_formed(where, b):
    assert len(b["cells"]) == b["rows"] * b["cols"], f"{where}: {len(b['cells'])} cells for {b['rows']}x{b['cols']}"
    if b.get("rowClues") is not None:
        assert len(b["rowClues"]) == b["rows"], f"{where}: row clues"
    if b.get("colClues") is not None:
        assert len(b["colClues"]) == b["cols"], f"{where}: column clues"
    for f in b.get("clueFocus") or []:
        assert f["axis"] in ("row", "col"), where
        clues = b["rowClues"] if f["axis"] == "row" else b["colClues"]
        assert 0 <= f["index"] < len(clues), f"{where}: focus on a missing clue"
    for i, c in enumerate(b["cells"]):
        assert set(c) <= {"fill", "mark", "wash"}, f"{where}: square {i} has {sorted(c)}"
        assert not (c.get("fill") and c.get("mark")), f"{where}: square {i} is filled and crossed"
        assert c.get("fill") in (None, "ink", "sage"), where
        assert c.get("mark") in (None, "cross"), where
        assert c.get("wash") in (None, "selection", "echo", "violation"), where
    # every line still has a way to fit its clue
    for axis, k in _lines(b):
        assert _fits(_clue(b, axis, k), _known(b, axis, k)), f"{where}: {axis} {k + 1} can't fit its clue"


def _settled_by(prev, nxt, lines, where):
    """Every square that changes from prev to nxt is forced by one of these lines, given prev."""
    before, after = _state(prev), _state(nxt)
    changed = [i for i in range(len(before)) if before[i] != after[i]]
    assert changed, f"{where}: nothing changed"
    for i in changed:
        assert before[i] is None, f"{where}: square {i} was already settled"
        ok = False
        for axis, k in lines:
            cells_known = _known(prev, axis, k)
            _, idx = _line(prev, axis, k)
            if i not in idx:
                continue
            filled, empty = _forced(_clue(prev, axis, k), cells_known)
            pos = idx.index(i)
            if (after[i] and pos in filled) or (after[i] is False and pos in empty):
                ok = True
        assert ok, f"{where}: square {i} isn't forced by {lines}"
    return changed


def _check_walkthrough(steps):
    assert len(WALKTHROUGH["steps"]) == len(steps), "one caption per lesson step"
    boards = [s["board"] for s in steps]
    for k, b in enumerate(boards):
        _well_formed(f"walkthrough {k + 1}", b)
    rows, cols = boards[0]["rowClues"], boards[0]["colClues"]
    assert rows == [[1, 1], [5], [5], [3], [1]] and cols == [[2], [4], [4], [4], [2]], "the heart's clues"

    # 1: nothing on the board yet; row two's clue is the one in focus, and it is a single 5
    assert all(not c for c in boards[0]["cells"]), "step 1 is empty"
    assert boards[0]["clueFocus"] == [{"axis": "row", "index": 1}] and rows[1] == [5]

    # 2: a 5 in a row of five fills it; rows two and three
    assert sum(rows[1]) == boards[0]["cols"] == 5 and rows[2] == [5]
    ch = _settled_by(boards[0], boards[1], [("row", 1), ("row", 2)], "step 2")
    assert sorted(ch) == row_of(boards[0], 1) + row_of(boards[0], 2)

    # 3: the edge columns already hold a run of two, their whole clue; the rest crossed
    for c in (0, 4):
        assert cols[c] == [2] and _run_lengths(_known(boards[1], "col", c)) == [2]
    ch = _settled_by(boards[1], boards[2], [("col", 0), ("col", 4)], "step 3")
    assert sorted(ch) == sorted(_sw(r, c) for r in (0, 3, 4) for c in (0, 4))

    # 4: a 4 in five squares: two placements, both cover the middle three
    pl = _placements([4], 5)
    assert len(pl) == 2 and {i for i in range(5) if all(p[i] for p in pl)} == {1, 2, 3}
    for c in (1, 2, 3):
        assert _known(boards[2], "col", c)[1:3] == [True, True], "two of the middle three already filled"
    ch = _settled_by(boards[2], boards[3], [("col", 1), ("col", 2), ("col", 3)], "step 4")
    assert sorted(ch) == [_sw(3, 1), _sw(3, 2), _sw(3, 3)]

    # 5: the top row with both corners crossed has exactly one fit: filled, empty, filled
    known = _known(boards[3], "row", 0)
    assert known[0] is False and known[4] is False and known[1:4] == [None, None, None]
    fits = _fits(rows[0], known)
    assert fits == [(False, True, False, True, False)]
    _settled_by(boards[3], boards[4], [("row", 0)], "step 5")
    assert _known(boards[4], "row", 0) == list(fits[0])

    # 6: columns two and four hold their whole 4; column three's top is crossed so its 4 reaches down
    for c in (1, 3):
        assert _known(boards[4], "col", c)[:4] == [True] * 4
    assert _known(boards[4], "col", 2)[0] is False
    ch = _settled_by(boards[4], boards[5], [("col", 1), ("col", 2), ("col", 3)], "step 6")
    assert sorted(ch) == [_sw(4, 1), _sw(4, 2), _sw(4, 3)]
    assert _known(boards[5], "col", 2)[4] is True

    # 7: every clue satisfied; the fills match the solved picture of step 6
    final = boards[6]
    for axis, k in _lines(final):
        bits = [bool(c.get("fill")) for c in _line(final, axis, k)[0]]
        assert _run_lengths(bits) == _runs(_clue(final, axis, k)), f"final {axis} {k + 1}"
    assert [bool(c.get("fill")) for c in final["cells"]] == [bool(c.get("fill")) for c in boards[5]["cells"]]
    assert all(c.get("fill") in (None, "ink") and not c.get("mark") for c in final["cells"])
    # every square of step 6 is settled
    assert None not in _state(boards[5])


def _washed(b, tone):
    return sorted(i for i, c in enumerate(b["cells"]) if c.get("wash") == tone)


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

    # overlap: 8 in 10 sits in three places; pushed left covers 1-8, pushed right 3-10, both share 3-8
    b = T["overlap"]
    pl = _placements([8], 10)
    assert len(pl) == 3, "two spare squares: three places"
    assert _washed(b[1], "echo") == [i for i in R10 if pl[0][i]], "pushed left"
    assert _washed(b[2], "echo") == [i for i in R10 if pl[-1][i]], "pushed right"
    filled, empty = _forced([8], [None] * 10)
    assert filled == set(range(2, 8)) and not empty
    assert filled == {i for i in R10 if pl[0][i] and pl[-1][i]}, "the overlap of the two extremes"
    _settled_by(b[0], b[3], [("row", 0)], "overlap 4")
    assert {i for i, v in enumerate(_state(b[3])) if v} == filled, "fills exactly the overlap"
    assert all(v is None for i, v in enumerate(_state(b[3])) if i not in filled), "the ends stay open"

    # add it up: 4 1 3 plus two gaps is 10, one placement; 3 1 3 is 9, and fills 2, 3, 8, 9 only
    b = T["add-it-up"]
    assert sum([4, 1, 3]) == 8 and sum([4, 1, 3]) + 2 == 10
    assert len(_placements([4, 1, 3], 10)) == 1
    _settled_by(b[0], b[1], [("row", 0)], "add-it-up 2")
    assert None not in _state(b[1])
    assert sum([3, 1, 3]) + 2 == 9
    filled, empty = _forced([3, 1, 3], [None] * 10)
    assert filled == {1, 2, 7, 8} and not empty
    assert {i for i, v in enumerate(_state(b[2])) if v} == filled and False not in _state(b[2])
    assert b[2]["rowClues"] == [[3, 1, 3]]
    # "each run can slide by one square": every run has exactly two starts
    pl = _placements([3, 1, 3], 10)
    for k in range(3):
        starts = {[s for s in range(10) if p[s] and (s == 0 or not p[s - 1])][k] for p in pl}
        assert len(starts) == 2, f"run {k + 1} slides by one"

    # crosses: with squares 3 and 6 crossed, the stretches are 2, 2, 4; the short ones can't hold a 3
    b = T["crosses"]
    known = _known(b[0], "row", 0)
    assert [i for i, v in enumerate(known) if v is False] == [2, 5]
    filled, empty = _forced([3], known)
    assert _washed(b[1], "violation") == [0, 1, 3, 4] and {0, 1, 3, 4} <= empty
    after_marks = _known(b[2], "row", 0)
    assert [i for i, v in enumerate(after_marks) if v is False] == [0, 1, 2, 3, 4, 5]
    f2, _ = _forced([3], [None if i not in (0, 1, 2, 3, 4, 5) else False for i in R10])
    assert f2 == {7, 8} and filled == {7, 8}
    _settled_by(b[0], b[2], [("row", 0)], "crosses 3")

    # edges: end squares filled; 4 2 grows from the left and the right
    b = T["edges"]
    _settled_by(b[0], b[1], [("row", 0)], "edges 2")
    assert _known(b[1], "row", 0)[:5] == [True, True, True, True, False]
    _settled_by(b[1], b[2], [("row", 0)], "edges 3")
    assert _known(b[2], "row", 0)[7:] == [False, True, True]
    # the first filled square at the border is the first run's start in every fit
    for p in _fits([4, 2], _known(b[0], "row", 0)):
        assert p[:5] == (True, True, True, True, False) and p[7:] == (False, True, True)

    # close and switch, on a grid whose picture fits every clue
    b = T["close-and-switch"]
    pic = board_from_art(SWITCH_PICTURE, lambda ch, r, c: {"fill": "ink"} if ch == "#" else {})
    pic.update(rowClues=SWITCH_ROWS, colClues=SWITCH_COLS)
    for axis, k in _lines(pic):
        bits = [bool(c.get("fill")) for c in _line(pic, axis, k)[0]]
        assert _run_lengths(bits) == _runs(_clue(pic, axis, k)), f"switch picture {axis} {k + 1}"
    for bb in b:
        for i, v in enumerate(_state(bb)):
            assert v is None or v == bool(pic["cells"][i].get("fill")), f"switch square {i} disagrees with the picture"
    start = _grid(["....."] * 3 + ["#####", "....."], SWITCH_ROWS, SWITCH_COLS)
    assert _runs(SWITCH_ROWS[1]) == [] and SWITCH_ROWS[1] == [0]
    ch = _settled_by(start, b[0], [("row", 1)], "switch 1")
    assert sorted(ch) == row_of(start, 1)
    # column two before the row-two crosses: the 3 could still sit higher up
    assert _forced([3], _known(start, "col", 1))[0] == {2, 3}, "without the crosses, row five isn't forced"
    ch = _settled_by(b[0], b[1], [("col", 1), ("col", 3)], "switch 2")
    assert sorted(ch) == sorted([_sw(0, 1), _sw(2, 1), _sw(4, 1), _sw(0, 3), _sw(2, 3), _sw(4, 3)])
    # the bottom row: its two singles are its whole clue
    assert _run_lengths(_known(b[1], "row", 4)[:]) == [1, 1] == SWITCH_ROWS[4]
    ch = _settled_by(b[1], b[2], [("row", 4)], "switch 3")
    assert sorted(ch) == [_sw(4, 0), _sw(4, 2), _sw(4, 4)]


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
