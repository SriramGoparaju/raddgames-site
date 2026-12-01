"""Cross Math: website captions for the app's lesson, and the tricks.

The tricks are drawn on the game's daily layout, the 7x7 lattice: three equations across,
three down, nine digit squares, all six totals given (packages/engines/src/crossmath/lattice.ts).
Two boards are used, both "each digit 1 to 9 once" and both with exactly one solution:

    P   8 x 9 + 7 = 79          Q   6 + 8 + 9 = 23
        -   ÷   -                   x   -   ÷
        5 + 3 x 6 = 23              7 - 5 + 3 = 5
        +   +   x                   -   +   +
        4 + 2 + 1 = 7               4 + 2 + 1 = 7
        =   =   =                   =   =   =
        7   5   1                   38  5   4

P has nothing given and solves in a chain of the tricks (x first, small totals, what's left,
division, both directions); Q shows the totals tricks and the positivity floor.

check() evaluates every equation with a port of the engine's one evaluator (evaluate.ts:
x and ÷ before + and -, every division whole, every value from 1 to 999 at every step),
and proves each caption's reason by enumeration.
"""

import itertools
import json
import os
from fractions import Fraction

from guides.lesson import cell_index, empty_board, board_from_art, put, merge, wash, with_, row_of, col_of, box_of, step

LESSON = "crossmath"

# ---------------------------------------------------------------------------
# The engine's arithmetic (packages/engines/src/crossmath/evaluate.ts)
# ---------------------------------------------------------------------------

GLYPH = {"+": "+", "-": "−", "*": "×", "/": "÷"}
FROM_GLYPH = {v: k for k, v in GLYPH.items()}
MIN_VALUE, MAX_VALUE = 1, 999


def _in_range(v):
    return isinstance(v, int) and MIN_VALUE <= v <= MAX_VALUE


def _step(acc, op, x):
    if op == "+":
        n = acc + x
    elif op == "-":
        n = acc - x
    elif op == "*":
        n = acc * x
    elif op == "/":
        if x == 0 or acc % x:
            return None
        n = acc // x
    else:
        return None
    return n if _in_range(n) else None


def evaluate(nums, ops):
    """evaluateChain: x and ÷ fold first (left to right), then + and - left to right; None if illegal."""
    if not nums or len(ops) != len(nums) - 1 or not _in_range(nums[0]):
        return None
    terms, signs, term = [], [], nums[0]
    for op, x in zip(ops, nums[1:]):
        if not _in_range(x):
            return None
        if op in "*/":
            term = _step(term, op, x)
            if term is None:
                return None
        else:
            terms.append(term)
            signs.append(op)
            term = x
    terms.append(term)
    acc = terms[0]
    for s, t in zip(signs, terms[1:]):
        acc = _step(acc, s, t)
        if acc is None:
            return None
    return acc


def naive(nums, ops):
    """The same precedence with no floor and exact fractions: what a sum 'looks like' it makes."""
    terms, signs = [Fraction(nums[0])], []
    for op, x in zip(ops, nums[1:]):
        if op == "*":
            terms[-1] *= x
        elif op == "/":
            terms[-1] /= x
        else:
            signs.append(op)
            terms.append(Fraction(x))
    acc = terms[0]
    for s, t in zip(signs, terms[1:]):
        acc = acc + t if s == "+" else acc - t
    return acc


# ---------------------------------------------------------------------------
# Lattice boards
# ---------------------------------------------------------------------------

at = cell_index(7)
DIGITS = range(1, 10)


def op_cell(o):
    return {"value": GLYPH.get(o, o), "tone": "muted", "kind": "bare"}


GAP = {"kind": "bare"}

