"""Shapelings, step by step: one real level solved a piece at a time, then the tricks.

Everything here is a Python copy of the game's own rules and look
(Desktop/Projects/block-puzzle, the Shapelings app):

  level data     src/content/world-01.json, world-02.json, world-03.json, world-05.json and
                 challenge.json (build 11, 25 December 2026: 1,320 levels in 22 worlds and the
                 Challenge pack), each level copied verbatim into LEVELS_JSON below
  cells, turns   src/engine/grid/squareGrid.ts   "row,col"; one turn is (r, c) -> (c, -r),
                                                 clockwise, then shifted back to the origin
  placements     src/engine/pieces/pieces.ts     placedCells = translate(rotate(cells, r), anchor)
  colour dots    src/engine/types.ts (Dot), PLAN.md 5.5: a piece may only cover a dot of
                 its own colour; src/features/play/dotSymbols.ts: each colour's symbol
  turning        src/state/playStore.ts turn(): a tap turns a tray piece one step clockwise
  look           src/ui/tokens.ts (colors, pieceColors, pieceShading), src/features/blocks/
                 shades.ts + draw.ts (the default "jelly" bun), play/skiaShapes.ts (slots),
                 play/PiecePaint.tsx (dots), play/TrayParts.tsx (tray, turn badge),
                 play/BoardCanvas.tsx (hint ring, ghost at 38%); compare the site's
                 screenshot images/shapelings/screen-1.png

The levels (Journey "Level N of <world>", or "Challenge N" from the Challenge pack):
  walkthrough        w01-l006  the letter T (6 pieces, ends on its stored solution): Sugar Hills Path 6
                               until vc5, no longer in the game (RETIRED below)
  corners first      c028      Challenge 28, the triangle (Sugar Hills 11 before vc5)
  no small pockets   w02-l028  Sugar Hills Top 28, the 5 by 5 (Sugar Hills 7 before vc5)
  count the cells    w01-l009  Sugar Hills Path 9, the 6 by 5
  colour dots        w03-l008  Jelly Lagoon Shore 8 (Jelly Lagoon 1 before vc5)
  turning pieces     w05-l025  Gumdrop Peaks Trail 25 (Gumdrop Peaks 1 before vc5)
  undo               w01-l016  Sugar Hills Path 16, the 6 by 4

guide(asset_url) returns the page dict (guides/__init__.py); check() raises
AssertionError if any picture or caption teaches something false.
"""

import json
import math
import os
import re
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

# ---------------------------------------------------------------------------
# Level data, copied verbatim from the game's src/content/world-NN.json (and challenge.json).
# Level "wWW-lNNN" is Level NNN of World WW in the Journey; "cNNN" is Challenge NNN, the
# Challenge pack's puzzle NNN (vc5).
# ---------------------------------------------------------------------------

LEVELS_JSON = {
    'w01-l006': r'''{"id":"w01-l006","world":1,"index":6,"grid":"square","hard":false,"shape":"letter-t-24","mask":["XXXXX","XXXXX","..XX.","..XX.","..XX.","..XX.","..XX.","..XX.","..XX."],"pieces":[{"id":"a","cells":["0,0","0,1","0,2","1,1","1,2"],"colour":"mint","rotatable":false},{"id":"b","cells":["0,0","0,1"],"colour":"violet","rotatable":false},{"id":"c","cells":["0,0","0,1","1,0","2,0","3,0"],"colour":"orange","rotatable":false},{"id":"d","cells":["0,0","0,1","1,0","1,1","1,2"],"colour":"pink","rotatable":false},{"id":"e","cells":["0,0","1,0","2,0"],"colour":"pink","rotatable":false},{"id":"f","cells":["0,0","0,1","1,0","1,1"],"colour":"yellow","rotatable":false}],"trayOrder":["a","e","c","b","f","d"],"solution":[{"pieceId":"a","anchor":"0,2","rotation":0},{"pieceId":"b","anchor":"2,2","rotation":0},{"pieceId":"c","anchor":"5,2","rotation":0},{"pieceId":"d","anchor":"0,0","rotation":0},{"pieceId":"e","anchor":"6,3","rotation":0},{"pieceId":"f","anchor":"3,2","rotation":0}],"dots":[],"meta":{"pieceCount":6,"solutions":6,"difficulty":0.319,"seed":15006000},"tier":"medium"}''',
    'c028': r'''{"id":"c028","oldId":"w01-l011","world":1,"index":28,"hard":false,"grid":"square","shape":"geo-triangle-28","mask":["X......","XX.....","XXX....","XXXX...","XXXXX..","XXXXXX.","XXXXXXX"],"pieces":[{"id":"a","cells":["0,0","1,0","1,1","2,0"],"colour":"yellow","rotatable":false},{"id":"b","cells":["0,0","1,0","2,0"],"colour":"mint","rotatable":false},{"id":"c","cells":["0,1","1,0","1,1","2,0","2,1"],"colour":"mint","rotatable":false},{"id":"d","cells":["0,0","1,0","2,0","3,0","4,0"],"colour":"violet","rotatable":false},{"id":"e","cells":["0,0","1,0"],"colour":"yellow","rotatable":false},{"id":"f","cells":["0,0","1,0","1,1","2,0","2,1","2,2"],"colour":"yellow","rotatable":false},{"id":"g","cells":["0,0","1,0","1,1"],"colour":"lime","rotatable":false}],"trayOrder":["a","b","g","f","e","c","d"],"solution":[{"pieceId":"a","anchor":"2,2","rotation":0},{"pieceId":"b","anchor":"2,0","rotation":0},{"pieceId":"c","anchor":"4,2","rotation":0},{"pieceId":"d","anchor":"1,1","rotation":0},{"pieceId":"e","anchor":"0,0","rotation":0},{"pieceId":"f","anchor":"4,4","rotation":0},{"pieceId":"g","anchor":"5,0","rotation":0}],"dots":[],"meta":{"pieceCount":7,"solutions":10,"difficulty":0.317,"seed":1110039},"tier":"hard"}''',
    'w02-l028': r'''{"id":"w02-l028","world":2,"index":28,"grid":"square","hard":false,"shape":"geo-square-5","mask":["XXXXX","XXXXX","XXXXX","XXXXX","XXXXX"],"pieces":[{"id":"a","cells":["0,0","0,1","0,2"],"colour":"yellow","rotatable":false},{"id":"b","cells":["0,0","1,0","1,1","2,0","2,1"],"colour":"sky","rotatable":false},{"id":"c","cells":["0,0","0,1","0,2","1,0","1,1","1,2"],"colour":"violet","rotatable":false},{"id":"d","cells":["0,0","0,1","1,0","1,1","2,1"],"colour":"orange","rotatable":false},{"id":"e","cells":["0,0","1,0"],"colour":"pink","rotatable":false},{"id":"f","cells":["0,0","0,1","1,0","1,1"],"colour":"violet","rotatable":false}],"trayOrder":["b","a","c","e","d","f"],"solution":[{"pieceId":"a","anchor":"2,2","rotation":0},{"pieceId":"b","anchor":"2,0","rotation":0},{"pieceId":"c","anchor":"3,2","rotation":0},{"pieceId":"d","anchor":"0,0","rotation":0},{"pieceId":"e","anchor":"0,4","rotation":0},{"pieceId":"f","anchor":"0,2","rotation":0}],"dots":[],"meta":{"pieceCount":6,"solutions":28,"difficulty":0.209,"seed":1072087},"tier":"medium"}''',
    'w01-l009': r'''{"id":"w01-l009","world":1,"index":9,"grid":"square","hard":false,"shape":"geo-rect-6x5","mask":["XXXXXX","XXXXXX","XXXXXX","XXXXXX","XXXXXX"],"pieces":[{"id":"a","cells":["0,0","0,1","1,0","1,1"],"colour":"violet","rotatable":false},{"id":"b","cells":["0,0","0,1","1,0","1,1","2,0","2,1"],"colour":"yellow","rotatable":false},{"id":"c","cells":["0,0","0,1","0,2","1,0","1,1","1,2"],"colour":"violet","rotatable":false},{"id":"d","cells":["0,0","0,1","1,0","1,1","2,0"],"colour":"orange","rotatable":false},{"id":"e","cells":["0,1","1,1","2,0","2,1"],"colour":"sky","rotatable":false},{"id":"f","cells":["0,0","1,0","2,0"],"colour":"sky","rotatable":false},{"id":"g","cells":["0,0","1,0"],"colour":"yellow","rotatable":false}],"trayOrder":["d","c","e","a","f","g","b"],"solution":[{"pieceId":"a","anchor":"0,0","rotation":0},{"pieceId":"b","anchor":"2,4","rotation":0},{"pieceId":"c","anchor":"0,3","rotation":0},{"pieceId":"d","anchor":"2,1","rotation":0},{"pieceId":"e","anchor":"2,2","rotation":0},{"pieceId":"f","anchor":"2,0","rotation":0},{"pieceId":"g","anchor":"0,2","rotation":0}],"dots":[],"meta":{"pieceCount":7,"solutions":169,"difficulty":0.186,"seed":1081394},"tier":"medium"}''',
    'w03-l008': r'''{"id":"w03-l008","world":3,"index":8,"grid":"square","hard":false,"shape":"geo-rect-21","mask":["XXXXXXX","XXXXXXX","XXXXXXX"],"pieces":[{"id":"a","cells":["0,0","1,0","2,0"],"colour":"pink","rotatable":false},{"id":"b","cells":["0,0","0,1","1,0","1,1","2,0","2,1"],"colour":"lime","rotatable":false},{"id":"c","cells":["0,0","1,0"],"colour":"orange","rotatable":false},{"id":"d","cells":["0,0","0,1","0,2","1,0","1,1","1,2"],"colour":"yellow","rotatable":false},{"id":"e","cells":["0,0","0,1","0,2","0,3"],"colour":"violet","rotatable":false}],"trayOrder":["b","c","d","e","a"],"solution":[{"pieceId":"a","anchor":"0,0","rotation":0},{"pieceId":"b","anchor":"0,5","rotation":0},{"pieceId":"c","anchor":"0,1","rotation":0},{"pieceId":"d","anchor":"0,2","rotation":0},{"pieceId":"e","anchor":"2,1","rotation":0}],"dots":[{"cell":"1,3","colour":"yellow"},{"cell":"1,5","colour":"lime"}],"meta":{"pieceCount":5,"solutions":8,"difficulty":0.231,"seed":2014649},"tier":"medium"}''',
    'w05-l025': r'''{"id":"w05-l025","world":5,"index":25,"grid":"square","hard":false,"shape":"geo-rtriangle-21","mask":["X.....","XX....","XXX...","XXXX..","XXXXX.","XXXXXX"],"pieces":[{"id":"a","cells":["0,0","0,1","0,2","1,1"],"colour":"pink","rotatable":false},{"id":"b","cells":["0,0","1,0"],"colour":"orange","rotatable":false},{"id":"c","cells":["0,0","0,1","0,2","1,1","1,2","2,2"],"colour":"yellow","rotatable":true},{"id":"d","cells":["0,0","1,0","1,1"],"colour":"orange","rotatable":false},{"id":"e","cells":["0,0","1,0","1,1","2,0","2,1","2,2"],"colour":"orange","rotatable":false}],"trayOrder":["c","d","e","b","a"],"solution":[{"pieceId":"a","anchor":"2,0","rotation":0},{"pieceId":"b","anchor":"3,0","rotation":0},{"pieceId":"c","anchor":"3,0","rotation":1},{"pieceId":"d","anchor":"0,0","rotation":0},{"pieceId":"e","anchor":"3,3","rotation":0}],"dots":[],"meta":{"pieceCount":5,"solutions":8,"difficulty":0.264,"seed":3011721},"tier":"easy"}''',
    'w01-l016': r'''{"id":"w01-l016","world":1,"index":16,"grid":"square","hard":false,"shape":"geo-rect-6x4","mask":["XXXXXX","XXXXXX","XXXXXX","XXXXXX"],"pieces":[{"id":"a","cells":["0,0","0,1","1,0","1,1","2,0","2,1"],"colour":"sky","rotatable":false},{"id":"b","cells":["0,0","0,1","0,2","0,3","0,4","0,5"],"colour":"orange","rotatable":false},{"id":"c","cells":["0,0","1,0"],"colour":"lime","rotatable":false},{"id":"d","cells":["0,0","0,1","0,2"],"colour":"pink","rotatable":false},{"id":"e","cells":["0,0","0,1","1,0","1,1"],"colour":"mint","rotatable":false},{"id":"f","cells":["0,0","1,0","2,0"],"colour":"sky","rotatable":false}],"trayOrder":["b","a","f","c","d","e"],"solution":[{"pieceId":"a","anchor":"1,0","rotation":0},{"pieceId":"b","anchor":"0,0","rotation":0},{"pieceId":"c","anchor":"1,4","rotation":0},{"pieceId":"d","anchor":"3,2","rotation":0},{"pieceId":"e","anchor":"1,2","rotation":0},{"pieceId":"f","anchor":"1,5","rotation":0}],"dots":[],"meta":{"pieceCount":6,"solutions":48,"difficulty":0.197,"seed":1082746},"tier":"medium"}''',
}

