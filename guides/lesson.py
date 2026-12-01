"""Board helpers for Inkbloom guide pictures.

A Python copy of the authoring helpers in the Inkbloom app's
`apps/mobile/src/features/howto/lesson.ts`. A board is a plain dict in the
same shape as the app's `LessonBoard` (camelCase keys, as in lessons.json),
so the app's own lessons and the website's extra examples go through one
renderer (`guides/lessonboard.py`).

Board keys (all optional except rows, cols, cells):
  rows, cols            size
  cells                 row-major list of cell dicts, rows*cols of them
  rowClues, colClues    Nonogram clues: list of lists of ints
  clueFocus             [{"axis": "row"|"col", "index": i}]  clues drawn in sage
  boxes                 {"rows": r, "cols": c}  Sudoku's thick box lines
  cages                 [{"cells": [i, ...], "sum": n}]  Killer Sudoku cages
  signs                 [{"a": i, "b": j, "aGreater": bool}]  Futoshiki, adjacent cells
  strikes               [{"from": i, "to": j}]  Word Search found-word capsules
  paths                 [{"pair": p, "cells": [i, ...]}]  Pipes, through adjacent cells
  tray                  [{"rows", "cols", "cells": [[r, c], ...], "placed": bool}]  Block Puzzle
  chips                 [{"label": str, "done": bool}]  Word Search word list
  arrows                [{"from": i, "to": j}]  website-only: a pointer from one cell to another
  note                  website-only: a short label drawn under the board

Cell keys (all optional):
  value                 digit, letter, operator or count
  symbol                "sun" | "moon"
  tone                  "ink" | "muted" | "sage" | "clay" | "gold" | "indigo"   (lettering colour)
  fill                  "ink" | "sage" | "clay" | "gold" | "indigo"            (solid square)
                        | "mist" (website-only: pale sage, a piece placed in an earlier step)
  wash                  "selection" | "echo" | "violation" | "drop"            (highlight under the content)
  pencil                small candidates, e.g. "1 4"
  mark                  "cross" | "flag"
  kind                  "block" (Kakuro wall) | "clue" (Kakuro sum, with across/down)
                        | "covered" (unopened Minesweeper square) | "bare" (no square: Cross Math gaps/operators)
  across, down          Kakuro clue sums
  marker                Pipes marker: the pair index (0 sage ●, 1 indigo ▲, 2 clay ■, 3 gold ◆, 4 teal ★, 5 plum ▼)
  ghost                 website-only: True for a trial entry ("try a sun here"), drawn faint in a dashed outline
  piece                 website-only: which placed piece covers this square (any int); neighbouring squares of
                        different pieces get a seam, so Block Puzzle pieces read as separate shapes
"""

import copy


def cell_index(cols):
    return lambda row, col: row * cols + col


def empty_board(rows, cols, cell=None):
    cell = cell or {}
    return {"rows": rows, "cols": cols, "cells": [dict(cell) for _ in range(rows * cols)]}


def board_from_art(art, read):
    """One string per row, one character per cell; read(char, row, col) -> cell dict."""
    rows, cols = len(art), len(art[0]) if art else 0
    cells = []
    for r, line in enumerate(art):
        if len(line) != cols:
            raise ValueError(f"row {r} is {len(line)} wide, not {cols}")
        for c, ch in enumerate(line):
            cells.append(read(ch, r, c))
    return {"rows": rows, "cols": cols, "cells": cells}


def put(board, changes):
    """The same board with some squares replaced: changes = [(row, col, cell), ...]."""
    b = copy.deepcopy(board)
    for r, c, cell in changes:
        i = r * b["cols"] + c
        if not 0 <= i < len(b["cells"]):
            raise IndexError(f"no cell at {r},{c}")
        b["cells"][i] = dict(cell)
    return b


def merge(board, indices, cell):
    """The same board with each named square merged with `cell`."""
    b = copy.deepcopy(board)
    for i in indices:
        b["cells"][i] = {**b["cells"][i], **cell}
    return b


def wash(board, indices, tone="selection"):
    """Every square unwashed, then these washed: the step's focus moves with its caption."""
    b = copy.deepcopy(board)
    for cell in b["cells"]:
        cell.pop("wash", None)
    for i in indices:
        b["cells"][i]["wash"] = tone
    return b


def with_(board, **extra):
    """The same board with extra top-level keys (cages, signs, paths, chips, clueFocus, ...)."""
    b = copy.deepcopy(board)
    b.update(copy.deepcopy(extra))
    return b


def row_of(board, row):
    return [row * board["cols"] + c for c in range(board["cols"])]


def col_of(board, col):
    return [r * board["cols"] + col for r in range(board["rows"])]


def box_of(board, boxes, box_row, box_col):
    out = []
    for r in range(boxes["rows"]):
        for c in range(boxes["cols"]):
            out.append((box_row * boxes["rows"] + r) * board["cols"] + box_col * boxes["cols"] + c)
    return out


def step(caption, board, title=None):
    """One picture: a caption (plain text) and the board as it stands after it."""
    s = {"caption": caption, "board": board}
    if title:
        s["title"] = title
    return s
