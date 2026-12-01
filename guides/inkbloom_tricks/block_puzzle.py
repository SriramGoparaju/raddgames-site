"""Block Puzzle: website captions for the app's lesson, and the tricks.

The tricks use one Medium board, 6x6, cut into eight pieces of four or five squares
(Medium's range is four to six: packages/engines/src/blockpuzzle/types.ts):

    A A A A A B      A  bar of five, lying flat        E  the U (open to the right)
    C C D D D B      B  bar of four, standing upright  F  the F-shaped piece
    C E E D F B      C  the L of four                  G  the long L (raised square on the left)
    C E F F F B      D  the T                          H  the 2 x 2 square
    G E E F H H
    G G G G H H

Pieces never rotate or flip in Inkbloom, so a piece covers exactly its card's outline,
shifted. On a board, a placed square is {"fill", "piece"}: mist (pale sage) for pieces that were already
down, sage for the piece(s) placed in that picture. check() rebuilds every board from piece
placements, so every filled square belongs to exactly one tray piece at its real outline,
and proves each caption's claim (pockets, counts, the only spot a piece fits) by search.
"""

import json
import os

from guides.lesson import cell_index, empty_board, board_from_art, put, merge, wash, with_, row_of, col_of, box_of, step

LESSON = "blockpuzzle"

N = 6
at = cell_index(N)
CUT = [
    "AAAAAB",
    "CCDDDB",
    "CEEDFB",
    "CEFFFB",
    "GEEFHH",
    "GGGGHH",
]


def _normalise(cells):
    r0 = min(r for r, c in cells)
    c0 = min(c for r, c in cells)
    return sorted((r - r0, c - c0) for r, c in cells)


def _cut():
    squares = {}
    for r, line in enumerate(CUT):
        for c, ch in enumerate(line):
            squares.setdefault(ch, []).append((r, c))
    shapes = {k: _normalise(v) for k, v in squares.items()}
    homes = {k: (min(r for r, c in v), min(c for r, c in v)) for k, v in squares.items()}
    return shapes, homes


SHAPES, HOME = _cut()
# The tray, in the order the cards are shown (shuffled, as the app shuffles it)
TRAY_ORDER = ["E", "A", "H", "D", "B", "F", "C", "G"]
PIECE_ID = {k: i for i, k in enumerate(TRAY_ORDER)}
SIZE = {k: len(v) for k, v in SHAPES.items()}


def footprint(piece, anchor):
    """Board squares a piece covers with its card's top-left at anchor, or None if it overhangs."""
    out = []
    for dr, dc in SHAPES[piece]:
        r, c = anchor[0] + dr, anchor[1] + dc
        if not (0 <= r < N and 0 <= c < N):
            return None
        out.append(r * N + c)
    return out


def tray(placed):
    out = []
    for k in TRAY_ORDER:
        sh = SHAPES[k]
        card = {"rows": max(r for r, c in sh) + 1, "cols": max(c for r, c in sh) + 1, "cells": [[r, c] for r, c in sh]}
        if k in placed:
            card["placed"] = True
        out.append(card)
    return out


def board(old=None, new=None, washes=()):
    """old/new: {piece: anchor} for pieces already down (mist, a pale sage) and placed in this picture (sage).
    washes: [(squares, tone)] on bare squares."""
    old, new = old or {}, new or {}
    b = empty_board(N, N)
    for group, fill in ((old, "mist"), (new, "sage")):
        for k, anchor in group.items():
            squares = footprint(k, anchor)
            assert squares is not None, f"{k} overhangs at {anchor}"
            for i in squares:
                assert not b["cells"][i], f"{k} overlaps at square {i}"
                b["cells"][i] = {"fill": fill, "piece": PIECE_ID[k]}
    for squares, tone in washes:
        for i in squares:
            b["cells"][i] = {**b["cells"][i], "wash": tone}
    b["tray"] = tray(set(old) | set(new))
    return b


def homes(*pieces):
    return {k: HOME[k] for k in pieces}