LEVELS = {k: json.loads(v) for k, v in LEVELS_JSON.items()}

# Levels the game no longer has: the guide shows them as puzzles from an earlier version.
RETIRED = {"w01-l006"}

# src/strings/enContent.ts WORLDS (22 worlds, two in each of eleven places)
WORLD_NAMES = {1: "Sugar Hills Path", 2: "Sugar Hills Top", 3: "Jelly Lagoon Shore", 5: "Gumdrop Peaks Trail"}

# The game's content folder, next to this site's repo (only read by check(), if present).
GAME_CONTENT = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "block-puzzle", "src", "content")


# ---------------------------------------------------------------------------
# The engine (ports of squareGrid.ts, pieces.ts, board rules)
# ---------------------------------------------------------------------------

def _cell(s):
    r, c = s.split(",")
    return (int(r), int(c))


def normalise(cells):
    """squareGrid.normalize: shifted to the origin and sorted row-major."""
    cells = list(cells)
    r0 = min(r for r, _ in cells)
    c0 = min(c for _, c in cells)
    return tuple(sorted((r - r0, c - c0) for r, c in cells))


def rotate(cells, steps):
    """squareGrid.rotate: `steps` clockwise quarter turns, (r, c) -> (c, -r), normalised."""
    out = list(cells)
    for _ in range(steps % 4):
        out = [(c, -r) for r, c in out]
    return normalise(out)


def neighbours4(cell):
    r, c = cell
    return [(r - 1, c), (r, c + 1), (r + 1, c), (r, c - 1)]


def regions(cells):
    """Edge-connected groups of cells, largest first."""
    left = set(cells)
    out = []
    while left:
        start = left.pop()
        group, stack = {start}, [start]
        while stack:
            for n in neighbours4(stack.pop()):
                if n in left:
                    left.remove(n)
                    group.add(n)
                    stack.append(n)
        out.append(frozenset(group))
    return sorted(out, key=lambda g: (-len(g), min(g)))


class Level:
    def __init__(self, level_id):
        d = LEVELS[level_id]
        assert d["grid"] == "square", level_id
        self.id = level_id
        self.data = d
        self.world, self.index = d["world"], d["index"]
        if self.id.startswith("c"):
            # PlayScreen.tsx: en.challenge.puzzleTitle(n) over en.challenge.label.
            self.title = f"Challenge {self.index}"
            self.header = f"Challenge {self.index} · Challenge pack"
        else:
            self.title = f"Level {self.index} of {WORLD_NAMES[self.world]}"
            self.header = f"Level {self.index} · {WORLD_NAMES[self.world]}"
        self.mask = d["mask"]
        self.rows, self.cols = len(self.mask), len(self.mask[0])
        self.cells = frozenset((r, c) for r, row in enumerate(self.mask)
                               for c, ch in enumerate(row) if ch == "X")
        self.pieces = {}
        for p in d["pieces"]:
            self.pieces[p["id"]] = {
                "cells": tuple(_cell(x) for x in p["cells"]),
                "colour": p["colour"],
                "rotatable": p["rotatable"],
                "size": len(p["cells"]),
            }
        self.tray_order = list(d["trayOrder"])
        self.dots = {_cell(x["cell"]): x["colour"] for x in d["dots"]}
        self.solution = {s["pieceId"]: (_cell(s["anchor"]), s["rotation"]) for s in d["solution"]}

    # -- one piece ----------------------------------------------------------
    def shape(self, pid, rotation=0):
        return rotate(self.pieces[pid]["cells"], rotation)

    def cells_of(self, pid, anchor, rotation=0):
        ar, ac = anchor
        return frozenset((r + ar, c + ac) for r, c in self.shape(pid, rotation))

    def allowed(self, pid, cells, filled=frozenset()):
        """Snaps: every cell over an empty board cell, and no dot of another colour."""
        colour = self.pieces[pid]["colour"]
        return (cells <= self.cells and not (cells & filled)
                and all(self.dots[x] == colour for x in cells if x in self.dots))

    def rotations(self, pid):
        return range(4) if self.pieces[pid]["rotatable"] else (0,)

    def positions(self, pid, filled=frozenset(), rotations=None):
        """Every distinct way `pid` can snap onto the board: [(anchor, rotation, cells)]."""
        out, seen = [], set()
        for rot in (self.rotations(pid) if rotations is None else rotations):
            shape = self.shape(pid, rot)
            r0, c0 = shape[0]
            for (br, bc) in sorted(self.cells - filled):
                anchor = (br - r0, bc - c0)
                cells = self.cells_of(pid, anchor, rot)
                if cells not in seen and self.allowed(pid, cells, filled):
                    seen.add(cells)
                    out.append((anchor, rot, cells))
        return out

    def options(self, target, filled, left):
        """Every (piece, anchor, rotation, cells) that could cover `target` now."""
        return [(pid, a, rot, cells) for pid in sorted(left)
                for a, rot, cells in self.positions(pid, filled) if target in cells]

    def neighbours(self, cell):
        return [n for n in neighbours4(cell) if n in self.cells]

    # -- whole boards -------------------------------------------------------
    def solutions(self, filled=frozenset(), left=None, region=None):
        """Every way to fill `region` (default: the whole board) exactly with pieces from
        `left` (default: all unplaced pieces must be used). Returns [{pid: cells}]."""
        must_use_all = region is None
        target = self.cells if region is None else frozenset(region)
        left = frozenset(self.pieces) if left is None else frozenset(left)
        blocked = (self.cells - target) | frozenset(filled)
        found = []

        def rec(full, pieces, acc):
            if full >= target:
                if not must_use_all or not pieces:
                    found.append(dict(acc))
                return
            cell = min(target - full)
            for pid in sorted(pieces):
                for _, _, cells in self.positions(pid, full | blocked):
                    if cell in cells and cells <= target:
                        acc[pid] = cells
                        rec(full | cells, pieces - {pid}, acc)
                        del acc[pid]

        rec(frozenset(filled) & target, left, {})
        return found


def can_fill(level, region, pieces, filled):
    """True if some of `pieces` (each at most once) can fill `region` exactly."""
    return bool(level.solutions(filled=filled, left=pieces, region=region))


def subset_sums(sizes):
    sums = {0}
    for s in sizes:
        sums |= {x + s for x in sums}
    return sums


class Board:
    """A board in play: the level and the placements made so far, in order."""

    def __init__(self, level, placed=()):
        self.level = level
        self.placed = [(pid, tuple(anchor), rot) for pid, anchor, rot in placed]
        self.cells = {}
        filled = frozenset()
        for pid, anchor, rot in self.placed:
            assert pid not in self.cells, f"{level.id}: {pid} placed twice"
            assert rot == 0 or level.pieces[pid]["rotatable"], f"{level.id}: {pid} cannot turn"
            cells = level.cells_of(pid, anchor, rot)
            assert cells <= level.cells, f"{level.id}: {pid} hangs over the edge"
            assert not cells & filled, f"{level.id}: {pid} overlaps another piece"
            assert level.allowed(pid, cells, filled), f"{level.id}: {pid} covers another colour's dot"
            self.cells[pid] = cells
            filled |= cells
        self.filled = filled

    @property
    def left(self):
        return [p for p in self.level.tray_order if p not in self.cells]

    @property
    def empty(self):
        return self.level.cells - self.filled

    def gaps(self):
        return regions(self.empty)

    def completions(self):
        return len(self.level.solutions(self.filled, self.left))

    def complete(self):
        return not self.empty and not self.left


# ---------------------------------------------------------------------------
# The look (tokens.ts, shades.ts, draw.ts, dotSymbols.ts)
# ---------------------------------------------------------------------------

INK = "#2E1A47"
INK_SOFT = "#615180"
BG = "#FFF3F6"
SURFACE = "#FFFFFF"
BORDER = "#F3D3DF"
EDGE = "#EBC3D2"
PRIMARY = "#D81B60"
PRIMARY_EDGE = "#A8124A"
SLOT = "#FBE3EC"
SLOT_SHADE_ALPHA = 0.14   # colors.slotShade rgba(216,27,96,0.14), over the slot
TRACK = "#F8D5E1"
TRAY = "#FFE9F0"
TRAY_BORDER = "#F6D0DD"
HINT_FILL = "#FFF0BF"
HINT_RING = "#FFC233"
HINT_EDGE = "#9A6A00"
MINT_EDGE = "#109A80"
VIOLET = "#6C3FE0"
TURN_BADGE = "rgba(43,22,64,0.72)"
SYMBOL_EDGE = "rgba(43,22,64,0.75)"
FONT = "Figtree, system-ui, sans-serif"

PIECE_COLOURS = {
    "pink": "#FF4D8D", "yellow": "#FFC61F", "violet": "#8A5BFF", "sky": "#2AA4FF",
    "orange": "#FF8527", "mint": "#10CCA4", "lime": "#7BD435",
}
# What the game calls each colour in words (enContent.ts COLOURS).
COLOUR_WORDS = {"pink": "pink", "yellow": "yellow", "violet": "violet", "sky": "blue",
                "orange": "orange", "mint": "green", "lime": "lime"}
SYMBOL_OF = {"pink": "heart", "yellow": "star", "violet": "diamond", "sky": "square",
             "orange": "triangle", "mint": "plus", "lime": "circle"}

GAP_RATIO = 0.125      # boardMetrics.ts GAP_RATIO (the tray uses the same share)
CORNER = 0.28          # pieceShading.cornerRadius (empty cells)
BUN_CORNER = 0.34      # looks.ts J1.corner
BUN_FILLET = 0.05      # looks.ts J1.fillet
BUN_DEPTH = 0.15       # looks.ts J1.depth
SYMBOL_SIZE = 0.42     # pieceDrawing.ts
DOT_RADIUS = 0.34      # pieceDrawing.ts
GHOST_OPACITY = 0.38   # BoardCanvas.tsx
LIFTED_OPACITY = 0.25  # TrayParts.tsx: a tray piece while it is carried (its ghost is showing)


def _hex_rgb(h):
    n = int(h[1:], 16)
    return ((n >> 16) & 255, (n >> 8) & 255, n & 255)


def _rgb_hex(rgb):
    return "#" + "".join("%02X" % max(0, min(255, int(math.floor(v + 0.5)))) for v in rgb)


def mix(a, b, t):
    A, B = _hex_rgb(a), _hex_rgb(b)
    return _rgb_hex([A[i] + (B[i] - A[i]) * t for i in range(3)])


def _to_hsl(hexc):
    r, g, b = (v / 255 for v in _hex_rgb(hexc))
    mx, mn = max(r, g, b), min(r, g, b)
    l = (mx + mn) / 2
    d = mx - mn
    h = s = 0.0
    if d:
        s = d / (1 - abs(2 * l - 1))
        if mx == r:
            h = math.fmod((g - b) / d, 6)
        elif mx == g:
            h = (b - r) / d + 2
        else:
            h = (r - g) / d + 4
        h *= 60
        if h < 0:
            h += 360
    return h, s, l


