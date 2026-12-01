"""Futoshiki: the web captions for the app's 4x4 lesson, and the tricks on 5x5 boards.

The trick boards are the daily's size, 5x5 with digits 1 to 5. Each is a part of a real
Latin square (one of SOLUTIONS below) whose signs all hold; only the givens and signs a
caption talks about are drawn. A sign {a, b, aGreater} joins two neighbouring squares,
a above or left of b, as in the engine. check() works out candidates from the visible
digits and signs and fails if any caption's reason is not true of its picture.
"""

import json
import os

from guides.lesson import cell_index, col_of, empty_board, merge, put, row_of, step, wash, with_

LESSON = "futoshiki"

WALKTHROUGH = {
    "heading": "Solve one with us",
    "intro": (
        "The app's own Futoshiki lesson: a 4×4 board with four signs. Halfway through it makes a "
        "deliberate mistake, so you can see what a broken sign looks like."
    ),
    "steps": [
        {
            "title": "Read the signs",
            "caption": (
                "Every row and column holds 1 to 4, once each. A sign between two squares opens "
                "towards the larger number. This board has four signs, an empty top row and two "
                "gaps in the bottom row."
            ),
            "alt": (
                "A 4 by 4 grid with four inequality signs. The top row is empty, the middle rows "
                "read 3 4 1 2 and 4 3 2 1, and the bottom row reads 2, two gaps, 3."
            ),
        },
        {
            "title": "A column with one gap",
            "caption": (
                "The first column already has 3, 4 and 2, so its empty top square is the 1. That "
                "suits the sign beside it, which wants this square to be the smaller one."
            ),
            "alt": "The first column is highlighted, and a sage 1 fills its top square.",
        },
        {
            "title": "The sign narrows it",
            "caption": (
                "The sign says the square right of the 1 is larger, so 2, 3 or 4. Its column "
                "already holds 4 and 3, which leaves only 2."
            ),
            "alt": "The 1 and the second column are highlighted. A sage 2 now sits right of the 1.",
        },
        {
            "title": "Column, then row",
            "caption": (
                "The last column holds 2, 1 and 3, so its top square is 4, and the sign under it "
                "holds: 4 is larger than 2. The top row then has one gap and one digit left: 3."
            ),
            "alt": "The last column and the top row are highlighted. The top row now reads 1 2 3 4.",
        },
        {
            "title": "A broken sign",
            "caption": (
                "Suppose you tried a 1 here. The sign says this square must be larger than the 3 "
                "beside it, and 1 is not, so the picture marks the broken sign. Relaxed mode shows "
                "a wrong digit in clay; Challenge mode marks nothing."
            ),
            "alt": (
                "In the bottom row, a clay 1 sits left of the 3. Both squares and the sign "
                "between them are marked in clay."
            ),
        },
        {
            "title": "Only 4 is larger",
            "caption": (
                "4 is the only digit larger than 3, so it goes beside the 3. The bottom row then "
                "has 2, 4 and 3, so its last gap takes the 1."
            ),
            "alt": "The bottom row is highlighted and now reads 2 1 4 3, the 1 and the 4 in sage.",
        },
        {
            "title": "Solved",
            "caption": "Every row and column runs 1 to 4 once each, and all four signs hold. The puzzle is solved.",
            "alt": "The finished 4 by 4 grid, every square filled and every sign satisfied.",
        },
    ],
}

# ---------------------------------------------------------------------------
# The tricks, on 5x5 boards
# ---------------------------------------------------------------------------

N = 5
at = cell_index(N)

SOLUTIONS = {
    "main": ["25134", "41352", "53241", "14523", "32415"],
    "chain": ["45123", "31254", "52431", "13542", "24315"],
    "prune": ["24513", "35142", "41235", "53421", "12354"],
}


def _value(name, r, c):
    return int(SOLUTIONS[name][r][c])


def _less(name, small, large):
    """A sign between two neighbours, small < large, in the engine's a-before-b order."""
    i, j = at(*small), at(*large)
    a, b = min(i, j), max(i, j)
    return {"a": a, "b": b, "aGreater": a == j}


def _board(name, givens, signs):
    b = with_(empty_board(N, N), signs=signs)
    return put(b, [(r, c, {"value": str(_value(name, r, c))}) for r, c in givens])


def _sage(board, name, squares):
    return put(board, [(r, c, {"value": str(_value(name, r, c)), "tone": "sage"}) for r, c in squares])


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


# --- Trick 1: the ends of a sign --------------------------------------------

