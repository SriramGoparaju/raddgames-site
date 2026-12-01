"""Sudoku: the web captions for the app's 6x6 lesson, and the tricks on 9x9 boards.

Every trick board is part of one real 9x9 solution (SOLUTION below): the givens
shown are its digits, and every sage digit a step places is its digit too.
Each board shows only the givens its caption talks about. check() rebuilds the
reason each caption gives from the visible digits (row, column and box
elimination) and fails if any picture teaches something false.
"""

import json
import os

from guides.lesson import (
    board_from_art,
    box_of,
    cell_index,
    col_of,
    merge,
    put,
    row_of,
    step,
    wash,
    with_,
)

LESSON = "sudoku"

WALKTHROUGH = {
    "heading": "Solve one with us",
    "intro": (
        "The app's own first puzzle: a small 6×6 Sudoku with boxes of two rows by three "
        "columns, so every row, column and box holds 1 to 6. Five gaps, and a reason for each."
    ),
    "steps": [
        {
            "title": "The rules on a small board",
            "caption": (
                "Every row, every column and every bold box holds 1 to 6, once each. The "
                "highlighted box shows it: 1 to 6, no repeats. The printed digits are given, "
                "and the five gaps are yours to fill."
            ),
            "alt": (
                "A 6 by 6 Sudoku grid split into six boxes of two rows by three columns. The "
                "top-left box, holding 1 2 3 over 4 5 6, is highlighted. Five squares are empty."
            ),
        },
        {
            "title": "A row with one gap",
            "caption": (
                "Start where a line is nearly full. The top row already has 1, 2, 3, 5 and 6, "
                "so its one gap can only be the digit it lacks: 4."
            ),
            "alt": "The top row is highlighted and a new 4 in sage fills its only gap, the fourth square.",
        },
        {
            "title": "A box with one gap",
            "caption": (
                "Boxes work the same way. This box holds 2, 3, 4, 5 and 6, so the 1 is the only "
                "digit left for its empty square."
            ),
            "alt": (
                "The left-hand box of the middle two rows is highlighted, and a new 1 in sage "
                "fills its empty square."
            ),
        },
        {
            "title": "A column with one gap",
            "caption": (
                "And columns too. The last column has 6, 3, 1, 5 and 2, so the gap in it takes "
                "the missing 4."
            ),
            "alt": "The last column is highlighted, and a new 4 in sage fills its gap in the third row.",
        },
        {
            "title": "Two gaps, two digits",
            "caption": (
                "This row has two gaps and is missing 1 and 4. At first sight either digit could "
                "go in either gap, so pencil both into each square and look further."
            ),
            "alt": (
                "The fifth row is highlighted. Its two empty squares each carry small pencil "
                "marks reading 1 4."
            ),
        },
        {
            "title": "The column decides",
            "caption": (
                "Look down from each gap. The second column already has a 4 at the bottom, so "
                "its gap can't be 4 and must be the 1. That leaves the 4 for the other gap."
            ),
            "alt": (
                "The second column is highlighted, with a 4 at its foot. The gap in it now holds "
                "a sage 1, and the other gap in the row a sage 4."
            ),
        },
        {
            "title": "Solved",
            "caption": (
                "Every row, column and box now holds 1 to 6 once each, so the puzzle is done. In "
                "Relaxed mode a wrong digit shows in clay; in Challenge mode nothing is marked, "
                "and the puzzle finishes only when every digit is right."
            ),
            "alt": "The finished 6 by 6 grid, with the five digits placed in sage and nothing highlighted.",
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


def _sage(digit):
    return {"value": str(digit), "tone": "sage"}


def _givens(art):
    """A 9x9 board from art: a digit is a given, '.' an empty square."""
    board = board_from_art(art, lambda ch, r, c: {} if ch == "." else {"value": ch})
    return with_(board, boxes=BOXES)


def _pencil(board, marks):
    """marks = {index: "1 4"}."""
    b = board
    for i, text in marks.items():
        b = merge(b, [i], {"pencil": text})
    return b


def _place(board, moves):
    """moves = [(row, col, digit)]: sage entries, pencil marks cleared."""
    return put(board, [(r, c, _sage(d)) for r, c, d in moves])


def _trick_step(title, caption, alt, board):
    s = step(caption, board, title)
    s["alt"] = alt
    return s


# --- Trick 1: the last empty square ----------------------------------------

LAST_BASE = _givens([
    "......9..",
    "......3..",
    "......5..",
    "......4..",
    "426853.91",
    "......8..",
    "......2..",
    ".........",
    "......1..",
])
LAST_1 = wash(LAST_BASE, row_of(LAST_BASE, 4))
LAST_2 = wash(_place(LAST_BASE, [(4, 6, 7)]), row_of(LAST_BASE, 4))
LAST_3 = wash(_place(LAST_2, [(7, 6, 6)]), col_of(LAST_BASE, 6))

# --- Trick 2: scan one digit -------------------------------------------------

SCAN_BASE = _givens([
    "..4......",
    ".....5...",
    "......5..",
    ".5.......",
    ".........",
    ".........",
    ".........",
    ".........",
    ".........",
])
SCAN_FIVES = [at(1, 5), at(2, 6), at(3, 1)]
SCAN_BOX = box_of(SCAN_BASE, BOXES, 0, 0)
SCAN_CROSSED = [at(0, 1), at(1, 0), at(1, 1), at(1, 2), at(2, 0), at(2, 1), at(2, 2)]
SCAN_1 = merge(wash(SCAN_BASE, SCAN_BOX), SCAN_FIVES, {"wash": "echo"})
SCAN_2 = with_(
    merge(wash(merge(SCAN_BASE, SCAN_CROSSED, {"mark": "cross"}), [at(0, 0)]), SCAN_FIVES, {"wash": "echo"}),
    arrows=[
        {"from": at(1, 5), "to": at(1, 0)},
        {"from": at(2, 6), "to": at(2, 0)},
        {"from": at(3, 1), "to": at(0, 1)},
    ],
)
SCAN_3 = wash(_place(SCAN_BASE, [(0, 0, 5)]), [at(0, 0)])

# --- Trick 3: hidden single ----------------------------------------------------

HIDDEN_BASE = _givens([
    ".........",
    ".........",
    ".........",
    "8.......3",
    "........1",
    "7..924..6",
    "..1......",
    ".........",
    ".........",
])
HIDDEN_ROW = 5
HIDDEN_MARKS = {at(5, 1): "1 3 5", at(5, 2): "3 5", at(5, 6): "5 8", at(5, 7): "5 8"}
HIDDEN_PENCILLED = _pencil(HIDDEN_BASE, HIDDEN_MARKS)
HIDDEN_ONES = [at(6, 2), at(4, 8)]
HIDDEN_1 = wash(HIDDEN_PENCILLED, row_of(HIDDEN_BASE, HIDDEN_ROW))
HIDDEN_2 = merge(wash(HIDDEN_PENCILLED, [at(5, 1)]), HIDDEN_ONES, {"wash": "echo"})
HIDDEN_3 = wash(_place(HIDDEN_PENCILLED, [(5, 1, 1)]), [at(5, 1)])

# --- Trick 4: a naked pair -----------------------------------------------------

PAIR_BASE = _givens([
    "5........",
    ".........",
    ".........",
    "8...6....",
    ".....3791",
    "....24...",
    ".6.......",
    "2........",
    ".45......",
])
PAIR_ROW = 4
PAIR_SQUARES = [at(4, 3), at(4, 4)]
PAIR_MARKS = {at(4, 0): "4 6", at(4, 1): "2 5", at(4, 2): "2 4 6", at(4, 3): "5 8", at(4, 4): "5 8"}
PAIR_PENCILLED = _pencil(PAIR_BASE, PAIR_MARKS)
PAIR_1 = wash(PAIR_PENCILLED, PAIR_SQUARES)
PAIR_2 = merge(wash(PAIR_PENCILLED, PAIR_SQUARES), [at(4, 1)], {"wash": "echo"})
PAIR_3 = wash(
    merge(_place(PAIR_PENCILLED, [(4, 1, 2)]), [at(4, 2)], {"pencil": "4 6"}),
    [at(4, 1)],
)

# --- Trick 5: box and line (a pointing pair) ---------------------------------

LINE_BASE = _givens([
    ".........",
    ".7.......",
    "........7",
    ".........",
    ".........",
    "7........",
    "..1...28.",
    "......63.",
    ".........",
])
LINE_DIGIT = 7
LINE_BOX = box_of(LINE_BASE, BOXES, 2, 2)       # bottom-right
LINE_NEXT = box_of(LINE_BASE, BOXES, 2, 0)      # bottom-left
LINE_HIGH = [at(2, 8)]                           # the 7 that rules out the last column
LINE_COLUMNS = [at(1, 1), at(5, 0)]              # the 7s that rule out two columns of the next box
LINE_PAIR = [at(8, 6), at(8, 7)]
LINE_CROSSED = [at(8, c) for c in range(6)]
LINE_TARGET = at(7, 2)
LINE_PENCILLED = _pencil(LINE_BASE, {i: "7" for i in LINE_PAIR})
LINE_1 = merge(wash(LINE_PENCILLED, LINE_BOX), LINE_HIGH, {"wash": "echo"})
LINE_CROSSES = merge(LINE_PENCILLED, LINE_CROSSED, {"mark": "cross"})
LINE_2 = with_(wash(LINE_CROSSES, LINE_PAIR), arrows=[{"from": at(8, 6), "to": at(8, 0)}])
LINE_3 = merge(wash(_place(LINE_CROSSES, [(7, 2, 7)]), LINE_NEXT), LINE_COLUMNS, {"wash": "echo"})

TRICKS = [
    {
        "id": "last-empty-square",
        "heading": "Trick: the last empty square",
        "intro": "The quickest digits on any board: a line or box with eight digits has only one answer for its ninth.",
        "steps": [
            _trick_step(
                "Count the gaps",
                "Count what each row, column and box already holds. This row has eight digits "
                "and one gap, so that gap has exactly one possible answer.",
                "A 9 by 9 grid. The fifth row is highlighted: eight digits and one empty square, "
                "with a nearly full column running through the gap.",
                LAST_1,
            ),
            _trick_step(
                "Name the missing digit",
                "Run through 1 to 9 and tick off what the row has: 4, 2, 6, 8, 5, 3, 9 and 1. "
                "Only 7 is missing, so the gap is 7.",
                "The fifth row is highlighted, and a sage 7 fills its gap.",
                LAST_2,
            ),
            _trick_step(
                "One finish starts another",
                "A digit you place can finish another line. That 7 was the eighth digit in its "
                "column, so the column's last gap takes the one digit it lacks: 6.",
                "The seventh column is highlighted. Its last gap, in the eighth row, now holds a sage 6.",
                LAST_3,
            ),
        ],
    },
    {
        "id": "scan-one-digit",
        "heading": "Trick: scan one digit",
        "intro": "Take a single digit and sweep it across the boxes: the copies already placed fence it into one square.",
        "steps": [
            _trick_step(
                "Pick a digit and a box",
                "Pick one digit and a box that lacks it: here 5 and the top-left box. Then find "
                "the 5s that share a row or a column with that box.",
                "The top-left box is highlighted, empty except for a 4. Three 5s nearby are "
                "picked out: two in the rows to its right and one in the column below.",
                SCAN_1,
            ),
            _trick_step(
                "Cross out where it can't go",
                "A 5 rules out its whole row and column. The two 5s on the right cross out the "
                "box's lower two rows, the 5 below crosses out its middle column, and the 4 fills "
                "a square. One square is left.",
                "Arrows run from each 5 into the box, and seven of its squares are crossed out. "
                "Only the top-left corner square is open.",
                SCAN_2,
            ),
            _trick_step(
                "The only place left",
                "The box must hold a 5 somewhere, and only one square is left, so it goes there. "
                "Then take the next digit and sweep it across the boxes the same way.",
                "A sage 5 fills the top-left corner square of the box.",
                SCAN_3,
            ),
        ],
    },
    {
        "id": "hidden-single",
        "heading": "Trick: the hidden single",
        "intro": "A digit with only one place in a row, column or box goes there, however many other pencil marks that square has.",
        "steps": [
            _trick_step(
                "Pencil the row",
                "This row is missing 1, 3, 5 and 8. Pencil each gap with the digits its column "
                "and box still allow. Every gap has two or more, so none is settled yet.",
                "The sixth row is highlighted. Its four gaps carry pencil marks: 1 3 5, then 3 5, "
                "then 5 8 and 5 8.",
                HIDDEN_1,
            ),
            _trick_step(
                "Follow one digit",
                "Now follow the 1. The 1 just below keeps it out of the second gap, and the 1 in "
                "the right-hand box keeps it out of both gaps there. Only one square in the row "
                "can take a 1.",
                "The gap marked 1 3 5 is highlighted. The 1 below the row and the 1 in the "
                "right-hand box are picked out.",
                HIDDEN_2,
            ),
            _trick_step(
                "It belongs there",
                "So that square is the 1, even though 3 and 5 were pencilled there too. The 1 "
                "was hidden among other marks, which is why this is called a hidden single.",
                "A sage 1 fills the square that had been marked 1 3 5.",
                HIDDEN_3,
            ),
        ],
    },
    {
        "id": "naked-pair",
        "heading": "Trick: use pairs",
        "intro": "Two squares in a line that can only be the same two digits claim both of them, so the rest of the line can't use either.",
        "steps": [
            _trick_step(
                "Two squares, two digits",
                "With this row pencilled, two squares side by side can only be 5 or 8. Their box "
                "already holds 2, 4 and 6, and the row holds 1, 3, 7 and 9.",
                "The fifth row has five gaps with pencil marks: 4 6, 2 5, 2 4 6, 5 8 and 5 8. "
                "The two squares marked 5 8 are highlighted.",
                PAIR_1,
            ),
            _trick_step(
                "Those digits are taken",
                "Whichever way round they go, those two squares take the row's 5 and its 8. So no "
                "other square in the row can be 5 or 8, and the square marked 2 5 loses its 5.",
                "The pair marked 5 8 is highlighted, and the square marked 2 5 is picked out "
                "more quietly.",
                PAIR_2,
            ),
            _trick_step(
                "A single left over",
                "That leaves it only 2, so the 2 goes in. Pairs like this show up only once "
                "pencil marks are in: fill the easy digits first, and pencil when the obvious "
                "moves run out.",
                "A sage 2 fills the square that had been marked 2 5. The square beside it is now "
                "marked 4 6.",
                PAIR_3,
            ),
        ],
    },
    {
        "id": "box-and-line",
        "heading": "Trick: box and line",
        "intro": "When a digit's only places in a box all sit in one row, that row's copy of the digit is inside the box.",
        "steps": [
            _trick_step(
                "Where can the 7 go?",
                "Where can 7 go in the bottom-right box? The 7 high up in the last column rules "
                "out that column, and four squares are full. The two squares left are both in the "
                "bottom row.",
                "The bottom-right box is highlighted. Two squares of its bottom row carry a "
                "pencilled 7, and the 7 near the top of the last column is picked out.",
                LINE_1,
            ),
            _trick_step(
                "The row's 7 is in the box",
                "One of those two squares will hold the bottom row's 7, so no other square in "
                "that row can be 7. Cross out the rest of the row.",
                "The two pencilled squares are highlighted, and an arrow runs from them along the "
                "bottom row over six crossed-out squares.",
                LINE_2,
            ),
            _trick_step(
                "One square left",
                "Now the bottom-left box. Its first two columns already see a 7, its top-right "
                "square is full, and its bottom row is crossed out. Only one square is left, so "
                "the 7 goes there.",
                "The bottom-left box is highlighted, with a sage 7 in the right-hand square of its "
                "middle row. The 7s above its first two columns are picked out.",
                LINE_3,
            ),
        ],
    },
]

# ---------------------------------------------------------------------------
# check()
# ---------------------------------------------------------------------------


def _fail(message):
    raise AssertionError("sudoku: " + message)


def _ok(condition, message):
    if not condition:
        _fail(message)


def _digit(cell):
    v = cell.get("value")
    return int(v) if v not in (None, "") else None


def _pencil_set(cell):
    return {int(x) for x in cell.get("pencil", "").split()}


def _units(rows, cols, box_rows, box_cols):
    units = [[r * cols + c for c in range(cols)] for r in range(rows)]
    units += [[r * cols + c for r in range(rows)] for c in range(cols)]
    for top in range(0, rows, box_rows):
        for left in range(0, cols, box_cols):
            units.append([(top + i) * cols + left + j for i in range(box_rows) for j in range(box_cols)])
    return units


def _size(board):
    _ok(board["rows"] == board["cols"], "board is not square")
    return board["rows"]


def _box_units(board):
    n = _size(board)
    boxes = board.get("boxes")
    _ok(boxes is not None, "board has no boxes")
    _ok(boxes["rows"] * boxes["cols"] == n, "boxes do not tile the board")
    return _units(n, n, boxes["rows"], boxes["cols"])


def _candidates(board, i):
    """Digits square i can still take, from every digit visible in its row, column and box."""
    n = _size(board)
    if _digit(board["cells"][i]) is not None:
        return None
    seen = set()
    for unit in _box_units(board):
        if i in unit:
            seen |= {_digit(board["cells"][j]) for j in unit if _digit(board["cells"][j]) is not None}
    return set(range(1, n + 1)) - seen


def _well_formed(board, where, solution=None):
    n = _size(board)
    _ok(len(board["cells"]) == board["rows"] * board["cols"], f"{where}: wrong number of cells")
    for unit in _box_units(board):
        digits = [_digit(board["cells"][j]) for j in unit if _digit(board["cells"][j]) is not None]
        _ok(len(digits) == len(set(digits)), f"{where}: a digit repeats in a unit {unit}")
        _ok(all(1 <= d <= n for d in digits), f"{where}: digit out of range")
    for i, cell in enumerate(board["cells"]):
        _ok(set(cell) <= {"value", "tone", "pencil", "wash", "mark"}, f"{where}: odd keys on square {i}")
        if cell.get("tone") not in (None, "sage", "clay"):
            _fail(f"{where}: unexpected tone on square {i}")
        if cell.get("wash") not in (None, "selection", "echo", "violation"):
            _fail(f"{where}: unexpected wash on square {i}")
        if solution is not None and _digit(cell) is not None:
            _ok(_digit(cell) == solution[i], f"{where}: square {i} disagrees with the solution")
        if "pencil" in cell:
            _ok(_digit(cell) is None, f"{where}: square {i} has a digit and pencil marks")
    for arrow in board.get("arrows", []):
        _ok(0 <= arrow["from"] < n * n and 0 <= arrow["to"] < n * n, f"{where}: arrow off the board")


def _washed(board, tone="selection"):
    return {i for i, cell in enumerate(board["cells"]) if cell.get("wash") == tone}


def _missing(board, unit):
    n = _size(board)
    return set(range(1, n + 1)) - {_digit(board["cells"][j]) for j in unit if _digit(board["cells"][j]) is not None}


def _gaps(board, unit):
    return [j for j in unit if _digit(board["cells"][j]) is None]


def _new_digits(before, after):
    return {
        i: _digit(c)
        for i, c in enumerate(after["cells"])
        if _digit(c) is not None and _digit(before["cells"][i]) is None
    }


def _lint(text, where):
    _ok("—" not in text and "–" not in text, f"{where}: dash in text")
    _ok(len(text.split()) <= 45, f"{where}: caption over 45 words ({len(text.split())})")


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
    _ok(final["boxes"] == {"rows": 2, "cols": 3}, "lesson boxes are not 2x3")
    n = _size(final)
    _ok(n == 6, "lesson board is not 6x6")
    solution = [_digit(c) for c in final["cells"]]
    _ok(None not in solution, "lesson's last board is not complete")
    for unit in _box_units(final):
        _ok(sorted(solution[j] for j in unit) == list(range(1, 7)), "lesson's last board breaks a unit")
    for k, b in enumerate(boards):
        _well_formed(b, f"walkthrough step {k}", solution)

    at6 = cell_index(6)
    b0 = boards[0]
    box0 = box_of(b0, b0["boxes"], 0, 0)
    _ok(_washed(b0) == set(box0), "step 0 should highlight the top-left box")
    _ok(sorted(_digit(b0["cells"][j]) for j in box0) == list(range(1, 7)), "step 0: box is not 1 to 6")
    _ok(sum(1 for c in b0["cells"] if _digit(c) is None) == 5, "step 0: not five gaps")

    def single(before, after, unit, where, cell, digit, listed=None):
        _ok(_washed(after) == set(unit), f"{where}: wash is not the unit")
        _ok(_gaps(before, unit) == [cell], f"{where}: unit has more than one gap")
        _ok(_missing(before, unit) == {digit}, f"{where}: the missing digit is not {digit}")
        if listed is not None:
            have = sorted(_digit(before["cells"][j]) for j in unit if _digit(before["cells"][j]) is not None)
            _ok(have == sorted(listed), f"{where}: caption lists {listed}, unit has {have}")
        _ok(_new_digits(before, after) == {cell: digit}, f"{where}: placed digits differ")
        _ok(after["cells"][cell].get("tone") == "sage", f"{where}: new digit not sage")

    single(boards[0], boards[1], row_of(b0, 0), "step 1", at6(0, 3), 4, [1, 2, 3, 5, 6])
    single(boards[1], boards[2], box_of(b0, b0["boxes"], 1, 0), "step 2", at6(2, 2), 1, [2, 3, 4, 5, 6])
    single(boards[2], boards[3], col_of(b0, 5), "step 3", at6(2, 5), 4, [6, 3, 1, 5, 2])

    b3, b4 = boards[3], boards[4]
    row4 = row_of(b0, 4)
    _ok(_washed(b4) == set(row4), "step 4: wash is not the fifth row")
    _ok(_gaps(b3, row4) == [at6(4, 1), at6(4, 4)], "step 4: row gaps differ")
    _ok(_missing(b3, row4) == {1, 4}, "step 4: row is not missing 1 and 4")
    # "At first sight either digit could go in either gap": the row alone allows both,
    # and the pencil marks are exactly the row's two missing digits.
    for j in (at6(4, 1), at6(4, 4)):
        _ok(_pencil_set(b4["cells"][j]) == {1, 4}, "step 4: pencil is not 1 4")
    _ok(_new_digits(b3, b4) == {}, "step 4 should place nothing")

    b5 = boards[5]
    col1 = col_of(b0, 1)
    _ok(_washed(b5) == set(col1) | {at6(4, 4)}, "step 5: wash is not the second column and the other gap")
    _ok(_digit(b4["cells"][at6(5, 1)]) == 4, "step 5: the second column's bottom square is not 4")
    _ok(_candidates(b4, at6(4, 1)) == {1}, "step 5: the column does not force the 1")
    _ok(_new_digits(b4, b5) == {at6(4, 1): 1, at6(4, 4): 4}, "step 5: placed digits differ")
    _ok(not _washed(boards[6]) and _new_digits(b5, boards[6]) == {}, "step 6 should only clear the wash")


def _check_tricks():
    solution = [int(ch) for row in SOLUTION for ch in row]
    full = _givens(SOLUTION)
    for unit in _box_units(full):
        _ok(sorted(solution[j] for j in unit) == list(range(1, 10)), "SOLUTION is not a valid Sudoku")

    _ok(3 <= len(TRICKS) <= 5, "need 3 to 5 tricks")
    ids = [t["id"] for t in TRICKS]
    _ok(len(ids) == len(set(ids)), "trick ids repeat")
    for t in TRICKS:
        _ok(t["heading"].startswith("Trick: "), f"{t['id']}: heading")
        _ok(2 <= len(t["steps"]) <= 4, f"{t['id']}: needs 2 to 4 steps")
        _lint(t["intro"], f"{t['id']} intro")
        for k, s in enumerate(t["steps"]):
            where = f"{t['id']} step {k}"
            _ok(s.get("title") and s.get("caption") and s.get("alt"), f"{where}: incomplete")
            _lint(s["caption"], where)
            _ok(s["board"]["boxes"] == BOXES and _size(s["board"]) == 9, f"{where}: not a 9x9 board")
            _well_formed(s["board"], where, solution)
        for k in range(1, len(t["steps"])):
            before, after = t["steps"][k - 1]["board"], t["steps"][k]["board"]
            for i, c in enumerate(before["cells"]):
                if _digit(c) is not None:
                    _ok(_digit(after["cells"][i]) == _digit(c), f"{t['id']} step {k}: a digit vanished")
            for i, d in _new_digits(before, after).items():
                _ok(after["cells"][i].get("tone") == "sage", f"{t['id']} step {k}: new digit not sage")

    # Trick 1: the last empty square, then the column it finishes.
    row4, col6 = row_of(LAST_BASE, 4), col_of(LAST_BASE, 6)
    _ok(_washed(LAST_1) == set(row4), "last-empty: step 0 wash")
    _ok(_gaps(LAST_1, row4) == [at(4, 6)], "last-empty: the row has more than one gap")
    _ok(_missing(LAST_1, row4) == {7}, "last-empty: the row is not missing only 7")
    have = [_digit(LAST_1["cells"][j]) for j in row4 if _digit(LAST_1["cells"][j]) is not None]
    _ok(have == [4, 2, 6, 8, 5, 3, 9, 1], "last-empty: caption lists the row's digits in a different order")
    _ok(_new_digits(LAST_1, LAST_2) == {at(4, 6): 7}, "last-empty: step 1 placement")
    _ok(_gaps(LAST_1, col6) == [at(4, 6), at(7, 6)], "last-empty: column did not have two gaps before")
    _ok(_gaps(LAST_2, col6) == [at(7, 6)] and _missing(LAST_2, col6) == {6}, "last-empty: the 7 does not leave the column one gap, a 6")
    _ok(_new_digits(LAST_2, LAST_3) == {at(7, 6): 6} and _washed(LAST_3) == set(col6), "last-empty: step 2")

    # Trick 2: scan one digit (5) into the top-left box.
    box = SCAN_BOX
    _ok(all(_digit(SCAN_BASE["cells"][j]) != 5 for j in box), "scan: the box already has a 5")
    _ok(_washed(SCAN_1) == set(box) and _washed(SCAN_1, "echo") == set(SCAN_FIVES), "scan: step 0 wash")
    for j in SCAN_FIVES:
        _ok(_digit(SCAN_BASE["cells"][j]) == 5, "scan: a picked-out square is not a 5")
        r, c = divmod(j, 9)
        _ok(r in (0, 1, 2) or c in (0, 1, 2), "scan: a 5 shares no line with the box")
        _ok(not (r in (0, 1, 2) and c in (0, 1, 2)), "scan: a 5 is inside the box")
    can = [j for j in box if _digit(SCAN_BASE["cells"][j]) is None and 5 in _candidates(SCAN_BASE, j)]
    _ok(can == [at(0, 0)], f"scan: 5 fits {can}, not one square")
    empty = [j for j in box if _digit(SCAN_BASE["cells"][j]) is None]
    _ok(set(SCAN_CROSSED) == set(empty) - {at(0, 0)}, "scan: crossed squares are not the ruled-out ones")
    _ok({i for i, c in enumerate(SCAN_2["cells"]) if c.get("mark") == "cross"} == set(SCAN_CROSSED), "scan: crosses")
    _ok([_digit(SCAN_BASE["cells"][j]) for j in box if _digit(SCAN_BASE["cells"][j])] == [4], "scan: the box should hold only a 4")
    # The two 5s on the right are in the box's lower rows; the one below is in its middle column.
    _ok([divmod(j, 9)[0] for j in SCAN_FIVES[:2]] == [1, 2], "scan: the right-hand 5s are not in rows 2 and 3")
    _ok(divmod(SCAN_FIVES[2], 9)[1] == 1, "scan: the lower 5 is not in the middle column")
    for a in SCAN_2["arrows"]:
        _ok(a["from"] in SCAN_FIVES and a["to"] in SCAN_CROSSED, "scan: an arrow does not run from a 5 to a crossed square")
        fr, fc = divmod(a["from"], 9)
        tr, tc = divmod(a["to"], 9)
        _ok(fr == tr or fc == tc, "scan: an arrow leaves its line")
    _ok(_new_digits(SCAN_BASE, SCAN_3) == {at(0, 0): 5}, "scan: step 2 placement")

    # Trick 3: the hidden single.
    row = row_of(HIDDEN_BASE, HIDDEN_ROW)
    gaps = _gaps(HIDDEN_BASE, row)
    _ok(_missing(HIDDEN_BASE, row) == {1, 3, 5, 8}, "hidden: row is not missing 1, 3, 5 and 8")
    _ok(set(HIDDEN_MARKS) == set(gaps), "hidden: pencilled squares are not the row's gaps")
    for j in gaps:
        _ok(_pencil_set(HIDDEN_PENCILLED["cells"][j]) == _candidates(HIDDEN_BASE, j), f"hidden: pencil on {j} is not its candidates")
        _ok(len(_candidates(HIDDEN_BASE, j)) >= 2, "hidden: a gap is already a single")
    where_one = [j for j in gaps if 1 in _candidates(HIDDEN_BASE, j)]
    _ok(where_one == [at(5, 1)], "hidden: 1 does not fit exactly one square")
    _ok(_candidates(HIDDEN_BASE, at(5, 1)) == {1, 3, 5}, "hidden: target is not 1 3 5")
    _ok(_digit(HIDDEN_BASE["cells"][at(6, 2)]) == 1 and at(6, 2) in col_of(HIDDEN_BASE, 2), "hidden: the 1 below")
    right_box = box_of(HIDDEN_BASE, BOXES, 1, 2)
    _ok(at(4, 8) in right_box and _digit(HIDDEN_BASE["cells"][at(4, 8)]) == 1, "hidden: the right-hand box's 1")
    _ok({at(5, 6), at(5, 7)} <= set(right_box), "hidden: the right-hand gaps are not in that box")
    _ok(_washed(HIDDEN_1) == set(row), "hidden: step 0 wash")
    _ok(_washed(HIDDEN_2) == {at(5, 1)} and _washed(HIDDEN_2, "echo") == set(HIDDEN_ONES), "hidden: step 1 wash")
    _ok(_new_digits(HIDDEN_PENCILLED, HIDDEN_3) == {at(5, 1): 1}, "hidden: step 2 placement")
    for j in gaps:
        if j != at(5, 1):
            _ok(_pencil_set(HIDDEN_3["cells"][j]) == _candidates(HIDDEN_3, j), "hidden: stale pencil after the 1")

    # Trick 4: the naked pair.
    row = row_of(PAIR_BASE, PAIR_ROW)
    gaps = _gaps(PAIR_BASE, row)
    _ok(set(PAIR_MARKS) == set(gaps), "pair: pencilled squares are not the row's gaps")
    for j in gaps:
        _ok(_pencil_set(PAIR_PENCILLED["cells"][j]) == _candidates(PAIR_BASE, j), f"pair: pencil on {j} is not its candidates")
        _ok(len(_candidates(PAIR_BASE, j)) >= 2, "pair: a gap is already a single")
    for d in _missing(PAIR_BASE, row):
        _ok(sum(1 for j in gaps if d in _candidates(PAIR_BASE, j)) >= 2, f"pair: {d} is already a hidden single")
    pair = {5, 8}
    _ok(all(_candidates(PAIR_BASE, j) == pair for j in PAIR_SQUARES), "pair: the pair is not exactly 5 and 8")
    _ok(PAIR_SQUARES[1] - PAIR_SQUARES[0] == 1, "pair: not side by side")
    pair_box = box_of(PAIR_BASE, BOXES, 1, 1)
    box_digits = {_digit(PAIR_BASE["cells"][j]) for j in pair_box if _digit(PAIR_BASE["cells"][j])}
    _ok(all(j in pair_box for j in PAIR_SQUARES), "pair: the pair is not in one box")
    _ok(box_digits == {2, 3, 4, 6}, "pair: the box does not hold 2, 4 and 6 (and the row's 3)")
    row_digits = {_digit(PAIR_BASE["cells"][j]) for j in row if _digit(PAIR_BASE["cells"][j])}
    _ok(row_digits == {1, 3, 7, 9}, "pair: the row does not hold 1, 3, 7 and 9")
    losers = [j for j in gaps if j not in PAIR_SQUARES and _candidates(PAIR_BASE, j) & pair]
    _ok(losers == [at(4, 1)], "pair: the only square to lose a digit should be the 2 5")
    _ok(_candidates(PAIR_BASE, at(4, 1)) & pair == {5}, "pair: it should lose exactly its 5")
    _ok(_candidates(PAIR_BASE, at(4, 1)) - pair == {2}, "pair: it is not left with only 2")
    _ok(_washed(PAIR_1) == set(PAIR_SQUARES), "pair: step 0 wash")
    _ok(_washed(PAIR_2) == set(PAIR_SQUARES) and _washed(PAIR_2, "echo") == {at(4, 1)}, "pair: step 1 wash")
    _ok(_new_digits(PAIR_PENCILLED, PAIR_3) == {at(4, 1): 2}, "pair: step 2 placement")
    for j in gaps:
        if j != at(4, 1):
            _ok(_pencil_set(PAIR_3["cells"][j]) == _candidates(PAIR_3, j), "pair: stale pencil after the 2")
    _ok(_pencil_set(PAIR_3["cells"][at(4, 2)]) == {4, 6}, "pair: the square beside should read 4 6")

    # Trick 5: box and line.
    d = LINE_DIGIT
    b = LINE_BASE

    def spots(board, cells):
        return [j for j in cells if _digit(board["cells"][j]) is None and d in _candidates(board, j)]

    # Without the trick, 7 has no single place in any row, column or box: the trick is needed.
    for unit in _box_units(b):
        if all(_digit(b["cells"][j]) != d for j in unit):
            _ok(len(spots(b, unit)) >= 2, f"line: 7 already has one place in unit {unit}")
    _ok(all(_digit(b["cells"][j]) != d for j in LINE_BOX + LINE_NEXT), "line: a box already has its 7")
    _ok(spots(b, LINE_BOX) == LINE_PAIR, "line: 7 does not fit exactly the two pencilled squares")
    _ok({divmod(j, 9)[0] for j in LINE_PAIR} == {8}, "line: the two squares are not in the bottom row")
    _ok(sum(1 for j in LINE_BOX if _digit(b["cells"][j])) == 4, "line: the box should have four full squares")
    _ok(_digit(b["cells"][LINE_HIGH[0]]) == d and LINE_HIGH[0] in col_of(b, 8) and divmod(LINE_HIGH[0], 9)[0] < 3, "line: the 7 high in the last column")
    _ok(all(_pencil_set(LINE_PENCILLED["cells"][j]) == {d} for j in LINE_PAIR), "line: pencil should be the 7 alone")
    bottom = row_of(b, 8)
    _ok(LINE_CROSSED == [j for j in bottom if j not in LINE_BOX], "line: crosses are not the rest of the bottom row")
    _ok(all(_digit(b["cells"][j]) is None for j in LINE_CROSSED), "line: a crossed square is full")
    in_next = spots(b, LINE_NEXT)
    _ok(in_next == [LINE_TARGET, at(8, 2)], f"line: 7 fits {in_next} in the bottom-left box")
    _ok([j for j in in_next if j not in LINE_CROSSED] == [LINE_TARGET], "line: crossing out the row does not leave one square")
    for j, col in zip(LINE_COLUMNS, (1, 0)):
        _ok(_digit(b["cells"][j]) == d and j in col_of(b, col) and j not in LINE_NEXT, "line: the 7s above the first two columns")
    _ok(_digit(b["cells"][at(6, 2)]) is not None, "line: the box's top-right square is not full")
    _ok(_washed(LINE_1) == set(LINE_BOX) and _washed(LINE_1, "echo") == set(LINE_HIGH), "line: step 0 wash")
    _ok(_washed(LINE_2) == set(LINE_PAIR), "line: step 1 wash")
    _ok({i for i, c in enumerate(LINE_2["cells"]) if c.get("mark") == "cross"} == set(LINE_CROSSED), "line: step 1 crosses")
    _ok(LINE_2["arrows"] == [{"from": LINE_PAIR[0], "to": LINE_CROSSED[0]}], "line: the arrow")
    _ok(_new_digits(LINE_PENCILLED, LINE_3) == {LINE_TARGET: d}, "line: step 2 placement")
    _ok(_washed(LINE_3) == set(LINE_NEXT) and _washed(LINE_3, "echo") == set(LINE_COLUMNS), "line: step 2 wash")


def check():
    _check_walkthrough()
    _check_tricks()