# operand k (0..8, row-major in the 3x3) sits at board square (2*(k//3), 2*(k%3))
SQ = [at(2 * (k // 3), 2 * (k % 3)) for k in range(9)]
ROW_OPERANDS = [[0, 1, 2], [3, 4, 5], [6, 7, 8]]
COL_OPERANDS = [[0, 3, 6], [1, 4, 7], [2, 5, 8]]
EQUATIONS = ROW_OPERANDS + COL_OPERANDS  # 0..2 across, 3..5 down


def across_line(r):
    """Every square of row equation r, from its first digit to its total."""
    return [at(2 * r, c) for c in range(7)]


def down_line(c):
    return [at(r, 2 * c) for r in range(7)]


def operand_squares(e):
    return [SQ[k] for k in EQUATIONS[e]]


class Puzzle:
    """A lattice: six operator pairs (rows then columns), six totals, its unique solution."""

    def __init__(self, name, ops, totals, solution):
        self.name, self.ops, self.totals, self.solution = name, ops, totals, solution

    def board(self, entries=None, pencils=None):
        entries, pencils = entries or {}, pencils or {}
        cells = [dict(GAP) for _ in range(49)]
        for k in range(9):
            cell = {}
            if k in entries:
                cell = {"value": str(entries[k]), "tone": "sage"}
            elif k in pencils:
                cell = {"pencil": pencils[k]}
            cells[SQ[k]] = cell
        for r in range(3):
            cells[at(2 * r, 1)] = op_cell(self.ops[r][0])
            cells[at(2 * r, 3)] = op_cell(self.ops[r][1])
            cells[at(2 * r, 5)] = op_cell("=")
            cells[at(2 * r, 6)] = {"value": str(self.totals[r])}
        for c in range(3):
            cells[at(1, 2 * c)] = op_cell(self.ops[3 + c][0])
            cells[at(3, 2 * c)] = op_cell(self.ops[3 + c][1])
            cells[at(5, 2 * c)] = op_cell("=")
            cells[at(6, 2 * c)] = {"value": str(self.totals[3 + c])}
        return {"rows": 7, "cols": 7, "cells": cells}

    def table(self, e, once=True):
        """Every assignment of digits that satisfies equation e on its own."""
        out = []
        for a in itertools.product(DIGITS, repeat=3):
            if once and len(set(a)) < 3:
                continue
            if evaluate(list(a), self.ops[e]) == self.totals[e]:
                out.append(a)
        return out

    def solutions(self, limit=5):
        rows = [self.table(r) for r in range(3)]
        out = []
        for a in rows[0]:
            for b in rows[1]:
                if set(a) & set(b):
                    continue
                for c in rows[2]:
                    if set(c) & (set(a) | set(b)):
                        continue
                    g = a + b + c
                    if all(evaluate([g[i] for i in EQUATIONS[e]], self.ops[e]) == self.totals[e] for e in range(3, 6)):
                        out.append(g)
                        if len(out) >= limit:
                            return out
        return out


P = Puzzle("P", [("*", "+"), ("+", "*"), ("+", "+"), ("-", "+"), ("/", "+"), ("-", "*")],
           [79, 23, 7, 7, 5, 1], (8, 9, 7, 5, 3, 6, 4, 2, 1))
Q = Puzzle("Q", [("+", "+"), ("-", "+"), ("+", "+"), ("*", "-"), ("-", "+"), ("/", "+")],
           [23, 5, 7, 38, 5, 4], (6, 8, 9, 7, 5, 3, 4, 2, 1))

# ---------------------------------------------------------------------------
# The walkthrough: the app's lesson, told for the web
# ---------------------------------------------------------------------------

WALKTHROUGH = {
    "heading": "Solve one with us",
    "intro": "This is the puzzle Inkbloom's own lesson uses: one equation across, one down, and a square they share. Follow it one picture at a time.",
    "steps": [
        {
            "title": "Two equations, one shared square",
            "caption": "Two equations share this board: one reads across the top, the other down the left side. The number after each = is its total. The two empty squares are yours, and the top-left one belongs to both equations.",
            "alt": "A small Cross Math board. Across: empty, plus, empty, times 4, equals 14. Down from the first square: times 5, equals 10.",
        },
        {
            "title": "Times before plus",
            "caption": "Start with the row: ? + ? × 4 = 14. Inkbloom works × and ÷ before + and −, so the second square times 4 is worked out first, and the first square is added to that.",
            "alt": "The across equation is highlighted: empty plus empty times 4 equals 14.",
        },
        {
            "title": "Two ways to make 14",
            "caption": "Only two pairs of digits fit the row: 6 + 2 × 4 and 2 + 3 × 4 both make 14. Try the 3: 3 × 4 is 12, and 14 − 12 leaves 2 for the first square.",
            "alt": "The across equation filled in: 2 plus 3 times 4 equals 14, with 2 and 3 in green.",
        },
        {
            "title": "Check the other direction",
            "caption": "The 2 also starts the column, and 2 × 5 = 10 agrees, so both equations hold. The other pair would have failed here: 6 × 5 is 30, not 10.",
            "alt": "The down equation is highlighted: 2 times 5 equals 10.",
        },
        {
            "title": "Two more rules",
            "caption": "Solved. Two more rules hold on every board: a division always comes out whole, and a running total never drops below 1, so 2 − 5 + 9 is refused even though it ends on 6. Digits may repeat unless the board says otherwise.",
            "alt": "The finished board: 2 plus 3 times 4 equals 14 across, and 2 times 5 equals 10 down.",
        },
    ],
}

# ---------------------------------------------------------------------------
# The tricks
# ---------------------------------------------------------------------------

# P, partway: what the first tricks have pencilled in
P_ROW0 = {0: "8 9", 1: "8 9"}
P_SETS = {3: "3 5 6", 4: "3 5 6", 5: "3 5 6", 6: "1 2 4", 7: "1 2 4", 8: "1 2 4"}

_t1_s1 = wash(P.board(), across_line(0))
_t1_s2 = wash(P.board(pencils=P_ROW0), across_line(0))
_t1_s3 = wash(P.board(entries={2: 7}, pencils=P_ROW0), across_line(0))

_q_top = {0: "6 8 9", 1: "6 8 9", 2: "6 8 9"}
_q_bottom = {6: "1 2 4", 7: "1 2 4", 8: "1 2 4"}
_t2_s1 = with_(wash(Q.board(pencils=_q_top), across_line(0)), note="Each digit 1 to 9 is used once")
_t2_s2 = wash(Q.board(pencils={**_q_top, **_q_bottom}), across_line(2))
_t2_s3 = wash(Q.board(entries={3: 3, 4: 5, 5: 7}, pencils={**_q_top, **_q_bottom}), [SQ[3], SQ[4]], "violation")
_t2_s4 = wash(Q.board(entries={3: 7, 4: 5, 5: 3}, pencils={**_q_top, **_q_bottom}), across_line(1))

_t3_pencils = {**P_ROW0, **P_SETS}
_t3_s1 = wash(P.board(entries={2: 7}, pencils=_t3_pencils), down_line(1))
_t3_s2 = wash(P.board(entries={2: 7}, pencils=_t3_pencils), [SQ[1], SQ[4]])
_t3_s3 = wash(P.board(entries={2: 7, 1: 9, 4: 3, 7: 2}, pencils=_t3_pencils), down_line(1))

_top_two_rows = {0: 8, 1: 9, 2: 7, 3: 5, 4: 3, 5: 6}
_wrong_bottom = {6: 1, 7: 2, 8: 4}
_right_bottom = {6: 4, 7: 2, 8: 1}
_t4_s1 = wash(P.board(entries={**_top_two_rows, **_wrong_bottom}), across_line(2))
_t4_s2 = wash(P.board(entries={**_top_two_rows, **_wrong_bottom}), down_line(0) + down_line(2), "violation")
_t4_s3 = wash(P.board(entries={**_top_two_rows, **_right_bottom}), across_line(2))

_t5_known = {0: 8, 1: 9, 2: 7, 4: 3, 5: 6, 7: 2, 8: 1}
_t5_s1 = with_(wash(P.board(entries=_t5_known, pencils={3: "4 5", 6: "4 5"}), [SQ[3], SQ[6]]), note="Left to place: 4 and 5")
_t5_s2 = wash(P.board(entries={**_t5_known, 3: 5}, pencils={6: "4 5"}), across_line(1))
_t5_s3 = wash(P.board(entries={**_t5_known, 3: 5, 6: 4}), across_line(2) + down_line(0))


def _ghost(board, indices):
    """Mark a trial's digits, so a 'try it' picture doesn't look like the answer."""
    b = dict(board)
    b["cells"] = [dict(c, ghost=True) if i in indices else c for i, c in enumerate(board["cells"])]
    return b


TRICKS = [
    {
        "id": "times-first",
        "heading": "Trick: start with × and ÷",
        "intro": "Multiplication and division let far fewer digits through than addition, and they are worked out first, so start there.",
        "steps": [
            {
                "title": "Find a ×",
                "caption": "Nothing is given here, so choose where to start. Pick an equation with × or ÷: products jump in big steps, so far fewer digits fit. The top row, ? × ? + ? = 79, is the tightest of the six.",
                "alt": "An empty Cross Math lattice with the top row highlighted: empty times empty plus empty equals 79.",
                "board": _t1_s1,
            },
            {
                "title": "× before +",
                "caption": "× comes first: the first two squares multiply, then the third is added. So their product is 79 minus one digit, 70 to 78, and the only product of two digits in that range is 8 × 9 = 72.",
                "alt": "The top row highlighted, with 8 and 9 pencilled into its first two squares.",
                "board": _t1_s2,
            },
            {
                "title": "The third square follows",
                "caption": "That leaves 79 − 72 = 7 for the third square. Whether 8 or 9 comes first is for the columns to settle, so keep both pencilled in for now.",
                "alt": "The top row with 7 placed in its third square and 8 and 9 still pencilled in the first two.",
                "board": _t1_s3,
            },
        ],
    },
    {
        "id": "big-totals",
        "heading": "Trick: big totals need big digits",
        "intro": "The size of a total tells you the size of its digits, and a running total never dips below 1.",
        "steps": [
            {
                "title": "A big total",
                "caption": "Three different digits add up to 24 at most, 9 + 8 + 7, and the top row needs 23, one less. The only way is to swap the 7 for a 6, so the row holds 6, 8 and 9.",
                "alt": "A Cross Math lattice with the top row highlighted: three empty squares added to make 23, each pencilled 6, 8, 9.",
                "board": _t2_s1,
            },
            {
                "title": "A small total",
                "caption": "Small totals need small digits. The least three different digits can make is 1 + 2 + 3 = 6, and the bottom row needs 7, so it must be 1, 2 and 4.",
                "alt": "The bottom row highlighted: three empty squares added to make 7, each pencilled 1, 2, 4.",
                "board": _t2_s2,
            },
            {
                "title": "Never below 1",
                "caption": "That leaves 3, 5 and 7 for the middle row, ? − ? + ? = 5. Filling it 3 − 5 + 7 seems to work, but 3 − 5 drops below 1 on the way, and the board never allows that.",
                "alt": "The middle row filled 3 minus 5 plus 7, with the 3 and the 5 marked in red.",
                "board": _ghost(_t2_s3, [14, 16, 18]),
            },
            {
                "title": "Start high",
                "caption": "Put the 7 first instead: 7 − 5 is 2, and 2 + 3 is 5. Of the six orders of 3, 5 and 7, it's the only one the board accepts.",
                "alt": "The middle row highlighted and filled: 7 minus 5 plus 3 equals 5.",
                "board": _t2_s4,
            },
        ],
    },
    {
        "id": "division",
        "heading": "Trick: division narrows things",
        "intro": "Every division comes out whole, so the number being divided must be a multiple of the one dividing it.",
        "steps": [
            {
                "title": "Spot the ÷",
                "caption": "The middle column reads ? ÷ ? + ? = 5. A division always comes out whole, so its top square must be a multiple of the one under it. The pencil marks show what each square can still be.",
                "alt": "A lattice part-solved with pencil marks. The middle column is highlighted: empty divided by empty plus empty equals 5.",
                "board": _t3_s1,
            },
            {
                "title": "Test the pairs",
                "caption": "The top is 8 or 9, the square under it 3, 5 or 6. None of 3, 5 and 6 goes into 8 evenly, and only 3 goes into 9. So the column starts 9 ÷ 3.",
                "alt": "The top two squares of the middle column highlighted: one pencilled 8, 9 and the other 3, 5, 6.",
                "board": _t3_s2,
            },
            {
                "title": "The column falls",
                "caption": "9 ÷ 3 is 3, so the bottom square is 5 − 3 = 2, one of its pencilled digits. The middle column reads 9 ÷ 3 + 2 = 5.",
                "alt": "The middle column highlighted and filled: 9 divided by 3 plus 2 equals 5.",
                "board": _t3_s3,
            },
        ],
    },
    {
        "id": "both-directions",
        "heading": "Trick: check both directions",
        "intro": "Most squares sit in two equations, so a digit is only right when it works across and down.",
        "steps": [
            {
                "title": "It adds up across",
                "caption": "Only 1, 2 and 4 are left for the bottom row. Fill it in as 1 + 2 + 4 and the row makes 7, so it looks finished.",
                "alt": "A nearly solved lattice. The bottom row is highlighted and filled 1 plus 2 plus 4 equals 7.",
                "board": _ghost(_t4_s1, [28, 30, 32]),
            },
            {
                "title": "But not down",
                "caption": "Each of those squares sits in a column too. Down the left, 8 − 5 + 1 is 4, not 7. Down the right, 7 − 6 × 4 would drop below 1. A digit that works across but breaks a column is wrong.",
                "alt": "The left and right columns marked in red: 8 minus 5 plus 1 does not make 7, and 7 minus 6 times 4 does not make 1.",
                "board": _ghost(_t4_s2, [28, 30, 32]),
            },
            {
                "title": "Let the columns choose",
                "caption": "Down the left, 8 − 5 + ? = 7 needs a 4, and down the right, 7 − 6 × ? = 1 needs a 1. The 2 stays in the middle, and 4 + 2 + 1 still makes 7 across.",
                "alt": "The bottom row highlighted and refilled: 4 plus 2 plus 1 equals 7. Every equation now holds.",
                "board": _t4_s3,
            },
        ],
    },
    {
        "id": "digits-left",
        "heading": "Trick: track what's left",
        "intro": "When each digit is used once, keep track of the ones still to place: the last few squares solve themselves.",
        "steps": [
            {
                "title": "Two digits, two squares",
                "caption": "Each digit 1 to 9 goes in once. Seven are on the board, so only 4 and 5 are left, and there are just two empty squares to put them in.",
                "alt": "A nearly solved lattice with two empty squares on the left, each pencilled 4 and 5.",
                "board": _t5_s1,
            },
            {
                "title": "Try them",
                "caption": "Try both in the middle row, ? + 3 × 6 = 23. × first: 3 × 6 is 18. 4 + 18 is only 22, but 5 + 18 is 23, so the 5 goes here.",
                "alt": "The middle row highlighted and filled: 5 plus 3 times 6 equals 23.",
                "board": _t5_s2,
            },
            {
                "title": "The last one is free",
                "caption": "That leaves the 4 for the last square, no sums needed. It checks out both ways: 4 + 2 + 1 = 7 across, and 8 − 5 + 4 = 7 down. Solved.",
                "alt": "The finished lattice, with the bottom row and the left column highlighted.",
                "board": _t5_s3,
            },
        ],
    },
]

# ---------------------------------------------------------------------------
# Truth
# ---------------------------------------------------------------------------


def _lesson():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(here, "lessons.json"), encoding="utf-8") as f:
        return json.load(f)[LESSON]


def _is_gap(cell):
    return cell.get("kind") == "bare" and not cell.get("value")


def read_lines(board):
    """Every equation on a board, read the way the player reads it: a run of squares and
    operators ending at '=', then the total. Returns [(operand squares, ops, total square)]."""
    rows, cols, cells = board["rows"], board["cols"], board["cells"]
    out = []
    for horizontal in (True, False):
        for a in range(rows if horizontal else cols):
            n = cols if horizontal else rows
            idx = [a * cols + b if horizontal else b * cols + a for b in range(n)]
            for k, i in enumerate(idx):
                if cells[i].get("value") != "=" or cells[i].get("kind") != "bare":
                    continue
                run = []
                j = k - 1
                while j >= 0 and not _is_gap(cells[idx[j]]):
                    run.insert(0, idx[j])
                    j -= 1
                if len(run) < 3 or k + 1 >= n:
                    continue
                assert len(run) % 2 == 1, f"equation run of even length at square {i}"
                operands, ops = run[0::2], [FROM_GLYPH[cells[s]["value"]] for s in run[1::2]]
                for s in operands:
                    assert cells[s].get("kind") != "bare", f"operand square {s} is bare"
                out.append((operands, ops, idx[k + 1]))
    return out


def _digit(cell):
    v = cell.get("value")
    return int(v) if v not in (None, "") else None


def _check_board_shape(board, where):
    assert len(board["cells"]) == board["rows"] * board["cols"], f"{where}: {len(board['cells'])} cells for {board['rows']}x{board['cols']}"
    for i, cell in enumerate(board["cells"]):
        if "wash" in cell:
            assert cell["wash"] in ("selection", "echo", "violation", "drop"), f"{where}: bad wash at {i}"
        if cell.get("tone") == "sage":
            assert cell.get("value", "").isdigit(), f"{where}: a sage square at {i} holds no digit"
        if "pencil" in cell:
            assert "value" not in cell, f"{where}: square {i} has a value and pencil marks"


def _complete_equations_hold(board, where, allow_wrong=()):
    """Every equation whose squares are all filled evaluates to its total (unless it is a
    deliberate wrong try named in allow_wrong, by its total square)."""
    cells = board["cells"]
    checked = 0
    for operands, ops, total in read_lines(board):
        nums = [_digit(cells[s]) for s in operands]
        if None in nums:
            continue
        ok = evaluate(nums, ops) == int(cells[total]["value"])
        if total in allow_wrong:
            assert not ok, f"{where}: the wrong try at {total} actually holds"
        else:
            assert ok, f"{where}: {nums} {ops} does not make {cells[total]['value']}"
        checked += 1
    return checked


def _agrees_with(puzzle, board, where, wrong=()):
    """The board is this puzzle's lattice; every placed digit is the solution's (except a named
    wrong try), and every pencil mark includes the solution's digit."""
    fresh = puzzle.board()
    for i, (a, b) in enumerate(zip(board["cells"], fresh["cells"])):
        if i in SQ:
            continue
        assert a.get("value") == b.get("value") and a.get("kind") == b.get("kind"), f"{where}: square {i} is not {puzzle.name}'s"
    for k in range(9):
        cell = board["cells"][SQ[k]]
        d = _digit(cell)
        if d is not None and k not in wrong:
            assert d == puzzle.solution[k], f"{where}: square {k} holds {d}, the solution has {puzzle.solution[k]}"
        if "pencil" in cell:
            marks = {int(x) for x in cell["pencil"].split()}
            assert puzzle.solution[k] in marks, f"{where}: pencil marks at {k} leave out the answer"


def _washed(board, tone=None):
    return sorted(i for i, c in enumerate(board["cells"]) if c.get("wash") and (tone is None or c["wash"] == tone))


def _sets(total, once=True):
    """Every set of three different digits adding to total."""
    return {frozenset(s) for s in itertools.combinations(DIGITS, 3) if sum(s) == total} if once else None


def check_walkthrough():
    lesson = _lesson()
    steps = lesson["steps"]
    assert len(WALKTHROUGH["steps"]) == len(steps), f"{len(WALKTHROUGH['steps'])} captions for {len(steps)} lesson steps"
    for k, s in enumerate(WALKTHROUGH["steps"]):
        assert s["caption"] and s["alt"] and s["title"], f"walkthrough step {k} is missing text"
    boards = [s["board"] for s in steps]
    for k, b in enumerate(boards):
        _check_board_shape(b, f"walkthrough {k}")
    lessonat = cell_index(7)
    across = [lessonat(0, c) for c in range(7)]
    down = [lessonat(r, 0) for r in range(5)]

    # 0: two equations, two empty squares, the top-left one in both
    lines = read_lines(boards[0])
    assert len(lines) == 2, "the lesson board should hold one equation across and one down"
    (a_ops_sq, a_ops, a_tot), (d_ops_sq, d_ops, d_tot) = lines
    blanks = [i for i, c in enumerate(boards[0]["cells"]) if c.get("kind") != "bare" and _digit(c) is None]
    assert blanks == [lessonat(0, 0), lessonat(0, 2)], f"empty squares are {blanks}"
    assert lessonat(0, 0) in a_ops_sq and lessonat(0, 0) in d_ops_sq, "the top-left square is not shared"
    assert a_ops == ["+", "*"] and d_ops == ["*"]
    assert not _washed(boards[0])

    # 1: the across line is what is washed, and the x is worked first
    assert _washed(boards[1]) == across, "step 1 should wash the across line"
    assert evaluate([2, 3, 4], ["+", "*"]) == 14 and naive([2, 3, 4], ["+", "*"]) == 14

    # 2: only two pairs fit the row: 6 + 2 x 4 and 2 + 3 x 4
    pairs = [(a, b) for a in DIGITS for b in DIGITS if evaluate([a, b, 4], ["+", "*"]) == 14]
    assert pairs == [(2, 3), (6, 2)], f"pairs that fit the row: {pairs}"
    assert 3 * 4 == 12 and 14 - 12 == 2
    c2 = boards[2]["cells"]
    assert (_digit(c2[lessonat(0, 0)]), _digit(c2[lessonat(0, 2)])) == (2, 3)
    assert c2[lessonat(0, 0)].get("tone") == "sage" and c2[lessonat(0, 2)].get("tone") == "sage"
    assert _washed(boards[2]) == across

    # 3: the down line is washed; 2 x 5 = 10 agrees, 6 x 5 = 30 does not
    assert _washed(boards[3]) == down, "step 3 should wash the down line"
    assert [a for a in DIGITS if evaluate([a, 5], ["*"]) == 10] == [2]
    assert evaluate([6, 5], ["*"]) == 30

    # 4: solved; whole division; the positivity floor (2 - 5 + 9 'ends on 6' but is refused)
    assert not _washed(boards[4])
    assert _complete_equations_hold(boards[4], "walkthrough 4") == 2
    assert naive([2, 5, 9], ["-", "+"]) == 6 and evaluate([2, 5, 9], ["-", "+"]) is None
    assert evaluate([7, 2], ["/"]) is None and evaluate([8, 2], ["/"]) == 4


def check_tricks():
    assert 3 <= len(TRICKS) <= 5
    assert len({t["id"] for t in TRICKS}) == len(TRICKS)
    for t in TRICKS:
        assert t["heading"].startswith("Trick: ") and t["intro"], t["id"]
        assert 2 <= len(t["steps"]) <= 4, f"{t['id']} has {len(t['steps'])} steps"
        for k, s in enumerate(t["steps"]):
            assert s["title"] and s["caption"] and s["alt"], f"{t['id']} step {k} is missing text"
            assert len(s["caption"].split()) <= 50, f"{t['id']} step {k}: caption is {len(s['caption'].split())} words"
            assert "—" not in s["caption"], f"{t['id']} step {k}: em dash"
            _check_board_shape(s["board"], f"{t['id']} {k}")

    # Both lattices have exactly one solution, under each digit 1 to 9 once.
    for puzzle in (P, Q):
        sols = puzzle.solutions()
        assert sols == [puzzle.solution], f"{puzzle.name}: solutions {sols}"
        assert _complete_equations_hold(puzzle.board(entries=dict(enumerate(puzzle.solution))), puzzle.name) == 6
    # P has nothing given, and no equation settles itself alone
    assert all(len(P.table(e)) > 1 for e in range(6))

    by = {t["id"]: [s["board"] for s in t["steps"]] for t in TRICKS}

    # --- start with x and ÷ -------------------------------------------------------
    b = by["times-first"]
    for k, bd in enumerate(b):
        _agrees_with(P, bd, f"times-first {k}")
        _complete_equations_hold(bd, f"times-first {k}")
        assert _washed(bd) == across_line(0)
    sizes = [len(P.table(e)) for e in range(6)]
    assert sizes[0] == min(sizes) and sizes.count(sizes[0]) == 1, f"the top row is not the tightest: {sizes}"
    assert "*" in P.ops[0] and P.totals[0] == 79
    products = {a * b2 for a in DIGITS for b2 in DIGITS if 70 <= a * b2 <= 78}
    assert products == {72}, products
    assert {(a, b2) for a in DIGITS for b2 in DIGITS if a * b2 == 72} == {(8, 9), (9, 8)}
    assert 79 - 9 == 70 and 79 - 1 == 78
    assert set(P.table(0, once=False)) == {(8, 9, 7), (9, 8, 7)}, P.table(0, once=False)
    assert b[1]["cells"][SQ[0]]["pencil"] == "8 9" and b[1]["cells"][SQ[1]]["pencil"] == "8 9"
    assert _digit(b[2]["cells"][SQ[2]]) == 7 and 79 - 72 == 7

    # --- big totals need big digits (board Q) ---------------------------------------
    b = by["big-totals"]
    _agrees_with(Q, b[0], "big-totals 0")
    _agrees_with(Q, b[1], "big-totals 1")
    _agrees_with(Q, b[2], "big-totals 2", wrong={3, 5})
    _agrees_with(Q, b[3], "big-totals 3")
    assert Q.ops[0] == ("+", "+") and Q.totals[0] == 23 and 9 + 8 + 7 == 24
    assert max(sum(s) for s in itertools.combinations(DIGITS, 3)) == 24
    assert _sets(23) == {frozenset({6, 8, 9})}
    assert _washed(b[0]) == across_line(0) and all(b[0]["cells"][SQ[k]]["pencil"] == "6 8 9" for k in (0, 1, 2))
    assert Q.ops[2] == ("+", "+") and Q.totals[2] == 7
    assert min(sum(s) for s in itertools.combinations(DIGITS, 3)) == 6
    assert _sets(7) == {frozenset({1, 2, 4})}
    assert _washed(b[1]) == across_line(2) and all(b[1]["cells"][SQ[k]]["pencil"] == "1 2 4" for k in (6, 7, 8))
    left = set(DIGITS) - {6, 8, 9} - {1, 2, 4}
    assert left == {3, 5, 7}
    assert Q.ops[1] == ("-", "+") and Q.totals[1] == 5
    assert [_digit(b[2]["cells"][SQ[k]]) for k in (3, 4, 5)] == [3, 5, 7]
    assert naive([3, 5, 7], Q.ops[1]) == 5 and evaluate([3, 5, 7], Q.ops[1]) is None and 3 - 5 < MIN_VALUE
    assert _washed(b[2]) == [SQ[3], SQ[4]] and _washed(b[2], "violation") == [SQ[3], SQ[4]]
    _complete_equations_hold(b[2], "big-totals 2", allow_wrong={at(2, 6)})
    fits = [p for p in itertools.permutations(sorted(left)) if evaluate(list(p), Q.ops[1]) == 5]
    assert fits == [(7, 5, 3)], fits
    assert 7 - 5 == 2 and 2 + 3 == 5
    _complete_equations_hold(b[3], "big-totals 3")
    assert _washed(b[3]) == across_line(1)

    # --- division narrows things --------------------------------------------------
    b = by["division"]
    for k, bd in enumerate(b):
        _agrees_with(P, bd, f"division {k}")
        _complete_equations_hold(bd, f"division {k}")
    # the pencil marks are what the earlier tricks proved
    assert {frozenset(a[:2]) for a in P.table(0)} == {frozenset({8, 9})}
    assert _sets(P.totals[2]) == {frozenset({1, 2, 4})} and P.ops[2] == ("+", "+")
    assert set(DIGITS) - {7, 8, 9} - {1, 2, 4} == {3, 5, 6}
    for k, marks in {**P_ROW0, **P_SETS}.items():
        assert b[0]["cells"][SQ[k]]["pencil"] == marks
    assert P.ops[4] == ("/", "+") and P.totals[4] == 5
    assert _washed(b[0]) == down_line(1)
    assert _washed(b[1]) == [SQ[1], SQ[4]]
    whole = [(t, m) for t in (8, 9) for m in (3, 5, 6) if t % m == 0]
    assert whole == [(9, 3)], whole
    assert [m for m in (3, 5, 6) if 8 % m == 0] == [] and [m for m in (3, 5, 6) if 9 % m == 0] == [3]
    bottoms = [x for x in (1, 2, 4) if evaluate([9, 3, x], P.ops[4]) == 5]
    assert bottoms == [2] and 9 // 3 == 3 and 5 - 3 == 2
    assert [_digit(b[2]["cells"][SQ[k]]) for k in (1, 4, 7)] == [9, 3, 2]
    assert _washed(b[2]) == down_line(1)

    # --- check both directions ----------------------------------------------------
    b = by["both-directions"]
    _agrees_with(P, b[0], "both 0", wrong={6, 8})
    _agrees_with(P, b[1], "both 1", wrong={6, 8})
    _agrees_with(P, b[2], "both 2")
    assert set(DIGITS) - set(P.solution[:6]) == {1, 2, 4}
    assert [_digit(b[0]["cells"][SQ[k]]) for k in (6, 7, 8)] == [1, 2, 4]
    assert evaluate([1, 2, 4], P.ops[2]) == 7
    assert _washed(b[0]) == across_line(2)
    # the wrong try breaks exactly the left and right columns
    _complete_equations_hold(b[0], "both 0", allow_wrong={at(6, 0), at(6, 4)})
    assert evaluate([8, 5, 1], P.ops[3]) == 4 != P.totals[3]
    assert evaluate([7, 6, 4], P.ops[5]) is None and 7 - 6 * 4 < MIN_VALUE
    assert evaluate([9, 3, 2], P.ops[4]) == P.totals[4]
    assert _washed(b[1]) == sorted(down_line(0) + down_line(2)) and _washed(b[1], "violation") == _washed(b[1])
    assert [x for x in DIGITS if evaluate([8, 5, x], P.ops[3]) == 7] == [4]
    assert [x for x in DIGITS if evaluate([7, 6, x], P.ops[5]) == 1] == [1]
    assert _complete_equations_hold(b[2], "both 2") == 6
    assert _washed(b[2]) == across_line(2)

    # --- track what's left --------------------------------------------------------
    b = by["digits-left"]
    for k, bd in enumerate(b):
        _agrees_with(P, bd, f"digits-left {k}")
        _complete_equations_hold(bd, f"digits-left {k}")
    placed = [_digit(b[0]["cells"][SQ[k]]) for k in range(9)]
    used = [d for d in placed if d is not None]
    assert len(used) == 7 and len(set(used)) == 7
    assert set(DIGITS) - set(used) == {4, 5}
    assert [k for k in range(9) if placed[k] is None] == [3, 6]
    assert _washed(b[0]) == [SQ[3], SQ[6]]
    assert P.ops[1] == ("+", "*") and P.totals[1] == 23
    assert evaluate([4, 3, 6], P.ops[1]) == 22 and evaluate([5, 3, 6], P.ops[1]) == 23 and 3 * 6 == 18
    assert _digit(b[1]["cells"][SQ[3]]) == 5 and _washed(b[1]) == across_line(1)
    assert _complete_equations_hold(b[2], "digits-left 2") == 6
    assert evaluate([4, 2, 1], P.ops[2]) == 7 and evaluate([8, 5, 4], P.ops[3]) == 7
    assert _washed(b[2]) == sorted(set(across_line(2) + down_line(0)))


def check():
    check_walkthrough()
    check_tricks()