ENDS_SIGN = _less("main", (3, 1), (3, 2))
ENDS_BASE = _board("main", [(1, 1), (2, 1), (4, 1), (1, 2), (2, 2), (4, 2)], [ENDS_SIGN])
ENDS_GAPS = [at(0, 1), at(3, 1), at(0, 2), at(3, 2)]
ENDS_PENCILLED = _pencil(ENDS_BASE, {at(0, 1): "4 5", at(3, 1): "4 5", at(0, 2): "1 5", at(3, 2): "1 5"})
ENDS_1 = wash(ENDS_PENCILLED, ENDS_GAPS)
ENDS_PRUNED = _pencil(ENDS_PENCILLED, {at(3, 1): "4", at(3, 2): "5"})
ENDS_2 = wash(ENDS_PRUNED, [at(3, 1), at(3, 2)])
ENDS_3 = wash(_sage(ENDS_PRUNED, "main", [(3, 1), (3, 2), (0, 1), (0, 2)]), ENDS_GAPS)

# --- Trick 2: follow chains ----------------------------------------------------

CHAIN = [at(0, 2), at(0, 3), at(0, 4)]
CHAIN_SIGNS = [_less("chain", (0, 2), (0, 3)), _less("chain", (0, 3), (0, 4))]
CHAIN_COLUMN = [at(1, 4), at(4, 4)]
CHAIN_BASE = _board("chain", [(1, 4), (4, 4)], CHAIN_SIGNS)
CHAIN_1 = wash(CHAIN_BASE, CHAIN)
CHAIN_BOUNDED = _pencil(CHAIN_BASE, {CHAIN[0]: "1 2 3", CHAIN[1]: "2 3 4", CHAIN[2]: "3 4 5"})
CHAIN_2 = wash(CHAIN_BOUNDED, CHAIN)
CHAIN_3 = _echo(wash(_sage(CHAIN_BOUNDED, "chain", [(0, 4), (0, 3), (0, 2)]), CHAIN), CHAIN_COLUMN)

# --- Trick 3: a squeezed square ------------------------------------------------

SQUEEZED = at(3, 1)
SQUEEZE_SIGNS = [_less("main", (2, 1), (3, 1)), _less("main", (3, 1), (3, 2))]
SQUEEZE_BASE = _board("main", [(3, 3), (3, 4)], SQUEEZE_SIGNS)
SQUEEZE_1 = _echo(wash(SQUEEZE_BASE, [SQUEEZED]), [at(2, 1), at(3, 2)])
SQUEEZE_PENCILLED = _pencil(SQUEEZE_BASE, {SQUEEZED: "2 3 4"})
SQUEEZE_2 = wash(SQUEEZE_PENCILLED, [SQUEEZED])
SQUEEZE_3 = wash(_sage(SQUEEZE_PENCILLED, "main", [(3, 1), (3, 2), (3, 0)]), row_of(SQUEEZE_BASE, 3))

# --- Trick 4: last place left --------------------------------------------------

LAST_SIGN = _less("main", (2, 3), (1, 3))
LAST_BASE = _board("main", [(2, 2), (2, 4), (0, 1)], [LAST_SIGN])
LAST_ROW = row_of(LAST_BASE, 2)
LAST_CROSSED = [at(2, 1), at(2, 3)]
LAST_1 = wash(LAST_BASE, LAST_ROW)
LAST_2 = with_(
    wash(merge(LAST_BASE, LAST_CROSSED, {"mark": "cross"}), [at(2, 0)]),
    arrows=[{"from": at(0, 1), "to": at(2, 1)}],
)
LAST_3 = wash(_sage(merge(LAST_BASE, LAST_CROSSED, {"mark": "cross"}), "main", [(2, 0)]), [at(2, 0)])

# --- Trick 5: pencil, then prune -----------------------------------------------

PRUNE_SIGNS = [
    _less("prune", (4, 0), (4, 1)),
    _less("prune", (4, 1), (4, 2)),
    _less("prune", (4, 4), (4, 3)),
]
PRUNE_BASE = _board("prune", [(4, 2)], PRUNE_SIGNS)
PRUNE_ROW = row_of(PRUNE_BASE, 4)
PRUNE_GAPS = [at(4, 0), at(4, 1), at(4, 3), at(4, 4)]
PRUNE_PENCILLED = _pencil(PRUNE_BASE, {i: "1 2 4 5" for i in PRUNE_GAPS})
PRUNE_1 = wash(PRUNE_PENCILLED, PRUNE_ROW)
PRUNE_PRUNED = _pencil(PRUNE_PENCILLED, {at(4, 0): "1", at(4, 1): "1 2"})
PRUNE_2 = wash(PRUNE_PRUNED, [at(4, 0), at(4, 1)])
PRUNE_3 = wash(_sage(PRUNE_PRUNED, "prune", [(4, 0), (4, 1), (4, 3), (4, 4)]), PRUNE_ROW)

