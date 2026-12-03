"""Lumiwire, step by step: real Journey levels solved one picture at a time.

Everything here is a Python copy of the game's own rules (Desktop/Projects/lumiwire):

  level data     src/content/levels/journey.json, copied verbatim into LEVELS below
                 (packed form, src/engine/levelCodec.ts: each wire is its start cell in
                 base 36 and a string of u/d/l/r moves, j = jump through a via)
  board          src/engine/board.ts      dead chips, cut traces, wrap-around edges
  play graph     src/engine/graph.ts      a bridge is two nodes (across and down), a via
                                          is an extra edge between its two pads
  obstacle rules src/engine/obstacles.ts  relay / solder masks, forced joints, fuses
  legal drags    src/engine/paths.ts      isLegalTrail
  solver         src/engine/solver.ts     countPipeSolutions (same three prunes)
  Perfect        src/engine/strokes.ts, src/state/progression.ts (vc9: a level is Perfect when no
                 joined wire was changed and no wire was revealed; stars are gone)
  look           src/theme/tokens.dark.ts, src/theme/board.ts, src/board/render/*.tsx,
                 src/board/glyphs.ts (the dark "Soft slate and gold" theme, as in the
                 site's screenshots images/lumiwire/screen-1.png and screen-3.png)

Levels used (all real Journey levels, solutions as shipped):
  14   Mainboard       walk-through and the Perfect section (6 pairs, 6x6)
  51   Power Grid      dead chips          201  Orbit      relays
  101  Neon District   cut traces          251  Deep Core  soldered traces
  151  Server Farm     fuses               301  Quantum    bridges
  351  Nebula          vias                371  Nebula     wrap-around edges
  401  Cryo Lab        keyed cells (11x11; two of its pictures show only the part around the keys)
Each is the level where the site's obstacle table (content_lumiwire.OBSTACLES) says the trick arrives:
nine tricks across chapters 2-9 (chapter 10, Singularity, brings no new one).

guide(asset_url) returns the page dict (guides/__init__.py); check() raises
AssertionError if any picture or caption teaches something false: every reason a caption
gives is re-derived here by exhaustive route search under the game's rules.
"""

import json
import math
import os
import re
from xml.sax.saxutils import escape

# ---------------------------------------------------------------------------
# Level data: copied from the game's src/content/levels/journey.json ("levels"),
# Journey level n is levels[n - 1]. Levels 1-400 are unchanged since Phase 8; levels 401-500
# (chapters 9-10, Cryo Lab and Singularity) arrived in commit a2e8bc7 on 26 Nov 2026.
# ---------------------------------------------------------------------------

LEVELS = {
    14: {"i": "j-0014", "w": 6, "h": 6, "s": ["2.drrdr", "b.ull", "k.luuu", "m.rddlllul", "0.dddddr", "s.luul"], "d": 65.1},
    51: {"i": "j-0051", "w": 6, "h": 6, "s": ["5.llld", "0.dddddrru", "p.urrr", "s.ld", "z.uuuulldll"], "x": "1,7,g,y", "d": 67.1},
    101: {"i": "j-0101", "w": 7, "h": 7, "s": ["0.d", "b.ull", "1.drrdrdd", "l.urr", "n.dll", "5.rdddlddllu", "y.ddllllulld"], "x": "c,j,m,o,17", "c": "x-y", "d": 75.5},
    151: {"i": "j-0151", "w": 8, "h": 8, "s": ["d.ulllllddd", "6.dddd", "t.ulullld", "v.uuu", "1m.uuuuru", "1l.uuu", "18.lu", "1a.rddll", "1k.uu", "1n.urruulu"], "x": "i,p,w,13,1i,1o", "o": [{"kind": "fuse", "socketCell": 17, "poweredBy": 4}], "d": 81.2},
    201: {"i": "j-0201", "w": 9, "h": 9, "s": ["6.llllllddrdd", "8.dlddlld", "n.lulll", "e.rd", "k.rdr", "r.dddrrddl", "z.ddddlllluul", "1p.uul", "1a.rurr", "1n.ru", "1s.l", "26.lllu"], "x": "7,q,t,1e,1l,20,27,28", "o": [{"kind": "relay", "cell": 17, "pair": 1}], "d": 86.3},
    251: {"i": "j-0251", "w": 9, "h": 9, "s": ["2.rdrddrd", "f.urrdd", "0.ddddr", "l.lul", "5.ddrddrrddlddr", "z.lu", "s.rrddddl", "1g.ldllu", "12.ddlddrr", "20.uuur", "1v.drru"], "x": "1,4,g,j,14,1e,1w,1z", "o": [{"kind": "solder", "pair": 2, "cells": [9, 18, 27]}], "d": 86.6},
    301: {"i": "j-0301", "w": 10, "h": 10, "s": ["6.llllddrddl", "0.rdrrrrrrur", "j.dldldd", "o.dddlld", "r.lld", "a.dddddr", "1f.uur", "1s.ldlldld", "22.ruuuru", "13.ddldllddrd", "2a.rrr", "2o.lllll", "2r.uuu"], "x": "9,i,l,1c,1k,1y,25,26,2g,2q", "o": [{"kind": "bridge", "cell": 12}], "d": 95.3},
    351: {"i": "j-0351", "w": 10, "h": 10, "s": ["d.ulll", "2a.djll", "a.rddrdd", "c.drruu", "9.dlld", "u.drddr", "22.uuluurru", "1c.u", "1w.ululuuulu", "1o.dd", "23.u", "2e.ldlluullddl", "2r.lluuluulul", "2g.ruuuuu"], "x": "k,s,t,11,1e,1r,1v,26,2c,2o", "o": [{"kind": "via", "a": 8, "b": 92}], "d": 100.9},
    371: {"i": "j-0371", "w": 10, "h": 10, "s": ["4.rr", "9.djrru", "k.uurrrddddr", "i.drdrruru", "z.l", "16.dllul", "o.rrdddlll", "1o.dddrr", "1v.rddlllu", "2b.lluurrrrr", "2c.ull", "2l.rrrrrruuuululuu"], "x": "8,b,e,w,12,15,19,1l,24,25", "o": [{"kind": "via", "a": 15, "b": 19}], "wr": 1, "d": 110.9},
    401: {"i": "j-0401", "w": 11, "h": 11, "s": ["1.rrrrdd", "6.drur", "0.drrrrddrr", "9.dl", "x.dddrdrr", "1d.llulur", "1w.uluuu", "1m.drrdrrdrrrdd", "1n.rrrdrrruuuu", "1r.ruuullddr", "2f.ll", "2i.llu", "2l.rddl", "32.urrruru", "33.rrrur", "39.u"], "x": "a,l,m,s,15,1a,1e,20,2z,30,3a,3b", "o": [{"kind": "keyed", "cell": 35, "pair": 5}, {"kind": "keyed", "cell": 24, "pair": 5}], "d": 104.7},
}

# Where the game keeps its level file; check() compares LEVELS with it when it is there.
GAME_JOURNEY = os.path.join(os.path.expanduser("~"), "Desktop", "Projects", "lumiwire",
                            "src", "content", "levels", "journey.json")


# ---------------------------------------------------------------------------
# The engine: board, play graph, constraints (ports of src/engine/*.ts)
# ---------------------------------------------------------------------------

def _b36(t):
    return int(t, 36)


class Level:
    """A decoded Journey level (unpackLevel + buildGraph + constraintsOf)."""

    def __init__(self, number, packed):
        self.number = number
        self.id = packed["i"]
        assert self.id == f"j-{number:04d}", (number, self.id)
        self.w, self.h = packed["w"], packed["h"]
        self.cell_count = self.w * self.h
        self.dead = {_b36(t) for t in packed.get("x", "").split(",") if t}
        self.cuts = set()
        for t in packed.get("c", "").split(","):
            if t:
                a, b = t.split("-")
                self.cuts.add(frozenset((_b36(a), _b36(b))))
        self.wrap = packed.get("wr") == 1
        self.obstacles = [dict(o) for o in packed.get("o", [])]
        self._build_graph()
        self._build_constraints()
        self.solution = [self._decode_path(code) for code in packed["s"]]
        self.pairs = [(p[0], p[-1]) for p in self.solution]
        self.sockets = {}
        for i, (a, b) in enumerate(self.pairs):
            self.sockets[a] = i
            self.sockets[b] = i

    # -- geometry (board.ts geometryOf) --
    def rc(self, cell):
        return divmod(cell, self.w)

    def cell(self, row, col):
        return row * self.w + col

    def is_open(self, cell):
        return 0 <= cell < self.cell_count and cell not in self.dead

    def _base_neighbours(self, cell):
        """Open neighbours of an open cell, in the engine's order (up, left, right, down)."""
        if not self.is_open(cell):
            return []
        w, h = self.w, self.h
        row, col = divmod(cell, w)
        out = []

        def consider(nxt):
            if self.is_open(nxt) and frozenset((cell, nxt)) not in self.cuts:
                out.append(nxt)
        if row > 0:
            consider(cell - w)
        if col > 0:
            consider(cell - 1)
        elif self.wrap and w > 2:
            consider(cell + w - 1)
        if col < w - 1:
            consider(cell + 1)
        elif self.wrap and w > 2:
            consider(cell - w + 1)
        if row < h - 1:
            consider(cell + w)
        return out

    def same_row(self, a, b):
        return a // self.w == b // self.w

    # -- play graph (graph.ts buildGraph) --
    def _build_graph(self):
        n_cells = self.cell_count
        self.bridges = sorted(o["cell"] for o in self.obstacles if o["kind"] == "bridge")
        self.node_count = n_cells + len(self.bridges)
        self.vnode_of = {cell: n_cells + k for k, cell in enumerate(self.bridges)}
        self.via_of = {}
        for o in self.obstacles:
            if o["kind"] == "via":
                self.via_of[o["a"]] = o["b"]
                self.via_of[o["b"]] = o["a"]
        self.cell_of = list(range(n_cells)) + list(self.bridges)
        self.usable = [self.is_open(self.cell_of[n]) for n in range(self.node_count)]

        def landing(frm, to):
            v = self.vnode_of.get(to)
            return v if v is not None and not self.same_row(frm, to) else to

        nb = [[] for _ in range(self.node_count)]
        for cell in range(n_cells):
            v = self.vnode_of.get(cell)
            for nxt in self._base_neighbours(cell):
                if v is None or self.same_row(cell, nxt):
                    nb[cell].append(landing(cell, nxt))
                else:
                    nb[v].append(landing(cell, nxt))
            partner = self.via_of.get(cell)
            if partner is not None and self.is_open(cell) and self.is_open(partner):
                nb[cell].append(partner)
        self.neighbours = nb

    # -- constraints (obstacles.ts constraintsOf) --
    def _build_constraints(self):
        self.only = [-1] * self.node_count
        self.forced = [[] for _ in range(self.node_count)]
        for o in self.obstacles:
            if o["kind"] == "via":
                self.forced[o["a"]].append(o["b"])
                self.forced[o["b"]].append(o["a"])
            elif o["kind"] in ("relay", "keyed"):
                self.only[o["cell"]] = o["pair"]
            elif o["kind"] == "solder":
                cells = o["cells"]
                for i, c in enumerate(cells):
                    self.only[c] = o["pair"]
                    if i > 0:
                        self.forced[c].append(cells[i - 1])
                        self.forced[cells[i - 1]].append(c)
        self.constraints_active = any(x != -1 for x in self.only) or any(self.forced)

    # -- codec (levelCodec.ts decodePath) --
    def _decode_path(self, code):
        w = self.w
        start, _, moves = code.partition(".")
        cell = _b36(start)
        out = [cell]
        for m in moves:
            if m == "j":
                cell = self.via_of[cell]
                out.append(cell)
                continue
            col = cell % w
            vertical = m in "ud"
            if m == "u":
                cell -= w
            elif m == "d":
                cell += w
            elif m == "l":
                cell = cell + w - 1 if col == 0 else cell - 1
            else:
                cell = cell - w + 1 if col == w - 1 else cell + 1
            v = self.vnode_of.get(cell)
            out.append(v if vertical and v is not None else cell)
        return out

    def adjacent(self, a, b):
        return b in self.neighbours[a]

    def is_via_jump(self, a, b):
        return a < self.cell_count and b < self.cell_count and self.via_of.get(a) == b

    # -- rules --
    def is_walk(self, nodes):
        """graph.ts isGraphWalk: legal steps, usable nodes, no repeats."""
        if not nodes:
            return False
        seen = set()
        for i, n in enumerate(nodes):
            if not (0 <= n < self.node_count) or not self.usable[n] or n in seen:
                return False
            seen.add(n)
            if i > 0 and not self.adjacent(nodes[i - 1], n):
                return False
        return True

    def honours(self, pair, path):
        """obstacles.ts pathHonours: masks on every node, forced joints consecutive."""
        index = {n: i for i, n in enumerate(path)}
        for i, n in enumerate(path):
            if self.only[n] not in (-1, pair):
                return False
            for f in self.forced[n]:
                j = index.get(f)
                if j is None or abs(j - i) != 1:
                    return False
        return True

    def legal_trail(self, pair, cells, dark=()):
        """paths.ts isLegalTrail: a drag the board accepts for this pair."""
        a, b = self.pairs[pair]
        if not cells or cells[0] not in (a, b) or cells[0] in dark:
            return False
        partner = b if cells[0] == a else a
        seen = set()
        for i, n in enumerate(cells):
            if not (0 <= n < self.node_count) or not self.usable[n] or n in seen:
                return False
            seen.add(n)
            if i > 0 and not self.adjacent(cells[i - 1], n):
                return False
            if i > 0 and n in self.sockets:
                if n != partner or i != len(cells) - 1 or n in dark:
                    return False
            if self.constraints_active:
                if self.only[n] not in (-1, pair):
                    return False
                f = self.forced[n]
                if i > 0 and len(f) == 2 and cells[i - 1] not in f:
                    return False
            via = self.via_of.get(n) if n < self.cell_count else None
            if via is not None and 0 < i < len(cells) - 1:
                if cells[i - 1] != via and cells[i + 1] != via:
                    return False
        return True

    def connects(self, pair, path):
        a, b = self.pairs[pair]
        return len(path) >= 2 and {path[0], path[-1]} == {a, b}

    def fuses(self):
        return [o for o in self.obstacles if o["kind"] == "fuse"]

    def blown(self, wires):
        """obstacles.ts blowFuses from nothing blown: fused sockets whose powering pair is connected."""
        return {o["socketCell"] for o in self.fuses()
                if o["poweredBy"] in wires and self.connects(o["poweredBy"], wires[o["poweredBy"]])}


