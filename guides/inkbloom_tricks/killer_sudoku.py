"""Killer Sudoku: the web captions for the app's 4x4 lesson, and the tricks on 9x9 boards.

The trick boards are 9x9 (digits 1 to 9, 3x3 boxes, every unit adds to 45), each a part
of one real solution (SOLUTION below). Only the cages a caption talks about are drawn,
and their sums are that solution's sums. check() lists every combination of distinct
digits a cage could hold, works out candidates from the visible digits, and fails if any
caption's reason is not true of its picture.
"""

import itertools
import json
import os

from guides.lesson import (
    box_of,
    cell_index,
    col_of,
    empty_board,
    merge,
    put,
    row_of,
    step,
    wash,
    with_,
)

LESSON = "killersudoku"

WALKTHROUGH = {
    "heading": "Solve one with us",
    "intro": (
        "The app's own Killer Sudoku lesson, on a tiny 4×4 board: digits 1 to 4, boxes of two "
        "by two, and nothing filled in at the start. The cages do all the work."
    ),
    "steps": [
        {
            "title": "Cages for clues",
            "caption": (
                "Sudoku rules, plus cages: the digits in each dotted cage add up to its corner "
                "number and never repeat inside it. This 4×4 uses 1 to 4 and has nothing filled "
                "in, so the cages are the only clues."
            ),
            "alt": "A bare 4 by 4 grid in four 2 by 2 boxes, with nine dotted cages, each with its sum in the corner.",
        },
        {
            "title": "One-square cages",
            "caption": (
                "Start with the cages of a single square. A one-square cage is simply its number, "
                "so these three squares are 1, 2 and 1."
            ),
            "alt": "The top-left square and the two bottom-right squares are highlighted, holding sage digits 1, 2 and 1.",
        },
        {
            "title": "The 7 cage",
            "caption": (
                "The 7 cage covers two squares, and with digits 1 to 4 only 3 + 4 makes 7, so "
                "pencil both. They fill the bottom of the top-left box, which already has its 1, "
                "so the last square there is the 2."
            ),
            "alt": (
                "The top-left box is highlighted. Its lower two squares are pencilled 3 4, and a "
                "sage 2 fills the square beside the 1."
            ),
        },
        {
            "title": "Finish the top row",
            "caption": (
                "The 2 sits in a cage of 5, so its partner is 3. The top row then has 1, 2 and 3, "
                "which leaves 4 for its last square."
            ),
            "alt": "The top row is highlighted and now reads 1 2 3 4, the 3 and the 4 in sage.",
        },
        {
            "title": "Down from the 4",
            "caption": (
                "The 4 shares a cage of 6 with the square below it, so that square is 2. The 7 "
                "cage holds this row's 3 and 4, so the one square left in the row is the 1."
            ),
            "alt": "The top-right 4 and the second row are highlighted. A sage 2 sits under the 4 and a sage 1 beside it.",
        },
        {
            "title": "Which way round?",
            "caption": (
                "Which way round go the 3 and 4? The first column's lower cage makes 6 from two "
                "squares: only 2 and 4, since 3 and 3 would repeat. So the column's 4 is down "
                "there: this square is 3, its neighbour 4."
            ),
            "alt": "The first column is highlighted. In the second row, a sage 3 fills the first square and a sage 4 the one beside it.",
        },
        {
            "title": "That cage's order",
            "caption": (
                "That cage holds 2 and 4. The bottom row already has a 2, so the 4 goes at the "
                "bottom and the 2 above it."
            ),
            "alt": "The first column is highlighted and now reads 1, 3, 2, 4 from top to bottom.",
        },
        {
            "title": "The last cage",
            "caption": (
                "The cage of 8 already holds a 1, so its other two squares make 7: 3 and 4. The "
                "third column has a 3, so the 4 goes in it and the 3 beside it. The last two "
                "squares follow, and every cage adds up."
            ),
            "alt": "The finished 4 by 4 grid, every square filled, with all nine cages adding up.",
        },
    ],
}

# ---------------------------------------------------------------------------
# The tricks, on parts of one 9x9 solution
# ---------------------------------------------------------------------------

SOLUTION = [
    "534678912",
    "672195348",
    "198342567",
    "859761423",
    "426853791",
    "713924856",
    "961537284",
    "287419635",
    "345286179",
]

BOXES = {"rows": 3, "cols": 3}
at = cell_index(9)
_SOL = [int(ch) for row in SOLUTION for ch in row]


def _cage(*squares):
    cells = sorted(at(r, c) for r, c in squares)
    return {"cells": cells, "sum": sum(_SOL[i] for i in cells)}