TRICKS = [
    {
        "id": "ends-of-a-sign",
        "heading": "Trick: the ends of a sign",
        "intro": "Every sign takes one digit away from each of its squares before you look at anything else.",
        "steps": [
            _trick_step(
                "Two columns, one sign",
                "The second column is missing 4 and 5, and the third is missing 1 and 5, so pencil "
                "those in. A sign joins the two lower gaps.",
                "A 5 by 5 grid. The gaps of the second and third columns are highlighted: two "
                "pencilled 4 5 and two pencilled 1 5, with a sign between the lower pair.",
                ENDS_1,
            ),
            _trick_step(
                "The ends of a sign",
                "The small side of a sign can never be 5, since no digit is larger. The large side "
                "can never be 1, since none is smaller. So the left square loses its 5 and the "
                "right square its 1.",
                "The two squares either side of the sign are highlighted, now pencilled 4 on the "
                "small side and 5 on the large side.",
                ENDS_2,
            ),
            _trick_step(
                "Play it",
                "So 4 and 5 go either side of the sign, and it holds. Each column's top gap takes "
                "what is left: 5 in the column of the 4, and 1 in the column of the 5.",
                "Sage digits fill all four gaps: 5 and 1 in the top row, 4 and 5 either side of the sign.",
                ENDS_3,
            ),
        ],
    },
    {
        "id": "chains",
        "heading": "Trick: follow chains",
        "intro": "Signs that point the same way link squares into a chain, and a chain bounds every square in it.",
        "steps": [
            _trick_step(
                "Signs in a row",
                "Two signs pointing the same way make a chain: each of these three squares is "
                "smaller than the one to its right.",
                "In the top row of a 5 by 5 grid, three squares joined by two signs are "
                "highlighted, each sign opening towards the right.",
                CHAIN_1,
            ),
            _trick_step(
                "Bound the chain",
                "From the chain alone: the first square needs two larger digits after it, so it is "
                "at most 3. The last needs two smaller ones before it, so it is at least 3. The "
                "middle can't be 1 or 5.",
                "The chain is pencilled 1 2 3, then 2 3 4, then 3 4 5.",
                CHAIN_2,
            ),
            _trick_step(
                "The chain collapses",
                "Now the column: the end of the chain shares it with a 4 and a 5, so it is 3. Then "
                "the middle must be smaller, 2, and the first smaller again, 1.",
                "The chain now reads 1 2 3 in sage. The 4 and the 5 lower in the last column are picked out.",
                CHAIN_3,
            ),
        ],
    },
    {
        "id": "squeezed",
        "heading": "Trick: squeezed squares",
        "intro": "A square that is larger than one neighbour and smaller than another can be neither the smallest digit nor the largest.",
        "steps": [
            _trick_step(
                "Squeezed between two signs",
                "This square has a sign on two sides. It is larger than the square above it and "
                "smaller than the square to its right, so it sits between them in size.",
                "A highlighted square in the fourth row, with a sign above it opening towards it "
                "and a sign on its right opening away from it. Both neighbours are picked out.",
                SQUEEZE_1,
            ),
            _trick_step(
                "Not the smallest, not the largest",
                "Squeezed like that, it can't be 1, as something is smaller, and it can't be 5, as "
                "something is larger. That leaves 2, 3 or 4.",
                "The squeezed square is pencilled 2 3 4.",
                SQUEEZE_2,
            ),
            _trick_step(
                "The row decides",
                "Its row already has 2 and 3, so it needs 1, 4 and 5. Only 4 fits the squeeze. The "
                "square to its right must be larger, so 5, and the first square takes the 1.",
                "The fourth row is highlighted and now reads 1 4 5 2 3, the first three in sage.",
                SQUEEZE_3,
            ),
        ],
    },
    {
        "id": "last-place",
        "heading": "Trick: last place left",
        "intro": "As in Sudoku, ask where a digit can go in a row or column, not only what a square can be.",
        "steps": [
            _trick_step(
                "Where does the 5 go?",
                "This row still needs 3, 4 and 5. Instead of asking what each square can be, ask "
                "where the 5 can go.",
                "The middle row of a 5 by 5 grid is highlighted. It holds a 2 and a 1, with three gaps.",
                LAST_1,
            ),
            _trick_step(
                "Rule squares out",
                "Not the second square: its column already has a 5. Not the fourth: it sits on the "
                "small side of a sign, and the small side is never 5. One square is left.",
                "Two gaps are crossed out: one with an arrow down to it from the 5 at the top of "
                "its column, and one on the small side of the sign above it.",
                LAST_2,
            ),
            _trick_step(
                "The last place left",
                "The row must hold a 5, and the first square is its only place, so the 5 goes "
                "there, even though 3 or 4 would have fitted it too.",
                "A sage 5 fills the first square of the middle row.",
                LAST_3,
            ),
        ],
    },
    {
        "id": "pencil-and-prune",
        "heading": "Trick: pencil, then prune",
        "intro": "Write every candidate, then let each sign cross out what it forbids; chains often collapse to one answer.",
        "steps": [
            _trick_step(
                "Pencil first",
                "This row has only its 3, so as far as the row goes each of the four gaps could be "
                "1, 2, 4 or 5. Pencil them all in.",
                "The bottom row is highlighted: a 3 in the middle and four gaps, each pencilled "
                "1 2 4 5, with three signs.",
                PRUNE_1,
            ),
            _trick_step(
                "Prune with the signs",
                "Now cross out what each sign forbids. The square left of the 3 must be smaller "
                "than 3: 1 or 2. The square before that must be smaller still, which leaves only 1.",
                "The first two squares of the row are highlighted, now pencilled 1 and 1 2.",
                PRUNE_2,
            ),
            _trick_step(
                "Chains collapse",
                "The first square is 1, so the next one, pencilled 1 or 2, is 2. That leaves 4 and "
                "5 for the right-hand pair, and their sign puts the 5 on its large side.",
                "The bottom row now reads 1 2 3 5 4, every gap filled in sage.",
                PRUNE_3,
            ),
        ],
    },
]