LEVEL_CACHE = {}


def level(n):
    if n not in LEVEL_CACHE:
        LEVEL_CACHE[n] = Level(n, LEVELS[n])
    return LEVEL_CACHE[n]


# ---------------------------------------------------------------------------
# The solver (solver.ts countPipeSolutions), able to start from wires already laid
# ---------------------------------------------------------------------------

EMPTY, DEAD = -1, -2


class Search:
    """The solver's state: grid owner per node, each pair's head and target, done flags.

    `laid` maps pair -> a wire already on the board, drawn from one of its sockets.
    """

    def __init__(self, lv, laid=None):
        self.lv = lv
        self.grid = [EMPTY if lv.usable[n] else DEAD for n in range(lv.node_count)]
        self.head, self.target, self.done = [], [], []
        self.filled = 0
        for p, (a, b) in enumerate(lv.pairs):
            self.grid[a] = p
            self.grid[b] = p
            self.filled += 2
            self.head.append(a)
            self.target.append(b)
            self.done.append(False)
        for p, path in (laid or {}).items():
            a, b = lv.pairs[p]
            assert path and path[0] in (a, b), (lv.id, p, path)
            self.head[p] = path[-1]
            self.target[p] = b if path[0] == a else a
            for n in path[1:]:
                if n == self.target[p]:
                    continue
                assert self.grid[n] == EMPTY, (lv.id, p, n)
                self.grid[n] = p
                self.filled += 1
            if path[-1] == self.target[p]:
                self.done[p] = True
        self.open_count = sum(lv.usable)

    def can_step(self, p, frm, nxt):
        lv = self.lv
        if not lv.constraints_active:
            return True
        if lv.only[nxt] not in (-1, p):
            return False
        f_next = lv.forced[nxt]
        if len(f_next) == 2 and frm not in f_next:
            return False
        for f in f_next:
            if f != frm and self.grid[f] != EMPTY:
                return False
        for f in lv.forced[frm]:
            if f != nxt and self.grid[f] == EMPTY:
                return False
        return True

    def usable_around(self, cell):
        """How many neighbours an empty cell could still be wired through (the dead-end prune)."""
        n = 0
        for nxt in self.lv.neighbours[cell]:
            g = self.grid[nxt]
            if g == EMPTY:
                n += 1
            elif g >= 0 and not self.done[g] and nxt in (self.head[g], self.target[g]):
                n += 1
        return n

    def dead_ends(self):
        return [c for c in range(self.lv.node_count) if self.grid[c] == EMPTY and self.usable_around(c) < 2]

    def regions(self):
        """Empty regions, each with the unfinished pairs whose head / target it touches."""
        seen = set()
        out = []
        for seed in range(self.lv.node_count):
            if self.grid[seed] != EMPTY or seed in seen:
                continue
            cells, heads, targets = [], set(), set()
            stack = [seed]
            seen.add(seed)
            while stack:
                c = stack.pop()
                cells.append(c)
                for nxt in self.lv.neighbours[c]:
                    g = self.grid[nxt]
                    if g == EMPTY:
                        if nxt not in seen:
                            seen.add(nxt)
                            stack.append(nxt)
                    elif g >= 0 and not self.done[g]:
                        if nxt == self.head[g]:
                            heads.add(g)
                        if nxt == self.target[g]:
                            targets.add(g)
            out.append((sorted(cells), heads, targets))
        return out

    def reachable(self):
        regs = self.regions()
        for _, heads, targets in regs:
            if not (heads & targets):
                return False
        for p in range(len(self.lv.pairs)):
            if self.done[p]:
                continue
            if self.target[p] in self.lv.neighbours[self.head[p]]:
                continue
            if not any(p in h and p in t for _, h, t in regs):
                return False
        return True

    def healthy(self):
        return self.filled == self.open_count or (not self.dead_ends() and self.reachable())

    def choose_pair(self):
        best, best_moves = -1, None
        for p in range(len(self.lv.pairs)):
            if self.done[p]:
                continue
            moves = 0
            for nxt in self.lv.neighbours[self.head[p]]:
                if (self.grid[nxt] == EMPTY or nxt == self.target[p]) and self.can_step(p, self.head[p], nxt):
                    moves += 1
            if moves == 0:
                return p
            if best_moves is None or moves < best_moves:
                best, best_moves = p, moves
                if moves == 1:
                    break
        return best

    def count(self, cap=2, max_nodes=2_000_000):
        """countPipeSolutions from this state: (solutions found up to cap, exhausted)."""
        state = {"count": 0, "nodes": 0, "ran_out": False}

        def search():
            if state["count"] >= cap or state["ran_out"]:
                return
            state["nodes"] += 1
            if state["nodes"] > max_nodes:
                state["ran_out"] = True
                return
            p = self.choose_pair()
            if p == -1:
                if self.filled == self.open_count:
                    state["count"] += 1
                return
            frm = self.head[p]
            for nxt in self.lv.neighbours[frm]:
                if not self.can_step(p, frm, nxt):
                    continue
                if nxt == self.target[p]:
                    self.done[p] = True
                    self.head[p] = nxt
                    if self.healthy():
                        search()
                    self.head[p] = frm
                    self.done[p] = False
                    if state["count"] >= cap or state["ran_out"]:
                        return
                    continue
                if self.grid[nxt] != EMPTY:
                    continue
                self.grid[nxt] = p
                self.head[p] = nxt
                self.filled += 1
                if self.healthy():
                    search()
                self.filled -= 1
                self.head[p] = frm
                self.grid[nxt] = EMPTY
                if state["count"] >= cap or state["ran_out"]:
                    return

        if self.healthy():
            search()
        return state["count"], not state["ran_out"]

    def routes(self, p, limit=50_000):
        """Every way pair p can run from its head to its twin, the other wires staying as they are,
        that leaves no stranded cell (the solver's prunes hold after every step). Paths start at
        the head. Raises if more than `limit` search steps are needed."""
        out = []
        steps = [0]
        path = [self.head[p]]

        def walk():
            steps[0] += 1
            assert steps[0] <= limit, "route search too big"
            frm = self.head[p]
            for nxt in self.lv.neighbours[frm]:
                if not self.can_step(p, frm, nxt):
                    continue
                if nxt == self.target[p]:
                    self.done[p] = True
                    self.head[p] = nxt
                    if self.healthy():
                        out.append(path + [nxt])
                    self.head[p] = frm
                    self.done[p] = False
                    continue
                if self.grid[nxt] != EMPTY:
                    continue
                self.grid[nxt] = p
                self.head[p] = nxt
                self.filled += 1
                path.append(nxt)
                if self.healthy():
                    walk()
                path.pop()
                self.filled -= 1
                self.head[p] = frm
                self.grid[nxt] = EMPTY

        walk()
        return out

    # -- the reasons a caption may give, each one a test on this state --
    def trapped(self, victims):
        """Victim pairs that can no longer reach their twin through empty cells at all."""
        out = []
        for v in victims:
            if self.done[v]:
                continue
            start, goal = self.head[v], self.target[v]
            seen = {start}
            stack = [start]
            ok = False
            while stack and not ok:
                c = stack.pop()
                for nxt in self.lv.neighbours[c]:
                    if self.lv.only[nxt] not in (-1, v):
                        continue
                    if nxt == goal:
                        ok = True
                        break
                    if self.grid[nxt] == EMPTY and nxt not in seen:
                        seen.add(nxt)
                        stack.append(nxt)
            if not ok:
                out.append(v)
        return out

    def fails(self, reasons):
        """True when one of the named reasons already rules this state out.

        reasons: "strand" (an empty cell left with fewer than two free neighbours),
        "fence" (an empty region that no single unfinished pair can reach both ends of),
        ("trap", pairs) (one of those pairs can no longer reach its twin)."""
        for r in reasons:
            if r == "strand" and self.dead_ends():
                return True
            if r == "fence" and not self.reachable():
                return True
            if isinstance(r, tuple) and r[0] == "trap" and self.trapped(r[1]):
                return True
        return False

    def legal_routes(self, p, reasons=(), limit=200_000):
        """Every legal route for pair p from its head to its twin (the other wires staying
        as they are), except those already ruled out by one of `reasons` at some step.
        With no reasons this is every legal route there is. Pruning is sound because each
        reason, once true, stays true as the route grows."""
        out = []
        steps = [0]
        path = [self.head[p]]

        def walk():
            steps[0] += 1
            assert steps[0] <= limit, "route enumeration too big"
            frm = self.head[p]
            for nxt in self.lv.neighbours[frm]:
                if not self.can_step(p, frm, nxt):
                    continue
                if nxt == self.target[p]:
                    self.done[p] = True
                    self.head[p] = nxt
                    if not self.fails(reasons):
                        out.append(path + [nxt])
                    self.head[p] = frm
                    self.done[p] = False
                    continue
                if self.grid[nxt] != EMPTY:
                    continue
                self.grid[nxt] = p
                self.head[p] = nxt
                self.filled += 1
                path.append(nxt)
                if not self.fails(reasons):
                    walk()
                path.pop()
                self.filled -= 1
                self.head[p] = frm
                self.grid[nxt] = EMPTY

        if not self.fails(reasons):
            walk()
        return out


# ---------------------------------------------------------------------------
# Perfect (strokes.ts, progression.ts; paths.ts applyTrail)
# ---------------------------------------------------------------------------

def apply_trail(paths, pair, cells):
    """paths.ts applyTrail: dragging into another wire cuts it back to just before that cell."""
    taken = set(cells)
    out = []
    for p, path in enumerate(paths):
        if p == pair:
            out.append([] if len(cells) <= 1 else list(cells))
            continue
        cut = len(path)
        for i, n in enumerate(path):
            if n in taken:
                cut = i
                break
        out.append([] if cut <= 1 else list(path[:cut]))
    return out


def play(lv, drags):
    """Plays drags (pair, cells) as strokes, as the board store does: (paths, joined changes).
    A joined change is a stroke that alters a wire whose two ends were already joined (redrawn,
    cut by another wire); changing a wire that is still loose costs nothing (strokes.ts)."""
    paths = [[] for _ in lv.pairs]
    joined_changes = 0
    for pair, cells in drags:
        dark = {o["socketCell"] for o in lv.fuses()} - lv.blown(dict(enumerate(paths)))
        assert lv.legal_trail(pair, cells, dark), (lv.id, "illegal drag", pair, cells)
        after = apply_trail(paths, pair, cells)
        for p in range(len(paths)):
            if after[p] != paths[p] and lv.connects(p, paths[p]):
                joined_changes += 1
        paths = after
    return paths, joined_changes


def perfect_now(joined_changes, reveals=0):
    """The board can still be Perfect: no joined wire changed and nothing revealed ("Perfect still possible")."""
    return joined_changes == 0 and reveals == 0


def perfect_for(lv, paths, joined_changes, reveals=0):
    """A finished board is Perfect: solved with no joined wire changed and no Reveal."""
    return _solved(lv, dict(enumerate(paths))) and perfect_now(joined_changes, reveals)


# ---------------------------------------------------------------------------
# The look: dark mode "Soft slate and gold" (tokens.dark.ts, theme/board.ts)
# ---------------------------------------------------------------------------

U = 100                    # board units per cell, as in the game
GROUND = "#1C1F26"         # color.ground
PANEL = "#15171D"          # color.boardBg
PANEL_LIP = "#12141A"      # color.surfaceLip, the solid lip under the board panel
CHIP = "#0E1014"           # color.chip
MARK = "#8E96A6"           # color.boardMark (cut traces, dark fuses)
GOLD = "#FFC93C"           # color.gold
EYEBROW = "#FFD45E"        # color.eyebrow (wrap edges, via rims and letters, "Complete")
FG = "#F6F7F9"
SUB = "#BFC5D1"
DANGER = "#FF9A9A"
BRIDGE_WELL = "#0E1014"
BRIDGE_DECK = "#3A404E"
BRIDGE_RAIL = "#BFC5D1"    # rgba(191, 197, 209, 0.45)
VIA_WALL = "#2A2E38"
VIA_HOLE = "#0A0B0E"
SOCKET_RING = "#FFFFFF"
SOCKET_GLYPH = "#15171D"
WIRE_WIDTH = 30
TINT = 0.12

WIRE = ["#4EE6FE", "#FE58A1", "#A0FF23", "#F7AB2C", "#C2A8FF", "#FD945C", "#FA0936", "#3B83E5",
        "#E3C5CE", "#A9E9B8", "#B946B1", "#FA5B0D", "#CFFCFB", "#FCA67F", "#6A6CFE", "#75868A"]
WIRE_NAMES = ["cyan", "pink", "lime", "amber", "lilac", "orange", "red", "blue", "pearl", "mint",
              "magenta", "vermilion", "ice", "peach", "indigo", "slate"]
