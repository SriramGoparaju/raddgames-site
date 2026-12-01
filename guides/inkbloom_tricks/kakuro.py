"""Kakuro: the web captions for the app's 3x3 lesson, and the tricks on small real boards.

Each trick board is built from its solution (art below: '#' is not a white square, a digit
is a white square's answer) and its clues are worked out from that solution, so every sum
on a picture is the sum of a real answer. check() proves each board has exactly that one
solution, lists every combination of distinct digits a run could hold, and fails if any
caption's reason is not true of its picture.
"""

import itertools
import json
import os

from guides.lesson import cell_index, merge, put, step, wash, with_

LESSON = "kakuro"

WALKTHROUGH = {
    "heading": "Solve one with us",
    "intro": "The smallest Kakuro there is, from the app's own lesson: two runs across, two down, and four squares to fill.",
    "steps": [
        {
            "title": "Read the clues",
            "caption": (
                "The squares with numbers carry the clues. A number in the top-right corner is the "
                "total of the run to its right; one in the bottom-left is the total of the run "
                "below it. Runs use digits 1 to 9, never repeated."
            ),
            "alt": (
                "A 3 by 3 Kakuro board: a blank corner, clues of 16 and 17 above the two columns "
                "and beside the two rows, and four empty squares."
            ),
        },
        {
            "title": "16 in two squares",
            "caption": (
                "Start with the top run: two different digits making 16. 8 and 8 would repeat, so 7 "
                "and 9 is the only way. Pencil both into each square, since the order isn't known yet."
            ),
            "alt": "The top run's two squares are highlighted and pencilled 7 9.",
        },
        {
            "title": "17 in two squares",
            "caption": (
                "The bottom run makes 17 from two squares. The largest digit is 9, and 17 − 9 "
                "leaves 8, so it can only be 8 and 9: pencil those in."
            ),
            "alt": "The bottom run's two squares are highlighted and pencilled 8 9.",
        },
        {
            "title": "Where two runs cross",
            "caption": (
                "Now read down. The left-hand column also totals 16, so it holds 7 and 9 too. Its "
                "lower square sits in the 17 across as well, which allows only 8 or 9, and 9 is the "
                "one digit in both lists."
            ),
            "alt": (
                "The left-hand column's two squares are highlighted. The lower one now holds a sage "
                "9; the upper still shows 7 9."
            ),
        },
        {
            "title": "Both runs finish",
            "caption": (
                "With the 9 placed, both of its runs finish themselves: the 17 across needs 8 "
                "beside it, and the 16 down needs 7 above it."
            ),
            "alt": "A sage 7 above the 9 and a sage 8 beside it, both highlighted.",
        },
        {
            "title": "They agree",
            "caption": (
                "The last square must make 16 across with the 7, so 9, and 17 down with the 8, "
                "also 9. The two runs agree. On bigger boards, the Run helper lists every "
                "combination that still fits the digits already in a run."
            ),
            "alt": "The finished board: 7 and 9 across the top, 9 and 8 across the bottom.",
        },
    ],
}

# ---------------------------------------------------------------------------
# The tricks
# ---------------------------------------------------------------------------

SOLUTIONS = {
    # 16 across, 23 across, 3 across; 7 down, 19 down, 16 down.
    "a": ["####", "##97", "#689", "#12#"],
    # 4 across, 22 across, 10 across; 11 down, 8 down, 17 down.
    "b": ["####", "#31#", "#859", "##28"],
    # 13 across, 10 across; 3 down, 4 down, 16 down.
    "c": ["####", "#139", "#217"],
}


def _clues(art):
    """The empty board for a solution: clue squares carry the sums of the runs they start."""
    rows, cols = len(art), len(art[0])
    cells = []
    for r in range(rows):
        for c in range(cols):
            if art[r][c] != "#":
                cells.append({})
                continue
            across = down = 0
            cc = c + 1
            while cc < cols and art[r][cc] != "#":
                across += int(art[r][cc])
                cc += 1
            rr = r + 1
            while rr < rows and art[rr][c] != "#":
                down += int(art[rr][c])
                rr += 1
            if across or down:
                cell = {"kind": "clue"}
                if across:
                    cell["across"] = across
                if down:
                    cell["down"] = down
                cells.append(cell)
            else:
                cells.append({"kind": "block"})
    return {"rows": rows, "cols": cols, "cells": cells}


def _answer(name, i):
    art = SOLUTIONS[name]
    r, c = divmod(i, len(art[0]))
    return int(art[r][c])