# ---------------------------------------------------------------------------
# check()
# ---------------------------------------------------------------------------


def _fail(message):
    raise AssertionError("futoshiki: " + message)


def _ok(condition, message):
    if not condition:
        _fail(message)


def _digit(cell):
    v = cell.get("value")
    return int(v) if v not in (None, "") else None


def _pencil_set(cell):
    return {int(x) for x in cell.get("pencil", "").split()}


def _latin(grid):
    n = len(grid)
    return all(sorted(row) == list(range(1, n + 1)) for row in grid) and all(
        sorted(grid[r][c] for r in range(n)) == list(range(1, n + 1)) for c in range(n)
    )


def _greater_lesser(sign):
    return (sign["a"], sign["b"]) if sign["aGreater"] else (sign["b"], sign["a"])


def _propagate(cands, signs):
    """Sign bounds to a fixed point: the larger side above the smaller side's least, and back."""
    cands = {i: set(v) for i, v in cands.items()}
    changed = True
    while changed:
        changed = False
        for s in signs:
            g, l = _greater_lesser(s)
            if not cands[g] or not cands[l]:
                continue
            ng = {v for v in cands[g] if v > min(cands[l])}
            nl = {v for v in cands[l] if v < max(cands[g])}
            if ng != cands[g] or nl != cands[l]:
                cands[g], cands[l], changed = ng, nl, True
    return cands


def _latin_candidates(board):
    """Each square's digits from row and column alone (a digit's own square is just that digit)."""
    n = board["rows"]
    out = {}
    for i, cell in enumerate(board["cells"]):
        d = _digit(cell)
        if d is not None:
            out[i] = {d}
            continue
        r, c = divmod(i, n)
        seen = {_digit(board["cells"][j]) for j in row_of(board, r) + col_of(board, c)} - {None}
        out[i] = set(range(1, n + 1)) - seen
    return out


def _candidates(board):
    """Row and column elimination, then every sign, to a fixed point."""
    return _propagate(_latin_candidates(board), board.get("signs", []))


def _signs_alone(board):
    n = board["rows"]
    return _propagate({i: set(range(1, n + 1)) for i in range(n * n)}, board.get("signs", []))