def _from_hsl(h, s, l):
    h = h % 360
    s = max(0.0, min(1.0, s))
    l = max(0.0, min(1.0, l))
    c = (1 - abs(2 * l - 1)) * s
    x = c * (1 - abs((h / 60) % 2 - 1))
    m = l - c / 2
    if h < 60:
        rgb = (c, x, 0)
    elif h < 120:
        rgb = (x, c, 0)
    elif h < 180:
        rgb = (0, c, x)
    elif h < 240:
        rgb = (0, x, c)
    elif h < 300:
        rgb = (x, 0, c)
    else:
        rgb = (c, 0, x)
    return _rgb_hex([(v + m) * 255 for v in rgb])


def shades(key):
    """shades.ts shades() with the default jelly look: body, glow, crease and side."""
    hh, ss, ll = _to_hsl(PIECE_COLOURS[key])
    yellow = 38 < hh < 75
    warm = -9 if yellow else (-4 if 15 < hh <= 38 else (5 if 75 <= hh < 170 else -3))
    l0 = ll * (0.97 if yellow else 0.9)
    sat = min(1.0, ss * 1.12)
    return {
        "base": _from_hsl(hh, sat, l0),
        "glow": _from_hsl(hh - warm * 0.6, 1, min(0.72 if yellow else 0.7, l0 + 0.13)),
        "deep": _from_hsl(hh + warm, sat, l0 * 0.8),
        "side": _from_hsl(hh + warm * 1.7, sat, l0 * 0.62),
    }


def _n(v):
    """A number for SVG: one decimal is plenty at this size; no trailing zeros."""
    s = f"{v:.1f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def _star_points(n, inner):
    pts = []
    for i in range(n * 2):
        rad = 1 if i % 2 == 0 else inner
        a = -math.pi / 2 + i * math.pi / n
        pts.append((math.cos(a) * rad, math.sin(a) * rad))
    return pts


SYMBOL_POLYGONS = {
    "star": _star_points(5, 0.45),
    "diamond": [(0, -1), (0.78, 0), (0, 1), (-0.78, 0)],
    "square": [(-0.78, -0.78), (0.78, -0.78), (0.78, 0.78), (-0.78, 0.78)],
    "triangle": [(0, -0.95), (0.95, 0.75), (-0.95, 0.75)],
    "plus": [(-0.3, -0.95), (0.3, -0.95), (0.3, -0.3), (0.95, -0.3), (0.95, 0.3), (0.3, 0.3),
             (0.3, 0.95), (-0.3, 0.95), (-0.3, 0.3), (-0.95, 0.3), (-0.95, -0.3), (-0.3, -0.3)],
}


def symbol_svg(kind, cx, cy, size, edge_width):
    """dotSymbols.ts symbolPath, drawn white with a thin dark edge (draw.ts)."""
    r = size / 2
    if kind == "circle":
        shape = f'<circle cx="{_n(cx)}" cy="{_n(cy)}" r="{_n(r * 0.85)}"'
    elif kind == "heart":
        d = (f"M{_n(cx)} {_n(cy + r * 0.9)}"
             f"C{_n(cx - r * 1.3)} {_n(cy + r * 0.05)} {_n(cx - r * 0.75)} {_n(cy - r * 1.05)} {_n(cx)} {_n(cy - r * 0.4)}"
             f"C{_n(cx + r * 0.75)} {_n(cy - r * 1.05)} {_n(cx + r * 1.3)} {_n(cy + r * 0.05)} {_n(cx)} {_n(cy + r * 0.9)}Z")
        shape = f'<path d="{d}"'
    else:
        pts = " ".join(f"{_n(cx + x * r)},{_n(cy + y * r)}" for x, y in SYMBOL_POLYGONS[kind])
        shape = f'<polygon points="{pts}"'
    return (f'{shape} fill="none" stroke="{SYMBOL_EDGE}" stroke-width="{_n(edge_width * 2)}" stroke-linejoin="round"/>'
            f'{shape} fill="#FFFFFF" fill-opacity="0.96"/>')


def outline_path(cells, cell, gap, lift=0.0):
    """The rounded outline of a piece's body (bun.ts): its cells joined across the gap,
    outer corners rounded by the bun's corner, inner corners by its fillet. `lift` raises
    every bottom edge (the top face sits above the darker side). Cells are (row, col)."""
    pitch = cell + gap
    corner, fillet = BUN_CORNER * cell, BUN_FILLET * cell
    S = set(cells)
    edges = {}
    for r, c in S:
        if (r - 1, c) not in S:
            edges.setdefault((c, r), []).append(((c + 1, r), (1, 0)))
        if (r, c + 1) not in S:
            edges.setdefault((c + 1, r), []).append(((c + 1, r + 1), (0, 1)))
        if (r + 1, c) not in S:
            edges.setdefault((c + 1, r + 1), []).append(((c, r + 1), (-1, 0)))
        if (r, c - 1) not in S:
            edges.setdefault((c, r + 1), []).append(((c, r), (0, -1)))
    assert all(len(v) == 1 for v in edges.values()), "pieces never touch themselves at a corner"
    start = min(edges)
    chain, v = [], start
    while True:
        nxt, heading = edges[v][0]
        chain.append((v, heading))
        v = nxt
        if v == start:
            break
    corners = []
    n = len(chain)
    for i in range(n):
        vtx, h_out = chain[i]
        h_in = chain[i - 1][1]
        if h_in != h_out:
            corners.append((vtx, h_in, h_out))

    def coord(vtx, h_in, h_out):
        X, Y = vtx
        horiz = h_in if h_in[1] == 0 else h_out
        vert = h_in if h_in[0] == 0 else h_out
        x = X * pitch - (gap if vert == (0, 1) else 0)
        y = Y * pitch - ((gap + lift) if horiz == (-1, 0) else 0)
        return x, y

    pts = [coord(*k) for k in corners]
    convex = [(h_in[0] * h_out[1] - h_in[1] * h_out[0]) > 0 for _, h_in, h_out in corners]
    m = len(corners)
    radii = []
    for i in range(m):
        prev_len = math.dist(pts[i - 1], pts[i])
        next_len = math.dist(pts[i], pts[(i + 1) % m])
        radii.append(min(corner if convex[i] else fillet, prev_len / 2, next_len / 2))
    d = []
    for i in range(m + 1):
        j = i % m
        (x, y), (_, h_in, h_out), rad = pts[j], corners[j], radii[j]
        a = (x - h_in[0] * rad, y - h_in[1] * rad)
        b = (x + h_out[0] * rad, y + h_out[1] * rad)
        if i == 0:
            d.append(f"M{_n(b[0])} {_n(b[1])}")
            continue
        d.append(f"L{_n(a[0])} {_n(a[1])}")
        d.append(f"A{_n(rad)} {_n(rad)} 0 0 {1 if convex[j] else 0} {_n(b[0])} {_n(b[1])}")
    return "".join(d) + "Z"


def label_cell(cells):
    """pieceDrawing.ts labelIndex: the cell nearest the middle (ties: first in row order)."""
    cells = sorted(cells)
    mr = sum(r for r, _ in cells) / len(cells)
    mc = sum(c for _, c in cells) / len(cells)
    best, best_d = cells[0], float("inf")
    for r, c in cells:
        dd = (r - mr) ** 2 + (c - mc) ** 2
        if dd < best_d - 1e-9:
            best, best_d = (r, c), dd
    return best


def piece_svg(cells, colour, x0, y0, cell, symbol=False, opacity=None):
    """One piece in the default jelly style (draw.ts drawBlock), its (0, 0) cell at (x0, y0).
    `cells` are (row, col) offsets. Blur and gradients are left out: flat shades only."""
    gap = cell * GAP_RATIO
    pitch = cell + gap
    D = BUN_DEPTH * cell
    k = shades(colour)
    body = outline_path(cells, cell, gap)
    face = outline_path(cells, cell, gap, lift=D)
    plain = label_cell(cells) if symbol else None
    out = [f'<path d="{body}" transform="translate(0 {_n(cell * 0.06)})" fill="{mix(k["side"], INK, 0.5)}" fill-opacity="0.22"/>',
           f'<path d="{body}" fill="{k["side"]}"/>',
           f'<path d="{face}" fill="{k["base"]}"/>']
    for r, c in cells:
        cx, cy = c * pitch + cell / 2, r * pitch + cell / 2
        out.append(f'<rect x="{_n(cx - cell * 0.3)}" y="{_n(cy - cell * 0.2 - D * 0.3)}" width="{_n(cell * 0.6)}" '
                   f'height="{_n(cell * 0.48)}" rx="{_n(cell * 0.22)}" fill="{k["glow"]}" fill-opacity="0.55"/>')
    crease = mix(k["deep"], k["side"], 0.55)
    S = set(cells)
    for r, c in cells:
        if (r, c + 1) in S:
            x = (c + 1) * pitch - gap / 2
            out.append(f'<line x1="{_n(x)}" y1="{_n(r * pitch + cell * 0.2)}" x2="{_n(x)}" y2="{_n(r * pitch + cell - D - cell * 0.12)}" '
                       f'stroke="{crease}" stroke-opacity="0.5" stroke-width="{_n(cell * 0.07)}" stroke-linecap="round"/>')
        if (r + 1, c) in S:
            y = (r + 1) * pitch - gap / 2 - D * 0.5
            out.append(f'<line x1="{_n(c * pitch + cell * 0.2)}" y1="{_n(y)}" x2="{_n(c * pitch + cell * 0.8)}" y2="{_n(y)}" '
                       f'stroke="{crease}" stroke-opacity="0.5" stroke-width="{_n(cell * 0.07)}" stroke-linecap="round"/>')
    out.append(f'<path d="{face}" fill="none" stroke="{k["deep"]}" stroke-opacity="0.45" stroke-width="{_n(cell * 0.05)}"/>')
    glints = []
    for r, c in cells:
        if (r, c) == plain:
            continue
        x, y = c * pitch, r * pitch - D * 0.4
        ex, ey = x + cell * 0.32, y + cell * 0.26
        glints.append(f'<ellipse cx="{_n(ex)}" cy="{_n(ey)}" rx="{_n(cell * 0.15)}" ry="{_n(cell * 0.068)}" '
                      f'transform="rotate(-28 {_n(ex)} {_n(ey)})"/>'
                      f'<circle cx="{_n(x + cell * 0.56)}" cy="{_n(y + cell * 0.18)}" r="{_n(cell * 0.034)}"/>')
    out.append('<g fill="#FFFFFF" fill-opacity="0.92">' + "".join(glints) + "</g>")
    if plain is not None:
        r, c = plain
        out.append(symbol_svg(SYMBOL_OF[colour], c * pitch + cell / 2, r * pitch + cell / 2 - D * 0.4,
                              cell * SYMBOL_SIZE, cell * 0.03))
    op = f' opacity="{_n(opacity)}"' if opacity is not None else ""
    return f'<g transform="translate({_n(x0)} {_n(y0)})"{op}>' + "".join(out) + "</g>"


def turn_badge_svg(cx, cy, r):
    """dotSymbols.ts turnArrowPaths: a clockwise arc from -60 deg through 270 deg, and its head."""
    start, sweep = -60, 270
    a0, a1 = math.radians(start), math.radians(start + sweep)
    sx, sy = cx + r * math.cos(a0), cy + r * math.sin(a0)
    ex, ey = cx + r * math.cos(a1), cy + r * math.sin(a1)
    tx, ty = -math.sin(a1), math.cos(a1)
    nx, ny = math.cos(a1), math.sin(a1)
    h, w = r * 0.75, r * 0.6
    head = [(ex + tx * h, ey + ty * h), (ex + nx * w, ey + ny * w), (ex - nx * w, ey - ny * w)]
    return (f'<path d="M{_n(sx)} {_n(sy)}A{_n(r)} {_n(r)} 0 1 1 {_n(ex)} {_n(ey)}" fill="none" stroke="{TURN_BADGE}" '
            f'stroke-width="{_n(r / 3)}" stroke-linecap="round"/>'
            f'<polygon points="{" ".join(f"{_n(x)},{_n(y)}" for x, y in head)}" fill="{TURN_BADGE}"/>')