def _sage(board, name, indices):
    b = board
    for i in indices:
        b = put(b, [(i // b["cols"], i % b["cols"], {"value": str(_answer(name, i)), "tone": "sage"})])
    return b


def _pencil(board, marks):
    b = board
    for i, text in marks.items():
        b = merge(b, [i], {"pencil": text})
    return b


def _echo(board, indices):
    return merge(board, indices, {"wash": "echo"})


def _trick_step(title, caption, alt, board):
    s = step(caption, board, title)
    s["alt"] = alt
    return s


# --- Board A: fixed runs, then a crossing -----------------------------------

A = _clues(SOLUTIONS["a"])
a = cell_index(4)
A_16ACROSS = [a(1, 2), a(1, 3)]
A_23ACROSS = [a(2, 1), a(2, 2), a(2, 3)]
A_3ACROSS = [a(3, 1), a(3, 2)]
A_7DOWN = [a(2, 1), a(3, 1)]
A_16DOWN = [a(1, 3), a(2, 3)]
A_CORNER = a(2, 3)

FIXED_PAIRS = _pencil(A, {a(1, 2): "7 9", a(1, 3): "7 9", a(2, 3): "7 9", a(3, 1): "1 2", a(3, 2): "1 2"})
FIXED_1 = wash(FIXED_PAIRS, [a(1, 2), a(1, 3), a(2, 3), a(3, 1), a(3, 2)])
FIXED_TRIPLE = _pencil(FIXED_PAIRS, {a(2, 1): "6 8 9", a(2, 2): "6 8 9"})
FIXED_2 = wash(FIXED_TRIPLE, A_23ACROSS)
FIXED_MET = _pencil(_sage(FIXED_TRIPLE, "a", [A_CORNER, a(1, 3), a(1, 2)]), {a(2, 1): "6 8", a(2, 2): "6 8"})
FIXED_3 = wash(FIXED_MET, [A_CORNER, a(1, 3), a(1, 2)])

CROSS_SQUARE = a(2, 1)
CROSS_1 = _echo(wash(FIXED_MET, [CROSS_SQUARE]), [a(2, 2), a(2, 3), a(3, 1)])
CROSS_NARROWED = _pencil(FIXED_MET, {CROSS_SQUARE: "6"})
CROSS_2 = wash(CROSS_NARROWED, [CROSS_SQUARE])
CROSS_3 = wash(_sage(CROSS_NARROWED, "a", [CROSS_SQUARE, a(3, 1), a(3, 2), a(2, 2)]), [CROSS_SQUARE, a(3, 1), a(3, 2), a(2, 2)])

# --- Board B: extremes first -------------------------------------------------

B = _clues(SOLUTIONS["b"])
b_ = cell_index(4)
B_4ACROSS = [b_(1, 1), b_(1, 2)]
B_17DOWN = [b_(2, 3), b_(3, 3)]
B_11DOWN = [b_(1, 1), b_(2, 1)]
B_22ACROSS = [b_(2, 1), b_(2, 2), b_(2, 3)]
ELEVEN_NOTE = "11: 2+9, 3+8, 4+7, 5+6"

EXT_1 = with_(wash(B, B_4ACROSS + B_17DOWN), note=ELEVEN_NOTE)
EXT_PENCILLED = _pencil(B, {b_(1, 1): "1 3", b_(1, 2): "1 3", b_(2, 3): "8 9", b_(3, 3): "8 9"})
EXT_2 = _echo(wash(EXT_PENCILLED, [b_(1, 1)]), [b_(2, 1)])
EXT_OPENED = _sage(EXT_PENCILLED, "b", [b_(1, 1), b_(1, 2), b_(2, 1)])
EXT_3 = wash(EXT_OPENED, [b_(1, 1), b_(1, 2), b_(2, 1)])
EXT_4 = _echo(wash(_sage(EXT_OPENED, "b", [b_(2, 3), b_(3, 3)]), B_17DOWN), [b_(2, 1)])

# --- Board C: rule out combinations -----------------------------------------

C = _clues(SOLUTIONS["c"])
c_ = cell_index(4)
C_10ACROSS = [c_(2, 1), c_(2, 2), c_(2, 3)]
C_16DOWN = [c_(1, 3), c_(2, 3)]
COMBO_1 = wash(C, C_10ACROSS)
COMBO_PENCILLED = _pencil(C, {c_(1, 3): "7 9", c_(2, 3): "7 9"})
COMBO_2 = _echo(wash(COMBO_PENCILLED, [c_(2, 3)]), [c_(1, 3)])
COMBO_LEFT = _pencil(_sage(COMBO_PENCILLED, "c", [c_(2, 3), c_(1, 3)]), {c_(2, 1): "1 2", c_(2, 2): "1 2"})
COMBO_3 = wash(COMBO_LEFT, C_10ACROSS)
COMBO_4 = wash(_sage(COMBO_LEFT, "c", [c_(2, 2), c_(2, 1), c_(1, 1), c_(1, 2)]), [c_(2, 1), c_(2, 2), c_(1, 1), c_(1, 2)])

TRICKS = [
    {
        "id": "fixed-runs",
        "heading": "Trick: runs with one answer",
        "intro": "Some totals can be made only one way, so they are the first thing to look for on any board.",
        "steps": [
            _trick_step(
                "Two squares, one answer",
                "Some totals can be made only one way. Two squares making 16 must be 7 and 9, "
                "since 8 and 8 would repeat, and two making 3 must be 1 and 2. Pencil them in.",
                "A small Kakuro board. The 16 across, the 16 down and the 3 across are "
                "highlighted and pencilled 7 9, 7 9 and 1 2.",
                FIXED_1,
            ),
            _trick_step(
                "Three squares too",
                "Three squares making 23 can only be 6, 8 and 9, so pencil the two open squares. "
                "Learn the totals with one answer: 3, 4, 16 and 17 in two squares; 6, 7, 23 and "
                "24 in three.",
                "The 23 across is highlighted. Its first two squares are pencilled 6 8 9 and its "
                "last still shows 7 9.",
                FIXED_2,
            ),
            _trick_step(
                "Where two meet",
                "Where two fixed runs cross, the square must suit both lists. The corner is 7 or 9 "
                "down and 6, 8 or 9 across, so it is 9. The 16s then put 7 above it and 9 beside that.",
                "Sage digits: 9 in the corner where the 23 and the 16 meet, 7 above it, and 9 to "
                "the left of the 7.",
                FIXED_3,
            ),
        ],
    },
    {
        "id": "crossings",
        "heading": "Trick: work the crossings",
        "intro": "Every square sits in an across run and a down run, and only a digit both of them allow can go there.",
        "steps": [
            _trick_step(
                "Two runs through one square",
                "Every square sits in one run across and one down, and must suit both. This "
                "square is in the 23 across, which leaves it 6 or 8, and in the 7 down.",
                "The same board, partly solved. One square, pencilled 6 8, is highlighted, and the "
                "rest of its 23 across and its 7 down are picked out.",
                CROSS_1,
            ),
            _trick_step(
                "Compare the lists",
                "Two squares making 7 can only use 1 to 6, since each needs a partner of at least "
                "1. The 23 across leaves this square 6 or 8, and only 6 is on both lists.",
                "The square is now pencilled 6 alone.",
                CROSS_2,
            ),
            _trick_step(
                "Everything follows",
                "So it is 6. Then each run finishes in turn: 1 below it makes the 7, 2 beside that "
                "makes the 3, and 8 completes both the 23 across and the 19 down.",
                "The finished board: 6 and 8 complete the middle row, 1 and 2 the bottom row.",
                CROSS_3,
            ),
        ],
    },
    {
        "id": "extremes-first",
        "heading": "Trick: extremes first",
        "intro": "Very small and very large totals have the fewest combinations, so start with them and leave the middling ones for later.",
        "steps": [
            _trick_step(
                "Start at the extremes",
                "Read each total against its length. Two squares make 3 at the least and 17 at "
                "the most, so 4 and 17 are near the ends and have one answer each. A middling "
                "total such as 11 can be made four ways.",
                "A small Kakuro board with the 4 across and the 17 down highlighted. A note lists "
                "the four ways to make 11 in two squares.",
                EXT_1,
            ),
            _trick_step(
                "Pencil the extremes",
                "4 can only be 1 and 3, and 17 only 8 and 9: pencil them in. Then see what they "
                "cross. The first square of the 4 is also in the 11 down, and 11 can't use a 1, "
                "as its partner would be 10.",
                "The 4 across is pencilled 1 3 and the 17 down 8 9. The first square of the 4 is "
                "highlighted, and the square below it in the 11 down is picked out.",
                EXT_2,
            ),
            _trick_step(
                "One run opens the next",
                "So that square is 3, the 4's other square is 1, and the 11's other square is 8. "
                "One extreme run has already placed three digits.",
                "Sage digits: 3 and 1 across the top, and 8 below the 3.",
                EXT_3,
            ),
            _trick_step(
                "And the other extreme",
                "The 17 down is 8 and 9, and its top square shares the 22 across with that 8. "
                "So the top square is 9 and the 8 goes below it.",
                "The 17 down is highlighted, now a sage 9 above a sage 8, and the 8 in the 22 "
                "across is picked out.",
                EXT_4,
            ),
        ],
    },
    {
        "id": "rule-out-combinations",
        "heading": "Trick: rule out combinations",
        "intro": "A middling total has several combinations; let the Run helper list them, then cross off the ones the crossings forbid.",
        "steps": [
            _trick_step(
                "Several ways to make 10",
                "Three squares making 10 can be made four ways: 1+2+7, 1+3+6, 1+4+5 and 2+3+5. "
                "Tap a square, then Run helper, and the app lists them for you; ruling them out "
                "is your part.",
                "A small Kakuro board with the three squares of the 10 across highlighted.",
                COMBO_1,
            ),
            _trick_step(
                "Check them against a crossing",
                "The last square is also in the 16 down, so it is 7 or 9. No combination for the "
                "10 holds a 9, and only 1+2+7 holds a 7, so the other three are out.",
                "The 16 down is pencilled 7 9. Its lower square, the last of the 10 across, is "
                "highlighted.",
                COMBO_2,
            ),
            _trick_step(
                "One combination left",
                "So the 10 is 1, 2 and 7: the 7 goes on the crossing, and 9 above it makes the 16. "
                "The other two squares share the 1 and the 2.",
                "The 10 across is highlighted: two squares pencilled 1 2 and a sage 7, with a sage "
                "9 above the 7.",
                COMBO_3,
            ),
            _trick_step(
                "The down runs decide",
                "The 4 down can only be 1 and 3, so its lower square is the 1 and the 2 goes "
                "beside it. Above them, 1 finishes the 3 down and 3 the 4 down, and the 13 across "
                "adds up.",
                "The finished board: 1, 3 and 9 across the top, 2, 1 and 7 across the bottom.",
                COMBO_4,
            ),
        ],
    },
]

# ---------------------------------------------------------------------------
# check()
# ---------------------------------------------------------------------------


def _fail(message):
    raise AssertionError("kakuro: " + message)


def _ok(condition, message):
    if not condition:
        _fail(message)


def _digit(cell):
    v = cell.get("value")
    return int(v) if v not in (None, "") else None


def _pencil_set(cell):
    return {int(x) for x in cell.get("pencil", "").split()}


def combos(size, total):
    return [set(c) for c in itertools.combinations(range(1, 10), size) if sum(c) == total]


def _digits_of(size, total):
    return set().union(*combos(size, total)) if combos(size, total) else set()


def _white(cell):
    return cell.get("kind") is None


def _runs(board):
    """[(clue index, 'across' | 'down', total, [white squares])], checking the layout."""
    rows, cols, cells = board["rows"], board["cols"], board["cells"]
    runs = []
    for i, cell in enumerate(cells):
        kind = cell.get("kind")
        if kind == "clue":
            _ok(cell.get("across") or cell.get("down"), f"clue square {i} has no sum")
            for way, dr, dc in (("across", 0, 1), ("down", 1, 0)):
                if cell.get(way) is None:
                    continue
                r, c = divmod(i, cols)
                r, c = r + dr, c + dc
                run = []
                while r < rows and c < cols and _white(cells[r * cols + c]):
                    run.append(r * cols + c)
                    r, c = r + dr, c + dc
                _ok(len(run) >= 2, f"clue {i} {way} has a run of {len(run)}")
                _ok(combos(len(run), cell[way]), f"clue {i} {way}: {cell[way]} can't be made in {len(run)}")
                runs.append((i, way, cell[way], run))
        elif kind == "block":
            _ok(set(cell) <= {"kind"}, f"block {i} carries more than a wall")
        else:
            _ok(kind is None, f"square {i} has an unknown kind")
    for i, cell in enumerate(cells):
        if _white(cell):
            for way in ("across", "down"):
                n = sum(1 for _, w, _, run in runs if w == way and i in run)
                _ok(n == 1, f"square {i} is in {n} {way} runs")
    return runs


def _run(board, way, square):
    return next(r for r in _runs(board) if r[1] == way and square in r[3])


def _solutions(board, limit=2):
    runs = _runs(board)
    whites = [i for i, c in enumerate(board["cells"]) if _white(c)]
    grid = {}
    found = []

    def fits(i):
        for _, _, total, run in runs:
            if i not in run:
                continue
            vals = [grid[j] for j in run if j in grid]
            if len(vals) != len(set(vals)) or sum(vals) > total:
                return False
            if len(vals) == len(run) and sum(vals) != total:
                return False
        return True

    def go(k):
        if len(found) >= limit:
            return
        if k == len(whites):
            found.append(dict(grid))
            return
        i = whites[k]
        for d in range(1, 10):
            grid[i] = d
            if fits(i):
                go(k + 1)
            del grid[i]

    go(0)
    return found


def _well_formed(board, where, answer):
    rows, cols = board["rows"], board["cols"]
    _ok(len(board["cells"]) == rows * cols, f"{where}: wrong number of cells")
    for _, way, total, run in _runs(board):
        vals = [_digit(board["cells"][j]) for j in run if _digit(board["cells"][j]) is not None]
        _ok(len(vals) == len(set(vals)), f"{where}: a run repeats a digit")
        if len(vals) == len(run):
            _ok(sum(vals) == total, f"{where}: a {way} run does not add up to {total}")
        else:
            _ok(sum(vals) < total, f"{where}: a {way} run is already over {total}")
    for i, cell in enumerate(board["cells"]):
        if _white(cell):
            _ok(set(cell) <= {"value", "tone", "pencil", "wash"}, f"{where}: odd keys on square {i}")
            if _digit(cell) is not None:
                _ok(1 <= _digit(cell) <= 9 and _digit(cell) == answer[i], f"{where}: square {i} disagrees with the answer")
            if "pencil" in cell:
                _ok(_digit(cell) is None, f"{where}: square {i} has a digit and pencil marks")
                _ok(answer[i] in _pencil_set(cell), f"{where}: pencil on {i} leaves out the answer")
        else:
            _ok("wash" not in cell and "value" not in cell, f"{where}: clue or wall {i} is washed or filled")


def _washed(board, tone="selection"):
    return {i for i, cell in enumerate(board["cells"]) if cell.get("wash") == tone}


def _new_digits(before, after):
    return {
        i: _digit(c)
        for i, c in enumerate(after["cells"])
        if _digit(c) is not None and _digit(before["cells"][i]) is None
    }


def _lint(text, where):
    _ok("—" not in text and "–" not in text, f"{where}: dash in text")
    _ok(len(text.split()) <= 45, f"{where}: caption over 45 words ({len(text.split())})")


def _layout(board):
    return [{k: v for k, v in c.items() if k in ("kind", "across", "down")} for c in board["cells"]]


def _check_walkthrough():
    path = os.path.join(os.path.dirname(__file__), "..", "lessons.json")
    with open(path, encoding="utf-8") as f:
        lesson = json.load(f)[LESSON]
    boards = [s["board"] for s in lesson["steps"]]
    _ok(len(WALKTHROUGH["steps"]) == len(boards), "walkthrough step count differs from the lesson")
    for k, s in enumerate(WALKTHROUGH["steps"]):
        _ok(s.get("title") and s.get("caption") and s.get("alt"), f"walkthrough step {k} incomplete")
        _lint(s["caption"], f"walkthrough step {k}")

    final = boards[-1]
    answer = {i: _digit(c) for i, c in enumerate(final["cells"]) if _white(c)}
    _ok(None not in answer.values(), "lesson's last board is not complete")
    sols = _solutions(boards[0])
    _ok(len(sols) == 1 and sols[0] == answer, "lesson's puzzle does not have exactly its own solution")
    for k, b in enumerate(boards):
        _ok(_layout(b) == _layout(boards[0]), f"walkthrough step {k}: layout changes")
        _well_formed(b, f"walkthrough step {k}", answer)
    for k in range(1, len(boards)):
        for i in _new_digits(boards[k - 1], boards[k]):
            _ok(boards[k]["cells"][i].get("tone") == "sage", f"walkthrough step {k}: new digit not sage")

    w = cell_index(3)
    b0, b1, b2, b3, b4, b5 = boards
    clue = lambda i: b0["cells"][i]  # noqa: E731
    _ok(clue(w(0, 0)).get("kind") == "block", "step 0: the corner is not blank")
    _ok(clue(w(0, 1)).get("down") == 16 and clue(w(0, 2)).get("down") == 17, "step 0: column clues")
    _ok(clue(w(1, 0)).get("across") == 16 and clue(w(2, 0)).get("across") == 17, "step 0: row clues")
    _ok(sum(1 for c in b0["cells"] if _white(c) and _digit(c) is None) == 4 and not _washed(b0), "step 0: four empty squares")

    top = [w(1, 1), w(1, 2)]
    _ok(_run(b0, "across", w(1, 1))[2] == 16 and combos(2, 16) == [{7, 9}], "step 1: 16 in two is not only 7 + 9")
    _ok((8, 8) in [p for p in itertools.product(range(1, 10), repeat=2) if sum(p) == 16], "step 1: 8 and 8")
    _ok(_washed(b1) == set(top) and all(_pencil_set(b1["cells"][i]) == {7, 9} for i in top), "step 1: pencil 7 9")

    bottom = [w(2, 1), w(2, 2)]
    _ok(_run(b0, "across", w(2, 1))[2] == 17 and combos(2, 17) == [{8, 9}] and 17 - 9 == 8, "step 2: 17 in two")
    _ok(_washed(b2) == set(bottom) and all(_pencil_set(b2["cells"][i]) == {8, 9} for i in bottom), "step 2: pencil 8 9")

    left = [w(1, 1), w(2, 1)]
    _ok(_run(b0, "down", w(1, 1))[2] == 16 and _run(b0, "down", w(1, 1))[3] == left, "step 3: the left-hand column's 16")
    _ok(_digits_of(2, 16) & _digits_of(2, 17) == {9}, "step 3: 9 is not the one digit in both lists")
    _ok(_washed(b3) == set(left) and _new_digits(b2, b3) == {w(2, 1): 9}, "step 3: the 9")
    _ok(_pencil_set(b3["cells"][w(1, 1)]) == {7, 9}, "step 3: the upper square still shows 7 9")

    _ok(_new_digits(b3, b4) == {w(2, 2): 17 - 9, w(1, 1): 16 - 9}, "step 4: 8 beside and 7 above")
    _ok(_washed(b4) == {w(2, 2), w(1, 1)}, "step 4: wash")
    _ok(16 - 7 == 9 == 17 - 8 and _new_digits(b4, b5) == {w(1, 2): 9} and not _washed(b5), "step 5: the runs agree")


def _check_tricks():
    for name, art in SOLUTIONS.items():
        board = _clues(art)
        answer = {i: _answer(name, i) for i, c in enumerate(board["cells"]) if _white(c)}
        sols = _solutions(board)
        _ok(len(sols) == 1 and sols[0] == answer, f"board {name} does not have exactly one solution")
    which = {"fixed-runs": "a", "crossings": "a", "extremes-first": "b", "rule-out-combinations": "c"}
    _ok(3 <= len(TRICKS) <= 5, "need 3 to 5 tricks")
    for t in TRICKS:
        _ok(t["heading"].startswith("Trick: "), f"{t['id']}: heading")
        _ok(2 <= len(t["steps"]) <= 4, f"{t['id']}: needs 2 to 4 steps")
        _lint(t["intro"], f"{t['id']} intro")
        name = which[t["id"]]
        base = _clues(SOLUTIONS[name])
        answer = {i: _answer(name, i) for i, c in enumerate(base["cells"]) if _white(c)}
        for k, s in enumerate(t["steps"]):
            where = f"{t['id']} step {k}"
            _ok(s.get("title") and s.get("caption") and s.get("alt"), f"{where}: incomplete")
            _lint(s["caption"], where)
            _ok(_layout(s["board"]) == _layout(base), f"{where}: layout differs from its board")
            _well_formed(s["board"], where, answer)
        for k in range(1, len(t["steps"])):
            before, after = t["steps"][k - 1]["board"], t["steps"][k]["board"]
            for i, c in enumerate(before["cells"]):
                if _digit(c) is not None:
                    _ok(_digit(after["cells"][i]) == _digit(c), f"{t['id']} step {k}: a digit vanished")
            for i in _new_digits(before, after):
                _ok(after["cells"][i].get("tone") == "sage", f"{t['id']} step {k}: new digit not sage")

    # The one-answer totals the note and captions teach.
    for total in (3, 4, 16, 17):
        _ok(len(combos(2, total)) == 1, f"{total} in two squares has more than one answer")
    for total in (6, 7, 23, 24):
        _ok(len(combos(3, total)) == 1, f"{total} in three squares has more than one answer")
    one_way = {n: sorted(t for t in range(1, 46) if len(combos(n, t)) == 1) for n in (2, 3)}
    _ok(one_way == {2: [3, 4, 16, 17], 3: [6, 7, 23, 24]}, f"the caption's list is not every one-answer total: {one_way}")

    # A note is drawn under the board at the board's own width: it must fit.
    from guides import lessonboard

    for t in TRICKS:
        for k, s in enumerate(t["steps"]):
            note = s["board"].get("note")
            if note:
                width = s["board"]["cols"] * lessonboard.C + 2 * lessonboard.PAD
                _ok(len(note) * 13.5 * 0.6 <= width - 8, f"{t['id']} step {k}: note is wider than the picture")

    # Trick 1: fixed runs on board A.
    _ok(_run(A, "across", a(1, 2))[2:] == (16, A_16ACROSS), "fixed: the 16 across")
    _ok(_run(A, "down", a(1, 3))[2:] == (16, A_16DOWN), "fixed: the 16 down")
    _ok(_run(A, "across", a(3, 1))[2:] == (3, A_3ACROSS), "fixed: the 3 across")
    _ok(_run(A, "across", a(2, 1))[2:] == (23, A_23ACROSS), "fixed: the 23 across")
    _ok(combos(2, 16) == [{7, 9}] and combos(2, 3) == [{1, 2}] and combos(3, 23) == [{6, 8, 9}], "fixed: the fixed runs")
    for i in A_16ACROSS + A_16DOWN:
        _ok(_pencil_set(FIXED_1["cells"][i]) == {7, 9}, "fixed: pencil 7 9")
    for i in A_3ACROSS:
        _ok(_pencil_set(FIXED_1["cells"][i]) == {1, 2}, "fixed: pencil 1 2")
    _ok(_washed(FIXED_1) == set(A_16ACROSS + A_16DOWN + A_3ACROSS), "fixed: step 0 wash")
    _ok(all(_pencil_set(FIXED_2["cells"][i]) == {6, 8, 9} for i in A_23ACROSS[:2]), "fixed: pencil 6 8 9")
    _ok(_pencil_set(FIXED_2["cells"][A_CORNER]) == {7, 9}, "fixed: the corner should still show 7 9")
    _ok(_washed(FIXED_2) == set(A_23ACROSS), "fixed: step 1 wash")
    _ok(_digits_of(2, 16) & _digits_of(3, 23) == {9}, "fixed: the corner is not forced to 9")
    _ok(_new_digits(FIXED_TRIPLE, FIXED_MET) == {A_CORNER: 9, a(1, 3): 16 - 9, a(1, 2): 16 - 7}, "fixed: 9, then 7 above, then 9 beside")
    _ok(all(_pencil_set(FIXED_MET["cells"][i]) == _digits_of(3, 23) - {9} for i in A_23ACROSS[:2]), "fixed: stale pencil after the 9")

    # Trick 2: a crossing with a run that is not fixed.
    _ok(_run(A, "down", CROSS_SQUARE)[2:] == (7, A_7DOWN), "cross: the 7 down")
    _ok(len(combos(2, 7)) > 1 and _digits_of(2, 7) == set(range(1, 7)), "cross: 7 in two squares does not allow exactly 1 to 6")
    _ok(_pencil_set(CROSS_1["cells"][CROSS_SQUARE]) == {6, 8}, "cross: the 23 does not leave 6 or 8")
    _ok({6, 8} & _digits_of(2, 7) == {6}, "cross: 6 is not the one digit in both")
    _ok(_washed(CROSS_1) == {CROSS_SQUARE} and _washed(CROSS_1, "echo") == {a(2, 2), a(2, 3), a(3, 1)}, "cross: step 0 wash")
    _ok(_pencil_set(CROSS_2["cells"][CROSS_SQUARE]) == {6}, "cross: step 1 pencil")
    placed = _new_digits(CROSS_NARROWED, CROSS_3)
    _ok(placed == {CROSS_SQUARE: 6, a(3, 1): 7 - 6, a(3, 2): 3 - 1, a(2, 2): 23 - 6 - 9}, "cross: the runs do not finish 6, 1, 2, 8")
    _ok(_run(A, "down", a(2, 2))[2] == 9 + 8 + 2, "cross: the 19 down")
    _ok(all(_digit(CROSS_3["cells"][i]) is not None for i, c in enumerate(CROSS_3["cells"]) if _white(c)), "cross: not finished")

    # Trick 3: extremes first on board B.
    _ok(_run(B, "across", b_(1, 1))[2:] == (4, B_4ACROSS), "extremes: the 4 across")
    _ok(_run(B, "down", b_(2, 3))[2:] == (17, B_17DOWN), "extremes: the 17 down")
    _ok(_run(B, "down", b_(1, 1))[2:] == (11, B_11DOWN), "extremes: the 11 down")
    _ok(min(sum(c) for c in itertools.combinations(range(1, 10), 2)) == 3, "extremes: least two-square total")
    _ok(max(sum(c) for c in itertools.combinations(range(1, 10), 2)) == 17, "extremes: largest two-square total")
    _ok(sorted(tuple(sorted(c)) for c in combos(2, 11)) == [(2, 9), (3, 8), (4, 7), (5, 6)], "extremes: the note's 11")
    _ok(EXT_1["note"] == "11: " + ", ".join(f"{x}+{11 - x}" for x in range(2, 6)), "extremes: the note")
    _ok(_washed(EXT_1) == set(B_4ACROSS + B_17DOWN), "extremes: step 0 wash")
    _ok(combos(2, 4) == [{1, 3}] and combos(2, 17) == [{8, 9}], "extremes: 4 and 17")
    _ok(all(_pencil_set(EXT_2["cells"][i]) == {1, 3} for i in B_4ACROSS), "extremes: pencil 1 3")
    _ok(all(_pencil_set(EXT_2["cells"][i]) == {8, 9} for i in B_17DOWN), "extremes: pencil 8 9")
    _ok(1 not in _digits_of(2, 11) and 11 - 1 == 10, "extremes: 11 could use a 1")
    _ok({1, 3} & _digits_of(2, 11) == {3}, "extremes: the shared square is not forced to 3")
    _ok(_washed(EXT_2) == {b_(1, 1)} and _washed(EXT_2, "echo") == {b_(2, 1)}, "extremes: step 1 wash")
    _ok(_new_digits(EXT_PENCILLED, EXT_OPENED) == {b_(1, 1): 3, b_(1, 2): 4 - 3, b_(2, 1): 11 - 3}, "extremes: 3, 1 and 8")
    _ok(b_(2, 1) in B_22ACROSS and B_17DOWN[0] in B_22ACROSS, "extremes: the 17's top square does not share the 22 with the 8")
    _ok(_run(B, "across", b_(2, 1))[2] == 22, "extremes: the 22 across")
    _ok({8, 9} - {8} == {9}, "extremes: the top square")
    _ok(_new_digits(EXT_OPENED, EXT_4) == {B_17DOWN[0]: 9, B_17DOWN[1]: 8}, "extremes: step 3 placements")
    _ok(_washed(EXT_4) == set(B_17DOWN) and _washed(EXT_4, "echo") == {b_(2, 1)}, "extremes: step 3 wash")

    # Trick 4: rule out combinations on board C.
    _ok(_run(C, "across", c_(2, 1))[2:] == (10, C_10ACROSS), "combos: the 10 across")
    _ok(_run(C, "down", c_(2, 3))[2:] == (16, C_16DOWN), "combos: the 16 down")
    tens = sorted(tuple(sorted(x)) for x in combos(3, 10))
    _ok(tens == [(1, 2, 7), (1, 3, 6), (1, 4, 5), (2, 3, 5)], "combos: the caption's four ways to make 10")
    _ok(_washed(COMBO_1) == set(C_10ACROSS), "combos: step 0 wash")
    _ok(all(_pencil_set(COMBO_2["cells"][i]) == _digits_of(2, 16) == {7, 9} for i in C_16DOWN), "combos: pencil 7 9")
    _ok(not any(9 in x for x in combos(3, 10)), "combos: a combination for 10 holds a 9")
    _ok([x for x in combos(3, 10) if 7 in x] == [{1, 2, 7}], "combos: 1+2+7 is not the only one with a 7")
    _ok(_washed(COMBO_2) == {c_(2, 3)} and _washed(COMBO_2, "echo") == {c_(1, 3)}, "combos: step 1 wash")
    _ok(_new_digits(COMBO_PENCILLED, COMBO_LEFT) == {c_(2, 3): 7, c_(1, 3): 16 - 7}, "combos: the 7 and the 9")
    _ok(all(_pencil_set(COMBO_LEFT["cells"][i]) == {1, 2} for i in C_10ACROSS[:2]), "combos: pencil 1 2")
    _ok(_washed(COMBO_3) == set(C_10ACROSS), "combos: step 2 wash")
    four = _run(C, "down", c_(2, 2))
    three = _run(C, "down", c_(2, 1))
    _ok(four[2] == 4 and combos(2, 4) == [{1, 3}] and 2 not in _digits_of(2, 4), "combos: the 4 down")
    _ok({1, 2} & _digits_of(2, 4) == {1}, "combos: the 4 down's lower square is not forced to 1")
    _ok(three[2] == 3, "combos: the 3 down")
    _ok(_new_digits(COMBO_LEFT, COMBO_4) == {c_(2, 2): 1, c_(2, 1): 2, c_(1, 1): 3 - 2, c_(1, 2): 4 - 1}, "combos: the down runs")
    _ok(_run(C, "across", c_(1, 1))[2] == 1 + 3 + 9 == 13, "combos: the 13 across")


def check():
    _check_walkthrough()
    _check_tricks()