GLYPH_NAMES = ["circle", "square", "triangle", "diamond", "star", "heart", "hexagon", "cross",
               "crescent", "bolt", "drop", "leaf", "ring", "chevron", "flower", "clover"]


def _circle(cx, cy, r, reverse=False):
    s = 1 if reverse else 0
    return f"M{cx - r} {cy}A{r} {r} 0 1 {s} {cx + r} {cy}A{r} {r} 0 1 {s} {cx - r} {cy}Z"


# board/glyphs.ts, in a 24-unit box
GLYPHS = [
    _circle(12, 12, 8.5),
    "M4.5 4.5H19.5V19.5H4.5Z",
    "M12 3L21.5 20H2.5Z",
    "M12 2L22 12L12 22L2 12Z",
    "M12 2.2L14.9 8.6L21.8 9.3L16.6 14L18.1 20.9L12 17.4L5.9 20.9L7.4 14L2.2 9.3L9.1 8.6Z",
    "M12 21C5.2 16.2 2.5 12.6 2.5 8.7A4.9 4.9 0 0 1 12 6.8A4.9 4.9 0 0 1 21.5 8.7C21.5 12.6 18.8 16.2 12 21Z",
    "M12 2.3L20.6 7.2V16.8L12 21.7L3.4 16.8V7.2Z",
    "M8.8 2.8H15.2V8.8H21.2V15.2H15.2V21.2H8.8V15.2H2.8V8.8H8.8Z",
    "M15.5 2.8A9.3 9.3 0 1 0 21.2 17.6A7.6 7.6 0 0 1 15.5 2.8Z",
    "M14 1.8L4.8 13.6H11L9.8 22.2L19.2 10H13Z",
    "M12 2.2C12 2.2 4.8 10.6 4.8 15.2A7.2 7.2 0 0 0 19.2 15.2C19.2 10.6 12 2.2 12 2.2Z",
    "M3.5 20.5C3.5 10.5 9.5 3.5 20.5 3.5C20.5 14.5 13.5 20.5 3.5 20.5Z",
    _circle(12, 12, 9.2) + " " + _circle(12, 12, 4.4, True),
    "M2.5 9L6.5 5L12 10.5L17.5 5L21.5 9L12 18.5Z",
    " ".join([_circle(12, 6.6, 4.3), _circle(17.4, 12, 4.3), _circle(12, 17.4, 4.3), _circle(6.6, 12, 4.3), _circle(12, 12, 3)]),
    " ".join([_circle(12, 7, 4.4), _circle(7.2, 13.4, 4.4), _circle(16.8, 13.4, 4.4), "M10.9 14H13.1V22.5H10.9Z"]),
]

FONT = "Figtree, system-ui, sans-serif"
PIC_WIDTH = 440            # viewBox width of every picture
PAD, MARGIN, LIP, RADIUS = 12, 30, 6, 34
TOP_H, FOOT_H = 124, 80


def _mix(a, b, t):
    """theme/color.ts mix: a toward b by t (rounded as JavaScript's Math.round does)."""
    pa = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    pb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{math.floor(x + (y - x) * t + 0.5):02x}" for x, y in zip(pa, pb)).upper()