def _text(x, y, s, size, colour, weight=800, anchor="start", spacing=None):
    sp = f' letter-spacing="{_n(spacing)}"' if spacing else ""
    return (f'<text x="{_n(x)}" y="{_n(y)}" font-family="{FONT}" font-size="{_n(size)}" font-weight="{weight}" '
            f'fill="{colour}" text-anchor="{anchor}"{sp}>{escape(s)}</text>')


# ---------------------------------------------------------------------------
# A picture: the header, the board card, the tray (and the buttons) as the game lays
# them out (PlayScreen: board above, tray below). One layout per section, so every
# picture in a carousel has the same size.
# ---------------------------------------------------------------------------

W = 440
SIDE = 16
CARD_PAD = 18
TRAY_PAD = 8           # Tray.tsx: paddingVertical / paddingHorizontal space.sm
SLOT_H = 66            # TRAY_SLOT 96 at this picture's scale
SLOT_PAD = 8           # TRAY_SIZES.regular.padding 12 at this scale
BADGE_ROOM = 14        # extra width in a turning piece's slot, so the badge never covers it


class Layout:
    def __init__(self, level, counts=False, buttons=False):
        self.level = level
        self.counts = counts
        self.buttons = buttons
        inner_w = W - 2 * SIDE - 2 * CARD_PAD
        units = lambda n: n + (n - 1) * GAP_RATIO
        self.cell = min(36.0, inner_w / units(level.cols), 250 / units(level.rows))
        self.pitch = self.cell * (1 + GAP_RATIO)
        self.board_w = self.cell * units(level.cols)
        self.board_h = self.cell * units(level.rows)
        self.card_top = 62
        self.card_h = self.board_h + 2 * CARD_PAD
        self.board_x = (W - self.board_w) / 2
        self.board_y = self.card_top + CARD_PAD
        # Tray (Tray.tsx trayLayout): one cell size for every piece of the level, counting
        # every way a turning piece can turn; a tall piece makes the slots taller rather
        # than the pieces tiny. The row is narrowed until every piece is in view.
        shapes = {pid: [level.shape(pid, r) for r in level.rotations(pid)] for pid in level.pieces}
        tall = max(max(r for r, _ in s) + 1 for v in shapes.values() for s in v)
        span = units(tall)
        avail = W - 2 * SIDE - 2 * TRAY_PAD
        cell = min(self.cell * 0.5, 16.0)
        while True:
            slot = max(SLOT_H, cell * span + 2 * SLOT_PAD)
            # A turning piece's slot fits it every way round, plus room for its badge.
            widths = {pid: max(max(cell * units(max(c for _, c in s) + 1) for s in v) + 2 * SLOT_PAD, SLOT_H * 0.7)
                      + (BADGE_ROOM if level.pieces[pid]["rotatable"] else 0)
                      for pid, v in shapes.items()}
            if sum(widths.values()) + 4 * (len(widths) - 1) <= avail or cell <= 8:
                break
            cell -= 0.25
        self.tray_cell, self.slot_h, self.slot_w = cell, slot, widths
        self.label_y = self.card_top + self.card_h + 4 + 24
        self.tray_top = self.label_y + 10
        self.tray_h = self.slot_h + 2 * TRAY_PAD + (14 if counts else 0)
        bottom = self.tray_top + self.tray_h
        if buttons:
            self.buttons_top = bottom + 14
            bottom = self.buttons_top + 40 + 4
        self.height = bottom + 16

    def cell_xy(self, r, c):
        return self.board_x + c * self.pitch, self.board_y + r * self.pitch


def _hint_cells(lay, cells):
    """BoardCanvas hint: a ring just inside each cell, yellow fill, with a darker line each side."""
    band, ring = lay.cell * 0.14, lay.cell * 0.075
    fills, rings = [], []
    for r, c in sorted(cells):
        x, y = lay.cell_xy(r, c)
        rect = (f'x="{_n(x + band / 2)}" y="{_n(y + band / 2)}" width="{_n(lay.cell - band)}" '
                f'height="{_n(lay.cell - band)}" rx="{_n(lay.cell * CORNER)}"')
        fills.append(f'<rect {rect} fill="{HINT_FILL}"/>')
        rings.append(f'<rect {rect} fill="none" stroke="{HINT_EDGE}" stroke-width="{_n(band)}"/>'
                     f'<rect {rect} fill="none" stroke="{HINT_RING}" stroke-width="{_n(ring)}"/>')
    return "".join(fills), "".join(rings)


def _ring_piece(lay, cells):
    """The blocker outline (BoardCanvas): the piece's own outline in the hint's yellow."""
    r0, c0 = min(r for r, _ in cells), min(c for _, c in cells)
    rel = [(r - r0, c - c0) for r, c in cells]
    x, y = lay.cell_xy(r0, c0)
    d = outline_path(rel, lay.cell, lay.cell * GAP_RATIO)
    band, ring = lay.cell * 0.14, lay.cell * 0.075
    return (f'<g transform="translate({_n(x)} {_n(y)})"><path d="{d}" fill="none" stroke="{HINT_EDGE}" '
            f'stroke-width="{_n(band)}" stroke-linejoin="round"/><path d="{d}" fill="none" stroke="{HINT_RING}" '
            f'stroke-width="{_n(ring)}" stroke-linejoin="round"/></g>')


def _reject(lay, cells):
    """A spot the caption rules out: a dashed raspberry outline."""
    r0, c0 = min(r for r, _ in cells), min(c for _, c in cells)
    rel = [(r - r0, c - c0) for r, c in cells]
    x, y = lay.cell_xy(r0, c0)
    d = outline_path(rel, lay.cell, lay.cell * GAP_RATIO)
    return (f'<g transform="translate({_n(x)} {_n(y)})"><path d="{d}" fill="{PRIMARY}" fill-opacity="0.07" '
            f'stroke="{PRIMARY}" stroke-width="{_n(lay.cell * 0.07)}" stroke-dasharray="{_n(lay.cell * 0.18)} {_n(lay.cell * 0.12)}" '
            f'stroke-linejoin="round"/></g>')


def _wrong_cells(lay, cells):
    out = []
    for r, c in sorted(cells):
        x, y = lay.cell_xy(r, c)
        i = lay.cell * 0.06
        out.append(f'<rect x="{_n(x + i)}" y="{_n(y + i)}" width="{_n(lay.cell - 2 * i)}" height="{_n(lay.cell - 2 * i)}" '
                   f'rx="{_n(lay.cell * CORNER)}" fill="{PRIMARY}" fill-opacity="0.12" stroke="{PRIMARY}" '
                   f'stroke-width="{_n(lay.cell * 0.07)}" stroke-dasharray="{_n(lay.cell * 0.14)} {_n(lay.cell * 0.09)}"/>')
        a, b = lay.cell * 0.34, lay.cell * 0.66
        out.append(f'<path d="M{_n(x + a)} {_n(y + a)}L{_n(x + b)} {_n(y + b)}M{_n(x + b)} {_n(y + a)}L{_n(x + a)} {_n(y + b)}" '
                   f'stroke="{PRIMARY}" stroke-width="{_n(lay.cell * 0.08)}" stroke-linecap="round"/>')
    return "".join(out)


TAG_COLOURS = {"wrong": PRIMARY, "right": MINT_EDGE, "info": VIOLET}