def _board(givens=(), cages=()):
    """A 9x9 board with these givens [(row, col)] (digits from SOLUTION) and cages."""
    b = with_(empty_board(9, 9), boxes=BOXES, cages=list(cages))
    return put(b, [(r, c, {"value": str(_SOL[at(r, c)])}) for r, c in givens])


def _sage(board, squares):
    return put(board, [(r, c, {"value": str(_SOL[at(r, c)]), "tone": "sage"}) for r, c in squares])


def _pencil(board, indices, text):
    return merge(board, indices, {"pencil": text})


def _echo(board, indices):
    return merge(board, indices, {"wash": "echo"})


def _trick_step(title, caption, alt, board):
    s = step(caption, board, title)
    s["alt"] = alt
    return s


# --- Trick 1: sums with one answer -----------------------------------------

FIXED_17 = _cage((4, 3), (5, 3))
FIXED_6 = _cage((4, 1), (5, 1), (5, 2))
FIXED_BASE = _board([(5, 6)], [FIXED_17, FIXED_6])
FIXED_1 = wash(FIXED_BASE, FIXED_17["cells"] + FIXED_6["cells"])
FIXED_PENCILLED = _pencil(_pencil(FIXED_BASE, FIXED_17["cells"], "8 9"), FIXED_6["cells"], "1 2 3")
FIXED_2 = _echo(wash(FIXED_PENCILLED, [at(5, 3)]), [at(5, 6)])
FIXED_3 = wash(_sage(FIXED_PENCILLED, [(4, 3), (5, 3)]), FIXED_17["cells"])

# --- Trick 2: no repeats in a cage -----------------------------------------

NOREP_4 = _cage((6, 4), (7, 4))
NOREP_10 = _cage((1, 3), (1, 4))
NOREP_BASE = _board([(7, 7), (0, 0), (2, 6)], [NOREP_4, NOREP_10])
NOREP_PENCILLED = _pencil(NOREP_BASE, NOREP_4["cells"], "1 3")
NOREP_1 = wash(NOREP_PENCILLED, NOREP_4["cells"])
NOREP_PLACED = _sage(NOREP_PENCILLED, [(6, 4), (7, 4)])
NOREP_2 = _echo(wash(NOREP_PLACED, NOREP_4["cells"]), [at(7, 7)])
NOREP_3 = with_(wash(NOREP_PLACED, NOREP_10["cells"]), note="10 is 1+9, 2+8, 3+7 or 4+6, never 5+5")
NOREP_FIVES = [at(0, 0), at(2, 6)]
NOREP_4TH = _echo(wash(_sage(NOREP_PLACED, [(1, 5)]), box_of(NOREP_BASE, BOXES, 0, 1)), NOREP_FIVES)

# --- Trick 3: the rule of 45 -------------------------------------------------

R45_A = _cage((3, 3), (4, 3))
R45_B = _cage((3, 4), (3, 5), (4, 5))
R45_C = _cage((4, 4), (5, 4), (5, 3))
R45_D = _cage((5, 5), (6, 5))
R45_INSIDE = [R45_A, R45_B, R45_C]
R45_BASE = _board([], [R45_A, R45_B, R45_C, R45_D])
R45_BOX = box_of(R45_BASE, BOXES, 1, 1)
R45_LEFT = at(5, 5)
R45_1 = wash(R45_BASE, R45_BOX)
R45_2 = _echo(wash(R45_BASE, [R45_LEFT]), R45_A["cells"] + R45_B["cells"] + R45_C["cells"])
R45_3 = wash(_sage(R45_BASE, [(5, 5)]), [R45_LEFT])
R45_4 = wash(_sage(R45_3, [(6, 5)]), R45_D["cells"])

# --- Trick 4: cages and lines together ---------------------------------------

LINE_24 = _cage((0, 4), (0, 5), (0, 6))
LINE_3 = _cage((0, 7), (0, 8))
LINE_REST = [at(0, 0), at(0, 1), at(0, 2), at(0, 3)]
LINE_COLUMN = [at(2, 3), at(6, 3), at(7, 3)]
LINE_BASE = _board([(2, 3), (6, 3), (7, 3)], [LINE_24, LINE_3])
LINE_CAGED = _pencil(_pencil(LINE_BASE, LINE_24["cells"], "7 8 9"), LINE_3["cells"], "1 2")
LINE_1 = wash(LINE_CAGED, LINE_24["cells"] + LINE_3["cells"])
LINE_RESTED = _pencil(LINE_CAGED, LINE_REST, "3 4 5 6")
LINE_2 = wash(LINE_RESTED, LINE_REST)
LINE_3RD = _echo(
    wash(_pencil(_sage(LINE_RESTED, [(0, 3)]), LINE_REST[:3], "3 4 5"), [at(0, 3)]),
    LINE_COLUMN,
)