ALL = "ABCDEFGH"

# ---------------------------------------------------------------------------
# The states the tricks are drawn from
# ---------------------------------------------------------------------------

# big and awkward first: the neat pieces went down first, with the T one row low
NEAT_FIRST = {**homes("A", "B", "C", "G", "H"), "D": (2, 1)}
# never leave a pocket: the U placed one row low
U_LOW = (3, 1)
# undo: everything down but the F, with the T two rows low
T_LOW = (3, 2)
# see the shape: the long L's mirror image, among the last nine bare squares
MIRROR_L = [at(4, 5), at(5, 2), at(5, 3), at(5, 4), at(5, 5)]
CORNERS = [at(0, 0), at(0, N - 1), at(N - 1, 0), at(N - 1, N - 1)]


def _bare(b):
    return [i for i, c in enumerate(b["cells"]) if "fill" not in c]


_big_1 = board(old=NEAT_FIRST)
_big_1 = board(old=NEAT_FIRST, washes=[(_bare(_big_1), "violation")])
_big_2 = board(new=homes("E", "F"))
_big_3 = board(old=homes("E", "F"), new=homes("A", "B", "C", "D", "G", "H"))

_edge_1 = board(washes=[(CORNERS, "selection")])
_edge_2 = board(washes=[(footprint("A", HOME["A"]), "drop")])
_edge_3 = board(old=homes("A"), new=homes("B"))

_pocket_1 = board(old=homes("A", "B", "C"), new={"E": U_LOW}, washes=[([at(4, 0), at(5, 0)], "violation")])
_pocket_2 = board(old=homes("A", "B", "C"), washes=[(footprint("E", HOME["E"]), "drop")])
_pocket_3 = board(old=homes("A", "B", "C"), new=homes("E"))

_shape_1 = board(old=homes("A", "B", "C", "D", "E", "F"), washes=[(MIRROR_L, "violation")])
_shape_2 = board(old=homes("A", "B", "C", "D", "E", "F"), washes=[(footprint("G", HOME["G"]), "drop")])
_shape_3 = board(old=homes("A", "B", "C", "D", "E", "F"), new=homes("G", "H"))

_undo_1 = board(old={**homes("A", "B", "C", "E", "G", "H"), "D": T_LOW})
_undo_1 = board(old={**homes("A", "B", "C", "E", "G", "H"), "D": T_LOW}, washes=[(_bare(_undo_1), "violation")])
_undo_2 = board(old=homes("A", "B", "C", "E", "G", "H"))
_undo_2 = board(old=homes("A", "B", "C", "E", "G", "H"), washes=[(_bare(_undo_2), "selection")])
_undo_3 = board(old=homes("A", "B", "C", "E", "G", "H"), new=homes("D", "F"))

# ---------------------------------------------------------------------------
# The walkthrough: the app's lesson, told for the web
# ---------------------------------------------------------------------------

WALKTHROUGH = {
    "heading": "Solve one with us",
    "intro": "This is the puzzle Inkbloom's own lesson uses: Easy's 4 × 4 board and four pieces. Follow it one picture at a time.",
    "steps": [
        {
            "title": "Sixteen squares, four pieces",
            "caption": "Four pieces wait in the tray: an L of four, a 2 × 2 square, a corner of three and a long L of five. Together they make 16 squares, exactly the board, so every piece is used and no square stays bare.",
            "alt": "An empty 4 by 4 board with four pieces in the tray below it.",
        },
        {
            "title": "The wash shows the landing",
            "caption": "Drag the square toward the top-right corner. Before you let go, a wash shows the four squares it will cover. Pieces never rotate, so the shape on the board is always the shape on the card.",
            "alt": "The top-right 2 by 2 corner of the board is washed green where the square will land.",
        },
        {
            "title": "Placed",
            "caption": "Let go and it's down, filling the corner. Its card in the tray dims, so the bright cards are what's left: 12 bare squares for 12 squares of pieces.",
            "alt": "The square fills the top-right corner and its card in the tray is dimmed.",
        },
        {
            "title": "The L down the left",
            "caption": "The L takes the top-left corner and runs down the left edge. Eight bare squares remain, the corner's 3 and the long L's 5. A piece in the wrong place can be dragged elsewhere, or tapped to send it back.",
            "alt": "The L covers the top-left corner, the square beside it and two squares below it. The square sits in the top-right corner.",
        },
        {
            "title": "No square bare",
            "caption": "The long L lines the bottom edge, its raised end under the square, and the corner fills the gap above it. Nothing is bare: solved. Inkbloom accepts any arrangement that fills the board; this small one happens to have only one.",
            "alt": "The whole board is filled by the four pieces, and every card in the tray is dimmed.",
        },
    ],
}