def render(scene, lay, alt=""):
    lv = lay.level
    board = Board(lv, scene.get("placed", ()))
    label = f' aria-label="{escape(alt, {chr(34): "&quot;"})}"' if alt else ""
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {_n(lay.height)}" role="img"{label}>',
         f'<rect x="0" y="0" width="{W}" height="{_n(lay.height)}" rx="20" fill="{BG}"/>']
    # Header: world and level on the left, pieces placed on the right, the progress bar.
    o.append(_text(SIDE + 2, 30, lv.header, 14, INK_SOFT))
    o.append(_text(W - SIDE - 2, 30, f"{len(board.cells)} of {len(lv.pieces)} pieces", 14, INK, anchor="end"))
    o.append(f'<rect x="{SIDE}" y="40" width="{W - 2 * SIDE}" height="6" rx="3" fill="{TRACK}"/>')
    if board.cells:
        o.append(f'<rect x="{SIDE}" y="40" width="{_n((W - 2 * SIDE) * len(board.cells) / len(lv.pieces))}" '
                 f'height="6" rx="3" fill="{PRIMARY}"/>')
    # Board card.
    o.append(f'<rect x="{SIDE}" y="{_n(lay.card_top + 4)}" width="{W - 2 * SIDE}" height="{_n(lay.card_h)}" rx="26" fill="{EDGE}"/>')
    o.append(f'<rect x="{SIDE + 1}" y="{_n(lay.card_top + 1)}" width="{W - 2 * SIDE - 2}" height="{_n(lay.card_h - 2)}" '
             f'rx="25" fill="{SURFACE}" stroke="{BORDER}" stroke-width="2"/>')
    # Empty cells: rounded slots with a thin shade along the top (skiaShapes.ts slotPaths):
    # the shaded slot, then the plain slot moved down by the shade's depth over it.
    s, rr, size = lay.cell * 0.05, _n(lay.cell * CORNER), _n(lay.cell)
    shade = mix(SLOT, PRIMARY, SLOT_SHADE_ALPHA)
    xy = [lay.cell_xy(r, c) for r, c in sorted(lv.cells)]
    o.append(f'<g fill="{shade}">' + "".join(
        f'<rect x="{_n(x)}" y="{_n(y)}" width="{size}" height="{size}" rx="{rr}"/>' for x, y in xy) + "</g>")
    o.append(f'<g fill="{SLOT}">' + "".join(
        f'<rect x="{_n(x)}" y="{_n(y + s)}" width="{size}" height="{_n(lay.cell - s)}" rx="{rr}"/>' for x, y in xy) + "</g>")
    hint_fill, hint_ring = _hint_cells(lay, scene.get("hint", ()))
    o.append(hint_fill)
    # Colour dots (PiecePaint.tsx DotMarks): a disc of the colour, a white ring, the symbol.
    for (r, c), colour in sorted(lv.dots.items()):
        x, y = lay.cell_xy(r, c)
        cx, cy = x + lay.cell / 2, y + lay.cell / 2
        o.append(f'<circle cx="{_n(cx)}" cy="{_n(cy)}" r="{_n(lay.cell * DOT_RADIUS)}" fill="{PIECE_COLOURS[colour]}" '
                 f'stroke="#FFFFFF" stroke-width="{_n(lay.cell * 0.05)}"/>')
        o.append(symbol_svg(SYMBOL_OF[colour], cx, cy, lay.cell * SYMBOL_SIZE, lay.cell * 0.03))
    o.append(hint_ring)
    with_symbols = bool(lv.dots)
    for pid, anchor, rot in board.placed:
        x, y = lay.cell_xy(*anchor)
        o.append(piece_svg(lv.shape(pid, rot), lv.pieces[pid]["colour"], x, y, lay.cell, with_symbols))
    for pid in scene.get("ring", ()):
        assert pid in board.cells, f"{lv.id}: a ring around {pid}, which is not on the board"
        o.append(_ring_piece(lay, board.cells[pid]))
    if scene.get("ghost"):
        pid, anchor, rot = scene["ghost"]
        x, y = lay.cell_xy(*anchor)
        o.append(piece_svg(lv.shape(pid, rot), lv.pieces[pid]["colour"], x, y, lay.cell, with_symbols, GHOST_OPACITY))
    for pid, anchor, rot in scene.get("reject", ()):
        o.append(_reject(lay, lv.cells_of(pid, anchor, rot)))
    o.append(_wrong_cells(lay, scene.get("wrong", ())))
    # Tray (Tray.tsx): the pieces not on the board, in the level's fixed order, under
    # PlayScreen's label.
    label = "ALL PIECES PLACED" if not board.left else "DRAG A PIECE ONTO THE BOARD"
    o.append(_text(SIDE + 2, lay.label_y, label, 12, INK_SOFT, spacing=1.6))
    o.append(f'<rect x="{SIDE + 1}" y="{_n(lay.tray_top + 1)}" width="{W - 2 * SIDE - 2}" height="{_n(lay.tray_h - 2)}" '
             f'rx="22" fill="{TRAY}" stroke="{TRAY_BORDER}" stroke-width="2"/>')
    x = SIDE + TRAY_PAD
    slot_y = lay.tray_top + TRAY_PAD
    turns = scene.get("tray_turns", {})
    for pid in board.left:
        w = lay.slot_w[pid]
        rot = turns.get(pid, 0)
        if pid in scene.get("tray_ring", ()):
            band, ring = 5.5 * lay.slot_h / 96, 3 * lay.slot_h / 96
            rad = 16 * lay.slot_h / 96
            o.append(f'<rect x="{_n(x)}" y="{_n(slot_y)}" width="{_n(w)}" height="{_n(lay.slot_h)}" rx="{_n(rad)}" fill="{HINT_FILL}"/>'
                     f'<rect x="{_n(x + band / 2)}" y="{_n(slot_y + band / 2)}" width="{_n(w - band)}" height="{_n(lay.slot_h - band)}" '
                     f'rx="{_n(rad - band / 2)}" fill="none" stroke="{HINT_EDGE}" stroke-width="{_n(band)}"/>'
                     f'<rect x="{_n(x + band / 2)}" y="{_n(slot_y + band / 2)}" width="{_n(w - band)}" height="{_n(lay.slot_h - band)}" '
                     f'rx="{_n(rad - band / 2)}" fill="none" stroke="{HINT_RING}" stroke-width="{_n(ring)}"/>')
        if lv.pieces[pid]["rotatable"]:
            # TrayParts.tsx: radius 6 and inset 9 on a 96-tall slot; drawn a little larger here.
            k = lay.slot_h / 96 * 1.35
            o.append(turn_badge_svg(x + w - 9 * k, slot_y + 9 * k, 6 * k))
        shape = lv.shape(pid, rot)
        tc = lay.tray_cell
        pw = tc * (max(c for _, c in shape) + 1 + GAP_RATIO * max(c for _, c in shape))
        ph = tc * (max(r for r, _ in shape) + 1 + GAP_RATIO * max(r for r, _ in shape))
        room = BADGE_ROOM if lv.pieces[pid]["rotatable"] else 0
        lifted = LIFTED_OPACITY if scene.get("ghost") and scene["ghost"][0] == pid else None
        o.append(piece_svg(shape, lv.pieces[pid]["colour"], x + (w - room - pw) / 2, slot_y + (lay.slot_h - ph) / 2, tc,
                           with_symbols, lifted))
        if lay.counts and scene.get("counts"):
            o.append(_text(x + w / 2, slot_y + lay.slot_h + 11, str(lv.pieces[pid]["size"]), 12, INK_SOFT, anchor="middle"))
        x += w + 4
    # Buttons (PlayControls): Hint, Undo, Restart.
    if lay.buttons:
        bw = (W - 2 * SIDE - 16) / 3
        y = lay.buttons_top
        for i, (label, primary) in enumerate((("HINT", True), ("UNDO", False), ("RESTART", False))):
            bx = SIDE + i * (bw + 8)
            fill, edge, ink = (PRIMARY, PRIMARY_EDGE, "#FFFFFF") if primary else (SURFACE, EDGE, INK)
            o.append(f'<rect x="{_n(bx)}" y="{_n(y + 4)}" width="{_n(bw)}" height="40" rx="15" fill="{edge}"/>')
            o.append(f'<rect x="{_n(bx)}" y="{_n(y)}" width="{_n(bw)}" height="40" rx="15" fill="{fill}"'
                     + ("" if primary else f' stroke="{BORDER}" stroke-width="1.5"') + "/>")
            if scene.get("press") == label.lower():
                o.append(f'<rect x="{_n(bx - 3)}" y="{_n(y - 3)}" width="{_n(bw + 6)}" height="50" rx="18" fill="none" '
                         f'stroke="{HINT_EDGE}" stroke-width="5.5"/><rect x="{_n(bx - 3)}" y="{_n(y - 3)}" width="{_n(bw + 6)}" '
                         f'height="50" rx="18" fill="none" stroke="{HINT_RING}" stroke-width="3"/>')
            o.append(_text(bx + bw / 2, y + 25, label, 14, ink, anchor="middle", spacing=1.2))
    # A label for the move, on the board card's top edge.
    if scene.get("tag"):
        label, kind = scene["tag"]
        tw = 18 + 8.2 * len(label)
        o.append(f'<rect x="{_n((W - tw) / 2)}" y="{_n(lay.card_top - 12)}" width="{_n(tw)}" height="24" rx="12" fill="{TAG_COLOURS[kind]}"/>')
        o.append(_text(W / 2, lay.card_top + 5, label, 13, "#FFFFFF", anchor="middle", spacing=0.6))
    o.append("</svg>")
    return "".join(o)


# ---------------------------------------------------------------------------
# The guide: each step is a picture (a scene) and its words. `facts` are checked by
# check(): every reason a caption gives is computed here, not just the answer.
# ---------------------------------------------------------------------------

L6, C28, W2L28, L9, W3L8, W5L25, L16 = (Level(i) for i in
                                        ("w01-l006", "c028", "w02-l028", "w01-l009", "w03-l008", "w05-l025", "w01-l016"))

BAR = [(r, c) for r in (0, 1) for c in range(5)]          # the bar of Level 6's T


def _sol(level, *pids):
    """The level's own stored solution placements for these pieces, in this order."""
    return [(p, level.solution[p][0], level.solution[p][1]) for p in pids]