TRICKS = [
    {
        "id": "fixed-sums",
        "heading": "Trick: sums with one answer",
        "intro": (
            "A few cage sums can be made only one way, and they are where a board opens up; on "
            "these 9×9 boards only the cages that matter are drawn."
        ),
        "steps": [
            _trick_step(
                "Sums with one answer",
                "Some cage sums can be made only one way. Two squares adding to 17 must be 8 and "
                "9. Three squares adding to 6 must be 1, 2 and 3, the three smallest digits.",
                "A 9 by 9 grid with two cages highlighted: an upright two-square cage of 17 in the "
                "centre box, and an L-shaped three-square cage of 6 in the box to its left.",
                FIXED_1,
            ),
            _trick_step(
                "Pencil them in",
                "Pencil those digits in first: they hold whatever else happens. Then ordinary "
                "Sudoku picks the order. The lower square of the 17 shares a row with an 8, so it "
                "can't be the 8.",
                "The 17 cage is pencilled 8 9 and the 6 cage 1 2 3. The lower square of the 17 is "
                "highlighted, and an 8 further along its row is picked out.",
                FIXED_2,
            ),
            _trick_step(
                "Play it",
                "So the lower square is 9 and the one above it 8. Worth learning by heart: in two "
                "squares, 3, 4, 16 and 17 have one answer each; in three squares, 6, 7, 23 and 24 do.",
                "The 17 cage now holds a sage 8 above a sage 9. The 6 cage is still pencilled 1 2 3.",
                FIXED_3,
            ),
        ],
    },
    {
        "id": "no-repeats",
        "heading": "Trick: no repeats in a cage",
        "intro": "A cage never holds the same digit twice, and that rules out more combinations than you might expect.",
        "steps": [
            _trick_step(
                "Not 2 and 2",
                "Two squares adding to 4 could be 1 and 3, or 2 and 2. A cage never repeats a "
                "digit, so 2 and 2 is out, and this cage must be 1 and 3.",
                "An upright two-square cage of 4 in the bottom-middle box is highlighted and "
                "pencilled 1 3 in both squares.",
                NOREP_1,
            ),
            _trick_step(
                "Sudoku settles the order",
                "The lower square shares a row with a 3, so it can't be the 3. It takes the 1, and "
                "the square above it the 3.",
                "The cage now holds a sage 3 above a sage 1. The 3 further along the lower "
                "square's row is picked out.",
                NOREP_2,
            ),
            _trick_step(
                "No half and half",
                "The same rule cuts the middle digit out of an even sum. Two squares adding to 10 "
                "can't hold a 5, because the other square would need a 5 as well.",
                "A two-square cage of 10 in the top-middle box is highlighted. A note under the "
                "board reads: 10 is 1+9, 2+8, 3+7 or 4+6, never 5+5.",
                NOREP_3,
            ),
            _trick_step(
                "So the 5 goes elsewhere",
                "This box still needs a 5. The 5s elsewhere in its top and bottom rows rule those "
                "rows out, and the cage can't take one, so the 5 goes in the last square of the "
                "middle row.",
                "The top-middle box is highlighted, with a sage 5 at the right end of its middle "
                "row. The 5s in the top row and the third row are picked out.",
                NOREP_4TH,
            ),
        ],
    },
    {
        "id": "rule-of-45",
        "heading": "Trick: the rule of 45",
        "intro": "Every row, column and box holds 1 to 9 once, so each adds up to 45, and the cages inside one tell you what the rest must make.",
        "steps": [
            _trick_step(
                "Every box adds to 45",
                "A box holds 1 to 9 once each, and those add up to 45. In the centre box, three "
                "cages lie wholly inside it and cover every square but one.",
                "A 9 by 9 grid with the centre box highlighted. Cages of 15, 10 and 16 fill it "
                "except its bottom-right square, which belongs to a cage of 11 reaching down out "
                "of the box.",
                R45_1,
            ),
            _trick_step(
                "Subtract",
                "Those three cages add to 15 + 10 + 16 = 41. The box must reach 45, so the one "
                "square left over holds 45 − 41 = 4.",
                "The bottom-right square of the centre box is highlighted, and the eight squares "
                "of the three inner cages are picked out more quietly.",
                R45_2,
            ),
            _trick_step(
                "Place it",
                "So that square is 4, though its own cage pokes out of the box and could not have "
                "told you. Rows and columns work the same way: each adds up to 45 too.",
                "A sage 4 fills the bottom-right square of the centre box.",
                R45_3,
            ),
            _trick_step(
                "Its cage follows",
                "Now its own cage is easy. It adds to 11, and 11 − 4 leaves 7 for the square below.",
                "The cage of 11 is highlighted: a sage 4 above a sage 7.",
                R45_4,
            ),
        ],
    },
    {
        "id": "cage-and-line",
        "heading": "Trick: cages and lines together",
        "intro": "Pencil the most limited cages first, then let ordinary Sudoku take over: a cage inside one row claims its digits from that row.",
        "steps": [
            _trick_step(
                "Pencil the tight cages",
                "Start with the cages that have one answer. In this row, three squares adding to "
                "24 must be 7, 8 and 9, and two adding to 3 must be 1 and 2.",
                "The top row of a 9 by 9 grid. A three-square cage of 24 is pencilled 7 8 9, and a "
                "two-square cage of 3 at the right-hand end is pencilled 1 2.",
                LINE_1,
            ),
            _trick_step(
                "What the row has left",
                "Between them, those cages hold the row's 1, 2, 7, 8 and 9, whatever their order. "
                "So the other four squares of the row can only be 3, 4, 5 and 6.",
                "The first four squares of the top row are highlighted and pencilled 3 4 5 6.",
                LINE_2,
            ),
            _trick_step(
                "A column finishes it",
                "Now bring in the columns. The fourth square's column already has 3, 5 and 4, so "
                "of those four digits only 6 is left for it.",
                "A sage 6 fills the fourth square of the top row. The 3, 5 and 4 lower in its "
                "column are picked out, and the first three squares now read 3 4 5.",
                LINE_3RD,
            ),
        ],
    },
]