# ---------------------------------------------------------------------------
# The tricks
# ---------------------------------------------------------------------------

TRICKS = [
    {
        "id": "big-first",
        "heading": "Trick: big and awkward first",
        "intro": "Place the largest and oddest-shaped pieces while there is still room for them.",
        "steps": [
            {
                "title": "Neat pieces first goes wrong",
                "caption": "Here the neat pieces went down first. Ten squares are left for the U and the F, five each, so the count is right. But neither piece fits anywhere: there's no spot left with either outline.",
                "alt": "A 6 by 6 board with six pieces placed and ten bare squares marked in red. The U and the F wait in the tray.",
                "board": _big_1,
            },
            {
                "title": "Awkward pieces first",
                "caption": "Start again with the awkward pair, while the board is still open: the U, and the F with its left arm tucked into the U's open side.",
                "alt": "An otherwise empty board with the U and the F placed together near the middle.",
                "board": _big_2,
            },
            {
                "title": "The neat ones fill in",
                "caption": "Now the neat pieces only have to fill in around them: the bars along the top and right, the L, the T, the long L and the 2 × 2 square in the gaps. No square is bare.",
                "alt": "The full board: the U and the F in the middle, the other six pieces around them.",
                "board": _big_3,
            },
        ],
    },
    {
        "id": "edges",
        "heading": "Trick: corners and edges early",
        "intro": "Corners are the hardest squares to reach later, and long straight pieces belong along a side.",
        "steps": [
            {
                "title": "Corners are tight",
                "caption": "A piece can only reach a corner if its own outline has a square in that corner, and then in just one position. The T can't reach either bottom corner, and the F only the top right.",
                "alt": "An empty 6 by 6 board with its four corner squares highlighted.",
                "board": _edge_1,
            },
            {
                "title": "Long pieces along a side",
                "caption": "Long straight pieces belong along a side. Laid across the top, the bar of five covers a corner and four edge squares in one go, squares that get harder to reach as the board fills.",
                "alt": "The top row's first five squares washed green where the bar of five will land.",
                "board": _edge_2,
            },
            {
                "title": "And down the side",
                "caption": "The bar of four stands upright on its card, and pieces never rotate, so it goes down the right side and takes the top-right corner. Two corners filled, and the bare squares are still one open area.",
                "alt": "The bar of five across the top and the bar of four down the right edge.",
                "board": _edge_3,
            },
        ],
    },
    {
        "id": "no-pockets",
        "heading": "Trick: never leave a small pocket",
        "intro": "A gap smaller than your smallest piece can never be filled, so close it up before it forms.",
        "steps": [
            {
                "title": "A pocket",
                "caption": "The U fits here, but it has shut off two squares in the bottom-left corner. The smallest piece still in the tray has four squares, so that pocket can never be filled.",
                "alt": "Four pieces placed. The U sits low on the left, and two bare squares below the L are marked in red.",
                "board": _pocket_1,
            },
            {
                "title": "Drag it up",
                "caption": "Drag the U up one row instead. The wash shows where it will land: snug against the L, with the corner left open for a bigger piece.",
                "alt": "The U lifted off the board, and its landing spot one row higher washed green.",
                "board": _pocket_2,
            },
            {
                "title": "One open area",
                "caption": "Placed, and the bare squares make one open area again: 18 squares for the T, the F, the long L and the 2 × 2 square. Check for pockets after every piece.",
                "alt": "The U placed against the L, leaving one connected bare area.",
                "board": _pocket_3,
            },
        ],
    },
    {
        "id": "exact-outline",
        "heading": "Trick: see the shape as it is",
        "intro": "Pieces never rotate or flip, so match each piece to a spot with exactly its outline.",
        "steps": [
            {
                "title": "It looks like a fit",
                "caption": "Two pieces left: the long L and the 2 × 2 square. These five squares look like a home for the L, but they're its mirror image: on the card the raised square is at the left end, not the right.",
                "alt": "Nine bare squares along the bottom. Five of them, an L with its raised square on the right, are marked in red.",
                "board": _shape_1,
            },
            {
                "title": "Match the card",
                "caption": "Pieces never rotate or flip, so look for the card's exact outline: four in a row with the raised square above the left end. Only the bottom-left corner has it.",
                "alt": "The long L's landing spot in the bottom-left corner washed green.",
                "board": _shape_2,
            },
            {
                "title": "Both in",
                "caption": "Down it goes, and the four squares left make a 2 × 2 block, the square's exact outline. Board full.",
                "alt": "The long L in the bottom-left corner and the square in the bottom-right corner. The board is full.",
                "board": _shape_3,
            },
        ],
    },
    {
        "id": "undo",
        "heading": "Trick: undo, don't force",
        "intro": "If the last pieces won't go, take one back rather than pushing on.",
        "steps": [
            {
                "title": "Stuck at the end",
                "caption": "One piece left, the F, and five bare squares: the count is right. But the gap isn't the F's outline, so the F can never go in. Something placed earlier is in the wrong spot.",
                "alt": "Seven pieces placed, the T low in the middle. Five bare squares near the top are marked in red, and the F waits in the tray.",
                "board": _undo_1,
            },
            {
                "title": "Take one back",
                "caption": "Don't force it: take a piece back. Tap the T to send it to the tray, and the gap opens to nine squares, room for the T and the F together.",
                "alt": "The T back in the tray, and nine bare squares in the middle of the board highlighted.",
                "board": _undo_2,
            },
            {
                "title": "Both fit now",
                "caption": "The T goes up under the top bar instead, and the five squares left are exactly the F's outline. Board full, with one piece moved and nothing forced.",
                "alt": "The T placed under the top bar and the F in the middle. The board is full.",
                "board": _undo_3,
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


def _shape_of_card(card):
    return sorted((r, c) for r, c in card["cells"])


def _anchors_of(shape, squares, n):
    """Every anchor where a shape (no rotation) covers exactly these squares."""
    target = sorted(squares)
    out = []
    for r in range(n):
        for c in range(n):
            f = []
            for dr, dc in shape:
                rr, cc = r + dr, c + dc
                if not (0 <= rr < n and 0 <= cc < n):
                    f = None
                    break
                f.append(rr * n + cc)
            if f is not None and sorted(f) == target:
                out.append((r, c))
    return out


def _fits(shape, bare, n):
    """Every anchor where a shape (no rotation) lands only on bare squares."""
    out = []
    for r in range(n):
        for c in range(n):
            f = []
            for dr, dc in shape:
                rr, cc = r + dr, c + dc
                if not (0 <= rr < n and 0 <= cc < n) or (rr * n + cc) not in bare:
                    f = None
                    break
                f.append(rr * n + cc)
            if f is not None:
                out.append(((r, c), f))
    return out


def _tilings(bare, shapes, n, limit=10):
    """Every way to cover exactly the bare squares with these shapes, each used once, no rotation."""
    bare = frozenset(bare)
    if sum(len(s) for s in shapes.values()) != len(bare):
        return []
    found = []

    def go(free, left, acc):
        if len(found) >= limit:
            return
        if not free:
            found.append(dict(acc))
            return
        first = min(free)
        fr, fc = divmod(first, n)
        for k in sorted(left):
            for dr, dc in shapes[k]:
                anchor = (fr - dr, fc - dc)
                f = []
                for er, ec in shapes[k]:
                    rr, cc = anchor[0] + er, anchor[1] + ec
                    if not (0 <= rr < n and 0 <= cc < n) or (rr * n + cc) not in free:
                        f = None
                        break
                    f.append(rr * n + cc)
                if f is not None:
                    acc[k] = anchor
                    go(free - set(f), left - {k}, acc)
                    del acc[k]

    go(bare, frozenset(shapes), {})
    return found


def _components(squares, n):
    squares = set(squares)
    out = []
    while squares:
        s = squares.pop()
        comp, stack = {s}, [s]
        while stack:
            r, c = divmod(stack.pop(), n)
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                rr, cc = r + dr, c + dc
                i = rr * n + cc
                if 0 <= rr < n and 0 <= cc < n and i in squares:
                    squares.discard(i)
                    comp.add(i)
                    stack.append(i)
        out.append(comp)
    return sorted(out, key=len)


def _read(b, cards, n):
    """What a board shows, as the game would hold it: for each piece id, the squares it covers.
    Asserts each placed piece covers exactly its card's outline somewhere (no rotation), and
    that a card is dimmed exactly when its piece is on the board."""
    pieces = {}
    for i, cell in enumerate(b["cells"]):
        if "fill" in cell:
            assert "piece" in cell, f"filled square {i} has no piece id"
            assert cell["fill"] in ("mist", "sage"), f"square {i}: fill {cell['fill']}"
            pieces.setdefault(cell["piece"], []).append(i)
        else:
            assert "piece" not in cell, f"bare square {i} carries a piece id"
    for pid, squares in pieces.items():
        assert 0 <= pid < len(cards), f"piece id {pid} is not in the tray"
        anchors = _anchors_of(_shape_of_card(cards[pid]), squares, n)
        assert len(anchors) == 1, f"piece {pid} on the board is not its card's outline: {squares}"
        fills = {b["cells"][i]["fill"] for i in squares}
        assert len(fills) == 1, f"piece {pid} is drawn in two colours"
        assert cards[pid].get("placed", False), f"piece {pid} is on the board but its card is not dimmed"
    for pid, card in enumerate(cards):
        if card.get("placed"):
            assert pid in pieces, f"card {pid} is dimmed but its piece is not on the board"
    return pieces


def _check_board(b, where, n):
    assert len(b["cells"]) == b["rows"] * b["cols"] == n * n, f"{where}: {len(b['cells'])} cells for {b['rows']}x{b['cols']}"
    for i, cell in enumerate(b["cells"]):
        if "wash" in cell:
            assert cell["wash"] in ("selection", "echo", "violation", "drop"), f"{where}: wash at {i}"
            assert "fill" not in cell, f"{where}: a wash on filled square {i}"
    cards = b["tray"]
    for card in cards:
        cells = [tuple(x) for x in card["cells"]]
        assert _normalise(cells) == sorted(cells), f"{where}: a card's cells are not normalised"
        assert card["rows"] == max(r for r, c in cells) + 1 and card["cols"] == max(c for r, c in cells) + 1
    return _read(b, cards, n)


def _bare_of(b):
    return {i for i, c in enumerate(b["cells"]) if "fill" not in c}


def _washed(b, tone=None):
    return sorted(i for i, c in enumerate(b["cells"]) if c.get("wash") and (tone is None or c["wash"] == tone))


def check_walkthrough():
    lesson = _lesson()
    steps = lesson["steps"]
    assert len(WALKTHROUGH["steps"]) == len(steps), f"{len(WALKTHROUGH['steps'])} captions for {len(steps)} lesson steps"
    for k, s in enumerate(WALKTHROUGH["steps"]):
        assert s["caption"] and s["alt"] and s["title"], f"walkthrough step {k} is missing text"
    boards = [s["board"] for s in steps]
    n = 4
    for k, b in enumerate(boards):
        assert len(b["cells"]) == b["rows"] * b["cols"] == 16, f"walkthrough {k}"
    cards = boards[0]["tray"]
    shapes = {i: _shape_of_card(c) for i, c in enumerate(cards)}
    L, SQUARE, CORNER, LONG = 0, 1, 2, 3
    assert [len(s) for s in shapes.values()] == [4, 4, 3, 5] and sum(len(s) for s in shapes.values()) == 16
    assert shapes[SQUARE] == [(0, 0), (0, 1), (1, 0), (1, 1)]
    assert shapes[CORNER] == [(0, 0), (1, 0), (1, 1)]
    assert shapes[LONG] == [(0, 3), (1, 0), (1, 1), (1, 2), (1, 3)]  # a long L: raised end on the right
    assert shapes[L] == [(0, 0), (0, 1), (1, 0), (2, 0)]
    la = cell_index(4)

    def filled(b):
        return {i for i, c in enumerate(b["cells"]) if c.get("fill")}

    def dimmed(b):
        return {i for i, c in enumerate(b["tray"]) if c.get("placed")}

    # 0: empty board, nothing placed
    assert not filled(boards[0]) and not dimmed(boards[0])
    # 1: the drop wash is the square's footprint in the top-right corner
    drop = sorted(i for i, c in enumerate(boards[1]["cells"]) if c.get("wash") == "drop")
    assert drop == sorted([la(0, 2), la(0, 3), la(1, 2), la(1, 3)])
    assert _anchors_of(shapes[SQUARE], drop, n) == [(0, 2)] and la(0, 3) in drop
    # 2: placed, its card dimmed; 12 bare squares for 4 + 3 + 5
    assert filled(boards[2]) == set(drop) and dimmed(boards[2]) == {SQUARE}
    assert 16 - len(filled(boards[2])) == 12 == 4 + 3 + 5
    # 3: the L in the top-left corner and down the left edge; 8 bare for 3 + 5
    ell = filled(boards[3]) - filled(boards[2])
    assert _anchors_of(shapes[L], ell, n) == [(0, 0)] and dimmed(boards[3]) == {SQUARE, L}
    assert {la(0, 0), la(1, 0), la(2, 0)} <= ell
    assert 16 - len(filled(boards[3])) == 8 == 3 + 5
    # 4: the long L on the bottom edge with its raised end under the square; the corner above it
    rest = set(range(16)) - filled(boards[3])
    tilings = _tilings(rest, {CORNER: shapes[CORNER], LONG: shapes[LONG]}, n)
    assert tilings == [{CORNER: (1, 1), LONG: (2, 0)}], tilings
    long_sq = [la(2 + r, c) for r, c in shapes[LONG]]
    assert {la(3, c) for c in range(4)} <= set(long_sq) and la(2, 3) in long_sq and la(1, 3) in drop
    assert filled(boards[4]) == set(range(16)) and dimmed(boards[4]) == {0, 1, 2, 3}
    # "this small one happens to have only one" arrangement
    assert len(_tilings(set(range(16)), shapes, n)) == 1


def check_tricks():
    assert 3 <= len(TRICKS) <= 5
    assert len({t["id"] for t in TRICKS}) == len(TRICKS)
    for t in TRICKS:
        assert t["heading"].startswith("Trick: ") and t["intro"], t["id"]
        assert 2 <= len(t["steps"]) <= 4, f"{t['id']} has {len(t['steps'])} steps"
        for k, s in enumerate(t["steps"]):
            assert s["title"] and s["caption"] and s["alt"], f"{t['id']} step {k} is missing text"
            assert len(s["caption"].split()) <= 50, f"{t['id']} step {k}: {len(s['caption'].split())} words"
            assert "—" not in s["caption"], f"{t['id']} step {k}: em dash"

    # the cut: eight Medium-sized pieces that tile the board, in exactly one way
    assert sorted(SIZE.values()) == [4, 4, 4, 4, 5, 5, 5, 5] and sum(SIZE.values()) == N * N
    assert 6 <= len(SHAPES) <= 9 and all(4 <= s <= 6 for s in SIZE.values())
    everything = set(range(N * N))
    assert _tilings(everything, SHAPES, N) == [HOME]
    min_piece = min(SIZE.values())

    by = {t["id"]: [s["board"] for s in t["steps"]] for t in TRICKS}
    for tid, boards in by.items():
        for k, b in enumerate(boards):
            _check_board(b, f"{tid} {k}", N)

    def on_board(b):
        """{letter: anchor} read back off the board."""
        out = {}
        for pid, squares in _read(b, b["tray"], N).items():
            k = TRAY_ORDER[pid]
            (anchor,) = _anchors_of(SHAPES[k], squares, N)
            out[k] = anchor
        return out

    def left_in_tray(b):
        return {TRAY_ORDER[i] for i, c in enumerate(b["tray"]) if not c.get("placed")}

    def new_pieces(b):
        return {TRAY_ORDER[c["piece"]] for c in b["cells"] if c.get("fill") == "sage"}

    def solvable(b):
        bare = _bare_of(b)
        return bool(_tilings(bare, {k: SHAPES[k] for k in left_in_tray(b)}, N, limit=1))

    # --- big and awkward first --------------------------------------------------------
    b = by["big-first"]
    assert left_in_tray(b[0]) == {"E", "F"} and on_board(b[0]) == NEAT_FIRST
    bare = _bare_of(b[0])
    assert len(bare) == 10 == SIZE["E"] + SIZE["F"]
    assert _fits(SHAPES["E"], bare, N) == [] and _fits(SHAPES["F"], bare, N) == []
    assert _washed(b[0], "violation") == sorted(bare) == _washed(b[0])
    assert on_board(b[1]) == homes("E", "F") and new_pieces(b[1]) == {"E", "F"}
    # the F's left arm sits in the U's open side: the square has U on three sides
    e_sq, f_sq = set(footprint("E", HOME["E"])), set(footprint("F", HOME["F"]))
    arm = min(f_sq, key=lambda i: i % N)
    assert arm == at(3, 2) and {at(2, 2), at(4, 2), at(3, 1)} <= e_sq
    assert solvable(b[1])
    assert on_board(b[2]) == HOME and not _bare_of(b[2]) and new_pieces(b[2]) == set("ABCDGH")
    assert HOME["A"] == (0, 0) and HOME["B"] == (0, 5)

    # --- corners and edges early ---------------------------------------------------------
    b = by["edges"]
    assert on_board(b[0]) == {} and _washed(b[0]) == sorted(CORNERS)

    def corner_reach(k, corner):
        return [a for a, f in _fits(SHAPES[k], everything, N) if corner in f]

    for k in ALL:
        for corner in CORNERS:
            assert len(corner_reach(k, corner)) <= 1, f"{k} reaches corner {corner} in more than one way"
    bl, br, tr = at(N - 1, 0), at(N - 1, N - 1), at(0, N - 1)
    assert not corner_reach("D", bl) and not corner_reach("D", br)
    assert [c for c in CORNERS if corner_reach("F", c)] == [tr]
    drop = _washed(b[1], "drop")
    assert drop == sorted(footprint("A", (0, 0))) and _washed(b[1]) == drop
    assert at(0, 0) in drop and all(i < N for i in drop) and len(drop) == 5
    assert SHAPES["A"] == [(0, c) for c in range(5)] and SHAPES["B"] == [(r, 0) for r in range(4)]
    assert on_board(b[2]) == homes("A", "B") and new_pieces(b[2]) == {"B"}
    assert tr in footprint("B", HOME["B"]) and all(i % N == N - 1 for i in footprint("B", HOME["B"]))
    assert len(_components(_bare_of(b[2]), N)) == 1 and solvable(b[2])

    # --- never leave a small pocket ------------------------------------------------------
    b = by["no-pockets"]
    assert on_board(b[0]) == {**homes("A", "B", "C"), "E": U_LOW} and new_pieces(b[0]) == {"E"}
    comps = _components(_bare_of(b[0]), N)
    assert len(comps) == 2 and comps[0] == {at(4, 0), at(5, 0)}
    assert len(comps[0]) < min(SIZE[k] for k in left_in_tray(b[0])) == 4
    assert _washed(b[0], "violation") == sorted(comps[0]) == _washed(b[0])
    assert left_in_tray(b[1]) == {"D", "E", "F", "G", "H"} and on_board(b[1]) == homes("A", "B", "C")
    drop = _washed(b[1], "drop")
    assert drop == sorted(footprint("E", HOME["E"])) and HOME["E"][0] == U_LOW[0] - 1 and HOME["E"][1] == U_LOW[1]
    assert set(drop) <= _bare_of(b[1])
    c_sq = set(footprint("C", HOME["C"]))
    assert any(abs(i - j) in (1, N) for i in drop for j in c_sq)  # against the L
    assert at(5, 0) not in drop and at(4, 0) not in drop
    assert on_board(b[2]) == homes("A", "B", "C", "E")
    comps = _components(_bare_of(b[2]), N)
    assert len(comps) == 1 and len(comps[0]) == 18 == sum(SIZE[k] for k in "DFGH")
    assert left_in_tray(b[2]) == set("DFGH") and solvable(b[2])

    # --- see the shape as it is ----------------------------------------------------------
    b = by["exact-outline"]
    assert left_in_tray(b[0]) == {"G", "H"} and on_board(b[0]) == homes("A", "B", "C", "D", "E", "F")
    bare = _bare_of(b[0])
    assert len(bare) == 9 == SIZE["G"] + SIZE["H"] and set(MIRROR_L) <= bare
    mirror = sorted((r, max(c for _, c in SHAPES["G"]) - c) for r, c in SHAPES["G"])
    cells = sorted(divmod(i, N) for i in MIRROR_L)
    assert _normalise(cells) == mirror != SHAPES["G"]
    assert SHAPES["G"][0] == (0, 0) and all(r == 1 for r, c in SHAPES["G"][1:])  # raised square over the left end
    assert _anchors_of(SHAPES["G"], MIRROR_L, N) == []
    assert _washed(b[0], "violation") == sorted(MIRROR_L) == _washed(b[0])
    assert [a for a, f in _fits(SHAPES["G"], bare, N)] == [(4, 0)]
    assert _washed(b[1], "drop") == sorted(footprint("G", (4, 0))) == _washed(b[1])
    left = bare - set(footprint("G", (4, 0)))
    assert _anchors_of(SHAPES["H"], left, N) == [HOME["H"]]
    assert on_board(b[2]) == HOME and not _bare_of(b[2]) and new_pieces(b[2]) == {"G", "H"}

    # --- undo, don't force ----------------------------------------------------------------
    b = by["undo"]
    assert left_in_tray(b[0]) == {"F"} and on_board(b[0])["D"] == T_LOW
    bare = _bare_of(b[0])
    assert len(bare) == SIZE["F"] == 5
    assert _fits(SHAPES["F"], bare, N) == [] and not _anchors_of(SHAPES["F"], bare, N)
    assert _washed(b[0], "violation") == sorted(bare) == _washed(b[0])
    assert left_in_tray(b[1]) == {"D", "F"} and "D" not in on_board(b[1])
    bare = _bare_of(b[1])
    assert len(bare) == 9 == SIZE["D"] + SIZE["F"] and _washed(b[1]) == sorted(bare)
    assert _tilings(bare, {"D": SHAPES["D"], "F": SHAPES["F"]}, N) == [homes("D", "F")]
    assert HOME["D"][0] == 1 and all(at(0, c) in footprint("A", HOME["A"]) for c in range(2, 5))  # under the top bar
    assert on_board(b[2]) == HOME and not _bare_of(b[2]) and new_pieces(b[2]) == {"D", "F"}
    for k in ALL:
        assert min_piece <= SIZE[k]


def check():
    check_walkthrough()
    check_tricks()