SECTIONS = [
    {
        "id": "walkthrough",
        "heading": "Solve one with us",
        "intro": "This letter T from an earlier version of the game has 24 cells and six pieces. It can be finished in more "
                 "than one way; here is the way we'd play it, one piece at a time.",
        "level": L6,
        "steps": [
            {"title": "Count first",
             "caption": "The T has 24 cells. The six pieces in the tray have 5 + 3 + 5 + 2 + 4 + 5 = 24 cells, "
                        "so every piece is used and none is spare.",
             "alt": "The empty T-shaped board above a tray of six pieces, each marked with its number of cells.",
             "scene": {"placed": [], "counts": True}},
            {"title": "Wide pieces go in the bar",
             "caption": "The stem is only two cells wide. The green piece and the big pink piece are three cells "
                        "wide, so wherever they go, they reach into the bar at the top.",
             "alt": "The bar of the T lit up in yellow. The green piece and the big pink piece are ringed in the tray.",
             "scene": {"placed": [], "hint": BAR, "tray_ring": ["a", "d"]}},
            {"title": "The fussy piece first",
             "caption": "The big pink piece fits in just three places. Moved right, it cuts off cells at an end of "
                        "the bar that no piece left can fill. Only the top-left corner is safe.",
             "alt": "The big pink piece placed in the top-left corner of the T.",
             "scene": {"placed": _sol(L6, "d"), "ring": ["d"]}},
            {"title": "Only one place left",
             "caption": "With the big pink piece in, the green piece fits in just one place: the rest of the bar. "
                        "Now the bar is full.",
             "alt": "The green piece placed beside the big pink piece, filling the rest of the bar.",
             "scene": {"placed": _sol(L6, "d", "a"), "ring": ["a"]}},
            {"title": "An L needs a partner",
             "caption": "The stem is two cells wide. Wherever the orange L goes, its long arm leaves a strip one "
                        "cell wide beside it, and only the pink stick fits a strip like that. We put the L at the bottom.",
             "alt": "The orange L placed at the bottom of the stem. Beside its long arm, a strip of three cells is lit up.",
             "scene": {"placed": _sol(L6, "d", "a", "c"), "ring": ["c"], "hint": [(6, 3), (7, 3), (8, 3)]}},
            {"title": "The stick beside it",
             "caption": "The pink stick fits in three places now, but only the strip beside the L leaves a board "
                        "that can be finished. Together they fill the bottom four rows.",
             "alt": "The pink stick placed in the strip beside the orange L. The bottom four rows of the stem are full.",
             "scene": {"placed": _sol(L6, "d", "a", "c", "e"), "ring": ["e"]}},
            {"title": "Two pieces, two ways",
             "caption": "Six cells are left at the top of the stem, and the yellow block and the violet piece fill "
                        "them either way round. We put the yellow block lower down.",
             "alt": "The yellow block placed in the stem above the orange L. A two-cell gap is left at the top of the stem.",
             "scene": {"placed": _sol(L6, "d", "a", "c", "e", "f"), "ring": ["f"], "hint": [(2, 2), (2, 3)]}},
            {"title": "Level complete",
             "caption": "The violet piece fills the last pair. Every cell is full and every piece is used, so the "
                        "level is complete.",
             "alt": "The finished T: every cell filled by the six pieces, and the tray empty.",
             "scene": {"placed": _sol(L6, "d", "a", "c", "e", "f", "b"), "ring": ["b"]}},
        ],
    },
    {
        "id": "corners-first",
        "heading": "Corners and edges first",
        "intro": "Corners, tips and edges have fewer neighbours, so fewer pieces fit there. Fill them early, while "
                 "the open middle can still take almost anything.",
        "level": C28,
        "steps": [
            {"title": "Spot the tightest cell",
             "caption": "Challenge 28, from the Challenge pack. The bottom-right corner touches just one other cell, "
                        "and fewer pieces can cover it than any other cell. Start there.",
             "alt": "An empty triangle-shaped board with its bottom-right corner cell lit up in yellow.",
             "scene": {"placed": [], "hint": [(6, 6)]}},
            {"title": "Only two pieces reach it",
             "caption": "Only two pieces can cover that corner: the yellow staircase and the lime L. The staircase has "
                        "the same steps as the shape's slanted edge.",
             "alt": "The corner cell lit up, with the yellow staircase and the lime L ringed in the tray.",
             "scene": {"placed": [], "hint": [(6, 6)], "tray_ring": ["f", "g"]}},
            {"title": "Fill it first",
             "caption": "Put the staircase in: it follows the edge with nothing left over, and every way to finish this "
                        "puzzle has it right here. The awkward piece is settled while the rest is still open.",
             "alt": "The yellow staircase placed in the bottom-right corner, along the slanted edge.",
             "scene": {"placed": _sol(C28, "f"), "ring": ["f"]}},
        ],
    },
    {
        "id": "no-small-pockets",
        "heading": "Never leave a small pocket",
        "intro": "A pocket is a gap shut off from the rest of the board. If it is smaller than the smallest piece "
                 "left, nothing can ever fill it.",
        "level": W2L28,
        "steps": [
            {"title": "A pocket in the corner",
             "caption": "Wrong move. The orange piece sits snugly against the left edge, but look below it: the corner "
                        "cell is cut off, with walls on two sides and orange on the other two.",
             "alt": "Marked as the wrong move: the orange piece on the left edge, with the bottom-left corner cell cut off and marked with a red cross.",
             "scene": {"placed": [("d", (2, 0), 0)], "wrong": [(4, 0)], "tag": ("Wrong move", "wrong")}},
            {"title": "Why it can't be filled",
             "caption": "That pocket is one cell, and the smallest piece left, the pink one, has two. Pieces can't "
                        "overlap or hang over the edge, so nothing will ever fill it, and the level can't be finished from here.",
             "alt": "Still the wrong move: the one-cell pocket marked in red, and the two-cell pink piece ringed in the tray.",
             "scene": {"placed": [("d", (2, 0), 0)], "wrong": [(4, 0)], "tray_ring": ["e"], "tag": ("Wrong move", "wrong")}},
            {"title": "Into the corner instead",
             "caption": "Drag it into the top-left corner instead. Now every empty cell is part of one open gap of "
                        "20 cells, and the level can still be finished.",
             "alt": "Marked as the right move: the orange piece in the top-left corner, with one open gap below and beside it.",
             "scene": {"placed": _sol(W2L28, "d"), "ring": ["d"], "tag": ("Right move", "right")}},
        ],
    },
    {
        "id": "count-the-cells",
        "heading": "Count the cells",
        "intro": "Every cell gets filled and every piece gets used, so the numbers must add up: for the whole board, "
                 "and for every gap you close off.",
        "level": L9,
        "steps": [
            {"title": "Add it up",
             "caption": "Level 9 of Sugar Hills Path has 30 cells, and its pieces have 5 + 6 + 4 + 4 + 3 + 2 + 6 = 30. "
                        "So any gap you close off must be filled exactly by pieces you still have.",
             "alt": "An empty six by five board above a tray of seven pieces, each marked with its number of cells.",
             "scene": {"placed": [], "counts": True}},
            {"title": "A gap of three",
             "caption": "Wrong move. With the small violet piece in the corner, the blue stick closes off 3 cells down "
                        "the left edge. The pieces left have 6, 6, 5, 4 and 2 cells: none has 3, and no mix of them adds up to 3.",
             "alt": "Marked as the wrong move: the blue stick one column in from the left edge, shutting a gap of three cells below the small violet piece.",
             "scene": {"placed": _sol(L9, "a") + [("f", (2, 1), 0)], "wrong": [(2, 0), (3, 0), (4, 0)],
                       "counts": True, "tag": ("Wrong move", "wrong")}},
            {"title": "Let the piece fill it",
             "caption": "That gap is the blue stick's own shape. Put the stick there instead, and the rest of the "
                        "board stays one open gap of 23 cells.",
             "alt": "Marked as the right move: the blue stick down the left edge, below the small violet piece.",
             "scene": {"placed": _sol(L9, "a", "f"), "ring": ["f"], "counts": True, "tag": ("Right move", "right")}},
        ],
    },
    {
        "id": "colour-dots",
        "heading": "Colour dots",
        "intro": "From World 3, some cells have a colour dot. A dot takes only a piece of its own colour, so the dots "
                 "tell you where pieces must go.",
        "level": W3L8,
        "steps": [
            {"title": "Read the dots",
             "caption": "Level 8 of Jelly Lagoon Shore. The star dot takes only the yellow piece, and the circle dot only "
                        "the lime one. Each piece shows its symbol too. Drop a piece on another colour's dot and it won't snap.",
             "alt": "A three by seven board with a yellow star dot and a lime circle dot lit up. The tray shows five pieces, each with its symbol.",
             "scene": {"placed": [], "hint": [(1, 3), (1, 5)], "tray_ring": ["b", "d"]}},
            {"title": "The lime piece has two places",
             "caption": "The lime piece is as tall as the board, so over its dot it has just two places. Against the "
                        "right edge, it leaves no thin strip behind it.",
             "alt": "The lime piece standing against the right edge, covering the circle dot.",
             "scene": {"placed": _sol(W3L8, "b"), "ring": ["b"]}},
            {"title": "Yellow over the star",
             "caption": "The star must be covered, and only the yellow piece may do it. Over the star it fits in four "
                        "places, and any of them works. We put it against the lime piece, at the top.",
             "alt": "The yellow piece placed at the top, next to the lime piece, covering the star dot.",
             "scene": {"placed": _sol(W3L8, "b", "d"), "ring": ["d"]}},
            {"title": "No dots left",
             "caption": "The rest of the board has no dots, so any piece may go there: pink down the left edge, orange "
                        "beside it, violet along the bottom. Every dot is covered by its own colour.",
             "alt": "The finished board: pink, orange, yellow, violet and lime pieces, each dot under its own colour.",
             "scene": {"placed": _sol(W3L8, "b", "d", "a", "c", "e")}},
        ],
    },
    {
        "id": "turning-pieces",
        "heading": "Turning pieces",
        "intro": "From World 5, some pieces carry the turn badge. Tap one in the tray and it turns a quarter turn "
                 "clockwise, as often as you like.",
        "level": W5L25,
        "steps": [
            {"title": "The turn badge",
             "caption": "Level 25 of Gumdrop Peaks Trail. The yellow staircase has the turn badge, the curved arrow in "
                        "its corner, so it turns when you tap it. Pieces without the badge never turn. As it starts, no "
                        "finished board has it this way round.",
             "alt": "An empty triangle-shaped board. In the tray, the yellow staircase with the turn badge is ringed.",
             "scene": {"placed": [], "tray_ring": ["c"]}},
            {"title": "One tap",
             "caption": "Tap it once: it turns a quarter turn clockwise. The top of the shape is a staircase of one, "
                        "two and three cells, and the piece doesn't match it yet.",
             "alt": "The yellow staircase in the tray after one tap, turned a quarter turn. The top three rows of the board are lit up.",
             "scene": {"placed": [], "tray_turns": {"c": 1}, "taps": 1, "tray_ring": ["c"],
                       "hint": [(0, 0), (1, 0), (1, 1), (2, 0), (2, 1), (2, 2)], "tag": ("1 tap", "info")}},
            {"title": "Two taps",
             "caption": "Tap it again. Now its steps match the top of the shape exactly: one cell, then two, then "
                        "three. That's half a turn from where it started.",
             "alt": "The yellow staircase in the tray after two taps, and the top three rows of the board lit up.",
             "scene": {"placed": [], "tray_turns": {"c": 2}, "taps": 2, "tray_ring": ["c"],
                       "hint": [(0, 0), (1, 0), (1, 1), (2, 0), (2, 1), (2, 2)], "tag": ("2 taps", "info")}},
            {"title": "In it goes",
             "caption": "Let go: turned twice, it fills the top three rows. The orange staircase has the same steps but "
                        "no badge, and it fits the bottom-right corner as it is. Turning pieces go back to the tray by "
                        "dragging, not a double-tap.",
             "alt": "The yellow staircase placed in the top three rows, and a faint ghost of the orange staircase in the bottom-right corner.",
             "scene": {"placed": [("c", (0, 0), 2)], "taps": 2, "ring": ["c"], "ghost": ("e", (3, 3), 0)}},
        ],
    },
    {
        "id": "undo",
        "heading": "Undo instead of forcing",
        "intro": "A piece that won't snap in never will, however you push it. Step back with Undo, or drag a "
                 "placed piece back to the tray, and look again.",
        "level": L16,
        "buttons": True,
        "steps": [
            {"title": "Stuck with one piece left",
             "caption": "Level 16 of Sugar Hills Path, one piece to go. The last gap has 3 cells and so does the blue "
                        "stick, but the gap bends. A piece only snaps when every cell is over an empty one, so it never will.",
             "alt": "A nearly full board with a bent gap of three cells at the right edge, and a blue stick of three cells left in the tray.",
             "scene": {"placed": [("b", (0, 0), 0), ("a", (1, 0), 0), ("e", (1, 2), 0), ("d", (3, 2), 0), ("c", (2, 5), 0)],
                       "wrong": [(1, 4), (1, 5), (2, 4)], "stuck": True}},
            {"title": "Tap Undo",
             "caption": "Tap Undo. The last piece you placed, the lime one, goes back to the tray. Undo has no limit "
                        "within a level, so you can step back as far as you need.",
             "alt": "Undo is ringed. The lime piece is back in the tray beside the blue stick, and the gap at the right edge is bigger.",
             "scene": {"placed": [("b", (0, 0), 0), ("a", (1, 0), 0), ("e", (1, 2), 0), ("d", (3, 2), 0)],
                       "press": "undo", "undone": "c",
                       "hint": [(1, 4), (1, 5), (2, 4), (2, 5), (3, 5)]}},
            {"title": "A straight gap",
             "caption": "Look again: stand the lime piece one column in from the right edge, and the edge is left as a "
                        "straight gap of 3, the blue stick's shape. Not sure which piece is wrong? Hint outlines the one "
                        "in the way, at no cost.",
             "alt": "The lime piece one column in from the right edge, and a faint ghost of the blue stick in the straight gap along the edge.",
             "scene": {"placed": [("b", (0, 0), 0), ("a", (1, 0), 0), ("e", (1, 2), 0), ("d", (3, 2), 0), ("c", (1, 4), 0)],
                       "ring": ["c"], "ghost": ("f", (1, 5), 0)}},
        ],
    },
]


def _layout(section):
    lv = section["level"]
    counts = any(st["scene"].get("counts") for st in section["steps"])
    return Layout(lv, counts=counts, buttons=section.get("buttons", False))


def guide(asset_url):
    """The page dict (guides/__init__.py). Pictures are pure SVG, so `asset_url` is unused."""
    sections = []
    for sec in SECTIONS:
        lay = _layout(sec)
        sections.append({
            "id": sec["id"],
            "heading": sec["heading"],
            "intro": sec["intro"],
            "steps": [{"title": st["title"], "caption": st["caption"], "alt": st["alt"],
                       "svg": render(st["scene"], lay, st["alt"])} for st in sec["steps"]],
        })
    return {
        "title": "Shapelings, step by step",
        "lede": "One real level solved a piece at a time, with the reason for every move. Then the tricks: tight "
                "spots first, no small pockets, counting cells, colour dots, turning pieces and Undo.",
        "sections": sections,
    }


# ---------------------------------------------------------------------------
# check(): every picture and every reason, recomputed
# ---------------------------------------------------------------------------

def _board(level, scene):
    return Board(level, scene.get("placed", ()))


def _check_level_data():
    for lid, data in LEVELS.items():
        world = data["world"]
        if lid.startswith("c"):
            assert lid == f"c{data['index']:03d}" == data["id"], lid
            path, key = os.path.join(GAME_CONTENT, "challenge.json"), "puzzles"
        else:
            assert lid == f"w{world:02d}-l{data['index']:03d}" == data["id"], lid
            path, key = os.path.join(GAME_CONTENT, f"world-{world:02d}.json"), "levels"
        lv = Level(lid)
        # The stored solution is a complete, legal board using every piece once.
        b = Board(lv, [(p, a, r) for p, (a, r) in lv.solution.items()])
        assert b.complete(), f"{lid}: stored solution does not fill the board"
        assert sorted(lv.tray_order) == sorted(lv.pieces), lid
        # vc5: colour dots arrive in World 3, turning pieces in World 5 (enContent.ts WORLDS).
        assert all(p["rotatable"] is False for p in data["pieces"]) or world >= 5, lid
        assert not lv.dots or world >= 3, lid
        if lid not in RETIRED and os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                game = {x["id"]: x for x in json.load(f)[key]}
            assert game[lid] == data, f"{lid} differs from the game's {path}"


def _check_scene(level, scene, caption):
    b = _board(level, scene)                        # legal placements (asserts inside)
    for pid, anchor, rot in b.placed:
        if rot:
            assert level.pieces[pid]["rotatable"], f"{level.id}: {pid} shown turned without a turn badge"
            assert re.search(r"\btap|\bturned\b", caption.lower()) and scene.get("taps", 0) % 4 == rot % 4, \
                f"{level.id}: {pid} placed turned but the caption does not say it was tapped that often"
        assert lv_shape_ok(level, pid, rot, b.cells[pid], anchor)
    for pid, rot in scene.get("tray_turns", {}).items():
        assert pid in b.left and level.pieces[pid]["rotatable"], pid
        assert rot == scene.get("taps", 0) % 4 and "tap" in caption.lower(), (level.id, pid, rot)
    if scene.get("ghost"):
        pid, anchor, rot = scene["ghost"]
        assert pid in b.left, f"ghost of a placed piece {pid}"
        assert rot % 4 == scene.get("tray_turns", {}).get(pid, 0) % 4, "the ghost is turned like the tray piece"
        assert level.allowed(pid, level.cells_of(pid, anchor, rot), b.filled), f"ghost of {pid} does not fit"
    for pid in scene.get("ring", ()):
        assert pid in b.cells, f"ring around unplaced {pid}"
    for pid in scene.get("tray_ring", ()):
        assert pid in b.left, f"tray ring on placed {pid}"
    for cell in scene.get("hint", ()):
        assert cell in level.cells, cell
    for cell in scene.get("wrong", ()):
        assert cell in b.empty, cell
    return b