def _luminance(hex_colour):
    """theme/color.ts luminance."""
    def channel(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (int(hex_colour[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def _contrast(a, b):
    la, lb = _luminance(a), _luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


KEYED_TINT = 0.26          # boardOpacity.keyedTile.dark
KEYED_GLYPH = 36           # boardUnits.keyedGlyph


def keyed_look(pair):
    """theme/keyed.ts keyedLook in dark mode: the tile tinted 26% in the pair's colour, and the
    glyph in the pair's colour, moved toward the text colour only as far as 3:1 on that tile needs."""
    wire = WIRE[pair]
    tile = _mix(_mix(PANEL, "#FFFFFF", 0.06), wire, KEYED_TINT)    # over(cell, boardBg), then the tint
    shift, glyph = 0.0, wire
    while _contrast(glyph, tile) < 3 and shift < 1:
        shift = min(1.0, math.floor((shift + 0.05) * 100 + 0.5) / 100)
        glyph = _mix(wire, FG, shift)
    return tile, glyph


def _n(v):
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


def board_svg(lv, wires, outline=(), rings=(), ghost=None, strand=(), top=None, footer=None,
              edge_glow=False, window=None):
    """One picture of a board in the game's look.

    wires: pair -> list of nodes (as in the game: cells, plus a bridge's down lane);
    outline: cells to glow and outline in dashed gold; rings: socket cells to ring in their
    pair's colour (the game's "Start here" rings); ghost: (pair, nodes) drawn dashed, a wrong
    route; strand: cells marked as impossible to fill; top: (title, chapter, Perfect still possible) drawn
    above the board like the level screen's top bar; footer: a word under the board;
    window: (row0, col0, row1, col1), end exclusive, to draw only that part of a big board. A
    window is cut by hand (no clip paths): only its cells are drawn, wires leaving it run on to
    the panel's edge, and the panel keeps round corners only where the board really ends."""
    r0, c0, r1, c1 = window or (0, 0, lv.h, lv.w)
    assert 0 <= r0 < r1 <= lv.h and 0 <= c0 < c1 <= lv.w
    assert not (window and lv.wrap and (c0 > 0 or c1 < lv.w)), "a wrap board is never cut sideways"
    W, H = (c1 - c0) * U, (r1 - r0) * U
    top_h = TOP_H if top else 0
    foot_h = FOOT_H if footer else 0
    tw = W + 2 * PAD + 2 * MARGIN
    th = top_h + H + 2 * PAD + 2 * MARGIN + LIP + foot_h
    k = PIC_WIDTH / tw
    ox, oy = MARGIN + PAD, top_h + MARGIN + PAD
    out = []
    add = out.append
    n = _n

    def vis(cell):
        r, c = divmod(cell, lv.w)
        return r0 <= r < r1 and c0 <= c < c1

    def centre(cell):
        r, c = divmod(cell, lv.w)
        return ox + (c - c0) * U + U / 2, oy + (r - r0) * U + U / 2

    def tile(cell, inset=5, rad=20, extra=""):
        r, c = divmod(cell, lv.w)
        r, c = r - r0, c - c0
        side = U - 2 * inset
        return (f'<rect x="{n(ox + c * U + inset)}" y="{n(oy + r * U + inset)}" width="{n(side)}" '
                f'height="{n(side)}" rx="{rad}"{extra}/>')

    cells_of = {}
    owner_of_node = {}
    for p, path in wires.items():
        seen = []
        for node in path:
            owner_of_node[node] = p
            c = lv.cell_of[node]
            if c not in seen:
                seen.append(c)
        cells_of[p] = seen

    # ground, the board panel on its lip, the cell tiles and dead chips (render/Ground.tsx)
    add(f'<rect width="{n(tw)}" height="{n(th)}" rx="{n(22 / k)}" fill="{GROUND}"/>')
    ends = (r0 == 0, c1 == lv.w, r1 == lv.h, c0 == 0)      # top, right, bottom, left: the board really ends
    corners = (ends[3] and ends[0], ends[0] and ends[1], ends[1] and ends[2], ends[2] and ends[3])
    for dy, col in ((LIP, PANEL_LIP), (0, PANEL)):
        add(f'<path d="{_panel_path(MARGIN, top_h + MARGIN + dy, W + 2 * PAD, H + 2 * PAD, RADIUS, corners)}" fill="{col}"/>')
    add('<g fill="#FFFFFF" fill-opacity="0.06">' + "".join(tile(c) for c in range(lv.cell_count) if lv.is_open(c) and vis(c)) + "</g>")
    if any(vis(c) for c in lv.dead):
        add(f'<g fill="{CHIP}">' + "".join(tile(c, 8, 18) for c in sorted(lv.dead) if vis(c)) + "</g>")
    assert all(vis(c) for c in list(outline) + list(rings) + list(strand)), "a highlight outside the picture"
    if outline:
        add(f'<g fill="{GOLD}" fill-opacity="0.16">' + "".join(tile(c) for c in outline) + "</g>")

    # obstacles under the wires (render/Obstacles.tsx)
    if lv.cuts:
        segs = []
        for cut in sorted(tuple(sorted(c)) for c in lv.cuts):
            if not (vis(cut[0]) and vis(cut[1])):
                continue
            (ax, ay), (bx, by) = centre(cut[0]), centre(cut[1])
            mx, my = (ax + bx) / 2, (ay + by) / 2
            if ay == by:
                segs.append(f"M{n(mx)} {n(my - 28)}V{n(my - 7)}M{n(mx)} {n(my + 7)}V{n(my + 28)}")
            else:
                segs.append(f"M{n(mx - 28)} {n(my)}H{n(mx - 7)}M{n(mx + 7)} {n(my)}H{n(mx + 28)}")
        if segs:
            add(f'<path d="{"".join(segs)}" fill="none" stroke="{MARK}" stroke-width="7" stroke-linecap="round"/>')
    for cell in [b for b in lv.bridges if vis(b)]:
        x, y = centre(cell)
        add(f'<rect x="{n(x - 50)}" y="{n(y - 19)}" width="100" height="38" fill="{BRIDGE_WELL}"/>')
        add(f'<path d="M{n(x - 50)} {n(y - 19)}H{n(x + 50)}M{n(x - 50)} {n(y + 19)}H{n(x + 50)}" stroke="{BRIDGE_RAIL}" stroke-opacity="0.45" stroke-width="3"/>')
    if lv.wrap:
        edges = f"M{n(ox)} {n(oy)}V{n(oy + H)}M{n(ox + W)} {n(oy)}V{n(oy + H)}"
        if edge_glow:
            add(f'<path d="{edges}" stroke="{GOLD}" stroke-opacity="0.22" stroke-width="24" stroke-linecap="round"/>')
        add(f'<path d="{edges}" stroke="{EYEBROW}" stroke-opacity="0.8" stroke-width="4" stroke-dasharray="16 12"/>')
        taken = set(lv.sockets) | set(lv.via_of) | set(lv.bridges)
        ch = []
        for r in range(r0, r1):
            y = oy + (r - r0) * U + U / 2
            if r * lv.w not in taken:
                ch.append(f"M{n(ox + 16)} {n(y - 9)}L{n(ox + 7)} {n(y)}L{n(ox + 16)} {n(y + 9)}")
            if r * lv.w + lv.w - 1 not in taken:
                ch.append(f"M{n(ox + W - 16)} {n(y - 9)}L{n(ox + W - 7)} {n(y)}L{n(ox + W - 16)} {n(y + 9)}")
        add(f'<path d="{"".join(ch)}" fill="none" stroke="{EYEBROW}" stroke-opacity="0.8" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')
    for o in lv.obstacles:
        if o["kind"] in ("relay", "keyed") and not vis(o["cell"]):
            continue
        if o["kind"] == "solder" and not all(vis(c) for c in o["cells"]):
            assert not any(vis(c) for c in o["cells"]), "a soldered trace cut by the picture's edge"
            continue
        if o["kind"] == "keyed":
            # render/Obstacles.tsx + theme/keyed.ts: the tile tinted in the pair's colour, its glyph flat
            # in the middle (no disc, no ring: never a socket)
            x, y = centre(o["cell"])
            _, glyph = keyed_look(o["pair"])
            add(tile(o["cell"], extra=f' fill="{WIRE[o["pair"]]}" fill-opacity="{KEYED_TINT}"'))
            g = KEYED_GLYPH
            add(f'<path d="{GLYPHS[o["pair"]]}" fill="{glyph}" transform="translate({n(x - g / 2)} {n(y - g / 2)}) scale({n(g / 24)})"/>')
        elif o["kind"] == "relay":
            x, y = centre(o["cell"])
            add(f'<path d="M{n(x)} {n(y - 34)}L{n(x + 34)} {n(y)}L{n(x)} {n(y + 34)}L{n(x - 34)} {n(y)}Z" fill="{PANEL}" stroke="{WIRE[o["pair"]]}" stroke-width="6" stroke-linejoin="round"/>')
        elif o["kind"] == "solder":
            col = WIRE[o["pair"]]
            pts = " ".join(f"{n(x)},{n(y)}" for x, y in (centre(c) for c in o["cells"]))
            add(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="{WIRE_WIDTH}" stroke-linecap="round" stroke-linejoin="round"/>')
            cap = _mix(col, "#FFFFFF", 0.65)
            for c in (o["cells"][0], o["cells"][-1]):
                x, y = centre(c)
                add(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(WIRE_WIDTH * 0.62)}" fill="{cap}"/>')

    # tinted tiles under each wire, then the wires (render/Wires.tsx)
    for p, cells in cells_of.items():
        cells = [c for c in cells if vis(c)]
        if cells:
            add(f'<g fill="{WIRE[p]}" fill-opacity="{TINT}">' + "".join(tile(c) for c in cells) + "</g>")

    def runs(path):
        """A wire's polylines: a via jump starts a new run; a wrap step runs off one edge and
        back in at the other (those stubs are drawn square-cut at the edges, as the canvas clips)."""
        out_runs, cur, stubs = [], [centre(lv.cell_of[path[0]])], []
        for a, b in zip(path, path[1:]):
            ca, cb = lv.cell_of[a], lv.cell_of[b]
            if lv.is_via_jump(a, b):
                out_runs.append(cur)
                cur = [centre(cb)]
                continue
            if lv.wrap and lv.same_row(ca, cb) and abs(ca % lv.w - cb % lv.w) == lv.w - 1:
                (xa, ya), (xb, yb) = centre(ca), centre(cb)
                right = ca % lv.w == lv.w - 1
                stubs.append(((xa, ya), (ox + W if right else ox, ya)))
                stubs.append(((ox if right else ox + W, yb), (xb, yb)))
                out_runs.append(cur)
                cur = [centre(cb)]
                continue
            cur.append(centre(cb))
        out_runs.append(cur)
        return out_runs, stubs

    box = (ox - PAD, oy - PAD, ox + W + PAD, oy + H + PAD)      # the panel: wires leaving a window run on to here

    def clip(a, b):
        """An axis-parallel piece of wire cut to the panel, or None."""
        (x1, y1), (x2, y2) = a, b
        xmin, ymin, xmax, ymax = box
        if y1 == y2:
            lo, hi = max(min(x1, x2), xmin), min(max(x1, x2), xmax)
            if not ymin <= y1 <= ymax or lo >= hi:
                return None
            return ((lo, y1), (hi, y1)) if x1 <= x2 else ((hi, y1), (lo, y1))
        lo, hi = max(min(y1, y2), ymin), min(max(y1, y2), ymax)
        if not xmin <= x1 <= xmax or lo >= hi:
            return None
        return ((x1, lo), (x1, hi)) if y1 <= y2 else ((x1, hi), (x1, lo))

    for p, path in wires.items():
        if len(path) < 2:
            continue
        rs, stubs = runs(path)
        if window:
            # square-cut pieces, with the round end drawn only where the wire really ends in view
            for run in rs:
                chains = []
                for a, b in zip(run, run[1:]):
                    piece = clip(a, b)
                    if piece is None:
                        continue
                    if chains and chains[-1][-1] == piece[0]:
                        chains[-1].append(piece[1])
                    else:
                        chains.append(list(piece))
                for ch in chains:
                    pts = " ".join(f"{n(x)},{n(y)}" for x, y in ch)
                    add(f'<polyline points="{pts}" fill="none" stroke="{WIRE[p]}" stroke-width="{WIRE_WIDTH}" stroke-linejoin="round"/>')
                for x, y in sorted({run[0], run[-1]}):
                    if ox < x < ox + W and oy < y < oy + H:
                        add(f'<circle cx="{n(x)}" cy="{n(y)}" r="{WIRE_WIDTH / 2:g}" fill="{WIRE[p]}"/>')
            continue
        for run in rs:
            if len(run) == 1:
                x, y = run[0]
                add(f'<circle cx="{n(x)}" cy="{n(y)}" r="{WIRE_WIDTH / 2:g}" fill="{WIRE[p]}"/>')
            else:
                pts = " ".join(f"{n(x)},{n(y)}" for x, y in run)
                add(f'<polyline points="{pts}" fill="none" stroke="{WIRE[p]}" stroke-width="{WIRE_WIDTH}" stroke-linecap="round" stroke-linejoin="round"/>')
        for (x1, y1), (x2, y2) in stubs:
            add(f'<line x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}" stroke="{WIRE[p]}" stroke-width="{WIRE_WIDTH}"/>')
    if ghost:
        gp, gpath = ghost
        assert all(vis(lv.cell_of[c]) for c in gpath), "a ghost route outside the picture"
        pts = " ".join(f"{n(x)},{n(y)}" for x, y in (centre(lv.cell_of[c]) for c in gpath))
        add(f'<polyline points="{pts}" fill="none" stroke="{WIRE[gp]}" stroke-opacity="0.9" stroke-width="14" stroke-dasharray="20 16" stroke-linecap="round" stroke-linejoin="round"/>')

    # bridge decks over the wires (render/Bridges.tsx); the down lane's wire rides on top
    for cell in [b for b in lv.bridges if vis(b)]:
        x, y = centre(cell)
        y0 = y - U / 2
        add(f'<rect x="{n(x - 28)}" y="{n(y - 19)}" width="56" height="38" fill="#000000" fill-opacity="0.35"/>')
        add(f'<rect x="{n(x - 19)}" y="{n(y0)}" width="38" height="{U}" fill="{BRIDGE_DECK}"/>')
        add(f'<path d="M{n(x - 19)} {n(y0)}V{n(y0 + U)}M{n(x + 19)} {n(y0)}V{n(y0 + U)}" stroke="{BRIDGE_RAIL}" stroke-opacity="0.45" stroke-width="3"/>')
        p = owner_of_node.get(lv.vnode_of[cell])
        if p is not None:
            add(f'<line x1="{n(x)}" y1="{n(y0)}" x2="{n(x)}" y2="{n(y0 + U)}" stroke="{WIRE[p]}" stroke-width="{WIRE_WIDTH}"/>')

    # via pads over the wires (render/Vias.tsx): the rims take the colour of the wire through them
    vias = [o for o in lv.obstacles if o["kind"] == "via"]
    for k_via, o in enumerate(vias):
        p = owner_of_node.get(o["a"])
        rim = WIRE[p] if p is not None else EYEBROW
        for c in (o["a"], o["b"]):
            if not vis(c):
                continue
            x, y = centre(c)
            add(f'<circle cx="{n(x)}" cy="{n(y)}" r="35" fill="{rim}"/>')
            for r_, col in ((26, VIA_WALL), (19, "#1D2027"), (12, "#131519"), (6, VIA_HOLE)):
                add(f'<circle cx="{n(x)}" cy="{n(y)}" r="{r_}" fill="{col}"/>')
            add(f'<text x="{n(x)}" y="{n(y)}" dy="0.35em" text-anchor="middle" font-family="{FONT}" font-size="40" font-weight="700" fill="{EYEBROW}">{"ABCDEFGH"[k_via % 8]}</text>')

    # sockets (render/Sockets.tsx): a disc in the pair's colour, a white ring and the glyph; a
    # fused socket still dark is a dim ring with the fuse zig-zag and its powering pair's glyph
    dark = {o["socketCell"]: o["poweredBy"] for o in lv.fuses()}
    for cell in lv.blown(wires):
        dark.pop(cell, None)
    for p, (a, b) in enumerate(lv.pairs):
        for cell in (a, b):
            if not vis(cell):
                continue
            x, y = centre(cell)
            if cell in dark:
                by = dark[cell]
                zig = (f"M{n(x - 15)} {n(y)}L{n(x - 9)} {n(y - 9)}L{n(x - 3)} {n(y + 9)}"
                       f"L{n(x + 3)} {n(y - 9)}L{n(x + 9)} {n(y + 9)}L{n(x + 15)} {n(y)}")
                add(f'<circle cx="{n(x)}" cy="{n(y)}" r="32" fill="{PANEL}"/>')
                add(f'<circle cx="{n(x)}" cy="{n(y)}" r="32" fill="none" stroke="{MARK}" stroke-opacity="0.5" stroke-width="4"/>')
                add(f'<path d="{zig}" fill="none" stroke="{MARK}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')
                add(f'<path d="{GLYPHS[by]}" fill="{WIRE[by]}" transform="translate({n(x + 14.4)} {n(y + 14.4)}) scale(0.8889)"/>')
                continue
            add(f'<circle cx="{n(x)}" cy="{n(y)}" r="32" fill="{WIRE[p]}" stroke="{SOCKET_RING}" stroke-width="5.4"/>')
            add(f'<path d="{GLYPHS[p]}" fill="{SOCKET_GLYPH}" transform="translate({n(x - 13)} {n(y - 13)}) scale(1.0833)"/>')

    for cell in rings:
        x, y = centre(cell)
        add(f'<circle cx="{n(x)}" cy="{n(y)}" r="43" fill="none" stroke="{WIRE[lv.sockets[cell]]}" stroke-width="6"/>')
    for cell in strand:
        x, y = centre(cell)
        add(tile(cell, extra=f' fill="{DANGER}" fill-opacity="0.18" stroke="{DANGER}" stroke-width="5"'))
        add(f'<path d="M{n(x - 14)} {n(y - 14)}L{n(x + 14)} {n(y + 14)}M{n(x + 14)} {n(y - 14)}L{n(x - 14)} {n(y + 14)}" stroke="{DANGER}" stroke-width="7" stroke-linecap="round"/>')
    if outline:
        add(f'<path d="{_outline(lv, outline, ox - c0 * U, oy - r0 * U)}" fill="none" stroke="{GOLD}" stroke-width="6" stroke-dasharray="16 11" stroke-linecap="round" stroke-linejoin="round"/>')

    # the level screen's top bar (title, chapter, and the gold Perfect pill while a Perfect is still possible)
    if top:
        title, chapter, perfect = top
        add(f'<text x="{MARGIN + 4}" y="{MARGIN + 46}" font-family="{FONT}" font-size="50" font-weight="800" fill="{FG}">{escape(title)}</text>')
        add(f'<text x="{MARGIN + 4}" y="{MARGIN + 88}" font-family="{FONT}" font-size="32" font-weight="600" fill="{SUB}">{escape(chapter)}</text>')
        if perfect:
            pw, ph = 214, 60
            px, py = tw - MARGIN - pw, MARGIN + 10
            add(f'<rect x="{n(px)}" y="{n(py)}" width="{pw}" height="{ph}" rx="{ph / 2}" fill="none" stroke="{GOLD}" stroke-width="4"/>')
            add(f'<path d="M{n(px + 30)} {n(py + 31)}l10 10 18-20" fill="none" stroke="{GOLD}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>')
            add(f'<text x="{n(px + 70)}" y="{n(py + 41)}" font-family="{FONT}" font-size="30" font-weight="800" fill="{GOLD}">Perfect</text>')
    if footer:
        add(f'<text x="{n(tw / 2)}" y="{n(top_h + MARGIN + H + 2 * PAD + LIP + 56)}" text-anchor="middle" font-family="{FONT}" font-size="40" font-weight="800" fill="{EYEBROW}">{escape(footer)}</text>')

    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {PIC_WIDTH} {n(th * k)}" role="img">'
            f'<g transform="scale({k:.5f})">{"".join(out)}</g></svg>')


def _panel_path(x, y, w, h, r, corners):
    """A rectangle whose corners (top-left, top-right, bottom-right, bottom-left) are rounded or square."""
    tl, tr, br, bl = (r if c else 0 for c in corners)
    n = _n
    return (f"M{n(x + tl)} {n(y)}H{n(x + w - tr)}" + (f"A{tr} {tr} 0 0 1 {n(x + w)} {n(y + tr)}" if tr else "")
            + f"V{n(y + h - br)}" + (f"A{br} {br} 0 0 1 {n(x + w - br)} {n(y + h)}" if br else "")
            + f"H{n(x + bl)}" + (f"A{bl} {bl} 0 0 1 {n(x)} {n(y + h - bl)}" if bl else "")
            + f"V{n(y + tl)}" + (f"A{tl} {tl} 0 0 1 {n(x + tl)} {n(y)}" if tl else "") + "Z")


def _outline(lv, cells, ox, oy):
    """The boundary of a set of cells, as closed loops of clockwise edges."""
    S = set(cells)
    nxt = {}

    def edge(a, b):
        nxt.setdefault(a, []).append(b)
    for c in S:
        r, col = divmod(c, lv.w)
        x0, y0 = ox + col * U, oy + r * U
        x1, y1 = x0 + U, y0 + U
        if r == 0 or c - lv.w not in S:
            edge((x0, y0), (x1, y0))
        if col == lv.w - 1 or c + 1 not in S:
            edge((x1, y0), (x1, y1))
        if r == lv.h - 1 or c + lv.w not in S:
            edge((x1, y1), (x0, y1))
        if col == 0 or c - 1 not in S:
            edge((x0, y1), (x0, y0))
    d = []
    while nxt:
        start = min(nxt)
        pts, cur = [start], start
        while True:
            ends = nxt[cur]
            b = ends.pop()
            if not ends:
                del nxt[cur]
            if b == start:
                break
            pts.append(b)
            cur = b
        keep = [p for i, p in enumerate(pts)
                if not ((pts[i - 1][0] == p[0] == pts[(i + 1) % len(pts)][0])
                        or (pts[i - 1][1] == p[1] == pts[(i + 1) % len(pts)][1]))]
        d.append("M" + "L".join(f"{_n(x)} {_n(y)}" for x, y in keep) + "Z")
    return "".join(d)


# ---------------------------------------------------------------------------
# The guide: every step is a picture spec plus the claims its caption makes.
#
# Claims are checked by check() against the wires of the PREVIOUS picture (the state the
# move was made in) unless their name ends in "_now". Cells are (row, col), 0-based from
# the top left; ("V", row, col) is a bridge's down lane. Reasons for "only" / "starts":
#   "strand"          an empty cell left with fewer than two free neighbours
#   "fence"           an empty region that no single unfinished pair can reach both ends of
#   ("trap", pairs)   one of those pairs can no longer reach its twin at all
# "only" means: of every legal route for that pair, exactly one escapes the reasons given,
# and it is the level's solution. With no reasons: the pair has exactly one legal route.
# ---------------------------------------------------------------------------

TITLE = "Lumiwire, step by step"
LEDE = ("A real Journey level solved one wire at a time, with the reason for every move. "
        "Then each circuit trick, shown on the level that introduces it.")


def _step(lv, title, caption, alt, wires, **kw):
    d = dict(title=title, caption=caption, alt=alt, wires=wires, outline=(), rings=(), ghost=None,
             strand=(), top=None, footer=None, edge_glow=False, claims=(), wrong=(), window=None)
    d.update(kw)
    cells = lambda xs: [lv.cell(*rc) for rc in xs]
    d["outline"] = cells(d["outline"])
    d["rings"] = cells(d["rings"])
    d["strand"] = cells(d["strand"])
    if d["ghost"]:
        d["ghost"] = (d["ghost"][0], cells(d["ghost"][1]))
    return d


def _sol(lv, *pairs):
    return {p: list(lv.solution[p]) for p in pairs}


def _cells(lv, *rcs):
    return [lv.cell(*rc) for rc in rcs]


def _walkthrough():
    lv = level(14)
    CYAN, PINK, LIME, AMBER, LILAC, ORANGE = range(6)
    S = lambda *ps: _sol(lv, *ps)
    wrong = [(0, 2), (1, 2), (1, 3), (2, 3), (2, 4), (2, 5)]
    lane = [(3, 5), (4, 5), (5, 5), (5, 4), (5, 3), (5, 2), (4, 2)]
    steps = [
        _step(lv, "Start where it's crowded",
              "Join each pair, cross nothing and cover every cell. Start where sockets crowd together: "
              "four sit side by side along the top, and the two in the middle each have only one free "
              "neighbour, the cell below.",
              "The start of Level 14: a dark 6 by 6 board with six pairs of sockets. The first four cells "
              "of the top row, each holding a socket, are outlined in gold.",
              {}, outline=[(0, 0), (0, 1), (0, 2), (0, 3)],
              claims=[("sockets", [(0, 0), (0, 1), (0, 2), (0, 3)]), ("exits", (0, 1), [(1, 1)]),
                      ("exits", (0, 2), [(1, 2)])]),
        _step(lv, "Boxed in: lime goes down",
              "Lime can only go down. Turning left on the way would trap the lilac star against the wall, "
              "and turning right would trap the cyan circle, so lime runs straight down and steps right "
              "into its twin.",
              "The lime wire runs from its socket in the top row straight down three cells and right into "
              "its twin. Rings mark the lilac and cyan sockets on either side of it.",
              S(LIME), rings=[(0, 0), (0, 2)],
              claims=[("exits", (0, 1), [(1, 1)]), ("turn_traps", LIME, (0, 1), 4, {"left": [LILAC], "right": [CYAN]}),
                      ("only", LIME, [("trap", [LILAC, CYAN])])]),
        _step(lv, "A corner needs both neighbours",
              "An empty cell is always the middle of a wire, so it needs two neighbours, and the top-right "
              "corner has only two. One is the pink socket: pink climbs into the corner and runs left into "
              "its twin. Any detour would trap the cyan circle.",
              "The pink wire climbs from its socket on the right edge into the top-right corner, then runs "
              "left along the top row into its twin. The corner cell is outlined.",
              S(LIME, PINK), outline=[(0, 5)],
              claims=[("needs_both", (0, 5), PINK), ("only", PINK, ["strand", ("trap", [CYAN])])]),
        _step(lv, "Wrong on purpose",
              "Wrong on purpose: if cyan turned down here, the cell under the pink wire would be boxed in, "
              "with no free neighbour at all. No wire could ever reach it, and every cell must be covered.",
              "A dashed cyan line shows a wrong route that turns down one cell too early. The cell it boxes "
              "in, under the pink wire, is marked with a cross.",
              S(LIME, PINK), ghost=(CYAN, wrong), strand=[(1, 4)],
              claims=[("strands", (1, 4), 0)]),
        _step(lv, "Cyan runs right",
              "So cyan goes down, meets the orange socket and turns right, all the way to the cell under "
              "the pink wire. Then it drops into its twin. Wandering any further would wall in the amber "
              "diamond.",
              "The cyan wire goes down one cell from its socket, right along the second row to the cell "
              "under the pink wire, and down into its twin. That cell is outlined.",
              S(LIME, PINK, CYAN), outline=[(1, 4)],
              claims=[("chain", CYAN, (0, 2), 2), ("directions", CYAN, (0, 2), "drrdr"), ("socket", (2, 2), ORANGE),
                      ("only", CYAN, ["strand", ("trap", [AMBER])])]),
        _step(lv, "Lilac follows the wall",
              "The lilac star has exactly one way on at every step: down the wall beside the lime wire, "
              "past the amber socket, then right at the bottom into its twin.",
              "The lilac wire runs from the top-left corner down the left edge to the bottom-left corner "
              "and right into its twin. The left edge below the corner is outlined.",
              S(LIME, PINK, CYAN, LILAC), outline=[(1, 0), (2, 0), (3, 0), (4, 0), (5, 0)],
              claims=[("chain", LILAC, (0, 0), 5), ("directions", LILAC, (0, 0), "dddddr"), ("socket", (4, 1), AMBER),
                      ("only", LILAC, [])]),
        _step(lv, "A short hop for orange",
              "The orange heart has one way on too: right, down and down again, which brings it beside its "
              "twin. It steps straight in, because any detour would cut the amber diamond off from its twin.",
              "The orange wire goes right one cell, down two cells and right into its twin. The three cells "
              "it passes through are outlined.",
              S(LIME, PINK, CYAN, LILAC, ORANGE), outline=[(2, 3), (3, 3), (4, 3)],
              claims=[("chain", ORANGE, (2, 2), 3), ("directions", ORANGE, (2, 2), "rddr"),
                      ("only", ORANGE, [("trap", [AMBER])])]),
        _step(lv, "The last wire fills the lane",
              "Seven empty cells are left, in one lane from the amber diamond round to its twin. The last "
              "wire fills it: every pair joined, every cell covered, and the level is complete.",
              "The solved board. The amber wire runs from its socket down the right edge, along the bottom "
              "row and up into its twin; the seven cells it fills are outlined.",
              S(LIME, PINK, CYAN, LILAC, ORANGE, AMBER), outline=lane, footer="Complete",
              claims=[("lane", AMBER, lane)]),
    ]
    return dict(id="walkthrough", heading="Solve one with us", level=14, chapter="Mainboard",
                intro="Level 14 from the Journey, in the Mainboard chapter: six pairs on a 6×6 board. "
                      "Every move here is forced, and each picture shows why.",
                steps=steps)


def _dead_chips():
    lv = level(51)
    CYAN, PINK, LIME, AMBER, LILAC = range(5)
    S = lambda *ps: _sol(lv, *ps)
    chips = [(0, 1), (1, 1), (2, 4), (5, 4)]
    steps = [
        _step(lv, "Spot the chips",
              "Dead chips are the dark blocks: they aren't part of the board. No wire may enter one, and "
              "they need no filling. Treat each chip as a piece of wall, which makes new edges and corners.",
              "Level 51: a 6 by 6 board with five pairs of sockets and four dead chips, dark blocks in four "
              "cells, each outlined in gold.",
              {}, outline=chips, claims=[("dead", chips)]),
        _step(lv, "A chip makes a corner",
              "The pink square sits in the corner with a chip on its right, so its only way out is down. It "
              "hugs the wall all the way round to its twin: cutting in any sooner would shut the lime "
              "triangle off from its twin.",
              "The pink wire runs from the top-left corner down the left edge, along the bottom row and up "
              "into its twin. The chip beside its socket is outlined and the nearby lime socket is ringed.",
              S(PINK), outline=[(0, 1)], rings=[(4, 1)],
              claims=[("dead_cell", (0, 1)), ("exits", (0, 0), [(1, 0)]), ("only", PINK, [("trap", [LIME])])]),
        _step(lv, "Another chip, another corner",
              "The lilac star is cornered the same way, by a chip on its left, so it climbs the right wall. "
              "It turns under the cyan socket and passes above the middle chip into its twin. Any other way "
              "would trap cyan or lime.",
              "The lilac wire climbs the right edge from the bottom-right corner, turns left under the cyan "
              "socket, passes above a chip and ends at its twin on the left. Both chips it meets are outlined.",
              S(PINK, LILAC), outline=[(5, 4), (2, 4)],
              claims=[("dead_cell", (5, 4)), ("exits", (5, 5), [(4, 5)]), ("socket", (0, 5), CYAN),
                      ("on_route", LILAC, (1, 5)), ("dead_cell", (2, 4)), ("on_route", LILAC, (1, 4)),
                      ("only", LILAC, [("trap", [CYAN, LIME])])]),
        _step(lv, "The rest follows",
              "Cyan runs along the top and drops into its twin beside the chips, lime crosses the middle, "
              "and amber takes the short way to its twin. Complete: the chips need no wire, but every other "
              "cell does.",
              "The solved board: cyan along the top, lime across the middle, amber in a short bend at the "
              "bottom, and every open cell covered.",
              S(PINK, LILAC, CYAN, LIME, AMBER), footer="Complete",
              claims=[("fills", [CYAN, LIME, AMBER], ["strand", "fence"]), ("length", AMBER, 3),
                      ("socket", (1, 2), CYAN), ("dead_cell", (1, 1))]),
    ]
    return dict(id="dead-chips", heading="Dead chips", level=51, chapter="Power Grid", kind="dead",
                intro="Dead chips arrive with Power Grid, on Level 51. Here is that board.", steps=steps)


def _cut_traces():
    lv = level(101)
    CYAN, PINK, LIME, AMBER, LILAC, ORANGE, RED = range(7)
    S = lambda *ps: _sol(lv, *ps)
    steps = [
        _step(lv, "Spot the cut",
              "The short broken mark between the red hexagon and the cell to its left is a cut trace. No "
              "wire may cross that edge, though both cells still need filling.",
              "Level 101: a 7 by 7 board with five dead chips and seven pairs. A broken grey mark sits on the "
              "edge between the red socket on the right and its left neighbour; both cells are outlined.",
              {}, outline=[(4, 5), (4, 6)], claims=[("cut", (4, 5), (4, 6)), ("socket", (4, 6), RED)]),
        _step(lv, "Down the corridor",
              "Only the orange socket can wire the top-right corner, and the chips below turn that edge into "
              "a corridor. Orange runs down it and round to its twin; swinging lower would shut in the red "
              "hexagon, whose left side is cut.",
              "The orange wire runs from its socket into the top-right corner, down the right edge past "
              "the chips, then left, down and round into its twin. The corner and the corridor are outlined.",
              S(ORANGE), outline=[(0, 6), (1, 6), (2, 6)],
              claims=[("needs_both", (0, 6), ORANGE), ("exits", (1, 6), [(0, 6), (2, 6)]),
                      ("exits", (2, 6), [(1, 6), (3, 6)]), ("only", ORANGE, ["strand", ("trap", [RED])])]),
        _step(lv, "The cut decides",
              "Now the red hexagon has one way out: orange is above it and the cut closes its left side. Red "
              "goes down and along the bottom, the only route that still lets the lilac star reach its twin.",
              "The red wire leaves its socket downwards, runs along the bottom row, up one row, left to the "
              "edge and down into its twin in the bottom-left corner. The cut is outlined and the lilac "
              "sockets are ringed.",
              S(ORANGE, RED), outline=[(4, 5), (4, 6)], rings=[(3, 2), (4, 0)],
              claims=[("on_route", ORANGE, (3, 6)), ("exits", (4, 6), [(5, 6)]), ("only", RED, [("trap", [LILAC])])]),
        _step(lv, "Complete",
              "The other five pairs fill in around them. Complete: both cells beside the cut are covered, and "
              "no wire crosses it.",
              "The solved board, every open cell covered, with no wire crossing the cut trace.",
              S(*range(7)), footer="Complete", claims=[("cut_respected_now",)]),
    ]
    return dict(id="cut-traces", heading="Cut traces", level=101, chapter="Neon District", kind="cut",
                intro="Cut traces arrive with Neon District, on Level 101.", steps=steps)


def _fuses():
    lv = level(151)
    CYAN, PINK, LIME, AMBER, LILAC, ORANGE, RED, BLUE, PEARL, MINT = range(10)
    S = lambda *ps: _sol(lv, *ps)
    steps = [
        _step(lv, "Spot the fuse",
              "The dark socket with a zig-zag is a fused lime socket. The small lilac star in its corner "
              "names the pair that powers it: until lilac is connected, no wire may start from it or enter it.",
              "Level 151: an 8 by 8 board. One socket on the left is dark, with a grey zig-zag and a small "
              "lilac star in its corner; it is outlined, and rings mark the two lilac star sockets.",
              {}, outline=[(2, 1)], rings=[(7, 2), (2, 3)],
              claims=[("fuse", (2, 1), LIME, LILAC)]),
        _step(lv, "Power it up",
              "So wire lilac first. It starts between orange and mint, whose only ways out are the cells "
              "above them, so it climbs straight up, then jogs right and up into its twin. When it connects, "
              "the fuse blows and the lime socket lights up.",
              "The lilac wire climbs four cells from the bottom row, then steps right and up into its twin. "
              "The fused socket is now lit lime with its triangle, and the orange and mint sockets beside "
              "the lilac one are ringed.",
              S(LILAC), outline=[(2, 1)], rings=[(7, 1), (7, 3)],
              claims=[("socket", (7, 1), ORANGE), ("socket", (7, 3), MINT), ("exits", (7, 1), [(6, 1)]),
                      ("exits", (7, 3), [(6, 3)]), ("directions", LILAC, (7, 2), "uuuuru"),
                      ("only", LILAC, [("trap", [ORANGE, MINT])]), ("blown_now", (2, 1))]),
        _step(lv, "Now wire lime",
              "Lime can go now, in one stroke. The cell left of its socket is the cyan circle's only way "
              "out, so lime goes up, along the second row, then down and across into its twin: the only route "
              "that traps neither cyan nor pink.",
              "The lime wire leaves its newly lit socket upwards, runs right along the second row, then "
              "steps down and across into its twin. The cell left of its socket is outlined.",
              S(LILAC, LIME), outline=[(2, 0)],
              claims=[("socket", (3, 0), CYAN), ("exits", (3, 0), [(2, 0)]), ("directions", LIME, (2, 1), "urrrdrd"),
                      ("only", LIME, [("trap", [CYAN, PINK])])]),
        _step(lv, "Complete",
              "The other pairs fill in as usual. Complete. A fused wire can be begun from its lit end, but it "
              "can only finish once its fuse has blown.",
              "The solved board with all ten pairs joined and every open cell covered.",
              S(*range(10)), footer="Complete", claims=[("fuse_rules", LIME)]),
    ]
    return dict(id="fuses", heading="Fuses", level=151, chapter="Server Farm", kind="fuse",
                intro="Fuses arrive with Server Farm, on Level 151.", steps=steps)


def _relays():
    lv = level(201)
    PINK = 1
    S = lambda *ps: _sol(lv, *ps)
    steps = [
        _step(lv, "Spot the relay",
              "The diamond pad ringed in pink is a relay. Only the pink wire may cover it, and since every "
              "cell must be covered, pink must pass through it.",
              "Level 201: a 9 by 9 board. Below the pink socket in the top-right corner is a diamond pad "
              "ringed in pink; it is outlined.",
              {}, outline=[(1, 8)], claims=[("relay", (1, 8), PINK)]),
        _step(lv, "Pink through the pad",
              "So the pad belongs to pink before you draw a thing, and other wires go round it. Here pink has "
              "just one route: any other turn from its corner runs into a dead end. It goes through the pad "
              "and down to its twin.",
              "The pink wire leaves the corner through the relay pad, steps left, runs down two cells, left "
              "two cells and down into its twin. The pad is outlined.",
              S(PINK), outline=[(1, 8)],
              claims=[("only", PINK, []), ("passes_now", PINK, (1, 8))]),
        _step(lv, "Complete",
              "The other eleven pairs fill in around it, and none of them touches the pad. Complete.",
              "The solved board, the pink wire through the relay pad and every open cell covered.",
              S(*range(12)), footer="Complete", claims=[("relay_only_now", (1, 8), PINK)]),
    ]
    return dict(id="relays", heading="Relays", level=201, chapter="Orbit", kind="relay",
                intro="Relays arrive with Orbit, on Level 201.", steps=steps)


def _solder():
    lv = level(251)
    LIME = 2
    S = lambda *ps: _sol(lv, *ps)
    trace = [(1, 0), (2, 0), (3, 0)]
    steps = [
        _step(lv, "Spot the solder",
              "This short lime wire was there before you: a soldered trace, with a joint at each end. It "
              "can't be cut or cleared, and the lime wire has to run through it, joint to joint.",
              "Level 251: a 9 by 9 board. Down the left edge, below the lime socket in the top-left corner, "
              "three cells of lime wire are already laid, with a pale joint at each end; they are outlined.",
              {}, outline=trace, claims=[("solder", LIME, trace)]),
        _step(lv, "Join both ends",
              "So lime only has to reach the two joints. Its corner socket touches the top one, with a chip "
              "on its other side. The bottom joint leads to the only free cell beside the lime twin. That's "
              "the whole wire.",
              "The lime wire runs from the corner down the soldered trace, one cell further, and right into "
              "its twin. The cell between the trace and the twin is outlined.",
              S(LIME), outline=[(4, 0)],
              claims=[("dead_cell", (0, 1)), ("exits", (0, 0), [(1, 0)]), ("exits", (4, 1), [(4, 0)]),
                      ("adjacent", (3, 0), (4, 0), True), ("only", LIME, [])]),
        _step(lv, "Complete",
              "The rest fills in as usual. Complete: a soldered trace is simply a piece of its wire that you "
              "didn't have to draw.",
              "The solved board, every open cell covered, the lime wire running through the soldered trace.",
              S(*range(11)), footer="Complete"),
    ]
    return dict(id="soldered-traces", heading="Soldered traces", level=251, chapter="Deep Core", kind="solder",
                intro="Soldered traces arrive with Deep Core, on Level 251.", steps=steps)


def _bridges():
    lv = level(301)
    CYAN, PINK, ORANGE = 0, 1, 5
    pink = list(lv.solution[PINK][:5])
    cyan = list(lv.solution[CYAN][:7])
    steps = [
        _step(lv, "Spot the bridge",
              "The cross-shaped pad is a bridge. Two wires pass straight through it, one across under the "
              "deck and one down over it. Neither may turn on the bridge, and both lanes must be used.",
              "Level 301: a 10 by 10 board. Near the top-left corner one cell holds a bridge, a raised deck "
              "running down over a dark lane running across; it is outlined.",
              {}, outline=[(1, 2)], claims=[("bridge", (1, 2))]),
        _step(lv, "Pink takes the lane",
              "The cell under the orange socket has only two neighbours, so orange must go down through it. "
              "That leaves the cell left of the bridge to be fed from above, by pink leaving its corner: pink "
              "takes the lane across.",
              "The first part of the pink wire: from the top-left corner one cell right, one down, then "
              "across the bridge's lower lane. The cell under the orange socket and the cell left of the "
              "bridge are outlined.",
              {PINK: pink}, outline=[(2, 0), (1, 1)],
              claims=[("needs_both", (2, 0), ORANGE), ("exits", (1, 1), [(0, 1), (1, 2)]), ("exits", (0, 0), [(0, 1)]),
                      ("starts", ORANGE, ["strand"], 2), ("starts", PINK, ["strand", "fence"], 5)]),
        _step(lv, "Cyan takes the deck",
              "Above the bridge, the only free way in is from the right, along the top row from the cyan "
              "socket. So cyan runs along the top and down over the deck, crossing pink without touching it.",
              "The first part of the cyan wire: from its socket in the top row left along the row, then down "
              "over the bridge deck, crossing the pink wire. The cell above the bridge is outlined.",
              {PINK: pink, CYAN: cyan}, outline=[(0, 2)],
              claims=[("exits", (0, 2), [(0, 3), ("V", 1, 2)]), ("starts", CYAN, ["fence"], 7)]),
        _step(lv, "Complete",
              "The rest of the board fills in as usual. Complete: pink passes under the deck and cyan over "
              "it, so the bridge cell is covered twice.",
              "The solved board. At the bridge the cyan wire crosses over the pink wire; every open cell is "
              "covered.",
              _sol(lv, *range(13)), footer="Complete", claims=[("bridge_lanes_now", (1, 2), PINK, CYAN)]),
    ]
    return dict(id="bridges", heading="Bridges", level=301, chapter="Quantum", kind="bridge",
                intro="Bridges arrive with Quantum, on Level 301.", steps=steps)


def _vias():
    lv = level(351)
    PINK = 1
    S = lambda *ps: _sol(lv, *ps)
    steps = [
        _step(lv, "Spot the via",
              "Two holes marked A make a via. A wire that goes into one comes out of the other and carries on "
              "from there. The holes are cells too, so some wire must pass through them.",
              "Level 351: a 10 by 10 board with two drilled holes marked A, one in the top row near the right "
              "and one in the bottom row near the left, both outlined.",
              {}, outline=[(0, 8), (9, 2)], claims=[("via", (0, 8), (9, 2))]),
        _step(lv, "Pink takes the shortcut",
              "Pink's socket sits just above the bottom hole, and its twin is two cells from the top one. "
              "Through the via, the pink wire is five cells long; any way round the board would wall off "
              "cells that no pair could fill.",
              "The pink wire drops from its socket into the bottom hole, comes out of the top hole and runs "
              "two cells left into its twin. Both hole rims turn pink, and the pink sockets are ringed.",
              S(PINK), rings=[(8, 2), (0, 6)],
              claims=[("adjacent", (8, 2), (9, 2), True), ("adjacent", (0, 6), (0, 7), True),
                      ("adjacent", (0, 7), (0, 8), True), ("only", PINK, ["fence"]), ("length", PINK, 5),
                      ("via_jump", PINK)]),
        _step(lv, "Complete",
              "The rest fills in as usual. Complete: one pink wire covers both holes, and their rims take "
              "its colour.",
              "The solved board with every open cell covered and both via holes ringed in pink.",
              S(*range(14)), footer="Complete"),
    ]
    return dict(id="vias", heading="Vias", level=351, chapter="Nebula", kind="via",
                intro="Vias arrive with Nebula, on Level 351.", steps=steps)


def _wrap():
    lv = level(371)
    AMBER, ORANGE = 3, 5
    S = lambda *ps: _sol(lv, *ps)
    rest = [p for p in range(12) if p not in (AMBER, ORANGE)]
    empty = sorted({lv.rc(lv.cell_of[x]) for p in (AMBER, ORANGE) for x in lv.solution[p][1:-1]})
    steps = [
        _step(lv, "Spot the wrap",
              "Dashed side edges mean this board wraps. A wire leaving the right edge comes back in on the "
              "left, in the same row, and the other way round.",
              "Level 371: a 10 by 10 board whose left and right edges are dashed gold lines with small "
              "arrows, glowing softly.",
              {}, edge_glow=True, claims=[("wrap",)]),
        _step(lv, "No walls at the sides",
              "So the side edges aren't walls. The empty cell at the far left of the orange heart's row "
              "touches the orange socket at the far right. Corner and wall tricks only work at the top and "
              "bottom here.",
              "The same board with two cells outlined: the empty cell at the left end of a row and the "
              "orange socket at the right end of the same row.",
              {}, outline=[(4, 0), (4, 9)],
              claims=[("adjacent", (4, 0), (4, 9), True), ("socket", (4, 9), ORANGE), ("socket", (4, 2), ORANGE)]),
        _step(lv, "Two wires left",
              "Solve the rest as usual and two pairs are left, amber and orange. Neither can reach its twin "
              "inside the board: both must cross the wrap, and only one way of doing that fills every cell.",
              "Every wire is laid except two. The empty cells, outlined, form two strips that touch the left "
              "and right edges.",
              S(*rest), outline=empty,
              claims=[("no_route_without_wrap_now", AMBER), ("no_route_without_wrap_now", ORANGE),
                      ("all_routes_wrap_now", AMBER), ("all_routes_wrap_now", ORANGE), ("unique_now",)]),
        _step(lv, "Complete",
              "Amber crosses the wrap in its row and orange in the row below. Complete: a wire across the wrap "
              "counts as one unbroken wire.",
              "The solved board. The amber wire runs off the right edge and back in on the left; one row lower, "
              "the orange wire also crosses between the two side edges. Every open cell is covered.",
              S(*range(12)), footer="Complete",
              claims=[("wraps_in_row", AMBER, 3), ("wraps_in_row", ORANGE, 4)]),
    ]
    return dict(id="wrap-around", heading="Wrap-around edges", level=371, chapter="Nebula", kind="wrap",
                intro="Wrap-around edges arrive later in Nebula, on Level 371. That board has a via as well.",
                steps=steps)


def _keyed():
    lv = level(401)
    LIME, ORANGE, RED = 2, 5, 6
    S = lambda *ps: _sol(lv, *ps)
    keys = [(2, 2), (3, 2)]
    part = (0, 0, 7, 8)                     # rows 0-6, columns 0-7: the part of the board around the keys
    steps = [
        _step(lv, "Spot the keyed cells",
              "The two cells tinted orange, each with a small heart, are keyed cells. Only the orange heart's "
              "wire may cover them, and since every cell must be covered, orange has to pass through both.",
              "Level 401: an 11 by 11 board with sixteen pairs and twelve dead chips. Two cells near the top "
              "left are tinted orange with a small heart in each; they are outlined.",
              {}, outline=keys, claims=[("board", 11, 11, 16, 12), ("keyed", ORANGE, keys)]),
        _step(lv, "Walls to everyone else",
              "Every other wire treats a keyed cell as a wall. Without these keys, lime could dip through them "
              "from the second row, and red could wiggle through them on its climb. With them, each has just "
              "one route that fences nothing off.",
              "The top-left part of the board. The lime wire runs from the corner along the second row and "
              "round the orange socket; the red wire climbs the column beside the two keyed cells, which are "
              "outlined.",
              S(LIME, RED), outline=keys, window=part,
              claims=[("only", LIME, ["fence"]), ("only", RED, ["fence"]),
                      ("without_keys", LIME, ["fence"], 2, ((1, 2), (2, 2))),
                      ("without_keys", RED, ["fence"], 2, ((3, 1), (3, 2))),
                      ("on_route", LIME, (1, 2)), ("on_route", RED, (3, 1))]),
        _step(lv, "Orange through both",
              "Orange must cover both keyed cells, and lime and red have hemmed them in, so from the orange "
              "socket the wire goes through both, then has one way on at every step. Note the bend: orange "
              "runs back beside its own socket.",
              "The same part of the board. The orange wire leaves its socket left into one keyed cell, goes "
              "down into the other, then right, down and right twice into its twin, passing back beside its "
              "own socket.",
              S(LIME, RED, ORANGE), outline=keys, window=part,
              claims=[("exits", (2, 2), [(3, 2)]), ("exits", (3, 2), [(2, 2), (3, 3)]),
                      ("must_cover_keyed", ORANGE), ("only", ORANGE, ["strand"]),
                      ("directions", ORANGE, (2, 3), "ldrdrr"), ("chain", ORANGE, (2, 3), 5, 1),
                      ("bends_beside", ORANGE, (3, 3), (2, 3))]),
        _step(lv, "Complete",
              "The other pairs fill in as usual. Complete: orange covers both keyed cells, and no other wire "
              "ever touches them.",
              "The solved board with every open cell covered; the orange wire covers both keyed cells.",
              S(*range(16)), footer="Complete", claims=[("keyed_only_now", ORANGE, keys)]),
    ]
    return dict(id="keyed-cells", heading="Keyed cells", level=401, chapter="Cryo Lab", kind="keyed",
                intro="Keyed cells arrive with Cryo Lab, on Level 401: an 11×11 board with sixteen pairs. "
                      "Two of its pictures show only the part of the board around the keys.",
                steps=steps)


def _perfect():
    lv = level(14)
    CYAN, PINK, LIME, AMBER, LILAC, ORANGE = range(6)
    sol = lv.solution
    wrong = _cells(lv, (0, 2), (1, 2), (1, 3), (2, 3), (2, 4), (2, 5))
    reroute = wrong[:3] + _cells(lv, (1, 4), (2, 4), (2, 5))       # picked up at its third cell
    first = [(LIME, sol[LIME]), (PINK, sol[PINK])]
    top = lambda perfect: ("Level 14", "Mainboard", perfect)
    steps = [
        _step(lv, "Join, and keep it Perfect",
              "Lime and pink are each joined, socket to twin, and nothing joined has changed, so the gold pill "
              "says Perfect. While a wire is still loose, lift your finger, back up or start it again as often "
              "as you like.",
              "Level 14 with the lime and pink wires drawn. A gold Perfect pill at the top right.",
              _sol(lv, LIME, PINK), top=top(True), claims=[("strokes_now", first, True)]),
        _step(lv, "A wrong turn",
              "Wrong on purpose: cyan is joined too, but it turned down early and boxed in the cell "
              "under the pink wire. The board can't be finished like this, so cyan has to change.",
              "The cyan wire has been drawn turning down one cell too early, and the cell left under the pink "
              "wire is marked with a cross. The Perfect pill still shows.",
              {LIME: sol[LIME], PINK: sol[PINK], CYAN: wrong}, top=top(True), strand=[(1, 4)], wrong=(CYAN,),
              claims=[("strokes_now", first + [(CYAN, wrong)], True), ("strands_now", (1, 4), 0)]),
        _step(lv, "Changing a joined wire",
              "Dragging from the middle of the cyan wire re-routes it, but cyan was already joined, so this "
              "ends the Perfect. Undo won't bring it back; Restart, in the pause menu, starts the level afresh.",
              "Cyan now runs along the second row to the cell under the pink wire and down into its twin; that "
              "cell is outlined. The Perfect pill is gone.",
              _sol(lv, LIME, PINK, CYAN), top=top(False), outline=[(1, 4)],
              claims=[("strokes_now", first + [(CYAN, wrong), (CYAN, reroute)], False), ("undo_restart",)]),
        _step(lv, "Plan, then join",
              "Work each route out before you join it, as in the walkthrough, and no joined wire ever has to "
              "change: six pairs joined, and the level is Perfect.",
              "Level 14 complete, with the gold Perfect pill at the top right.",
              _sol(lv, *range(6)), top=top(True), footer="Complete",
              claims=[("strokes_now", [(p, sol[p]) for p in (LIME, PINK, CYAN, LILAC, ORANGE, AMBER)], True),
                      ("finish_perfect", True)]),
    ]
    return dict(id="perfect", heading="Perfect", level=14, chapter="Mainboard",
                intro="A finished level is Perfect when no joined wire was changed: once a wire's two ends are "
                      "joined, redrawing it, cutting through it, undoing it or clearing it ends the Perfect, and "
                      "so does revealing a wire with a hint. Start here never does.",
                steps=steps)


def _sections():
    return [_walkthrough(), _dead_chips(), _cut_traces(), _fuses(), _relays(), _solder(), _bridges(),
            _vias(), _wrap(), _keyed(), _perfect()]


def _render(sec, st):
    lv = level(sec["level"])
    return board_svg(lv, st["wires"], outline=st["outline"], rings=st["rings"], ghost=st["ghost"],
                     strand=st["strand"], top=st["top"], footer=st["footer"], edge_glow=st["edge_glow"],
                     window=st["window"])


def guide(asset_url=None):
    """The page dict (guides/__init__.py). Lumiwire's pictures are pure SVG, so asset_url is unused."""
    sections = []
    for sec in _sections():
        sections.append({
            "id": sec["id"],
            "heading": sec["heading"],
            "intro": sec["intro"],
            "steps": [{"title": st["title"], "caption": st["caption"], "svg": _render(sec, st), "alt": st["alt"]}
                      for st in sec["steps"]],
        })
    return {"title": TITLE, "lede": LEDE, "sections": sections}


# ---------------------------------------------------------------------------
# check(): every picture and every reason, against the game's rules
# ---------------------------------------------------------------------------

def _reasons(rs):
    return [("trap", list(r[1])) if isinstance(r, tuple) else r for r in rs]


def _free(s, cell):
    return sorted(nb for nb in s.lv.neighbours[cell] if s.grid[nb] == EMPTY)


def _node(lv, rc):
    if rc[0] == "V":
        return lv.vnode_of[lv.cell(rc[1], rc[2])]
    return lv.cell(*rc)


def _is_wrap_step(lv, a, b):
    ca, cb = lv.cell_of[a], lv.cell_of[b]
    return lv.wrap and lv.same_row(ca, cb) and abs(ca % lv.w - cb % lv.w) == lv.w - 1


def _same_route(route, sol):
    return list(route) == list(sol) or list(route) == list(sol)[::-1]


def _check_claim(lv, claim, before, now, st, where):
    kind, args = claim[0], claim[1:]
    state = now if kind.endswith("_now") else before
    s = Search(lv, state)
    sol = lv.solution
    if kind == "exits":
        rc, expect = args
        got = _free(s, _node(lv, rc))
        assert got == sorted(_node(lv, e) for e in expect), (where, claim, [lv.rc(lv.cell_of[g]) for g in got])
    elif kind == "needs_both":
        rc, pair = args
        cell = lv.cell(*rc)
        nbs = lv.neighbours[cell]
        assert s.grid[cell] == EMPTY and cell not in lv.sockets, (where, claim)
        assert len(nbs) == 2 and any(lv.sockets.get(nb) == pair for nb in nbs), (where, claim, nbs)
    elif kind in ("only", "only_now"):
        pair, rs = args
        routes = s.legal_routes(pair, _reasons(rs))
        assert len(routes) == 1 and _same_route(routes[0], sol[pair]), (where, claim, len(routes))
        if kind == "only":
            assert pair in now and _same_route(now[pair], sol[pair]), (where, "the forced wire is not drawn", pair)
    elif kind == "starts":
        pair, rs, k = args
        routes = s.legal_routes(pair, _reasons(rs))
        assert routes and all(r[:k] == list(sol[pair][:k]) for r in routes), (where, claim, len(routes))
    elif kind == "strands":
        rc, free = args
        gp, gpath = st["ghost"]
        assert lv.legal_trail(gp, gpath) and lv.connects(gp, gpath), (where, "ghost route is not legal")
        laid = dict(before)
        laid[gp] = gpath
        g = Search(lv, laid)
        cell = lv.cell(*rc)
        assert g.grid[cell] == EMPTY and g.usable_around(cell) == free < 2, (where, claim, g.usable_around(cell))
    elif kind == "strands_now":
        rc, free = args
        cell = lv.cell(*rc)
        assert s.grid[cell] == EMPTY and s.usable_around(cell) == free < 2, (where, claim)
    elif kind == "sockets":
        assert all(lv.cell(*rc) in lv.sockets for rc in args[0]), (where, claim)
    elif kind == "dead_cell":
        assert lv.cell(*args[0]) in lv.dead, (where, claim)
    elif kind == "on_route":
        pair, rc = args
        assert lv.cell(*rc) in sol[pair], (where, claim)
    elif kind == "directions":
        pair, start, moves = args
        path = list(sol[pair]) if sol[pair][0] == lv.cell(*start) else list(sol[pair])[::-1]
        assert path[0] == lv.cell(*start), (where, claim)
        step = {"u": -lv.w, "d": lv.w, "l": -1, "r": 1}
        got = "".join(next(m for m, d in step.items() if lv.cell_of[b] - lv.cell_of[a] == d)
                      for a, b in zip(path, path[1:]))
        assert got == moves, (where, claim, got)
    elif kind == "turn_traps":
        # every turn off this wire's route, in the first k steps, traps the pair named for that side
        pair, start, k, sides = args
        path = list(sol[pair]) if sol[pair][0] == lv.cell(*start) else list(sol[pair])[::-1]
        for i in range(k):
            for x in _free(Search(lv, {**before, pair: path[:i + 1]}), path[i]):
                if x == path[i + 1]:
                    continue
                dc = lv.cell_of[x] % lv.w - lv.cell_of[path[i]] % lv.w
                side = "left" if dc < 0 else "right" if dc > 0 else "straight"
                assert side in sides, (where, claim, i, side)
                trial = Search(lv, {**before, pair: path[:i + 1] + [x]})
                assert trial.trapped(sides[side]), (where, claim, i, side)
    elif kind == "board":
        w, h, pairs, chips = args
        assert (lv.w, lv.h, len(lv.pairs), len(lv.dead)) == (w, h, pairs, chips), (where, claim)
    elif kind == "keyed":
        pair, cells = args
        want = sorted(lv.cell(*rc) for rc in cells)
        got = sorted(o["cell"] for o in lv.obstacles if o["kind"] == "keyed")
        assert got == want and all(o["pair"] == pair for o in lv.obstacles if o["kind"] == "keyed"), (where, claim)
        assert all(lv.is_open(c) and c not in lv.sockets and lv.only[c] == pair for c in want), (where, claim)
        assert all(c in sol[pair] for c in want), (where, "the keyed cells lie on their pair's wire")
    elif kind == "without_keys":
        # the keys are what rule the other route out: without them there would be more, through the keys
        pair, rs, count, (a_rc, b_rc) = args
        bare = dict(LEVELS[lv.number])
        bare["o"] = [o for o in bare["o"] if o["kind"] != "keyed"]
        lv2 = Level(lv.number, bare)
        keys = {o["cell"] for o in lv.obstacles if o["kind"] == "keyed"}
        routes = Search(lv2, state).legal_routes(pair, _reasons(rs))
        assert len(routes) == count, (where, claim, len(routes))
        others = [r for r in routes if not _same_route(r, sol[pair])]
        assert len(others) == count - 1 and all(keys <= set(r) for r in others), (where, claim)
        a, b = lv.cell(*a_rc), lv.cell(*b_rc)
        assert all(any({x, y} == {a, b} for x, y in zip(r, r[1:])) for r in others), (where, "enters the keys elsewhere")
        assert Search(lv2).count(cap=2) == (2, True), (where, "without its keys the board has two solutions")
    elif kind == "must_cover_keyed":
        pair = args[0]
        keys = {o["cell"] for o in lv.obstacles if o["kind"] == "keyed" and o["pair"] == pair}
        routes = [r for r in s.legal_routes(pair, []) if keys <= set(r)]
        assert len(routes) == 1 and _same_route(routes[0], sol[pair]), (where, claim, len(routes))
    elif kind == "bends_beside":
        pair, a_rc, b_rc = args
        path = list(sol[pair])
        a, b = lv.cell(*a_rc), lv.cell(*b_rc)
        assert a in path and b in path and b in lv.neighbours[a], (where, claim)
        assert abs(path.index(a) - path.index(b)) > 1, (where, "not a bend: the two cells follow each other")
    elif kind == "keyed_only_now":
        pair, cells = args
        for rc in cells:
            c = lv.cell(*rc)
            assert [p for p, path in now.items() if c in path] == [pair], (where, claim)
    elif kind == "socket":
        rc, pair = args
        assert lv.sockets.get(lv.cell(*rc)) == pair, (where, claim)
    elif kind == "adjacent":
        a, b, yes = args
        assert (_node(lv, b) in lv.neighbours[_node(lv, a)]) == yes, (where, claim)
    elif kind == "chain":
        pair, start, k = args[:3]
        first = args[3] if len(args) > 3 else 0
        path = list(sol[pair]) if sol[pair][0] == lv.cell(*start) else list(sol[pair])[::-1]
        assert path[0] == lv.cell(*start), (where, claim)
        for i in range(first, k):
            laid = dict(before)
            laid[pair] = path[:i + 1]
            assert _free(Search(lv, laid), path[i]) == [path[i + 1]], (where, claim, i)
    elif kind == "lane":
        pair, cells = args
        empties = sorted(n for n in range(lv.node_count) if s.grid[n] == EMPTY)
        assert empties == sorted(sol[pair][1:-1]) == sorted(lv.cell(*rc) for rc in cells), (where, claim)
        assert len(s.legal_routes(pair, [])) == 1, (where, claim)
    elif kind == "fills":
        pairs, rs = args
        laid = dict(before)
        for p in pairs:
            routes = Search(lv, laid).legal_routes(p, _reasons(rs))
            assert len(routes) == 1 and _same_route(routes[0], sol[p]), (where, claim, p, len(routes))
            laid[p] = sol[p]
    elif kind == "length":
        pair, n = args
        assert len(sol[pair]) == n, (where, claim)
    elif kind == "via_jump":
        assert any(lv.is_via_jump(a, b) for a, b in zip(sol[args[0]], sol[args[0]][1:])), (where, claim)
    elif kind == "dead":
        assert sorted(lv.dead) == sorted(lv.cell(*rc) for rc in args[0]), (where, claim)
    elif kind == "cut":
        assert lv.cuts == {frozenset((lv.cell(*args[0]), lv.cell(*args[1])))}, (where, claim)
        assert lv.cell(*args[1]) not in lv.neighbours[lv.cell(*args[0])], (where, claim)
    elif kind == "cut_respected_now":
        for cut in lv.cuts:
            a, b = sorted(cut)
            assert any(a in path for path in now.values()) and any(b in path for path in now.values()), where
            for path in now.values():
                for x, y in zip(path, path[1:]):
                    assert {lv.cell_of[x], lv.cell_of[y]} != {a, b}, (where, "a wire crosses the cut")
    elif kind == "fuse":
        rc, owner, by = args
        cell = lv.cell(*rc)
        assert lv.fuses() == [{"kind": "fuse", "socketCell": cell, "poweredBy": by}], (where, claim)
        assert lv.sockets.get(cell) == owner, (where, claim)
        assert cell not in lv.blown(now), (where, "the fuse should still be dark")
    elif kind == "blown_now":
        cell = lv.cell(*args[0])
        assert cell in lv.blown(now) and cell not in lv.blown(before), (where, claim)
    elif kind == "fuse_rules":
        pair = args[0]
        o = lv.fuses()[0]
        dark = {o["socketCell"]}
        path = sol[pair] if sol[pair][-1] == o["socketCell"] else sol[pair][::-1]   # lit end first
        assert lv.legal_trail(pair, path[:-1], dark), (where, "a fused wire can be begun from its lit end")
        assert not lv.legal_trail(pair, path, dark), (where, "it must not finish into a dark socket")
        assert not lv.legal_trail(pair, path[::-1], dark), (where, "nor start from one")
        assert lv.legal_trail(pair, path, set()), (where, "once blown it can finish")
    elif kind == "relay":
        rc, pair = args
        assert [o for o in lv.obstacles if o["kind"] == "relay"] == [{"kind": "relay", "cell": lv.cell(*rc), "pair": pair}], (where, claim)
    elif kind == "relay_only_now":
        rc, pair = args
        cell = lv.cell(*rc)
        assert [p for p, path in now.items() if cell in path] == [pair], (where, claim)
    elif kind == "passes_now":
        pair, rc = args
        assert lv.cell(*rc) in now[pair], (where, claim)
    elif kind == "solder":
        pair, cells = args
        want = [lv.cell(*rc) for rc in cells]
        assert [o for o in lv.obstacles if o["kind"] == "solder"] == [{"kind": "solder", "pair": pair, "cells": want}], (where, claim)
        joined = sol[pair]
        i = joined.index(want[0])
        assert joined[i:i + len(want)] == want or joined[i - len(want) + 1:i + 1][::-1] == want, (where, "the wire runs through the trace")
    elif kind == "bridge":
        cell = lv.cell(*args[0])
        assert lv.bridges == [cell], (where, claim)
        across = [x for x in lv.neighbours[cell]]
        down = [x for x in lv.neighbours[lv.vnode_of[cell]]]
        assert sorted(lv.cell_of[x] for x in across) == [cell - 1, cell + 1], (where, "the lane runs straight across")
        assert sorted(lv.cell_of[x] for x in down) == [cell - lv.w, cell + lv.w], (where, "the deck runs straight down")
    elif kind == "bridge_lanes_now":
        rc, under, over = args
        cell = lv.cell(*rc)
        assert cell in now[under] and lv.vnode_of[cell] in now[over], (where, claim)
    elif kind == "via":
        a, b = lv.cell(*args[0]), lv.cell(*args[1])
        assert lv.via_of == {a: b, b: a}, (where, claim)
        assert lv.forced[a] == [b] and lv.forced[b] == [a], (where, "a wire through a hole jumps to its twin")
    elif kind == "wrap":
        assert lv.wrap and all(lv.cell(r, 0) in lv.neighbours[lv.cell(r, lv.w - 1)] or not lv.is_open(lv.cell(r, 0))
                               or not lv.is_open(lv.cell(r, lv.w - 1)) for r in range(lv.h)), (where, claim)
    elif kind == "no_route_without_wrap_now":
        pair = args[0]
        flat = dict(LEVELS[lv.number])
        flat.pop("wr")
        lv2 = Level(lv.number, flat)
        assert lv2.solution[pair] == lv.solution[pair], where
        assert Search(lv2, state).legal_routes(pair, []) == [], (where, claim)
    elif kind == "all_routes_wrap_now":
        routes = s.legal_routes(args[0], [])
        assert routes and all(any(_is_wrap_step(lv, a, b) for a, b in zip(r, r[1:])) for r in routes), (where, claim)
    elif kind == "unique_now":
        assert s.count(cap=2) == (1, True), (where, claim)
    elif kind == "wraps_in_row":
        pair, row = args
        steps = [(a, b) for a, b in zip(sol[pair], sol[pair][1:]) if _is_wrap_step(lv, a, b)]
        assert len(steps) == 1 and lv.rc(lv.cell_of[steps[0][0]])[0] == row, (where, claim)
    elif kind == "strokes_now":
        drags, perfect = args
        paths, joined = play(lv, drags)
        assert perfect_now(joined) == perfect == st["top"][2], (where, claim, joined)
        for p in range(len(lv.pairs)):
            assert paths[p] == list(now.get(p, [])), (where, "the strokes do not draw this picture", p)
    elif kind == "undo_restart":
        drags = [c for c in st["claims"] if c[0] == "strokes_now"][0][1]
        paths, joined = play(lv, drags)
        # Undo of a joined wire is a joined change too (strokes.ts), so it never brings the Perfect back;
        # Restart starts the level afresh.
        assert not perfect_now(joined), where
        _, fresh = play(lv, [])
        assert perfect_now(fresh), where
    elif kind == "finish_perfect":
        drags = [c for c in st["claims"] if c[0] == "strokes_now"][0][1]
        paths, joined = play(lv, drags)
        assert perfect_for(lv, paths, joined) == args[0], (where, claim)
        assert not perfect_for(lv, paths, joined + 1) and not perfect_for(lv, paths, joined, reveals=1), where
    else:
        raise AssertionError(f"{where}: unknown claim {kind}")


def _solved(lv, wires):
    """engine.ts isSolved: every pair joined by a legal, rule-abiding walk; every node covered once."""
    owner = {}
    for p in range(len(lv.pairs)):
        path = wires.get(p, [])
        if not lv.connects(p, path) or not lv.is_walk(path) or not lv.honours(p, path):
            return False
        for i, node in enumerate(path):
            if node in owner:
                return False
            if 0 < i < len(path) - 1 and node in lv.sockets:
                return False
            owner[node] = p
    return all(owner.get(n) is not None for n in range(lv.node_count) if lv.usable[n])


def _check_svg(svg, where):
    import xml.etree.ElementTree as ET
    root = ET.fromstring(svg)
    assert root.tag == "{http://www.w3.org/2000/svg}svg", where
    assert "viewBox" in root.attrib and "width" not in root.attrib and "height" not in root.attrib, where
    vb = [float(v) for v in root.attrib["viewBox"].split()]
    assert vb[0] == vb[1] == 0 and 360 <= vb[2] <= 480 and vb[3] > 0, (where, vb)
    assert not re.search(r"\sid=", svg) and "<defs" not in svg and "url(#" not in svg and "<image" not in svg, where
    for el in root.iter():
        if el.tag.endswith("}text"):
            assert el.attrib.get("font-family") == FONT, where


AMERICAN = re.compile(r"\b(color|colors|center|centered|neighbor|neighbors|gray|favorite)\b", re.I)


def _check_text(text, where, words=None):
    assert text and text == text.strip(), where
    assert "—" not in text and "–" not in text and " - " not in text, (where, "no dashes")
    assert not AMERICAN.search(text), (where, "British spelling")
    if words:
        assert len(text.split()) <= words, (where, len(text.split()))


def check():
    # the level data is the game's, and every board has exactly one solution
    if os.path.exists(GAME_JOURNEY):
        with open(GAME_JOURNEY, encoding="utf-8") as f:
            shipped = json.load(f)["levels"]
        for n, packed in LEVELS.items():
            assert shipped[n - 1] == packed, f"level {n} differs from the game's journey.json"
    for n in LEVELS:
        lv = level(n)
        assert _solved(lv, dict(enumerate(lv.solution))), f"level {n}: the stored solution is not a solution"
        assert Search(lv).count(cap=2, max_nodes=3_000_000) == (1, True), f"level {n}: not exactly one solution"

    # agreement with the site's own facts (content_lumiwire.py)
    import sys
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if root not in sys.path:
        sys.path.insert(0, root)
    import content_lumiwire as site
    chapter_of = lambda n: next(name for name, a, b, _ in site.CHAPTERS if a <= n <= b)

    g = guide(lambda k: k)
    secs = _sections()
    assert [s["id"] for s in g["sections"]] == [s["id"] for s in secs]
    assert len({s["id"] for s in secs}) == len(secs)
    _check_text(g["title"], "title")
    _check_text(g["lede"], "lede", 45)

    kinds = {"Dead chips": "dead", "Cut traces": "cut", "Fuses": "fuse", "Relays": "relay",
             "Soldered traces": "solder", "Bridges": "bridge", "Vias": "via", "Wrap-around edges": "wrap",
             "Keyed cells": "keyed"}
    for ob in site.OBSTACLES:
        sec = next((s for s in secs if s["heading"] == ob["name"]), None)
        assert sec is not None, f"no section for {ob['name']}"
        assert sec["level"] == ob["level"] and sec.get("kind") == kinds[ob["name"]], ob["name"]
        assert chapter_of(sec["level"]) == sec["chapter"] and site.CHAPTERS[ob["chapter"] - 1][0] == sec["chapter"], ob["name"]
        assert f"Level {sec['level']}" in sec["intro"] and sec["chapter"] in sec["intro"], ob["name"]
        lv = level(sec["level"])
        has = {"dead": bool(lv.dead), "cut": bool(lv.cuts), "wrap": lv.wrap}
        for o in lv.obstacles:
            has[o["kind"]] = True
        assert has.get(sec["kind"]), (ob["name"], "the level does not have this trick")
    walk = secs[0]
    assert walk["id"] == "walkthrough" and walk["heading"] == "Solve one with us"
    assert "Level 14 from the Journey" in walk["intro"] and chapter_of(14) == "Mainboard" in walk["intro"]
    lv14 = level(14)
    assert f"{lv14.w}×{lv14.h}" in walk["intro"] and len(lv14.pairs) == 6 and "six pairs" in walk["intro"]
    assert 6 <= len(walk["steps"]) <= 10
    assert any("joined wire" in t for _, t in site.PERFECT) and secs[-1]["id"] == "perfect"

    for sec, gsec in zip(secs, g["sections"]):
        lv = level(sec["level"])
        _check_text(sec["heading"], sec["id"])
        _check_text(sec["intro"], sec["id"] + " intro", 45)
        assert 2 <= len(sec["steps"]) <= 10, sec["id"]
        before = {}
        for i, (st, gst) in enumerate(zip(sec["steps"], gsec["steps"])):
            where = f"{sec['id']} step {i + 1}"
            _check_text(st["title"], where, 7)
            _check_text(st["caption"], where, 45)
            _check_text(st["alt"], where + " alt")
            for text in (st["title"], st["caption"], st["alt"]):
                words = re.findall(r"[a-z]+", text.lower())
                for w_i, w in enumerate(words):
                    if w in WIRE_NAMES:
                        idx = WIRE_NAMES.index(w)
                        assert idx < len(lv.pairs), (where, "names a pair the level does not have", w)
                        nxt = words[w_i + 1] if w_i + 1 < len(words) else ""
                        assert nxt not in GLYPH_NAMES or GLYPH_NAMES.index(nxt) == idx, (where, w, nxt)
            _check_svg(gst["svg"], where)
            now = st["wires"]
            wrong = bool(st["ghost"]) or bool(st["wrong"])
            assert wrong == st["caption"].startswith("Wrong on purpose"), (where, "wrong pictures say so")
            # every wire is a legal drag, no two wires share a cell or a bridge lane
            dark = {o["socketCell"] for o in lv.fuses()} - lv.blown(now)
            used = {}
            for p, path in now.items():
                assert len(path) >= 2 and lv.legal_trail(p, path, dark), (where, "illegal wire", p)
                assert lv.honours(p, path) or not lv.connects(p, path), (where, "obstacle rule broken", p)
                for node in path:
                    assert node not in used, (where, "wires share a cell", p, used.get(node))
                    used[node] = p
                full = list(lv.solution[p])
                ok = any(path == seq[:len(path)] for seq in (full, full[::-1]))
                assert ok or p in st["wrong"], (where, "wire disagrees with the solution", p)
                if p in st["wrong"]:
                    assert not ok, where
            for o in lv.fuses():
                owner = lv.sockets[o["socketCell"]]
                if owner in now:
                    assert o["socketCell"] in lv.blown(now), (where, "a fused pair drawn before its fuse blew")
            for cell in st["rings"]:
                assert cell in lv.sockets, (where, "rings go round sockets")
            if st["window"]:
                # a cut-out picture says so, shows every cell its caption names, and keeps cells readable
                r0, c0, r1, c1 = st["window"]
                assert "part of the board" in st["alt"], (where, "the alt must say it shows part of the board")
                assert (c1 - c0) <= 8 < lv.w, (where, "a window is for a big board, and must be small")
                inside = lambda c: r0 <= c // lv.w < r1 and c0 <= c % lv.w < c1
                for claim in st["claims"]:
                    for rc in [a for a in claim[1:] if isinstance(a, tuple) and len(a) == 2 and all(isinstance(v, int) for v in a)]:
                        assert inside(lv.cell(*rc)), (where, "a claim about a cell outside the picture", claim)
            else:
                assert lv.w <= 11, (where, "boards wider than 11 are shown in parts")
            for claim in st["claims"]:
                _check_claim(lv, claim, before, now, st, where)
            before = now
        last = sec["steps"][-1]
        assert last["footer"] == "Complete", sec["id"]
        assert set(last["wires"]) == set(range(len(lv.pairs))), (sec["id"], "the last picture is the finished board")
        assert all(_same_route(last["wires"][p], lv.solution[p]) for p in last["wires"]), sec["id"]
        assert _solved(lv, last["wires"]), (sec["id"], "the last picture is not a complete, valid board")
        assert not any(s["footer"] for s in sec["steps"][:-1]), sec["id"]

    # the walk-through lays the wires one at a time, each one forced, in the order shown
    laid = set()
    for st in walk["steps"]:
        new = set(st["wires"]) - laid
        assert len(new) <= 1, "one wire per picture"
        if new:
            p = new.pop()
            assert any(c[0] in ("only", "lane") and c[1] == p for c in st["claims"]), ("no reason given for", p)
        laid = set(st["wires"])
    return True