# ---------------------------------------------------------------------------
# check()
# ---------------------------------------------------------------------------


def _fail(message):
    raise AssertionError("killer sudoku: " + message)


def _ok(condition, message):
    if not condition:
        _fail(message)


def _digit(cell):
    v = cell.get("value")
    return int(v) if v not in (None, "") else None


def _pencil_set(cell):
    return {int(x) for x in cell.get("pencil", "").split()}


def combos(size, total, top=9):
    """Every set of `size` distinct digits from 1..top adding to `total`."""
    return [set(c) for c in itertools.combinations(range(1, top + 1), size) if sum(c) == total]


def _units(board):
    n = board["rows"]
    bx = board["boxes"]
    units = [row_of(board, r) for r in range(n)] + [col_of(board, c) for c in range(n)]
    for br in range(n // bx["rows"]):
        for bc in range(n // bx["cols"]):
            units.append(box_of(board, bx, br, bc))
    return units


def _candidates(board, i):
    """Digits square i can take from row, column and box elimination (cages ignored)."""
    n = board["rows"]
    if _digit(board["cells"][i]) is not None:
        return None
    seen = set()
    for unit in _units(board):
        if i in unit:
            seen |= {_digit(board["cells"][j]) for j in unit if _digit(board["cells"][j]) is not None}
    return set(range(1, n + 1)) - seen


def _contiguous(cells, cols):
    cells = set(cells)
    start = next(iter(cells))
    seen, todo = {start}, [start]
    while todo:
        i = todo.pop()
        r, c = divmod(i, cols)
        for j, ok in ((i - cols, r > 0), (i + cols, True), (i - 1, c > 0), (i + 1, c < cols - 1)):
            if ok and j in cells and j not in seen:
                seen.add(j)
                todo.append(j)
    return seen == cells


def _well_formed(board, where, solution=None, cover=False):
    n = board["rows"]
    _ok(board["cols"] == n and len(board["cells"]) == n * n, f"{where}: wrong number of cells")
    _ok(board["boxes"]["rows"] * board["boxes"]["cols"] == n, f"{where}: boxes do not tile the board")
    for unit in _units(board):
        digits = [_digit(board["cells"][j]) for j in unit if _digit(board["cells"][j]) is not None]
        _ok(len(digits) == len(set(digits)), f"{where}: a digit repeats in a unit")
        _ok(all(1 <= d <= n for d in digits), f"{where}: digit out of range")
    owned = {}
    for cage in board.get("cages", []):
        cells = cage["cells"]
        _ok(cells and len(cells) == len(set(cells)), f"{where}: cage has repeated squares")
        _ok(all(0 <= i < n * n for i in cells), f"{where}: cage off the board")
        _ok(_contiguous(cells, n), f"{where}: cage {cells} is not one piece")
        _ok(combos(len(cells), cage["sum"], n), f"{where}: no digits can make cage {cage}")
        for i in cells:
            _ok(i not in owned, f"{where}: cages overlap on square {i}")
            owned[i] = cage
        digits = [_digit(board["cells"][i]) for i in cells if _digit(board["cells"][i]) is not None]
        _ok(len(digits) == len(set(digits)), f"{where}: a digit repeats in cage {cells}")
        if len(digits) == len(cells):
            _ok(sum(digits) == cage["sum"], f"{where}: cage {cells} does not add up to {cage['sum']}")
        else:
            _ok(sum(digits) < cage["sum"], f"{where}: cage {cells} is already over its sum")
        if solution is not None:
            _ok(sum(solution[i] for i in cells) == cage["sum"], f"{where}: cage {cells} disagrees with the solution")
    if cover:
        _ok(len(owned) == n * n, f"{where}: cages do not cover the board")
    for i, cell in enumerate(board["cells"]):
        _ok(set(cell) <= {"value", "tone", "pencil", "wash", "mark"}, f"{where}: odd keys on square {i}")
        if solution is not None and _digit(cell) is not None:
            _ok(_digit(cell) == solution[i], f"{where}: square {i} disagrees with the solution")
        if "pencil" in cell:
            _ok(_digit(cell) is None, f"{where}: square {i} has a digit and pencil marks")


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


def _cage_of(board, i):
    return next(c for c in board["cages"] if i in c["cells"])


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
    n = final["rows"]
    _ok(n == 4 and final["boxes"] == {"rows": 2, "cols": 2}, "lesson is not a 4x4 with 2x2 boxes")
    solution = [_digit(c) for c in final["cells"]]
    _ok(None not in solution, "lesson's last board is not complete")
    for unit in _units(final):
        _ok(sorted(solution[j] for j in unit) == [1, 2, 3, 4], "lesson's last board breaks a unit")
    for k, b in enumerate(boards):
        _ok(b["cages"] == boards[0]["cages"], f"walkthrough step {k}: cages change")
        _well_formed(b, f"walkthrough step {k}", solution, cover=True)
    for k in range(1, len(boards)):
        for i, d in _new_digits(boards[k - 1], boards[k]).items():
            _ok(boards[k]["cells"][i].get("tone") == "sage", f"walkthrough step {k}: new digit not sage")

    at4 = cell_index(4)
    b0, b1, b2, b3, b4, b5, b6, b7 = boards
    _ok(not _washed(b0) and all(_digit(c) is None for c in b0["cells"]), "step 0 should be bare")

    singles = [c for c in b0["cages"] if len(c["cells"]) == 1]
    _ok([(c["cells"][0], c["sum"]) for c in singles] == [(0, 1), (14, 2), (15, 1)], "step 1: one-square cages differ")
    _ok(_washed(b1) == {0, 14, 15} and _new_digits(b0, b1) == {0: 1, 14: 2, 15: 1}, "step 1: placements")

    seven = _cage_of(b0, at4(1, 0))
    _ok(seven["sum"] == 7 and seven["cells"] == [at4(1, 0), at4(1, 1)], "step 2: the 7 cage")
    _ok(combos(2, 7, 4) == [{3, 4}], "step 2: 7 from two of 1 to 4 is not only 3 + 4")
    box00 = box_of(b0, b0["boxes"], 0, 0)
    _ok(_washed(b2) == set(box00), "step 2: wash is not the top-left box")
    _ok(set(seven["cells"]) <= set(box00) and all(divmod(i, 4)[0] == 1 for i in seven["cells"]), "step 2: cage is not the box's bottom")
    _ok(all(_pencil_set(b2["cells"][i]) == {3, 4} for i in seven["cells"]), "step 2: pencil is not 3 4")
    _ok(_digit(b1["cells"][0]) == 1, "step 2: the box's 1")
    rest = [i for i in box00 if i not in seven["cells"] and _digit(b1["cells"][i]) is None]
    _ok(rest == [at4(0, 1)], "step 2: the box should have one square left")
    _ok(set(range(1, 5)) - {1} - {3, 4} == {2}, "step 2: the box's last square is not forced to 2")
    _ok(_new_digits(b1, b2) == {at4(0, 1): 2}, "step 2: the remaining square should be the 2")

    five = _cage_of(b0, at4(0, 1))
    _ok(five["sum"] == 5 and five["cells"] == [at4(0, 1), at4(0, 2)], "step 3: the cage of 5")
    _ok(_new_digits(b2, b3) == {at4(0, 2): 3, at4(0, 3): 4} and _washed(b3) == set(row_of(b0, 0)), "step 3")

    six = _cage_of(b0, at4(0, 3))
    _ok(six["sum"] == 6 and six["cells"] == [at4(0, 3), at4(1, 3)], "step 4: the cage of 6")
    _ok(_digit(b3["cells"][at4(0, 3)]) == 4 and six["sum"] - 4 == 2, "step 4: the 4's partner is not 2")
    row1_left = set(range(1, 5)) - {3, 4} - {2}
    _ok(set(seven["cells"]) <= set(row_of(b0, 1)) and row1_left == {1}, "step 4: the row's last square is not forced to 1")
    _ok(_new_digits(b3, b4) == {at4(1, 3): 2, at4(1, 2): 1}, "step 4: placements")
    _ok(_washed(b4) == {at4(0, 3)} | set(row_of(b0, 1)), "step 4: wash")

    lower = _cage_of(b0, at4(2, 0))
    _ok(lower["sum"] == 6 and lower["cells"] == [at4(2, 0), at4(3, 0)], "step 5: the first column's lower cage")
    _ok(combos(2, 6, 4) == [{2, 4}], "step 5: 6 from two of 1 to 4 is not only 2 and 4")
    _ok(_washed(b5) == set(col_of(b0, 0)), "step 5: wash is not the first column")
    _ok(_new_digits(b4, b5) == {at4(1, 0): 3, at4(1, 1): 4}, "step 5: placements")

    _ok(_digit(b5["cells"][at4(3, 2)]) == 2, "step 6: the bottom row's 2")
    _ok(_new_digits(b5, b6) == {at4(3, 0): 4, at4(2, 0): 2} and _washed(b6) == set(col_of(b0, 0)), "step 6")

    eight = _cage_of(b0, at4(1, 2))
    _ok(eight["sum"] == 8 and len(eight["cells"]) == 3 and _digit(b6["cells"][at4(1, 2)]) == 1, "step 7: the cage of 8")
    _ok(combos(2, 7, 4) == [{3, 4}], "step 7: 7 from two squares")
    _ok(_digit(b6["cells"][at4(0, 2)]) == 3 and at4(2, 2) in col_of(b0, 2), "step 7: the third column's 3")
    _ok(_new_digits(b6, b7) == {at4(2, 2): 4, at4(2, 3): 3, at4(2, 1): 1, at4(3, 1): 3}, "step 7: placements")
    _ok(not _washed(b7), "step 7 should have no wash")


def _check_tricks():
    sol = _SOL
    full = with_(empty_board(9, 9), boxes=BOXES)
    full = put(full, [(i // 9, i % 9, {"value": str(sol[i])}) for i in range(81)])
    for unit in _units(full):
        _ok(sorted(sol[j] for j in unit) == list(range(1, 10)), "SOLUTION is not a valid Sudoku")

    _ok(3 <= len(TRICKS) <= 5, "need 3 to 5 tricks")
    for t in TRICKS:
        _ok(t["heading"].startswith("Trick: "), f"{t['id']}: heading")
        _ok(2 <= len(t["steps"]) <= 4, f"{t['id']}: needs 2 to 4 steps")
        _lint(t["intro"], f"{t['id']} intro")
        for k, s in enumerate(t["steps"]):
            where = f"{t['id']} step {k}"
            _ok(s.get("title") and s.get("caption") and s.get("alt"), f"{where}: incomplete")
            _lint(s["caption"], where)
            _ok(s["board"]["rows"] == 9 and s["board"]["boxes"] == BOXES, f"{where}: not 9x9")
            _well_formed(s["board"], where, sol)
            _ok(s["board"]["cages"] == t["steps"][0]["board"]["cages"], f"{where}: cages change")
        for k in range(1, len(t["steps"])):
            before, after = t["steps"][k - 1]["board"], t["steps"][k]["board"]
            for i, c in enumerate(before["cells"]):
                if _digit(c) is not None:
                    _ok(_digit(after["cells"][i]) == _digit(c), f"{t['id']} step {k}: a digit vanished")
            for i in _new_digits(before, after):
                _ok(after["cells"][i].get("tone") == "sage", f"{t['id']} step {k}: new digit not sage")

    # Trick 1: 17 in two squares is 8 + 9; 6 in three is 1 + 2 + 3; the row's 8 orders the pair.
    _ok(FIXED_17["sum"] == 17 and FIXED_6["sum"] == 6, "fixed: cage sums")
    _ok(combos(2, 17) == [{8, 9}] and combos(3, 6) == [{1, 2, 3}], "fixed: the sums are not one-answer")
    _ok(_washed(FIXED_1) == set(FIXED_17["cells"] + FIXED_6["cells"]), "fixed: step 0 wash")
    _ok(all(_pencil_set(FIXED_2["cells"][i]) == {8, 9} for i in FIXED_17["cells"]), "fixed: 17 pencil")
    _ok(all(_pencil_set(FIXED_2["cells"][i]) == {1, 2, 3} for i in FIXED_6["cells"]), "fixed: 6 pencil")
    lower = at(5, 3)
    _ok(FIXED_17["cells"] == [at(4, 3), lower], "fixed: the 17 cage is not upright")
    _ok(_washed(FIXED_2) == {lower} and _washed(FIXED_2, "echo") == {at(5, 6)}, "fixed: step 1 wash")
    _ok(_digit(FIXED_BASE["cells"][at(5, 6)]) == 8 and at(5, 6) in row_of(FIXED_BASE, 5), "fixed: the row's 8")
    _ok(_candidates(FIXED_BASE, lower) & {8, 9} == {9}, "fixed: the lower square is not forced to 9")
    _ok(_new_digits(FIXED_PENCILLED, FIXED_3) == {at(4, 3): 8, lower: 9}, "fixed: placements")
    for d in (3, 4, 16, 17):
        _ok(len(combos(2, d)) == 1, f"fixed: {d} in two squares has more than one answer")
    for d in (6, 7, 23, 24):
        _ok(len(combos(3, d)) == 1, f"fixed: {d} in three squares has more than one answer")
    _ok(all(_pencil_set(FIXED_3["cells"][i]) == {1, 2, 3} for i in FIXED_6["cells"]), "fixed: 6 cage still pencilled")

    # Trick 2: 4 in two squares is 1 + 3 (2 + 2 repeats); 10 in two squares never holds a 5.
    _ok(NOREP_4["sum"] == 4 and NOREP_10["sum"] == 10, "no-repeats: cage sums")
    with_repeats = [p for p in itertools.product(range(1, 10), repeat=2) if sum(p) == 4]
    _ok((2, 2) in with_repeats and combos(2, 4) == [{1, 3}], "no-repeats: 4 is not 1+3 once 2+2 is out")
    _ok(all(_pencil_set(NOREP_1["cells"][i]) == {1, 3} for i in NOREP_4["cells"]), "no-repeats: pencil 1 3")
    _ok(_washed(NOREP_1) == set(NOREP_4["cells"]), "no-repeats: step 0 wash")
    low = at(7, 4)
    _ok(NOREP_4["cells"] == [at(6, 4), low], "no-repeats: the cage is not upright")
    _ok(_digit(NOREP_BASE["cells"][at(7, 7)]) == 3, "no-repeats: the row's 3")
    _ok(3 not in _candidates(NOREP_BASE, low), "no-repeats: the lower square could still be 3")
    _ok(_new_digits(NOREP_PENCILLED, NOREP_PLACED) == {low: 1, at(6, 4): 3}, "no-repeats: placements")
    _ok(_washed(NOREP_2, "echo") == {at(7, 7)}, "no-repeats: step 1 echo")
    tens = combos(2, 10)
    _ok(all(5 not in c for c in tens) and (5, 5) in [p for p in itertools.product(range(1, 10), repeat=2) if sum(p) == 10], "no-repeats: 10")
    _ok(sorted(tuple(sorted(c)) for c in tens) == [(1, 9), (2, 8), (3, 7), (4, 6)], "no-repeats: the note's list")
    from guides import lessonboard

    note = NOREP_3["note"]
    _ok(len(note) * 13.5 * 0.6 <= 9 * lessonboard.C + 2 * lessonboard.PAD - 8, "no-repeats: note is wider than the picture")
    _ok(_washed(NOREP_3) == set(NOREP_10["cells"]), "no-repeats: step 2 wash")
    box = box_of(NOREP_BASE, BOXES, 0, 1)
    _ok(set(NOREP_10["cells"]) <= set(box), "no-repeats: the 10 cage is not in the box")
    _ok(all(_digit(NOREP_PLACED["cells"][i]) != 5 for i in box), "no-repeats: the box already has a 5")
    fits = [i for i in box if 5 in (_candidates(NOREP_PLACED, i) or set())]
    _ok(fits == [at(1, 3), at(1, 4), at(1, 5)], f"no-repeats: 5 fits {fits}")
    _ok([i for i in fits if i not in NOREP_10["cells"]] == [at(1, 5)], "no-repeats: the cage does not leave one square")
    for f5 in NOREP_FIVES:
        _ok(_digit(NOREP_BASE["cells"][f5]) == 5 and divmod(f5, 9)[0] in (0, 2), "no-repeats: the ruling 5s")
    _ok(_new_digits(NOREP_PLACED, NOREP_4TH) == {at(1, 5): 5} and _washed(NOREP_4TH) == set(box), "no-repeats: step 3")
    _ok(_washed(NOREP_4TH, "echo") == set(NOREP_FIVES), "no-repeats: step 3 echo")

    # Trick 3: the rule of 45 in the centre box.
    box = set(R45_BOX)
    inside = [i for c in R45_INSIDE for i in c["cells"]]
    _ok(all(set(c["cells"]) <= box for c in R45_INSIDE), "45: a cage is not wholly inside the box")
    _ok(len(inside) == 8 and box - set(inside) == {R45_LEFT}, "45: the inner cages do not cover all but one square")
    _ok(R45_LEFT in R45_D["cells"] and not set(R45_D["cells"]) <= box, "45: the leftover's cage does not poke out")
    _ok([c["sum"] for c in R45_INSIDE] == [15, 10, 16] and sum(c["sum"] for c in R45_INSIDE) == 41, "45: the sums")
    _ok(sum(range(1, 10)) == 45 and 45 - 41 == 4 == sol[R45_LEFT], "45: the leftover is not 4")
    _ok(R45_D["sum"] == 11 and len(combos(2, 11)) > 1, "45: the poking cage could have told you")
    _ok(_washed(R45_1) == box and _washed(R45_2) == {R45_LEFT} and _washed(R45_2, "echo") == set(inside), "45: washes")
    _ok(_new_digits(R45_BASE, R45_3) == {R45_LEFT: 4}, "45: step 2 placement")
    below = at(6, 5)
    _ok(R45_D["cells"] == [R45_LEFT, below] and 11 - 4 == 7 == sol[below], "45: the square below")
    _ok(_new_digits(R45_3, R45_4) == {below: 7} and _washed(R45_4) == set(R45_D["cells"]), "45: step 3")

    # Trick 4: cages and lines.
    _ok(LINE_24["sum"] == 24 and LINE_3["sum"] == 3, "line: cage sums")
    _ok(combos(3, 24) == [{7, 8, 9}] and combos(2, 3) == [{1, 2}], "line: the cages are not one-answer")
    row0 = row_of(LINE_BASE, 0)
    _ok(set(LINE_24["cells"]) | set(LINE_3["cells"]) <= set(row0), "line: the cages are not in the row")
    _ok(all(_pencil_set(LINE_1["cells"][i]) == {7, 8, 9} for i in LINE_24["cells"]), "line: 24 pencil")
    _ok(all(_pencil_set(LINE_1["cells"][i]) == {1, 2} for i in LINE_3["cells"]), "line: 3 pencil")
    _ok(_washed(LINE_1) == set(LINE_24["cells"] + LINE_3["cells"]), "line: step 0 wash")
    rest = [i for i in row0 if i not in LINE_24["cells"] + LINE_3["cells"]]
    _ok(rest == LINE_REST, "line: the rest of the row")
    left_for_rest = set(range(1, 10)) - {7, 8, 9} - {1, 2}
    _ok(left_for_rest == {3, 4, 5, 6}, "line: the rest is not 3, 4, 5 and 6")
    _ok(all(_pencil_set(LINE_2["cells"][i]) == left_for_rest for i in LINE_REST), "line: step 1 pencil")
    _ok(_washed(LINE_2) == set(LINE_REST), "line: step 1 wash")
    target = at(0, 3)
    _ok([_digit(LINE_BASE["cells"][i]) for i in LINE_COLUMN] == [3, 5, 4], "line: the column's 3, 5 and 4")
    _ok(all(i in col_of(LINE_BASE, 3) for i in LINE_COLUMN), "line: those digits are not in its column")
    _ok(left_for_rest & _candidates(LINE_BASE, target) == {6}, "line: the column does not leave only 6")
    _ok(_new_digits(LINE_RESTED, LINE_3RD) == {target: 6}, "line: step 2 placement")
    for i in LINE_REST[:3]:
        _ok(_pencil_set(LINE_3RD["cells"][i]) == left_for_rest - {6}, "line: stale pencil after the 6")
        _ok(left_for_rest - {6} <= _candidates(LINE_3RD, i), "line: pencil 3 4 5 not possible")
    _ok(_washed(LINE_3RD) == {target} and _washed(LINE_3RD, "echo") == set(LINE_COLUMN), "line: step 2 wash")


def check():
    _check_walkthrough()
    _check_tricks()