def lv_shape_ok(level, pid, rot, cells, anchor):
    """A placed piece's cells are exactly the tray piece's shape (turned `rot` times), moved."""
    shape = level.shape(pid, rot)
    return normalise(cells) == shape and min(cells) == (anchor[0] + shape[0][0], anchor[1] + shape[0][1])


def _check_svg(svg):
    root = ET.fromstring(svg)
    assert root.tag.endswith("svg") and root.get("viewBox"), "svg needs a viewBox"
    assert root.get("role") == "img" and root.get("aria-label"), "the picture has its alt text"
    assert root.get("width") is None and root.get("height") is None, "no width/height on the svg"
    for el in root.iter():
        assert el.get("id") is None, "no id attributes"
        assert not el.tag.endswith("defs"), "no <defs>"
        assert not el.tag.endswith("image"), "no images"
        if el.tag.endswith("text"):
            assert el.get("font-family") == FONT, "text uses the site's font stack"
        for v in el.attrib.values():
            assert "url(" not in v, "nothing referenced by id"
    vb = [float(x) for x in root.get("viewBox").split()]
    assert 360 <= vb[2] <= 480, vb


def _check_words(text, where):
    assert "—" not in text and "–" not in text, f"{where}: no em or en dashes"
    for us in ("color", "center", "favorite", "gray"):
        assert us not in text.lower(), f"{where}: British spelling ({us})"
    assert not re.search(r"\bsquares?\b", text, re.I), f"{where}: Shapelings says cell, not square"


def _words(s):
    return len(s.split())


def _says(text, lv, pid, phrase):
    """The caption names this piece by the game's own word for its colour."""
    said = phrase.format(COLOUR_WORDS[lv.pieces[pid]["colour"]])
    assert said in text, f"{lv.id}: expected {said!r} for piece {pid} in {text!r}"


def check():
    _check_level_data()
    g = guide(lambda k: k)
    assert g["title"] and g["lede"]
    _check_words(g["lede"], "lede")
    ids = [s["id"] for s in g["sections"]]
    assert len(ids) == len(set(ids)) and ids[0] == "walkthrough"
    assert 3 <= len(ids) - 1 <= 6, "3 to 6 tricks"
    for sec, out in zip(SECTIONS, g["sections"]):
        heights = set()
        _check_words(sec["intro"], sec["id"])
        n = len(sec["steps"])
        assert (6 <= n <= 9) if sec["id"] == "walkthrough" else (2 <= n <= 4), (sec["id"], n)
        for st, o in zip(sec["steps"], out["steps"]):
            where = f'{sec["id"]}: {st["title"]}'
            assert 1 <= _words(st["caption"]) <= 45, f"{where}: caption is {_words(st['caption'])} words"
            assert _words(st["title"]) <= 6 and st["alt"], where
            for t in (st["caption"], st["title"], st["alt"]):
                _check_words(t, where)
            _check_svg(o["svg"])
            heights.add(ET.fromstring(o["svg"]).get("viewBox"))
            b = _check_scene(sec["level"], st["scene"], st["caption"])
            tag = st["scene"].get("tag", ("", ""))
            if tag[1] == "wrong":
                # Labelled in the picture and the alt text, and really a dead end.
                assert tag[0] == "Wrong move" and "wrong move" in st["alt"].lower(), where
                assert b.completions() == 0, f"{where}: a wrong move that can still be finished"
            elif st["scene"].get("stuck"):
                assert b.completions() == 0, where
            else:
                assert b.completions() >= 1, f"{where}: this board can no longer be finished"
            if tag[1] == "right":
                assert tag[0] == "Right move" and "right move" in st["alt"].lower(), where
        wrong = [st for st in sec["steps"] if st["scene"].get("tag", ("", ""))[1] == "wrong"]
        if wrong:
            assert wrong[0]["caption"].startswith("Wrong move."), sec["id"]
        assert len(heights) == 1, f"{sec['id']}: every picture in a carousel has the same size"
    _check_walkthrough()
    _check_corners()
    _check_pockets()
    _check_count()
    _check_dots()
    _check_turning()
    _check_undo()


def _steps(section_id):
    sec = next(s for s in SECTIONS if s["id"] == section_id)
    return sec["level"], [(st, _board(sec["level"], st["scene"])) for st in sec["steps"]]


def _check_walkthrough():
    lv, steps = _steps("walkthrough")
    assert lv.world == 1 and 5 <= len(lv.pieces) <= 7, "a World 1 level with 5 to 7 pieces"
    intro = SECTIONS[0]["intro"]
    assert "earlier version" in intro and f"{len(lv.cells)} cells" in intro and "six pieces" in intro and len(lv.pieces) == 6
    assert len(lv.solutions()) > 1 and "more than one way" in intro
    # Pieces go in one at a time, never moved, each step adding at most one; the tray loses them.
    prev = []
    for st, b in steps:
        assert b.placed[:len(prev)] == prev and len(b.placed) - len(prev) <= 1, st["title"]
        prev = b.placed
    first, last = steps[0][1], steps[-1][1]
    assert not first.placed and first.left == lv.tray_order
    # It ends on a full board using every piece exactly once, and it is the level's own stored answer.
    assert last.complete() and sorted(last.cells) == sorted(lv.pieces)
    assert {p: (a, r) for p, a, r in last.placed} == lv.solution, "ends on the stored solution"
    assert all(b.completions() >= 1 for _, b in steps), "every step can still be finished"
    s = {st["title"]: (st, b) for st, b in steps}
    width = lambda cells: max(c for _, c in cells) - min(c for _, c in cells) + 1
    bar = frozenset(BAR)
    stem = lv.cells - bar
    assert bar == {c for c in lv.cells if c[0] <= 1} and len(bar) == 10, "the T's bar: the top two rows"
    assert {c for _, c in stem} == {2, 3}, "a stem two cells wide"

    # 1. Count first: 24 cells; tray sizes in tray order.
    st, b = s["Count first"]
    sizes = [lv.pieces[p]["size"] for p in lv.tray_order]
    assert len(lv.cells) == sum(sizes) == 24 and sizes == [5, 3, 5, 2, 4, 5]
    assert "5 + 3 + 5 + 2 + 4 + 5 = 24" in st["caption"]

    # 2. The two pieces three cells wide (the only ones wider than the stem) always reach into the bar.
    st, b = s["Wide pieces go in the bar"]
    wide = sorted(p for p in lv.pieces if width(lv.shape(p)) > 2)
    assert wide == ["a", "d"] == sorted(st["scene"]["tray_ring"])
    assert all(width(lv.shape(p)) == 3 for p in wide)
    assert all(cells & bar for p in wide for _, _, cells in lv.positions(p))
    assert frozenset(st["scene"]["hint"]) == bar
    assert sorted(p for p in lv.pieces if lv.pieces[p]["colour"] == "pink") == ["d", "e"]
    assert lv.pieces["d"]["size"] > lv.pieces["e"]["size"], "the big pink piece and the pink stick"
    _says(st["caption"], lv, "a", "The {} piece")
    _says(st["caption"], lv, "d", "the big {} piece")

    # 3. The big pink piece: three places; the two further right cut off cells at an end of the bar
    #    that the pieces left can't fill; only the top-left corner can be finished.
    st, b = s["The fussy piece first"]
    spots = lv.positions("d")
    assert len(spots) == 3 and "three places" in st["caption"]
    assert (0, 0) in b.cells["d"] and b.cells["d"] in [c for _, _, c in spots]
    rest = [p for p in lv.tray_order if p != "d"]
    for _, _, cells in spots:
        if cells == b.cells["d"]:
            continue
        assert min(c for _, c in cells) > min(c for _, c in b.cells["d"]), "moved right"
        assert not lv.solutions(cells, rest), "a spot further right can't be finished"
        ends = [g for g in regions(lv.cells - cells) if g <= bar and any(c in (0, lv.cols - 1) for _, c in g)]
        assert ends and any(not can_fill(lv, g, rest, cells) for g in ends), "cells cut off at an end of the bar"
    _says(st["caption"], lv, "d", "The big {} piece")

    # 4. With it in, the green piece has one place, the rest of the bar, which is then full.
    st, b = s["Only one place left"]
    before = Board(lv, b.placed[:-1])
    assert [c for _, _, c in lv.positions("a", before.filled)] == [b.cells["a"]]
    assert b.cells["a"] | b.cells["d"] == bar
    _says(st["caption"], lv, "a", "the {} piece fits")

    # 5. The orange L: wherever it goes in the stem, its long arm leaves a strip one cell wide and three
    #    long beside it, which only the pink stick (a column of three) can fill. We put it at the bottom.
    st, b = s["An L needs a partner"]
    before = Board(lv, b.placed[:-1])
    assert lv.shape("c") == ((0, 0), (0, 1), (1, 0), (2, 0), (3, 0)), "an L: a column of four and one beside its top"
    assert lv.shape("e") == ((0, 0), (1, 0), (2, 0)), "the pink stick: a column of three"
    others = [p for p in before.left if p != "c"]
    for _, _, cells in lv.positions("c", before.filled):
        assert cells <= stem
        arm = [(r, cc) for r, cc in cells if (r, cc + 1) not in cells]
        strip = frozenset((r, cc + 1) for r, cc in arm if (r, cc + 1) in lv.cells)
        assert len(strip) == 3 and len({cc for _, cc in strip}) == 1, "a strip one cell wide, three long"
        for x in strip:
            assert {p for p, *_ in lv.options(x, before.filled | cells, others)} == {"e"}, "only the pink stick"
        assert lv.solutions(before.filled | cells, others), "any of the L's places can be finished"
    assert max(r for r, _ in b.cells["c"]) == lv.rows - 1, "at the bottom"
    arm = [(r, cc) for r, cc in b.cells["c"] if (r, cc + 1) not in b.cells["c"]]
    assert frozenset(st["scene"]["hint"]) == frozenset((r, cc + 1) for r, cc in arm if (r, cc + 1) in lv.cells)
    _says(st["caption"], lv, "c", "the {} L")
    _says(st["caption"], lv, "e", "the {} stick")

    # 6. The pink stick: three places, only the strip can be finished; the two fill the bottom four rows.
    st, b = s["The stick beside it"]
    before = Board(lv, b.placed[:-1])
    spots = [c for _, _, c in lv.positions("e", before.filled)]
    good = [c for c in spots if lv.solutions(before.filled | c, [p for p in before.left if p != "e"])]
    assert len(spots) == 3 and good == [b.cells["e"]] and "three places" in st["caption"]
    assert b.cells["c"] | b.cells["e"] == {c for c in stem if c[0] >= lv.rows - 4}
    _says(st["caption"], lv, "e", "The {} stick")

    # 7. Six cells left at the top of the stem; the yellow block and the violet piece fill them either way round.
    st, b = s["Two pieces, two ways"]
    before = Board(lv, b.placed[:-1])
    (gap,) = before.gaps()
    assert len(gap) == 6 and gap <= stem and min(r for r, _ in gap) == 2 and before.completions() == 2
    assert sorted(before.left) == ["b", "f"]
    assert frozenset(st["scene"]["hint"]) == b.empty == b.level.cells_of("b", *lv.solution["b"])
    assert min(r for r, _ in b.cells["f"]) > max(r for r, _ in b.empty), "the yellow block lower down"
    assert lv.shape("f") == ((0, 0), (0, 1), (1, 0), (1, 1))
    _says(st["caption"], lv, "f", "the {} block")
    _says(st["caption"], lv, "b", "the {} piece fill")

    # 8. The violet piece, the smallest, fills the last pair.
    st, b = s["Level complete"]
    assert lv.pieces["b"]["size"] == 2 == min(p["size"] for p in lv.pieces.values()) and b.complete()
    _says(st["caption"], lv, "b", "The {} piece fills")