def _well_formed(board, where, solution, broken=()):
    n = board["rows"]
    _ok(board["cols"] == n and len(board["cells"]) == n * n, f"{where}: wrong number of cells")
    for line in [row_of(board, r) for r in range(n)] + [col_of(board, c) for c in range(n)]:
        digits = [_digit(board["cells"][j]) for j in line if _digit(board["cells"][j]) is not None]
        if not broken:
            _ok(len(digits) == len(set(digits)), f"{where}: a digit repeats in a line")
        _ok(all(1 <= d <= n for d in digits), f"{where}: digit out of range")
    for s in board.get("signs", []):
        a, b = s["a"], s["b"]
        _ok(0 <= a < b < n * n, f"{where}: sign {s} is not in a-before-b order")
        _ok((b == a + 1 and a // n == b // n) or b == a + n, f"{where}: sign {s} joins squares that are not neighbours")
        g, l = _greater_lesser(s)
        _ok(solution[g] > solution[l], f"{where}: sign {s} fails in the solution")
        dg, dl = _digit(board["cells"][g]), _digit(board["cells"][l])
        if dg is not None and dl is not None and (g, l) not in broken and (l, g) not in broken:
            _ok(dg > dl, f"{where}: sign {s} is broken on the board")
    _ok(len({(s["a"], s["b"]) for s in board.get("signs", [])}) == len(board.get("signs", [])), f"{where}: repeated sign")
    for i, cell in enumerate(board["cells"]):
        _ok(set(cell) <= {"value", "tone", "pencil", "wash", "mark"}, f"{where}: odd keys on square {i}")
        d = _digit(cell)
        if d is not None and cell.get("tone") != "clay":
            _ok(d == solution[i], f"{where}: square {i} disagrees with the solution")
        if "pencil" in cell:
            _ok(d is None, f"{where}: square {i} has a digit and pencil marks")
    for arrow in board.get("arrows", []):
        _ok(0 <= arrow["from"] < n * n and 0 <= arrow["to"] < n * n, f"{where}: arrow off the board")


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


def _line_digits(board, line):
    return {_digit(board["cells"][j]) for j in line} - {None}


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
    _ok(n == 4, "lesson is not 4x4")
    solution = [_digit(c) for c in final["cells"]]
    _ok(None not in solution, "lesson's last board is not complete")
    _ok(_latin([solution[r * n:(r + 1) * n] for r in range(n)]), "lesson's last board is not a Latin square")
    a4 = cell_index(4)
    broken = {(a4(3, 2), a4(3, 3))}
    for k, b in enumerate(boards):
        _ok(b["signs"] == boards[0]["signs"], f"walkthrough step {k}: signs change")
        _well_formed(b, f"walkthrough step {k}", solution, broken if k == 4 else ())
    _ok(len(boards[0]["signs"]) == 4, "step 0: not four signs")
    b0, b1, b2, b3, b4, b5, b6 = boards

    _ok(all(_digit(b0["cells"][i]) is None for i in row_of(b0, 0)), "step 0: top row not empty")
    _ok([i for i in row_of(b0, 3) if _digit(b0["cells"][i]) is None] == [a4(3, 1), a4(3, 2)], "step 0: bottom row gaps")
    _ok(not _washed(b0), "step 0 should have no wash")

    col0 = col_of(b0, 0)
    _ok(_line_digits(b0, col0) == {2, 3, 4} and _new_digits(b0, b1) == {a4(0, 0): 1}, "step 1: the column's 1")
    _ok(_washed(b1) == set(col0), "step 1: wash")
    s01 = next(s for s in b0["signs"] if {s["a"], s["b"]} == {a4(0, 0), a4(0, 1)})
    _ok(_greater_lesser(s01) == (a4(0, 1), a4(0, 0)), "step 1: the sign beside the 1 does not make it the smaller")

    _ok(_washed(b2) == {a4(0, 0)} | set(col_of(b0, 1)), "step 2: wash")
    after_sign = {v for v in range(1, 5) if v > 1}
    _ok(after_sign == {2, 3, 4} and _line_digits(b1, col_of(b0, 1)) == {4, 3}, "step 2: the column's 4 and 3")
    _ok(after_sign - {3, 4} == {2} and _new_digits(b1, b2) == {a4(0, 1): 2}, "step 2: placement")

    col3 = col_of(b0, 3)
    _ok(_line_digits(b2, col3) == {2, 1, 3}, "step 3: the last column")
    s37 = next(s for s in b0["signs"] if {s["a"], s["b"]} == {a4(0, 3), a4(1, 3)})
    _ok(_greater_lesser(s37) == (a4(0, 3), a4(1, 3)) and _digit(b2["cells"][a4(1, 3)]) == 2, "step 3: the sign under it")
    _ok(_new_digits(b2, b3) == {a4(0, 3): 4, a4(0, 2): 3}, "step 3: placements")
    _ok(_washed(b3) == set(col3) | set(row_of(b0, 0)), "step 3: wash")

    s_bad = next(s for s in b0["signs"] if {s["a"], s["b"]} == {a4(3, 2), a4(3, 3)})
    _ok(_greater_lesser(s_bad) == (a4(3, 2), a4(3, 3)), "step 4: the sign does not want the left square larger")
    tried = b4["cells"][a4(3, 2)]
    _ok(_digit(tried) == 1 and tried.get("tone") == "clay" and _digit(b4["cells"][a4(3, 3)]) == 3, "step 4: the clay 1")
    _ok(_washed(b4, "violation") == {a4(3, 2), a4(3, 3)}, "step 4: both squares of the broken sign")
    _ok(solution[a4(3, 2)] != 1, "step 4: the 1 is not wrong")

    _ok([v for v in range(1, 5) if v > 3] == [4], "step 5: more than one digit is larger than 3")
    _ok(_new_digits(b3, b5) == {a4(3, 2): 4, a4(3, 1): 1} and _washed(b5) == set(row_of(b0, 3)), "step 5")
    _ok(_digit(b5["cells"][a4(3, 2)]) == 4 and b5["cells"][a4(3, 2)].get("tone") == "sage", "step 5: the 4 is sage")
    _ok(not _washed(b6) and _new_digits(b5, b6) == {}, "step 6 should only clear the wash")


def _check_tricks():
    grids = {k: [[int(ch) for ch in row] for row in v] for k, v in SOLUTIONS.items()}
    for k, g in grids.items():
        _ok(len(g) == N and _latin(g), f"solution {k} is not a Latin square")
    flat = {k: [d for row in g for d in row] for k, g in grids.items()}
    which = {
        "ends-of-a-sign": "main", "chains": "chain", "squeezed": "main",
        "last-place": "main", "pencil-and-prune": "prune",
    }
    _ok(3 <= len(TRICKS) <= 5, "need 3 to 5 tricks")
    for t in TRICKS:
        _ok(t["heading"].startswith("Trick: "), f"{t['id']}: heading")
        _ok(2 <= len(t["steps"]) <= 4, f"{t['id']}: needs 2 to 4 steps")
        _lint(t["intro"], f"{t['id']} intro")
        for k, s in enumerate(t["steps"]):
            where = f"{t['id']} step {k}"
            _ok(s.get("title") and s.get("caption") and s.get("alt"), f"{where}: incomplete")
            _lint(s["caption"], where)
            _ok(s["board"]["rows"] == N, f"{where}: not 5x5")
            _well_formed(s["board"], where, flat[which[t["id"]]])
            _ok(s["board"]["signs"] == t["steps"][0]["board"]["signs"], f"{where}: signs change")
            # Pencil marks never drop a digit the square could still be.
            cands = _candidates(s["board"])
            for i, cell in enumerate(s["board"]["cells"]):
                if "pencil" in cell:
                    _ok(cands[i] <= _pencil_set(cell), f"{where}: pencil on {i} drops a possible digit")
        for k in range(1, len(t["steps"])):
            before, after = t["steps"][k - 1]["board"], t["steps"][k]["board"]
            for i in _new_digits(before, after):
                _ok(after["cells"][i].get("tone") == "sage", f"{t['id']} step {k}: new digit not sage")

    # Trick 1: the ends of a sign.
    b = ENDS_BASE
    col1, col2 = col_of(b, 1), col_of(b, 2)
    _ok(set(range(1, 6)) - _line_digits(b, col1) == {4, 5}, "ends: second column is not missing 4 and 5")
    _ok(set(range(1, 6)) - _line_digits(b, col2) == {1, 5}, "ends: third column is not missing 1 and 5")
    _ok([i for i in col1 if _digit(b["cells"][i]) is None] == [at(0, 1), at(3, 1)], "ends: second column's gaps")
    _ok([i for i in col2 if _digit(b["cells"][i]) is None] == [at(0, 2), at(3, 2)], "ends: third column's gaps")
    _ok(_greater_lesser(ENDS_SIGN) == (at(3, 2), at(3, 1)), "ends: the sign does not make the left square small")
    latin = _latin_candidates(b)
    _ok(latin[at(3, 1)] == {4, 5} and latin[at(3, 2)] == {1, 5}, "ends: the row and column alone do not give 4 5 and 1 5")
    _ok(_propagate({0: set(range(1, 6)), 1: set(range(1, 6))}, [{"a": 0, "b": 1, "aGreater": True}]) == {0: {2, 3, 4, 5}, 1: {1, 2, 3, 4}}, "ends: a sign alone does not cut 1 and 5")
    _ok(_candidates(b)[at(3, 1)] == {4} and _candidates(b)[at(3, 2)] == {5}, "ends: the sign does not leave 4 and 5")
    _ok(_washed(ENDS_1) == set(ENDS_GAPS) and _washed(ENDS_2) == {at(3, 1), at(3, 2)}, "ends: washes")
    _ok(_pencil_set(ENDS_2["cells"][at(3, 1)]) == {4} and _pencil_set(ENDS_2["cells"][at(3, 2)]) == {5}, "ends: step 1 pencil")
    _ok(_new_digits(ENDS_PRUNED, ENDS_3) == {at(3, 1): 4, at(3, 2): 5, at(0, 1): 5, at(0, 2): 1}, "ends: placements")

    # Trick 2: a chain bounds its squares; the column collapses it.
    b = CHAIN_BASE
    for s in CHAIN_SIGNS:
        _ok(s["a"] in CHAIN and s["b"] in CHAIN and _greater_lesser(s) == (s["b"], s["a"]), "chain: signs do not point the same way, left to right")
    alone = _signs_alone(b)
    _ok([alone[i] for i in CHAIN] == [{1, 2, 3}, {2, 3, 4}, {3, 4, 5}], "chain: the chain's own bounds differ")
    _ok([_pencil_set(CHAIN_2["cells"][i]) for i in CHAIN] == [{1, 2, 3}, {2, 3, 4}, {3, 4, 5}], "chain: step 1 pencil")
    _ok({_digit(b["cells"][i]) for i in CHAIN_COLUMN} == {4, 5} and all(i in col_of(b, 4) for i in CHAIN_COLUMN), "chain: the column's 4 and 5")
    full = _candidates(b)
    _ok([full[i] for i in CHAIN] == [{1}, {2}, {3}], "chain: the column does not collapse the chain to 1 2 3")
    _ok(alone[CHAIN[2]] - {4, 5} == {3}, "chain: the end is not forced to 3 by the column")
    _ok(_washed(CHAIN_1) == set(CHAIN) and _washed(CHAIN_2) == set(CHAIN), "chain: washes")
    _ok(_washed(CHAIN_3) == set(CHAIN) and _washed(CHAIN_3, "echo") == set(CHAIN_COLUMN), "chain: step 2 wash")
    _ok(_new_digits(CHAIN_BOUNDED, CHAIN_3) == {CHAIN[0]: 1, CHAIN[1]: 2, CHAIN[2]: 3}, "chain: placements")

    # Trick 3: a squeezed square.
    b = SQUEEZE_BASE
    above, right = at(2, 1), at(3, 2)
    gl = {_greater_lesser(s) for s in SQUEEZE_SIGNS}
    _ok(gl == {(SQUEEZED, above), (right, SQUEEZED)}, "squeeze: not larger than above and smaller than right")
    _ok(_signs_alone(b)[SQUEEZED] == {2, 3, 4}, "squeeze: the signs alone do not leave 2 3 4")
    row3 = row_of(b, 3)
    _ok(_line_digits(b, row3) == {2, 3}, "squeeze: the row does not hold 2 and 3")
    _ok(_latin_candidates(b)[SQUEEZED] == {1, 4, 5}, "squeeze: the row does not need 1, 4 and 5")
    _ok({1, 4, 5} & {2, 3, 4} == {4}, "squeeze: more than 4 fits")
    _ok(_candidates(b)[SQUEEZED] == {4}, "squeeze: only 4 does not fit")
    after_x = put(b, [(3, 1, {"value": "4"})])
    _ok(_candidates(after_x)[right] == {5}, "squeeze: the square to its right is not forced to 5")
    after_r = put(after_x, [(3, 2, {"value": "5"})])
    _ok(_latin_candidates(after_r)[at(3, 0)] == {1}, "squeeze: the first square is not left the 1")
    _ok(_washed(SQUEEZE_1) == {SQUEEZED} and _washed(SQUEEZE_1, "echo") == {above, right}, "squeeze: step 0 wash")
    _ok(_pencil_set(SQUEEZE_2["cells"][SQUEEZED]) == {2, 3, 4}, "squeeze: step 1 pencil")
    _ok(_new_digits(SQUEEZE_PENCILLED, SQUEEZE_3) == {SQUEEZED: 4, right: 5, at(3, 0): 1}, "squeeze: placements")
    _ok(_washed(SQUEEZE_3) == set(row3), "squeeze: step 2 wash")

    # Trick 4: last place left for the 5.
    b = LAST_BASE
    row = LAST_ROW
    gaps = [i for i in row if _digit(b["cells"][i]) is None]
    _ok(gaps == [at(2, 0), at(2, 1), at(2, 3)], "last: the row's gaps")
    _ok(set(range(1, 6)) - _line_digits(b, row) == {3, 4, 5}, "last: the row does not need 3, 4 and 5")
    _ok(_digit(b["cells"][at(0, 1)]) == 5 and at(0, 1) in col_of(b, 1), "last: the second square's column 5")
    _ok(_greater_lesser(LAST_SIGN) == (at(1, 3), at(2, 3)), "last: the fourth square is not the small side")
    _ok(_digit(b["cells"][at(1, 3)]) is None, "last: the sign's large side should be empty")
    full = _candidates(b)
    _ok([i for i in gaps if 5 in full[i]] == [at(2, 0)], "last: 5 does not have exactly one place")
    _ok(5 not in _latin_candidates(b)[at(2, 1)] and 5 in _latin_candidates(b)[at(2, 3)], "last: the reasons are mixed up")
    _ok(5 not in _signs_alone(b)[at(2, 3)], "last: the sign alone does not keep 5 out")
    _ok(full[at(2, 0)] == {3, 4, 5}, "last: 3 or 4 would not have fitted the first square")
    _ok({i for i, c in enumerate(LAST_2["cells"]) if c.get("mark") == "cross"} == set(LAST_CROSSED), "last: crosses")
    _ok(LAST_2["arrows"] == [{"from": at(0, 1), "to": at(2, 1)}], "last: arrow")
    _ok(_washed(LAST_1) == set(row) and _washed(LAST_2) == {at(2, 0)}, "last: washes")
    _ok(_new_digits(LAST_BASE, LAST_3) == {at(2, 0): 5}, "last: placement")

    # Trick 5: pencil, then prune.
    b = PRUNE_BASE
    row = PRUNE_ROW
    _ok(_line_digits(b, row) == {3}, "prune: the row should hold only its 3")
    latin = _latin_candidates(b)
    _ok(all(latin[i] == {1, 2, 4, 5} for i in PRUNE_GAPS), "prune: the row alone does not allow 1 2 4 5")
    _ok(all(_pencil_set(PRUNE_1["cells"][i]) == {1, 2, 4, 5} for i in PRUNE_GAPS), "prune: step 0 pencil")
    three = at(4, 2)
    _ok(_greater_lesser(PRUNE_SIGNS[1]) == (three, at(4, 1)) and _greater_lesser(PRUNE_SIGNS[0]) == (at(4, 1), at(4, 0)), "prune: left-hand signs")
    step1 = _propagate(latin, PRUNE_SIGNS[1:2])
    _ok(step1[at(4, 1)] == {1, 2}, "prune: the square left of the 3 is not 1 or 2")
    step2 = _propagate(step1, PRUNE_SIGNS[0:1])
    _ok(step2[at(4, 0)] == {1}, "prune: the square before it is not only 1")
    _ok(_pencil_set(PRUNE_2["cells"][at(4, 0)]) == {1} and _pencil_set(PRUNE_2["cells"][at(4, 1)]) == {1, 2}, "prune: step 1 pencil")
    _ok(_washed(PRUNE_2) == {at(4, 0), at(4, 1)}, "prune: step 1 wash")
    after1 = put(b, [(4, 0, {"value": "1"})])
    _ok(_candidates(after1)[at(4, 1)] == {2}, "prune: the next square is not 2 once the 1 is in")
    after2 = put(after1, [(4, 1, {"value": "2"})])
    right_pair = _latin_candidates(after2)
    _ok(right_pair[at(4, 3)] == {4, 5} and right_pair[at(4, 4)] == {4, 5}, "prune: the right-hand pair is not 4 and 5")
    _ok(_greater_lesser(PRUNE_SIGNS[2]) == (at(4, 3), at(4, 4)), "prune: the right-hand sign's large side")
    _ok(_candidates(after2)[at(4, 3)] == {5}, "prune: the sign does not put 5 on its large side")
    _ok(_new_digits(PRUNE_PRUNED, PRUNE_3) == {at(4, 0): 1, at(4, 1): 2, at(4, 3): 5, at(4, 4): 4}, "prune: placements")


def check():
    _check_walkthrough()
    _check_tricks()