def _is(lv, pid, kind):
    s = lv.shape(pid)
    if kind == "plus":
        assert s == ((0, 1), (1, 0), (1, 1), (1, 2), (2, 1)), pid
    else:  # a T: a row of three with one cell above or below its middle
        rows = sorted({r for r, _ in s})
        assert len(s) == 4 and len(rows) == 2 and sorted(len([1 for r, _ in s if r == x]) for x in rows) == [1, 3], pid


def _check_corners():
    lv, steps = _steps("corners-first")
    (s1, b1), (s2, b2), (s3, b3) = steps
    corner = (6, 6)
    assert lv.title in s1["caption"] and len(lv.neighbours(corner)) == 1
    pieces = {c: {p for p, *_ in lv.options(c, b1.filled, b1.left)} for c in lv.cells}
    assert len(pieces[corner]) < min(len(v) for c, v in pieces.items() if c != corner), "fewest pieces can cover it"
    opts = {p for p, *_ in lv.options(corner, b2.filled, b2.left)}
    assert opts == {"f", "g"} == set(s2["scene"]["tray_ring"])
    assert lv.shape("f") == ((0, 0), (1, 0), (1, 1), (2, 0), (2, 1), (2, 2))
    assert lv.shape("g") == ((0, 0), (1, 0), (1, 1))
    _says(s2["caption"], lv, "f", "{} staircase")
    _says(s2["caption"], lv, "g", "{} L")
    # It follows the slanted edge: every cell it covers is on or below the diagonal, nothing left over.
    staircase = b3.cells["f"]
    assert staircase == {(r, c) for (r, c) in lv.cells if r >= 4 and c >= 4}
    assert all(p["f"] == staircase for p in lv.solutions()), "every finish has it here"


def _check_pockets():
    lv, steps = _steps("no-small-pockets")
    (s1, b1), (s2, b2), (s3, b3) = steps
    pocket = frozenset(s1["scene"]["wrong"])
    assert pocket in b1.gaps() and len(pocket) == 1
    (cell,) = pocket
    assert cell in ((0, 0), (0, lv.cols - 1), (lv.rows - 1, 0), (lv.rows - 1, lv.cols - 1)), "a corner cell"
    assert all(n in b1.cells["d"] for n in lv.neighbours(cell)) and len(lv.neighbours(cell)) == 2
    assert min(c for _, c in b1.cells["d"]) == 0, "against the left edge"
    _says(s1["caption"], lv, "d", "{} piece sits")
    _says(s1["caption"], lv, "d", "and {} on the other two")
    smallest = min(lv.pieces[p]["size"] for p in b2.left)
    assert [p for p in b2.left if lv.pieces[p]["size"] == smallest] == ["e"] == s2["scene"]["tray_ring"]
    assert smallest == 2 > len(pocket) and "has two" in s2["caption"]
    _says(s2["caption"], lv, "e", "the {} one")
    assert not can_fill(lv, pocket, b2.left, b2.filled), "the pocket really can't be filled"
    assert b2.completions() == 0
    assert (0, 0) in b3.cells["d"] and [len(g) for g in b3.gaps()] == [20] and b3.completions() >= 1


def _check_count():
    lv, steps = _steps("count-the-cells")
    (s1, b1), (s2, b2), (s3, b3) = steps
    sizes = [lv.pieces[p]["size"] for p in lv.tray_order]
    assert lv.title in s1["caption"] and len(lv.cells) == sum(sizes) == 30
    assert "5 + 6 + 4 + 4 + 3 + 2 + 6 = 30" in s1["caption"] and sizes == [5, 6, 4, 4, 3, 2, 6]
    gap = frozenset(s2["scene"]["wrong"])
    assert gap in b2.gaps() and len(gap) == 3 and all(c == 0 for _, c in gap), "3 cells down the left edge"
    # The small violet piece (the other violet one is bigger) sits in the corner; the blue stick is a
    # column of three (the other blue piece is not).
    violet = sorted((lv.pieces[p]["size"], p) for p in lv.pieces if lv.pieces[p]["colour"] == "violet")
    assert violet[0][1] == "a" and violet[0][0] < violet[-1][0] and (0, 0) in b2.cells["a"]
    assert lv.shape("f") == ((0, 0), (1, 0), (2, 0)) and lv.shape("e") != lv.shape("f")
    _says(s2["caption"], lv, "a", "small {} piece in the corner")
    _says(s2["caption"], lv, "f", "the {} stick closes off")
    _says(s3["caption"], lv, "f", "the {} stick's own shape")
    left_sizes = sorted((lv.pieces[p]["size"] for p in b2.left), reverse=True)
    assert left_sizes == [6, 6, 5, 4, 2] and "6, 6, 5, 4 and 2" in s2["caption"]
    assert 3 not in left_sizes and 3 not in subset_sums(left_sizes)
    assert not can_fill(lv, gap, b2.left, b2.filled) and b2.completions() == 0
    assert b3.cells["f"] == gap and normalise(gap) == lv.shape("f")
    assert [len(g) for g in b3.gaps()] == [23] and b3.completions() >= 1


def _check_dots():
    lv, steps = _steps("colour-dots")
    (s1, b1), (s2, b2), (s3, b3), (s4, b4) = steps
    assert lv.world == 3 and lv.title in s1["caption"]          # vc5: colour dots from World 3
    assert lv.dots == {(1, 3): "yellow", (1, 5): "lime"} and sorted(s1["scene"]["hint"]) == sorted(lv.dots)
    assert SYMBOL_OF["yellow"] == "star" and SYMBOL_OF["lime"] == "circle"
    for colour in lv.dots.values():
        assert [p for p in lv.pieces if lv.pieces[p]["colour"] == colour] in (["b"], ["d"])
    assert {lv.pieces[p]["colour"] for p in s1["scene"]["tray_ring"]} == {"yellow", "lime"}
    _says(s1["caption"], lv, "d", "star dot takes only the {} piece")
    _says(s1["caption"], lv, "b", "circle dot only the {} one")
    _says(s2["caption"], lv, "b", "The {} piece is as tall")
    _says(s3["caption"], lv, "d", "only the {} piece may")
    for pid in lv.pieces:                 # no piece of another colour can ever cover a dot
        for _, _, cells in lv.positions(pid):
            assert all(lv.dots[c] == lv.pieces[pid]["colour"] for c in cells if c in lv.dots)
    # The lime piece: as tall as the board, two places over its dot; the right edge leaves no strip.
    assert max(r for r, _ in lv.shape("b")) + 1 == lv.rows
    spots = [c for _, _, c in lv.positions("b", b1.filled) if (1, 5) in c]
    assert len(spots) == 2 and b2.cells["b"] in spots and max(c for _, c in b2.cells["b"]) == lv.cols - 1
    assert [len(g) for g in b2.gaps()] == [15]
    other = next(c for c in spots if c != b2.cells["b"])
    strips = [g for g in regions(lv.cells - other) if len({c for _, c in g}) == 1]
    assert len(strips) == 1 and len(next(iter(strips))) == 3
    # Yellow: must cover the star; four places, any of them finishes; we take the top one by the lime piece.
    spots = [c for _, _, c in lv.positions("d", b2.filled) if (1, 3) in c]
    assert len(spots) == 4
    for c in spots:
        assert lv.solutions(b2.filled | c, [p for p in b2.left if p != "d"])
    d = b3.cells["d"]
    assert d in spots and min(r for r, _ in d) == 0 and any((r, c + 1) in b3.cells["b"] for r, c in d)
    # The rest: pink down the left edge, orange beside it, violet along the bottom; dots honoured.
    assert b4.complete() and {p: (a, r) for p, a, r in b4.placed} == lv.solution
    assert b4.cells["a"] == {(r, 0) for r in range(3)}
    assert all(c == 1 for _, c in b4.cells["c"]), "orange beside the pink"
    assert all(r == 2 for r, _ in b4.cells["e"])
    _says(s4["caption"], lv, "a", "{} down the left edge")
    _says(s4["caption"], lv, "c", "{} beside it")
    _says(s4["caption"], lv, "e", "{} along the bottom")
    for cell, colour in lv.dots.items():
        owner = next(p for p, cs in b4.cells.items() if cell in cs)
        assert lv.pieces[owner]["colour"] == colour


def _check_turning():
    lv, steps = _steps("turning-pieces")
    (s1, b1), (s2, b2), (s3, b3), (s4, b4) = steps
    assert lv.world == 5 and lv.title in s1["caption"]          # vc5: turning pieces from World 5
    assert [p for p in lv.pieces if lv.pieces[p]["rotatable"]] == ["c"] == s1["scene"]["tray_ring"]
    _says(s1["caption"], lv, "c", "The {} staircase has the turn badge")
    # As it starts, no finished board has it this way round.
    assert all(normalise(sol["c"]) != lv.shape("c", 0) for sol in lv.solutions())
    top = frozenset(c for c in lv.cells if c[0] <= 2)
    assert sorted(top) == sorted(s2["scene"]["hint"]) and [sum(1 for r, _ in top if r == x) for x in range(3)] == [1, 2, 3]
    # One tap: a quarter turn clockwise (squareGrid rotateOnce), not yet the top's shape.
    one = rotate(lv.shape("c", 0), 1)
    assert one == lv.shape("c", 1) != normalise(top)
    # Two taps: the top's shape, half a turn from the start.
    assert rotate(one, 1) == lv.shape("c", 2) == normalise(top) == rotate(lv.shape("c", 0), 2)
    assert frozenset(s3["scene"]["hint"]) == top
    # In it goes: the top three rows, and the level can still be finished.
    assert b4.cells["c"] == top and b4.completions() >= 1
    # The orange staircase: same steps, no badge, fits the bottom-right corner unturned, and
    # the level can still be finished with both there.
    assert not lv.pieces["e"]["rotatable"]
    _says(s4["caption"], lv, "e", "The {} staircase has the same steps but no badge")
    assert lv.shape("e") == normalise(top)
    pid, anchor, rot = s4["scene"]["ghost"]
    corner = frozenset(c for c in lv.cells if c[0] >= 3 and c[1] >= 3)
    assert pid == "e" and rot == 0 and lv.cells_of(pid, anchor, rot) == corner
    assert (lv.rows - 1, lv.cols - 1) in corner and normalise(corner) == normalise(top)
    assert lv.solutions(b4.filled | corner, [p for p in b4.left if p != "e"])


def _check_undo():
    lv, steps = _steps("undo")
    (s1, b1), (s2, b2), (s3, b3) = steps
    assert lv.title in s1["caption"] and b1.left == ["f"]
    gap = frozenset(s1["scene"]["wrong"])
    assert b1.gaps() == [gap] and len(gap) == lv.pieces["f"]["size"] == 3
    assert lv.shape("f") == ((0, 0), (1, 0), (2, 0)), "the blue stick: a column of three"
    assert len({r for r, _ in gap}) > 1 and len({c for _, c in gap}) > 1, "the gap bends"
    assert normalise(gap) != lv.shape("f")
    _says(s1["caption"], lv, "f", "so does the {} stick")
    assert not lv.positions("f", b1.filled), "the blue stick fits nowhere"
    # Undo takes back the last placement: the lime piece.
    assert b1.placed[-1][0] == "c" == s2["scene"]["undone"] and b2.placed == b1.placed[:-1]
    assert b2.left == [p for p in lv.tray_order if p in ("c", "f")]
    _says(s2["caption"], lv, "c", "the {} one, goes back")
    _says(s3["caption"], lv, "c", "stand the {} piece")
    _says(s3["caption"], lv, "f", "the {} stick's shape")
    assert frozenset(s2["scene"]["hint"]) == b2.empty
    # Look again: the lime piece one column in from the right edge leaves the edge as a straight gap of 3.
    assert b3.placed[:-1] == b2.placed and b3.cells["c"] != b1.cells["c"]
    assert all(c == lv.cols - 2 for _, c in b3.cells["c"]), "one column in from the right edge"
    (rest,) = b3.gaps()
    assert len(rest) == 3 and all(c == lv.cols - 1 for _, c in rest), "a straight gap along the edge"
    assert lv.cells_of(*s3["scene"]["ghost"]) == rest and normalise(rest) == lv.shape("f")
    assert b3.completions() == 1
