"""Loopo, step by step: one Journey level played in ten pictures, then the tricks.

Round 3 (build 15): the bubbles rest on calm water, and a level gives you a goal and a
number of loops instead of a timer. Every picture is a scene kept as data (bubbles,
urchins, the control points of the finger's line), and check() replays the game's own
rules on it: which bubbles a loop holds, whether it pops, what it costs, the power it
leaves, a Bomb's blast, Lightning's jumps, Paint's new colours, a bonus pop, and the
goal and loops in the HUD. The pictures draw what the rules compute, so a picture can't
show a pop the game wouldn't make.

The walk-through is built one step from the last: each picture's board is what the
previous picture left (what didn't pop, plus the power a loop earned).

Two things a still picture can't show, so the pictures keep them simple:
  * after a pop the board settles (gaps are pulled shut). Here the bubbles stay where
    they were, except in the step about a bonus pop, where arrows show the settling;
  * a Dart flies for four seconds in a random direction. Its line here is the start of
    one flight, and only what that line touches is drawn popping.

Pictures use the game's field units one to one: the water is FIELD_WIDTH (390) units
wide, as on the phone, so the closing distance, the Bomb's blast and the touching
distance are the game's own numbers with no scaling.

Every rule and number below comes from the Loopo source (the sibling repo
../loopo/src). check() compares them with that source when it is there.
"""

import json
import math
import os
import re

# --- The game's numbers (round 3, build 15) -------------------------------------------
# src/engine/constants.ts (LAB_DEFAULTS and LAB_UPGRADE_STEPS for the round 3 rules).
FIELD_WIDTH = 390                    # FIELD_WIDTH
BUBBLE_R = 20                        # LAB_DEFAULTS.bubbleRadius
URCHIN_R = 20                        # LAB_DEFAULTS.urchinRadius
URCHIN_SPAN = 2.9                    # src/theme/lagoon.ts urchinPictureSpan (spikes reach 1.45 r)
PICTURE_SPAN = 128 / 56              # src/theme/lagoon.ts bubbleRecipe.pictureSpan
PERFECT_RATIO = 1.6                  # PERFECT_RATIO: loop area at most this x the popping bubbles' hull
PERFECT_MULT = 1.5                   # PERFECT_MULT: a PERFECT loop's points
PERFECT_MIN_SUM = 2                  # PERFECT_MIN_SUM
HULL_POINTS = 16                     # HULL_POINTS_PER_BUBBLE
NEAR_LINE = 0.35                     # FEEL_DEFAULTS.nearLine   (capture.ts)
DEEP_INSIDE = 0.5                    # FEEL_DEFAULTS.deepInside (capture.ts)
MIN_LOOP_AREAS = 1.25                # FEEL_DEFAULTS.minLoopAreas (stroke.ts minLoopArea)
CLOSE_GAP_MIN = 40                   # FEEL_DEFAULTS.closeGapMin (device points)
CLOSE_GAP_SHARE = 0.2                # FEEL_DEFAULTS.closeGapShare (share of the line's length)
CLOSE_GAP_MAX = 100                  # FEEL_DEFAULTS.closeGapMax (device points)
STROKE_MIN_POINT_DIST = 3            # STROKE_MIN_POINT_DIST
EARN_DART_MIN = 4                    # LAB_DEFAULTS.earnDartMin
EARN_BOMB_MIN = 5                    # LAB_DEFAULTS.earnBombMin
EARN_COLOUR_MIN = 6                  # LAB_DEFAULTS.earnColourMin
EARN_LIGHTNING_MIN = 7               # LAB_DEFAULTS.earnLightningMin (levels with the new powers)
BOMB_BLAST = 0.7                     # LAB_UPGRADE_STEPS.bombBlast[0]: the blast circle, share of the width across
DART_SECONDS = 4.0                   # LAB_UPGRADE_STEPS.dartTime[0]
LIGHTNING_JUMPS = 10                 # LAB_UPGRADE_STEPS.lightning[0]
PAINT_COUNT = 10                     # LAB_UPGRADE_STEPS.paint[0]
DART_RADIUS = 18                     # LAB_DEFAULTS.dartRadius
AFTERSHOCK_MIN = 4                   # LAB_DEFAULTS.aftershockMin: touching bubbles that pop by themselves
AFTERSHOCK_GAP = 16                  # LAB_DEFAULTS.aftershockGap: "touching" on a calm board, edge to edge
LINK_DISTANCE = 120                  # LAB_DEFAULTS.linkDistance: powers this close are joined
URCHIN_LOOPS = 2                     # LAB_DEFAULTS.urchinLoops: a loop round an urchin costs this many
FRENZY_COINS = 5                     # LAB_DEFAULTS.frenzyCoins: each leftover loop's dart on a first win
FRENZY_COIN_CAP = 25                 # LAB_DEFAULTS.frenzyCoinCap
PAINT_LEVEL = 8                      # src/content/journeyLevels.json: the first level with Paint
LIGHTNING_LEVEL = 9                  # src/content/journeyLevels.json: the first level that earns Lightning
BLAST_R = BOMB_BLAST * FIELD_WIDTH / 2
MIN_LOOP_AREA = MIN_LOOP_AREAS * math.pi * BUBBLE_R * BUBBLE_R
TOUCH = 2 * BUBBLE_R + AFTERSHOCK_GAP   # centres at most this far apart touch
# A phone's field is 390 units across its width, so a device point is about one unit;
# the closing gaps are checked at every scale a phone or small tablet might use.
PHONE_SCALES = (0.9, 1.0, 1.1, 1.25, 1.5)

PLAIN = {"c": "coral", "m": "mint", "l": "lemon", "v": "lavender", "s": "sky"}
COLOUR_ORDER = ("coral", "mint", "lemon", "lavender", "sky")      # COLOUR_ORDER
POWERS = {"B": "bomb", "C": "colour", "D": "dart", "Z": "lightning", "P": "paint"}
POWER_NAME = {"B": "Bomb", "C": "Colour bubble", "D": "Dart", "Z": "Lightning", "P": "Paint"}
ART = {"c": "bubble-coral", "m": "bubble-mint", "l": "bubble-lemon", "v": "bubble-lav", "s": "bubble-sky",
       "B": "power-bomb", "C": "power-colour", "D": "power-dart", "Z": "power-lightning", "P": "power-paint"}
KIND_OF = {v: k for k, v in PLAIN.items()}
# The middle of each bubble's gradient (src/theme/lagoon.ts bubbleGradients): pop particles.
TINT = {"c": "#FF5A70", "m": "#2FDC9C", "l": "#FFD23A", "v": "#A678FF", "s": "#4CC6FF",
        "B": "#FFD43A", "C": "#FFFFFF", "D": "#FFD43A", "Z": "#FFE45C", "P": "#FF8AD8"}
# The game's words (src/content/strings.ts).
WORDS = {"perfect": "PERFECT", "bonus": "Bonus!", "urchin": "Urchin inside!", "tap": "Tap to speed up"}

# --- The look (src/theme/lagoon.ts) ---------------------------------------------------
WATER = (("#2A6FD8", 0.0), ("#2450C0", 0.36), ("#1C3090", 0.74), ("#172268", 1.0))   # water.play
FONT = "Figtree, system-ui, sans-serif"
NAVY = "#17336F"          # panel.text
AMBER = "#FFD43A"         # toneMain.yellow: the closing preview, the blast circle, PERFECT
DANGER = "#FF3F6C"        # danger.main: a mixed loop's flash, the urchin warning
PILL = "#091A5C"          # pill.fill rgba(9,26,92,0.6)
LOOPS_FILL = "#FFD43A"    # the calm HUD's loops pill
LOOPS_TEXT = "#4A2600"
VIEW_W = 400
FX, FY = 5, 5             # the water's top-left corner in the picture
WALK_H = 462              # walk-through pictures
TRICK_H = 360             # trick pictures
HUD_H = 58                # the HUD row at the top of the water

# --- Geometry (the same tests as src/engine/geometry.ts) -----------------------------
def point_in_polygon(px, py, poly):
    inside = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > py) != (yj > py) and px < (xj - xi) * (py - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def dist_to_segment(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    l2 = vx * vx + vy * vy
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy) / l2))
    return math.hypot(px - (ax + vx * t), py - (ay + vy * t))


def dist_to_polyline(px, py, pts, closed):
    n = len(pts)
    best = float("inf")
    last = n if closed else n - 1
    for i in range(last):
        a, b = pts[i], pts[(i + 1) % n]
        best = min(best, dist_to_segment(px, py, a[0], a[1], b[0], b[1]))
    return best


def polygon_area(poly):
    s = 0.0
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2


def convex_hull(points):
    pts = sorted(set(points))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def _orient(ax, ay, bx, by, cx, cy):
    return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)


def segments_cross(a, b, c, d):
    """True when a->b properly crosses c->d (geometry.ts segmentsIntersect)."""
    d1 = _orient(c[0], c[1], d[0], d[1], a[0], a[1])
    d2 = _orient(c[0], c[1], d[0], d[1], b[0], b[1])
    d3 = _orient(a[0], a[1], b[0], b[1], c[0], c[1])
    d4 = _orient(a[0], a[1], b[0], b[1], d[0], d[1])
    return d1 * d2 < 0 and d3 * d4 < 0


def intersection_t(a, b, c, d):
    rx, ry = b[0] - a[0], b[1] - a[1]
    sx, sy = d[0] - c[0], d[1] - c[1]
    den = rx * sy - ry * sx
    return ((c[0] - a[0]) * sy - (c[1] - a[1]) * sx) / den


def path_length(pts):
    return sum(math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]) for i in range(1, len(pts)))


# --- The finger's line -----------------------------------------------------------------
def _catmull_closed(cps, per=14):
    n = len(cps)
    out = []
    for i in range(n):
        p0, p1, p2, p3 = cps[(i - 1) % n], cps[i], cps[(i + 1) % n], cps[(i + 2) % n]
        for k in range(per):
            t = k / per
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    return out


class _Curve:
    """A closed smooth curve through control points, walked by arc length."""

    def __init__(self, cps):
        self.pts = _catmull_closed(cps)
        self.cum = [0.0]
        n = len(self.pts)
        for i in range(1, n + 1):
            a, b = self.pts[i - 1], self.pts[i % n]
            self.cum.append(self.cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        self.length = self.cum[-1]
        # outward normal sign: probe from the middle of the first segment
        x, y, nx, ny = self._raw(self.length * 0.01)
        self.sign = 1.0 if not point_in_polygon(x + nx * 2, y + ny * 2, self.pts) else -1.0

    def _raw(self, s):
        s %= self.length
        lo, hi = 0, len(self.pts)
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if self.cum[mid] <= s:
                lo = mid
            else:
                hi = mid
        a, b = self.pts[lo], self.pts[(lo + 1) % len(self.pts)]
        seg = max(1e-9, self.cum[lo + 1] - self.cum[lo])
        t = (s - self.cum[lo]) / seg
        tx, ty = (b[0] - a[0]) / seg, (b[1] - a[1]) / seg
        return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, ty, -tx

    def at(self, s, offset=0.0):
        """The point at arc length s, pushed `offset` units outwards."""
        x, y, nx, ny = self._raw(s)
        return (x + nx * self.sign * offset, y + ny * self.sign * offset)


def finger_path(loop):
    """The points the finger drew, at least STROKE_MIN_POINT_DIST apart (stroke.ts addPoint).

    close "lift": the line ends `gap` units short of its start and the finger lifts.
    close "open": the same, with the finger still down (nothing has closed yet).
    close "cross": the line comes in from outside, goes round, and on the way back runs
    out over its own start, crossing it, so the loop closes as it crosses.
    """
    c = _Curve(loop["cps"])
    step = 4.0
    pts = []
    if loop["close"] in ("lift", "open"):
        end = c.length - loop.get("gap", 26)
        s = 0.0
        while s < end:
            pts.append(c.at(s))
            s += step
        pts.append(c.at(end))
    else:
        lead, eps, tail, off = loop.get("lead", 34.0), 14.0, loop.get("tail", 30.0), loop.get("off", 9.0)
        s = -lead
        while s <= c.length + tail:
            if s < eps:
                o = off * (eps - s) / (eps + lead)
            elif s > c.length - eps:
                o = 2 * off * (s - (c.length - eps)) / (eps + tail)
            else:
                o = 0.0
            pts.append(c.at(s, o))
            s += step
    out = [pts[0]]
    for p in pts[1:]:
        if math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) >= STROKE_MIN_POINT_DIST:
            out.append(p)
    return [(round(x, 2), round(y, 2)) for x, y in out]


def close_tolerance(length, scale):
    """stroke.ts closeTolerance, with the device-point gaps turned into field units."""
    t = max(CLOSE_GAP_MIN / scale, CLOSE_GAP_SHARE * length)
    return min(t, CLOSE_GAP_MAX / scale)


def ring_by_crossing(pts):
    """stroke.ts tryCloseRing, point by point as the finger draws. Returns (n, ring) or None."""
    for n in range(4, len(pts)):
        a, b = pts[n - 1], pts[n]
        hit, hit_t, hit_ring = -1, float("inf"), None
        for j in range(0, n - 3):
            if segments_cross(a, b, pts[j], pts[j + 1]):
                t = intersection_t(a, b, pts[j], pts[j + 1])
                if t < hit_t:
                    h = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                    ring = [h] + list(pts[j + 1:n + 1])
                    if polygon_area(ring) >= MIN_LOOP_AREA:
                        hit, hit_t, hit_ring = j, t, ring
        if hit >= 0:
            return n, hit_ring
    return None


def ring_by_lift(pts):
    """stroke.ts tryGapClose: the ends are within the closing distance on every phone scale."""
    gap = math.hypot(pts[-1][0] - pts[0][0], pts[-1][1] - pts[0][1])
    length = path_length(pts)
    if all(gap <= close_tolerance(length, s) for s in PHONE_SCALES) and polygon_area(pts) >= MIN_LOOP_AREA:
        return list(pts)
    return None



# --- The rules (src/engine/capture.ts, evaluate.ts, labCore.ts, lab.ts, darts.ts) ----------
DEEP, CAPTURED, IGNORED = "deep", "captured", "ignored"


def classify(x, y, ring):
    r = BUBBLE_R
    d = dist_to_polyline(x, y, ring, True)
    if point_in_polygon(x, y, ring):
        return DEEP if d >= DEEP_INSIDE * r else CAPTURED
    return CAPTURED if d < NEAR_LINE * r else IGNORED


def has_colour(kind):
    return kind in PLAIN


def lab_earn(plain, new_powers):
    """labCore labEarn: what a loop of `plain` plain bubbles leaves where it was."""
    if plain >= EARN_LIGHTNING_MIN and new_powers:
        return "Z"
    if plain >= EARN_COLOUR_MIN:
        return "C"
    if plain >= EARN_BOMB_MIN:
        return "B"
    return "D" if plain >= EARN_DART_MIN else None


def _hull_area(points):
    pts = []
    for x, y in points:
        for j in range(HULL_POINTS):
            a = 2 * math.pi * j / HULL_POINTS
            pts.append((x + BUBBLE_R * math.cos(a), y + BUBBLE_R * math.sin(a)))
    return polygon_area(convex_hull(pts))


def evaluate_ring(board, alive, urchins, ring, new_powers):
    """evaluateRing on a calm board, for the bubbles still `alive` (a set of indices)."""
    res = {"ring": ring, "cost": 0}
    if any(point_in_polygon(ux, uy, ring) for ux, uy in urchins):
        res.update(kind="urchin", cost=URCHIN_LOOPS)
        return res
    cls = {i: classify(board[i][1], board[i][2], ring) for i in alive}
    held = [i for i in sorted(alive) if cls[i] != IGNORED]
    counts = {c: 0 for c in COLOUR_ORDER}
    for i in held:
        if has_colour(board[i][0]):
            counts[PLAIN[board[i][0]]] += 1
    best, main, tie = 0, None, False
    for c in COLOUR_ORDER:
        if counts[c] > best:
            best, main, tie = counts[c], c, False
        elif counts[c] == best and counts[c] > 0:
            tie = True
    mixed = tie
    if not tie and main is not None:
        mixed = any(cls[i] == DEEP and has_colour(board[i][0]) and PLAIN[board[i][0]] != main for i in alive)
    res["held"] = held
    if mixed:
        res["kind"] = "mixed"
        res["offenders"] = [i for i in held if has_colour(board[i][0]) and (
            main is None or tie or (cls[i] == DEEP and PLAIN[board[i][0]] != main))]
        return res
    powers = [i for i in held if board[i][0] in POWERS]
    if not (best > 0 or powers):
        res["kind"] = "empty"
        return res
    pops = [i for i in held if board[i][0] in POWERS or (has_colour(board[i][0]) and PLAIN[board[i][0]] == main)]
    plain = sum(1 for i in pops if has_colour(board[i][0]))
    perfect = len(pops) >= PERFECT_MIN_SUM and polygon_area(ring) <= PERFECT_RATIO * _hull_area(
        [(board[i][1], board[i][2]) for i in pops])
    px = sum(board[i][1] for i in pops) / len(pops)
    py = sum(board[i][2] for i in pops) / len(pops)
    res.update(kind="pop", cost=1, main=main, pops=pops, plain=plain, perfect=perfect,
               earn=lab_earn(plain, new_powers), earn_at=(px, py), fired=powers)
    return res


def dart_flight(x, y, angle_deg, length, bounds):
    """darts.ts dartStep: straight, bouncing off the play area's edges (less the dart's
    radius). Returns the path's corner points (start, each bounce, end)."""
    l, t, r, b = bounds
    vx, vy = math.cos(math.radians(angle_deg)), math.sin(math.radians(angle_deg))
    pts = [(x, y)]
    left = length
    while left > 1e-6:
        cand = []
        if vx > 1e-9:
            cand.append((r - x) / vx)
        if vx < -1e-9:
            cand.append((l - x) / vx)
        if vy > 1e-9:
            cand.append((b - y) / vy)
        if vy < -1e-9:
            cand.append((t - y) / vy)
        hit = max(0.0, min(cand))
        go = min(hit, left)
        x, y = x + vx * go, y + vy * go
        pts.append((x, y))
        left -= go
        if go == hit:
            if abs(x - l) < 1e-6 or abs(x - r) < 1e-6:
                vx = -vx
            if abs(y - t) < 1e-6 or abs(y - b) < 1e-6:
                vy = -vy
    return pts


def dart_hits(board, alive, path):
    """Plain bubbles the dart touches (centre within r + dartRadius of its path), in the
    order it meets them; it flies over powers and urchins (darts.ts dartPops)."""
    order = {}
    walked = 0.0
    for k in range(1, len(path)):
        a, b = path[k - 1], path[k]
        seg = math.hypot(b[0] - a[0], b[1] - a[1])
        for i in alive:
            kind, bx, by = board[i]
            if not has_colour(kind) or i in order:
                continue
            if dist_to_segment(bx, by, a[0], a[1], b[0], b[1]) <= BUBBLE_R + DART_RADIUS:
                vx, vy = (b[0] - a[0]) / seg, (b[1] - a[1]) / seg
                order[i] = walked + (bx - a[0]) * vx + (by - a[1]) * vy
        walked += seg
    return sorted(order, key=order.get)


def joined(board, alive, start):
    """labCore labJoined: every power linked to `start` (centres within linkDistance; joins pass along)."""
    seen, todo = {start}, [start]
    while todo:
        i = todo.pop()
        for j in alive:
            if j not in seen and board[j][0] in POWERS and math.hypot(
                    board[j][1] - board[i][1], board[j][2] - board[i][2]) <= LINK_DISTANCE:
                seen.add(j)
                todo.append(j)
    return seen - {start}


def touching_groups(board, alive):
    """labCore groupTouching: plain bubbles of one colour whose edges are at most aftershockGap apart."""
    idx = [i for i in sorted(alive) if has_colour(board[i][0])]
    root = {i: i for i in idx}

    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i
    for a in range(len(idx)):
        for b in range(a + 1, len(idx)):
            i, j = idx[a], idx[b]
            if board[i][0] == board[j][0] and math.hypot(board[i][1] - board[j][1], board[i][2] - board[j][2]) <= TOUCH:
                root[find(j)] = find(i)
    groups = {}
    for i in idx:
        groups.setdefault(find(i), set()).add(i)
    return list(groups.values())


def _near(board, alive, at, kinds=None):
    best = None
    for i in alive:
        if kinds is not None and board[i][0] not in kinds:
            continue
        d = math.hypot(board[i][1] - at[0], board[i][2] - at[1])
        if d < 1.0 and (best is None or d < best[0]):
            best = (d, i)
    assert best is not None, "nothing at %r" % (at,)
    return best[1]


def play_top(scene):
    return FY + (HUD_H if scene.get("hud") else 0)


def scene_height(scene):
    return scene.get("h", TRICK_H)


def dart_bounds(scene):
    """darts.ts dartBounds: the play area less the dart's radius."""
    return (FX + DART_RADIUS, play_top(scene) + DART_RADIUS,
            FX + FIELD_WIDTH - DART_RADIUS, scene_height(scene) - FY - DART_RADIUS)


# --- One scene: replay its loops, the powers they set off, the settling ---------------------
def play(scene):
    """Everything check() and the drawing need: each loop's ring and result, the powers
    that went off and what each popped, the board as it is left."""
    board = [tuple(b) for b in scene["bubbles"]]
    alive = set(range(len(board)))
    urchins = list(scene.get("urchins", ()))
    new_powers = scene.get("new_powers", True)
    out = {"loops": [], "popping": set(), "painted": {}, "earned": [], "fired": [], "darts": [],
           "bonus": [], "moved": [], "cost": 0, "goal_popped": {}}

    def popped(ids, colour_count=None):
        for i in ids:
            if has_colour(board[i][0]):
                c = PLAIN[board[i][0]]
                out["goal_popped"][c] = out["goal_popped"].get(c, 0) + 1
                if colour_count is not None:
                    colour_count[c] = colour_count.get(c, 0) + 1
        out["popping"] |= set(ids)
        alive.difference_update(ids)

    def go_off(queue, colour):
        """Powers going off one after another: each lights what it reaches and what is joined to it."""
        done = set()
        while queue:
            i = queue.pop(0)
            if i in done:
                continue
            done.add(i)
            kind, x, y = board[i]
            src = {"kind": kind, "at": (x, y), "counts": {}, "pops": []}
            alive.discard(i)
            out["popping"].add(i)
            lit = set()
            if kind == "B":
                inside = [j for j in sorted(alive) if math.hypot(board[j][1] - x, board[j][2] - y) <= BLAST_R]
                src["pops"] = [j for j in inside if board[j][0] not in POWERS]
                lit |= {j for j in inside if board[j][0] in POWERS}
            elif kind == "C":
                src["pops"] = [j for j in sorted(alive) if has_colour(board[j][0]) and PLAIN[board[j][0]] == colour]
            elif kind == "Z":
                pos, hits = (x, y), []
                for _ in range(LIGHTNING_JUMPS):
                    cand = [j for j in sorted(alive) if j not in hits]
                    if not cand:
                        break
                    j = min(cand, key=lambda j: (math.hypot(board[j][1] - pos[0], board[j][2] - pos[1]), j))
                    assert board[j][0] not in POWERS, "Lightning would jump to a power here: keep powers out of reach"
                    hits.append(j)
                    pos = (board[j][1], board[j][2])
                src["pops"] = hits
            elif kind == "P":
                cand = [j for j in sorted(alive) if has_colour(board[j][0]) and PLAIN[board[j][0]] != colour]
                cand.sort(key=lambda j: (math.hypot(board[j][1] - x, board[j][2] - y), j))
                for j in cand[:PAINT_COUNT]:
                    out["painted"][j] = board[j][0]
                    board[j] = (KIND_OF[colour], board[j][1], board[j][2])
                src["painted"] = cand[:PAINT_COUNT]
            elif kind == "D":
                aim = scene.get("dart_aim", {}).get((round(x), round(y)))
                assert aim is not None, "a Dart goes off at %r: give its line in dart_aim" % ((round(x), round(y)),)
                path = dart_flight(x, y, aim[0], aim[1], dart_bounds(scene))
                src["pops"] = dart_hits(board, alive, path)
                src["path"] = path
                out["darts"].append({"path": path, "hits": src["pops"], "from": (x, y)})
            popped(src["pops"], src["counts"])
            lit |= joined(board, alive | {i}, i) & alive
            src["lit"] = sorted(lit)
            out["fired"].append(src)
            queue.extend(sorted(lit - done))

    for loop in scene.get("loops", ()):
        path = finger_path(loop)
        lr = {"path": path, "close": loop["close"], "spec": loop}
        if loop["close"] == "cross":
            got = ring_by_crossing(path)
            assert got is not None, "this line never crosses itself"
            n, ring = got
            lr["closed_at"] = n
        else:
            assert ring_by_crossing(path) is None, "this line crosses itself before the lift"
            ring = ring_by_lift(path)
            assert ring is not None, "this line ends too far from its start to close"
        lr["ring"] = ring
        res = evaluate_ring(board, alive, urchins, ring, new_powers)
        lr["result"] = res
        out["cost"] += res["cost"]
        if res["kind"] == "pop":
            own = [i for i in res["pops"] if board[i][0] not in POWERS]
            popped(own)
            if res["earn"]:
                out["earned"].append((res["earn"], round(res["earn_at"][0], 1), round(res["earn_at"][1], 1)))
            go_off(list(res["fired"]), res["main"])
        out["loops"].append(lr)

    # The board settles: bubbles move, and a touching group that has grown to
    # aftershockMin pops by itself (a bonus pop); groups that were that big already stay.
    moves = scene.get("settle", ())
    if moves:
        before = {i: len(g) for g in touching_groups(board, alive) for i in g}
        for (x0, y0), (x1, y1) in moves:
            i = _near(board, alive, (x0, y0))
            board[i] = (board[i][0], x1, y1)
            out["moved"].append((i, (x0, y0), (x1, y1)))
        for g in touching_groups(board, alive):
            if len(g) >= AFTERSHOCK_MIN and max(before[i] for i in g) < len(g):
                out["bonus"].append(sorted(g))
        for g in out["bonus"]:
            popped(g)

    # The win: every leftover loop flies as a dart from the top middle (lab.ts fireFrenzyDart).
    for angle, length in scene.get("frenzy", ()):
        x, y = FX + FIELD_WIDTH / 2, play_top(scene) + 2 * BUBBLE_R
        path = dart_flight(x, y, angle, length, dart_bounds(scene))
        hits = dart_hits(board, alive, path)
        out["darts"].append({"path": path, "hits": hits, "from": (x, y), "frenzy": True})
        popped(hits)

    for kind, x, y in scene.get("remove", ()):
        # Bubbles a Dart popped later in its flight, off the picture's line (they are simply gone next time).
        i = _near(board, alive, (x, y), {kind})
        alive.discard(i)
        out.setdefault("removed", []).append(i)
    out["board"] = board
    out["alive"] = alive
    return out


def board_after(scene, res):
    """The board a scene leaves: what didn't pop (painted bubbles in their new colour, settled
    bubbles where they came to rest), then the powers its loops earned."""
    b = res["board"]
    return [b[i] for i in sorted(res["alive"]) if i not in res.get("removed", ())] + list(res["earned"])

# --- Drawing ------------------------------------------------------------------------------
def _n(v):
    s = "%.1f" % v
    return s[:-2] if s.endswith(".0") else s


def _hex(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def _water_at(u):
    for (c0, s0), (c1, s1) in zip(WATER, WATER[1:]):
        if u <= s1:
            t = (u - s0) / (s1 - s0)
            a, b = _hex(c0), _hex(c1)
            return "#%02X%02X%02X" % tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))
    return WATER[-1][0]


def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _text(x, y, s, size=14, fill="#FFFFFF", weight=800, anchor="middle", extra=""):
    return ('<text x="%s" y="%s" font-family="%s" font-size="%s" font-weight="%d" fill="%s" text-anchor="%s"%s>%s</text>'
            % (_n(x), _n(y), FONT, _n(size), weight, fill, anchor, extra, _esc(s)))


def _rounded_rect_poly(x, y, w, h, r, per=6):
    pts = []
    for cx, cy, a0 in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
        for k in range(per + 1):
            a = math.radians(a0 + 90 * k / per)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def _clip(poly, clipper):
    """Sutherland-Hodgman: poly clipped by the convex polygon `clipper` (clockwise on screen)."""
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= 0

    def meet(p, q, a, b):
        t = intersection_t(p, q, a, b)
        return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)

    out = poly
    for i in range(len(clipper)):
        a, b = clipper[i], clipper[(i + 1) % len(clipper)]
        src, out = out, []
        for j in range(len(src)):
            p, q = src[j - 1], src[j]
            if inside(q, a, b):
                if not inside(p, a, b):
                    out.append(meet(p, q, a, b))
                out.append(q)
            elif inside(p, a, b):
                out.append(meet(p, q, a, b))
        if not out:
            break
    return out


def _poly_d(pts, close=True):
    d = "M" + " L".join("%s,%s" % (_n(x), _n(y)) for x, y in pts)
    return d + ("Z" if close else "")


class _Pic:
    def __init__(self, h, asset_url):
        self.h = h
        self.url = asset_url
        self.parts = []
        self.lag_h = h - 2 * FY

    def add(self, s):
        self.parts.append(s)

    def svg(self):
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d">' % (VIEW_W, self.h)
                + "".join(self.parts) + "</svg>")

    # the lagoon
    def water(self):
        x0, y0, w, h, r = FX, FY, FIELD_WIDTH, self.lag_h, 24
        self.add('<rect x="%d" y="%d" width="%d" height="%d" rx="%d" fill="%s"/>' % (x0, y0, w, h, r, _water_at(0.02)))
        bands = 12
        yb = y0 + h
        for k in range(1, bands):
            y = y0 + h * k / bands
            if y > yb - r:
                break
            self.add('<path d="M%d,%s H%d V%s A%d,%d 0 0 1 %d,%d H%d A%d,%d 0 0 1 %d,%s Z" fill="%s"/>' % (
                x0, _n(y), x0 + w, _n(yb - r), r, r, x0 + w - r, yb, x0 + r, r, r, x0, _n(yb - r),
                _water_at((k + 0.5) / bands)))
        frame = _rounded_rect_poly(x0, y0, w, h, r)
        for left, width in ((50, 120), (240, 80)):          # waterRays.play
            cx, cy = x0 + left + width / 2, y0 - 90
            th = math.radians(14)
            rect = [(x0 + left, cy), (x0 + left + width, cy), (x0 + left + width, cy + 760), (x0 + left, cy + 760)]
            rot = [(cx + (x - cx) * math.cos(th) - (y - cy) * math.sin(th),
                    cy + (x - cx) * math.sin(th) + (y - cy) * math.cos(th)) for x, y in rect]
            ray = _clip(rot, frame)
            if ray:
                self.add('<path d="%s" fill="#FFFFFF" fill-opacity="0.07"/>' % _poly_d(ray))

    def frame_shape(self, fill, opacity):
        self.add('<rect x="%d" y="%d" width="%d" height="%d" rx="24" fill="%s" fill-opacity="%s"/>' % (
            FX, FY, FIELD_WIDTH, self.lag_h, fill, _n(opacity)))

    def red_frame(self):
        self.add('<rect x="%s" y="%s" width="%s" height="%s" rx="22" fill="none" stroke="%s" stroke-width="5"/>' % (
            _n(FX + 2.5), _n(FY + 2.5), _n(FIELD_WIDTH - 5), _n(self.lag_h - 5), DANGER))

    # things on the water
    def image(self, key, cx, cy, size, opacity=1.0):
        op = '' if opacity >= 1 else ' opacity="%s"' % _n(opacity)
        self.add('<image href="%s" x="%s" y="%s" width="%s" height="%s"%s/>' % (
            self.url("loopo/" + key), _n(cx - size / 2), _n(cy - size / 2), _n(size), _n(size), op))

    def bubble(self, kind, x, y, opacity=1.0, scale=1.0):
        self.image(ART[kind], x, y, BUBBLE_R * PICTURE_SPAN * scale, opacity)

    def urchin(self, x, y):
        self.image("urchin", x, y, URCHIN_SPAN * URCHIN_R)

    def ring(self, x, y, r, colour, width, opacity=1.0, dash=None, fill="none", fill_opacity=0):
        da = ' stroke-dasharray="%s"' % dash if dash else ""
        fo = ' fill-opacity="%s"' % _n(fill_opacity) if fill != "none" else ""
        self.add('<circle cx="%s" cy="%s" r="%s" fill="%s"%s stroke="%s" stroke-width="%s" stroke-opacity="%s"%s/>' % (
            _n(x), _n(y), _n(r), fill, fo, colour, _n(width), _n(opacity), da))

    def blast(self, x, y, opacity=0.1):
        """The Bomb's dashed blast circle, cut to the lagoon (pictures can't use clip paths)."""
        frame = _rounded_rect_poly(FX, FY, FIELD_WIDTH, self.lag_h, 24)
        circle = [(x + BLAST_R * math.cos(2 * math.pi * k / 144), y + BLAST_R * math.sin(2 * math.pi * k / 144))
                  for k in range(144)]
        self.fill_poly(_clip(circle, frame), AMBER, opacity)
        inside = [point_in_polygon(px, py, frame) for px, py in circle]
        if all(inside):
            self.ring(x, y, BLAST_R, AMBER, 2.5, 1, dash="8 6")
            return
        start = inside.index(False)
        run = []
        for k in range(1, 145):
            i = (start + k) % 144
            if inside[i]:
                run.append(circle[i])
            elif run:
                self.add('<path d="%s" fill="none" stroke="%s" stroke-width="2.5" stroke-dasharray="8 6"/>' % (
                    _poly_d(run, False), AMBER))
                run = []
        if run:
            self.add('<path d="%s" fill="none" stroke="%s" stroke-width="2.5" stroke-dasharray="8 6"/>' % (
                _poly_d(run, False), AMBER))

    def dot(self, x, y, r, fill, opacity=1.0):
        self.add('<circle cx="%s" cy="%s" r="%s" fill="%s" fill-opacity="%s"/>' % (_n(x), _n(y), _n(r), fill, _n(opacity)))

    def popping(self, kind, x, y, seed):
        """A bubble bursting: faded, a white ring, and dots of its colour flying out."""
        self.bubble(kind, x, y, opacity=0.85)
        self.ring(x, y, BUBBLE_R + 3, "#FFFFFF", 2.5, 0.9)
        for k in range(7):
            a = 2 * math.pi * k / 7 + seed * 0.9
            d = BUBBLE_R + 9 + 3 * ((k + seed) % 3)
            self.dot(x + d * math.cos(a), y + d * math.sin(a), 2.6, TINT[kind], 0.95)

    def lit(self, x, y):
        self.ring(x, y, BUBBLE_R + 3, "#FFFFFF", 7, 0.3)
        self.ring(x, y, BUBBLE_R + 3, "#FFFFFF", 2.5, 0.95)

    def line(self, pts, colour="#FFFFFF", close=False):
        d = _poly_d(pts, close)
        self.add('<path d="%s" fill="none" stroke="%s" stroke-opacity="0.25" stroke-width="10" '
                 'stroke-linecap="round" stroke-linejoin="round"/>' % (d, colour))
        self.add('<path d="%s" fill="none" stroke="%s" stroke-opacity="0.95" stroke-width="3.5" '
                 'stroke-linecap="round" stroke-linejoin="round"/>' % (d, colour))

    def fill_poly(self, pts, colour, opacity):
        self.add('<path d="%s" fill="%s" fill-opacity="%s"/>' % (_poly_d(pts), colour, _n(opacity)))

    def dashed(self, a, b, colour, width=3.5, dash="7 6", glow=True, cap="round"):
        if glow:
            self.add('<path d="M%s,%s L%s,%s" stroke="%s" stroke-opacity="0.35" stroke-width="10" stroke-linecap="round"/>' % (
                _n(a[0]), _n(a[1]), _n(b[0]), _n(b[1]), colour))
        self.add('<path d="M%s,%s L%s,%s" stroke="%s" stroke-width="%s" stroke-dasharray="%s" stroke-linecap="%s"/>' % (
            _n(a[0]), _n(a[1]), _n(b[0]), _n(b[1]), colour, _n(width), dash, cap))

    def fingertip(self, x, y):
        self.dot(x, y, 8.25, "#FFFFFF", 0.25)
        self.dot(x, y, 5, "#FFFFFF", 0.95)

    def arrow(self, a, b, colour="#FFFFFF", width=2.5, opacity=0.9, dash=None, head=9):
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        end = (b[0] - math.cos(ang) * head * 0.6, b[1] - math.sin(ang) * head * 0.6)
        da = ' stroke-dasharray="%s"' % dash if dash else ""
        self.add('<path d="M%s,%s L%s,%s" stroke="%s" stroke-width="%s" stroke-opacity="%s" stroke-linecap="round"%s/>' % (
            _n(a[0]), _n(a[1]), _n(end[0]), _n(end[1]), colour, _n(width), _n(opacity), da))
        p1 = (b[0] - head * math.cos(ang - 0.45), b[1] - head * math.sin(ang - 0.45))
        p2 = (b[0] - head * math.cos(ang + 0.45), b[1] - head * math.sin(ang + 0.45))
        self.add('<path d="%s" fill="%s" fill-opacity="%s"/>' % (_poly_d([b, p1, p2]), colour, _n(opacity)))

    # words
    def shout(self, x, y, s, size=22, fill="#FFFFFF"):
        self.add(_text(x, y, s, size, fill=fill, extra=' stroke="#123A94" stroke-width="5" '
                       'stroke-linejoin="round" paint-order="stroke"'))

    def note(self, x, y, s, size=13):
        """A dark label on the water (the guide's own notes, in the HUD's pill style)."""
        w = len(s) * size * 0.55 + 20
        h = size + 12
        self.add('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s" fill-opacity="0.8" stroke="#FFFFFF" '
                 'stroke-opacity="0.5" stroke-width="1.5"/>' % (_n(x - w / 2), _n(y - h / 2), _n(w), _n(h), _n(h / 2), PILL))
        self.add(_text(x, y + size * 0.36, s, size, weight=700))

    def white_pill(self, x, y, s, size=15, icon=None, fill=NAVY):
        """The game's white pill ("Tap where to blast", "6 -> Bomb")."""
        icon_w = size + 12 if icon else 0
        w = len(s) * size * 0.55 + 24 + icon_w
        h = size + 15
        self.add('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="#FFFFFF" stroke="#0C1C66" stroke-opacity="0.25" '
                 'stroke-width="1.5"/>' % (_n(x - w / 2), _n(y - h / 2), _n(w), _n(h), _n(h / 2)))
        self.add(_text(x - icon_w / 2, y + size * 0.36, s, size, fill=fill))
        if icon:
            self.image(icon, x + w / 2 - 12 - icon_w / 2 + 4, y, size * 1.9)

    # the HUD (build 10's play screen row)
    def pause_button(self):
        x, y = FX + 27, FY + 29
        self.dot(x, y + 2, 16, "#1257B4")
        self.dot(x, y, 16, "#45B6FF")
        self.add('<rect x="%s" y="%s" width="4" height="12" rx="1.5" fill="#FFFFFF"/>' % (_n(x - 6), _n(y - 6)))
        self.add('<rect x="%s" y="%s" width="4" height="12" rx="1.5" fill="#FFFFFF"/>' % (_n(x + 2), _n(y - 6)))

    # overlays
    def dim(self):
        self.frame_shape("#080E3A", 0.5)



def _centre(pts):
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))


def _hud(pic, hud):
    """The calm level's HUD row: the pause button, the goal pill (what is left, a tick once
    met) and the yellow loops pill (src/game/render/LabHud.tsx)."""
    pic.pause_button()
    x, y, w, h = VIEW_W / 2 - 44, FY + 14, 88, 30
    pic.add('<rect x="%s" y="%s" width="%d" height="%d" rx="15" fill="%s" fill-opacity="0.6" stroke="#FFFFFF" '
            'stroke-opacity="0.7" stroke-width="2"/>' % (_n(x), _n(y), w, h, PILL))
    if hud["left"] > 0:
        pic.bubble(hud["goal"], x + 22, y + 15, scale=0.55)
        pic.add(_text(x + 58, y + 21, str(hud["left"]), 17))
    else:
        pic.add('<path d="M%s,%s l8,8 l14,-16" fill="none" stroke="#66DB45" stroke-width="4.5" stroke-linecap="round" '
                'stroke-linejoin="round"/>' % (_n(x + 33), _n(y + 15)))
    lw, lx = 104, FX + FIELD_WIDTH - 12 - 104
    pic.add('<rect x="%s" y="%s" width="%d" height="%d" rx="15" fill="%s" stroke="#3A1E00" stroke-opacity="0.55" '
            'stroke-width="2"/>' % (_n(lx), _n(y), lw, h, LOOPS_FILL))
    pic.add(_text(lx + lw / 2, y + 21, "%d loop%s" % (hud["loops"], "" if hud["loops"] == 1 else "s"), 16, fill=LOOPS_TEXT))


def _bolt(pic, pts):
    """Lightning's jumps: a jagged bright line from the power through each bubble it hits."""
    jag = [pts[0]]
    for k in range(1, len(pts)):
        (ax, ay), (bx, by) = pts[k - 1], pts[k]
        mx, my = (ax + bx) / 2, (ay + by) / 2
        nx, ny = -(by - ay), bx - ax
        ln = math.hypot(nx, ny) or 1
        s = 7 if k % 2 else -7
        jag += [(mx + nx / ln * s, my + ny / ln * s), (bx, by)]
    d = _poly_d(jag, False)
    pic.add('<path d="%s" fill="none" stroke="#FFE45C" stroke-opacity="0.4" stroke-width="9" stroke-linejoin="round"/>' % d)
    pic.add('<path d="%s" fill="none" stroke="#FFFBD6" stroke-width="2.5" stroke-linejoin="round"/>' % d)


def render(scene, asset_url):
    """The picture of one scene, drawn from what play() says happens."""
    res = play(scene)
    start = [tuple(b) for b in scene["bubbles"]]
    board = res["board"]
    pic = _Pic(scene_height(scene), asset_url)
    pic.water()

    for src in res["fired"]:
        if src["kind"] == "B":
            pic.blast(*src["at"])
    for lr in res["loops"]:
        r = lr["result"]
        if r["kind"] == "pop":
            pic.fill_poly(lr["ring"], "#FFFFFF", 0.12)
        elif r["kind"] in ("mixed", "urchin"):
            pic.fill_poly(lr["ring"], DANGER, 0.16)
    for at in scene.get("halo", ()):
        pic.dot(at[0], at[1], BUBBLE_R + 10, "#FFFFFF", 0.16)

    offenders = set()
    for lr in res["loops"]:
        offenders |= set(lr["result"].get("offenders", ()))
    for i, (x0, y0), _ in res["moved"]:
        pic.bubble(start[i][0], x0, y0, opacity=0.3)
    bonus = {i for g in res["bonus"] for i in g}
    for i, (kind, x, y) in enumerate(board):
        if i in res.get("removed", ()):
            continue
        shown = start[i][0] if i in res["popping"] and i not in res["painted"] else kind
        if i in res["popping"]:
            pic.popping(shown, x, y, i)
        else:
            pic.bubble(kind, x, y)
            if i in offenders:
                pic.ring(x, y, BUBBLE_R + 3, DANGER, 3.5)
            if i in res["painted"]:
                pic.lit(x, y)
    for ux, uy in scene.get("urchins", ()):
        pic.urchin(ux, uy)
    for i, (x0, y0), (x1, y1) in res["moved"]:
        d = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / d, (y1 - y0) / d
        pic.arrow((x0 + ux * 8, y0 + uy * 8), (x1 - ux * (BUBBLE_R + 4), y1 - uy * (BUBBLE_R + 4)), dash="1 5", width=3)

    for src in res["fired"]:
        if src["kind"] == "Z":
            _bolt(pic, [src["at"]] + [(board[j][1], board[j][2]) for j in src["pops"]])
    for flight in res["darts"]:
        path = flight["path"]
        d = _poly_d(path, False)
        pic.add('<path d="%s" fill="none" stroke="#FFD43A" stroke-opacity="0.35" stroke-width="9" '
                'stroke-linecap="round" stroke-linejoin="round"/>' % d)
        pic.add('<path d="%s" fill="none" stroke="#FFF29A" stroke-width="3.5" stroke-linecap="round" '
                'stroke-linejoin="round"/>' % d)
        pic.arrow(path[-2], path[-1], "#FFF29A", 3.5, 1, head=12)
        pic.bubble("D", path[-1][0], path[-1][1], scale=0.8)

    for lr in res["loops"]:
        path = lr["path"]
        bad = lr["result"]["kind"] in ("mixed", "urchin")
        pic.line(path, DANGER if bad else "#FFFFFF")
        if lr["close"] == "lift":
            pic.dashed(path[-1], path[0], AMBER)
            pic.ring(path[0][0], path[0][1], 5, "#FFFFFF", 2.5)

    for lr in res["loops"]:
        r = lr["result"]
        if r["kind"] != "pop" or not r["earn"]:
            continue
        ex, ey = r["earn_at"]
        pic.ring(ex, ey, BUBBLE_R + 6, AMBER, 3)
        pic.bubble(r["earn"], ex, ey)
        px, py = lr["spec"].get("pill", (ex, min(p[1] for p in lr["ring"]) - 20))
        pic.white_pill(px, py, "%d →" % r["plain"], icon=ART[r["earn"]])

    for lr in res["loops"]:
        r, spec = lr["result"], lr["spec"]
        cx = _centre(lr["ring"])[0]
        if r["kind"] == "pop" and r["perfect"]:
            ly = max(p[1] for p in lr["ring"]) + 30 if spec.get("label_below") else min(p[1] for p in lr["ring"]) - 14
            lx, ly = spec.get("label", (cx, ly))
            pic.shout(lx, ly, WORDS["perfect"], 21, fill=AMBER)
        if r["kind"] == "mixed":
            lx, ly = spec.get("label", (cx, max(p[1] for p in lr["ring"]) + 28))
            pic.white_pill(lx, ly, "No pop. Still %d." % scene["hud"]["loops"], fill="#B3123F")
        if r["kind"] == "urchin":
            lx, ly = spec.get("label", (cx, max(p[1] for p in lr["ring"]) + 30))
            pic.shout(lx, ly, WORDS["urchin"], 22)
            pic.white_pill(lx, ly + 32, "−%d loops" % URCHIN_LOOPS, fill="#B3123F")
    for g in res["bonus"]:
        cx, cy = _centre([(board[i][1], board[i][2]) for i in g])
        pic.shout(cx, min(board[i][2] for i in g) - BUBBLE_R - 12, WORDS["bonus"], 22)

    for (a, b) in scene.get("arrows", ()):
        pic.arrow(a, b, dash="1 6", width=3.5)
    for x, y, s in scene.get("notes", ()):
        pic.note(x, y, s)
    for x, y, s in scene.get("pills", ()):
        pic.white_pill(x, y, s)
    if scene.get("hud"):
        _hud(pic, scene["hud"])
    return pic.svg(), res



# --- Loops round a group ----------------------------------------------------------------------
def _around(points, margin, n=14, start=200.0, dents=()):
    """Control points for a smooth loop round `points` (bubble centres), `margin` units out:
    the edge of their hull grown by `margin`, sampled in n directions from `start` degrees.
    dents: (angle, units) pairs that pull the loop in at that direction."""
    cps = []
    for k in range(n):
        a = math.radians(start + 360.0 * k / n)
        ux, uy = math.cos(a), math.sin(a)
        p = max(points, key=lambda q: q[0] * ux + q[1] * uy)
        m = margin
        for da, units in dents:
            diff = abs((math.degrees(a) - da + 180) % 360 - 180)
            if diff < 360.0 / n * 0.75:
                m -= units
        cps.append((round(p[0] + ux * m, 1), round(p[1] + uy * m, 1)))
    return cps


def _pts(board, kind=None, near=None, within=None):
    return [(x, y) for k, x, y in board if (kind is None or k == kind)
            and (near is None or math.hypot(x - near[0], y - near[1]) <= within)]


# --- The walk-through: one level, built step by step ---------------------------------------------
# Bubbles are (kind, x, y) in picture units: c coral, m mint, l lemon, v lavender, s sky;
# B Bomb, C Colour bubble, D Dart, Z Lightning, P Paint. The level: pop 12 mint in 11 loops.
GOAL_COLOUR, GOAL_N, LOOPS_N = "m", 12, 11
W_START = [
    ("m", 55, 122), ("m", 103, 118), ("m", 78, 162),                         # three touching mint
    ("m", 250, 122), ("m", 298, 120), ("m", 346, 126), ("c", 322, 182),      # three more, a coral below
    ("l", 50, 237), ("l", 98, 232), ("l", 74, 278), ("l", 122, 276), ("l", 98, 322),   # five lemon
    ("s", 182, 237), ("s", 230, 232), ("s", 206, 278), ("s", 182, 322),     # four sky
    ("m", 158, 172), ("m", 40, 367), ("m", 150, 377), ("c", 30, 322),       # scattered mint
    ("v", 300, 284), ("v", 348, 280), ("v", 324, 326), ("v", 364, 384),     # lavender, one apart
    ("m", 236, 380), ("m", 284, 376), ("m", 260, 420),                      # the last three mint
    ("c", 180, 122), ("c", 215, 172), ("c", 30, 422), ("s", 105, 427), ("c", 318, 434),
]
W_FLOOD = [  # the win's flood: the water fills up round what was left
    ("v", 65, 182), ("c", 123, 182), ("s", 181, 182), ("l", 239, 182),
    ("v", 40, 232), ("c", 98, 232), ("l", 156, 232), ("s", 214, 232), ("c", 272, 232),
    ("v", 65, 282), ("l", 123, 282), ("s", 181, 282), ("v", 239, 282), ("c", 297, 282), ("s", 355, 282),
    ("l", 40, 332), ("v", 98, 332), ("c", 156, 332), ("l", 214, 332), ("s", 272, 332), ("c", 330, 332),
    ("v", 65, 382), ("l", 123, 382), ("s", 181, 382), ("v", 239, 382), ("c", 297, 382), ("s", 355, 382)]


def _walk_steps():
    """The ten scenes, each made from the board the last one left."""
    def M(cluster_from, kind=None, near=None, within=60):
        return _pts(cluster_from, kind, near, within)
    b = list(W_START)
    loops, goal = LOOPS_N, GOAL_N
    out = []

    def add(scene, title, caption, alt, check):
        nonlocal b
        scene = dict(scene, h=WALK_H, bubbles=list(b))
        res = play(scene)
        out.append({"title": title, "caption": caption, "alt": alt, "scene": scene, "check": check})
        b = board_after(scene, res)
        return res

    hud = lambda: {"goal": GOAL_COLOUR, "left": goal, "loops": loops}
    first3 = M(b, "m", (78, 134), 50)
    add({"hud": hud(), "halo": first3}, "Read the board",
        "A level starts on calm water. The goal pill asks for 12 mint and the loops pill shows 11. "
        "Nothing moves until you draw, so look first: three mint bubbles touch at the top left.",
        "A calm board of bubbles in four colours. At the top, a goal pill with a mint bubble and 12, and a pill "
        "reading 11 loops. Three touching mint bubbles at the top left are lit.", "read")
    goal, loops = goal - 3, loops - 1
    add({"hud": hud(), "loops": [{"close": "cross", "cps": _around(first3, 25, 12, 160)}]}, "One colour, one loop",
        "Loop the three mint bubbles and lift your finger: they pop. The goal pill drops to 9 and the loops pill to 10. "
        "This loop hugs its bubbles, so it also says PERFECT and scores half as much again.",
        "A tight white loop round the three mint bubbles, which burst, with PERFECT above them. The goal pill reads 9 "
        "and the loops pill 10.", "loop")
    row = M(b, "m", (298, 122), 52)
    add({"hud": hud(), "loops": [{"close": "cross", "cps": _around(row + [(322, 182)], 32, 14, 150), "label": (298, 70)}]},
        "Two colours: nothing pops",
        "Next come three mint, but a coral bubble sits just below them and this round loop takes it in. Two colours "
        "inside, so the loop flashes red and nothing pops. A loop that pops nothing costs no loop.",
        "A red loop round three mint bubbles and one coral bubble. The coral one is ringed in red, and a label says "
        "No pop. Still 10.", "mixed")
    goal, loops = goal - 3, loops - 1
    add({"hud": hud(), "loops": [{"close": "lift", "gap": 24, "cps": _around(row, 34, 14, 150, dents=((90, 6),))}]},
        "Close enough closes",
        "Keep the line above the coral so it stays outside. You don't have to meet your start: lift close to it and "
        "the loop closes itself. Three mint pop and the goal pill reads 6.",
        "A loop round the three mint bubbles that passes above the coral one, and a dashed line joining its end to "
        "its start. The mint bubbles burst; the goal pill reads 6 and the loops pill 9.", "bent")
    loops -= 1
    lemons = M(b, "l", (88, 269), 70)
    add({"hud": hud(), "loops": [{"close": "cross", "cps": _around(lemons, 30, 14, 200), "pill": (88, 150)}]},
        "A big loop leaves a power",
        "Five lemon bubbles touch. Lemon isn't the goal, but five in one loop leave a Bomb where the loop was. "
        "Its blast will reach mint bubbles that are too far apart to loop together.",
        "A loop round five lemon bubbles, which burst. A Bomb appears where they were, and a white pill reads 5 "
        "with a Bomb. The loops pill reads 8.", "earn_bomb")
    loops -= 1
    sky = M(b, "s", (200, 267), 70)
    add({"hud": hud(), "loops": [{"close": "cross", "cps": _around(sky, 27, 14, 200), "pill": (80, 150), "label": (305, 238)}]},
        "Four make a Dart",
        "Four sky bubbles beside the Bomb leave a Dart. Powers that sit close together are joined: "
        "set one off and the other goes off after it.",
        "A loop round four sky bubbles next to the Bomb. A Dart appears where they were, and a white pill reads 4 "
        "with a Dart. The loops pill reads 7.", "earn_dart")
    goal, loops = goal - 3, loops - 1
    bomb = [(x, y) for k, x, y in b if k == "B"]
    dart = [(x, y) for k, x, y in b if k == "D"][0]
    add({"hud": hud(), "loops": [{"close": "cross", "lead": 18, "tail": 16, "off": 6,
                                  "cps": _around(bomb, 34, 12, 200)}],
         "dart_aim": {(round(dart[0]), round(dart[1])): (-62, 110)}},
        "Set off the chain",
        "Loop the Bomb. Its blast pops every bubble in its circle, whatever the colour, and three of them are mint, "
        "so 3 are left. The Dart was joined to it, so it flies off next, popping what it touches.",
        "A small loop round the Bomb and its dashed blast circle over a third of the board. Three mint bubbles and a "
        "coral one burst inside it, and the Dart streaks off up and to the right. The goal pill reads 3.", "chain")
    add({"hud": hud(), "settle": [((364, 384), (346, 367))],
         "remove": [("c", 180, 122), ("s", 105, 427)]},
        "A bonus pop",
        "As the board settles, a fourth lavender bubble ends up touching three others. Four of one colour touching "
        "pop by themselves: a bonus pop, and it costs no loop. The Dart popped two more as it bounced on.",
        "A lavender bubble sliding up against three other lavender bubbles, and all four bursting with Bonus! above "
        "them. The loops pill still reads 6.", "bonus")
    goal, loops = goal - 3, loops - 1
    last = M(b, "m", (260, 392), 50)
    add({"hud": hud(), "loops": [{"close": "cross", "cps": _around(last, 28, 14, 200)}]}, "The last loop",
        "The last three mint sit together at the bottom. Loop them and the goal is met with 5 loops to spare.",
        "A loop round the last three mint bubbles, which burst. The goal pill shows a tick and the loops pill reads 5.",
        "last")
    b = b + W_FLOOD
    spare = loops
    loops = 0
    add({"hud": hud(), "frenzy": [(58, 250), (82, 260), (104, 250), (128, 240), (150, 230)],
         "pills": [(VIEW_W / 2, WALK_H - FY - 26, WORDS["tap"])]},
        "The win",
        "With the goal met, the water fills up again and each of your 5 spare loops flies across it as a dart. "
        "On a level's first win the darts pay 25 bonus coins. Tap to speed it up.",
        "Five bright darts fanning out from the top of a refilled board and popping bubbles, with Tap to speed up "
        "at the bottom. The loops pill reads 0.", "win")
    out[-1]["spare"] = spare
    return out


# --- The tricks ---------------------------------------------------------------------------------------
def _cluster(kind, n, cx, cy, gap=50):
    """n bubbles of one colour in a tight bunch (a hex patch, centres `gap` apart), round (cx, cy)."""
    spots = [(0, 0), (1, 0), (0.5, 0.866), (-0.5, 0.866), (-1, 0), (-0.5, -0.866), (0.5, -0.866), (1.5, 0.866)]
    return [(kind, round(cx + gap * u, 1), round(cy + gap * v, 1)) for u, v in spots[:n]]


EARN_OTHERS = [("l", 50, 60), ("v", 340, 60), ("s", 45, 300), ("c", 350, 305), ("m", 200, 330), ("v", 40, 190),
               ("l", 355, 185)]


def _earn_scene(kind, n, new_powers=True):
    group = _cluster(kind, n, 180, 175)
    others = [o for o in EARN_OTHERS if o[0] != kind]
    return {"bubbles": group + others, "new_powers": new_powers,
            "loops": [{"close": "cross", "cps": _around([(x, y) for _, x, y in group], 33, 14, 200),
                       "pill": (200, 66), "label_below": True}]}


PAINT_AT = (200, 190)
PAINT_BOARD = [("P", 200, 190), ("m", 262, 190),
               ("c", 169, 136), ("l", 231, 136), ("s", 138, 190), ("v", 169, 244), ("c", 231, 244),
               ("s", 293, 136), ("l", 293, 244), ("v", 107, 136), ("l", 107, 244), ("s", 200, 298),
               ("c", 355, 190), ("v", 350, 320), ("c", 50, 320), ("l", 45, 50), ("v", 355, 50), ("s", 45, 190)]


def _paint_steps():
    s1 = {"bubbles": PAINT_BOARD,
          "loops": [{"close": "cross", "lead": 18, "tail": 16, "off": 6,
                     "cps": _around([(200, 190), (262, 190)], 31, 12, 200)}]}
    after = board_after(s1, play(s1))
    mint = [(x, y) for k, x, y in after if k == "m"]
    s2 = {"bubbles": after, "big_groups_ok": True,
          "loops": [{"close": "cross", "cps": _around(mint, 31, 16, 200), "pill": (200, 32)}]}
    return s1, s2


UR_BUBBLES = [("c", 130, 190), ("c", 178, 184), ("c", 152, 230),
              ("l", 60, 110), ("v", 330, 110), ("s", 60, 300), ("l", 330, 310), ("v", 200, 320)]
UR_AT = (236, 236)


def _urchin_steps():
    corals = [(x, y) for k, x, y in UR_BUBBLES if k == "c"]
    s1 = {"bubbles": UR_BUBBLES, "urchins": [UR_AT], "hud": {"goal": "c", "left": 9, "loops": 6},
          "loops": [{"close": "cross", "cps": _around(corals + [UR_AT], 36, 14, 200), "label": (196, 96)}]}
    s2 = {"bubbles": UR_BUBBLES, "urchins": [UR_AT], "hud": {"goal": "c", "left": 6, "loops": 5},
          "loops": [{"close": "cross", "cps": _around(corals, 30, 14, 200)}]}
    return s1, s2


def _tricks():
    p1, p2 = _paint_steps()
    u1, u2 = _urchin_steps()
    return [
        {"id": "earn", "heading": "Big loops earn powers",
         "intro": "In a level, powers come from the bubbles you pop. The more of one colour you take in a single loop, "
                  "the stronger the power it leaves where the loop was. Paint is the odd one out: it turns up by itself.",
         "steps": [
             {"title": "Four for a Dart", "scene": _earn_scene("c", 4), "check": "earn",
              "caption": "Four bubbles of one colour in one loop leave a Dart. Loop it and it flies off, bouncing round "
                         "the board for four seconds and popping the bubbles it touches.",
              "alt": "A loop round four coral bubbles bursting, a Dart where they were, and a white pill reading 4 with a Dart."},
             {"title": "Five for a Bomb", "scene": _earn_scene("l", 5), "check": "earn",
              "caption": "Five leave a Bomb. Loop it and it pops every bubble in its circle, whatever the colour, "
                         "and breaks any stone inside it.",
              "alt": "A loop round five lemon bubbles bursting, a Bomb where they were, and a white pill reading 5 with a Bomb."},
             {"title": "Six for a Colour bubble", "scene": _earn_scene("v", 6), "check": "earn",
              "caption": "Six leave a Colour bubble. Loop it with bubbles of one colour and every bubble of that colour "
                         "on the board pops, near or far.",
              "alt": "A loop round six lavender bubbles bursting, a Colour bubble where they were, and a white pill "
                     "reading 6 with a Colour bubble."},
             {"title": "Seven for Lightning", "scene": _earn_scene("s", 7), "check": "earn",
              "caption": "From level 9, seven leave Lightning. Loop it and it jumps from bubble to bubble ten times, "
                         "each time to the nearest one it hasn't hit, popping each.",
              "alt": "A loop round seven sky bubbles bursting, Lightning where they were, and a white pill reading 7 with Lightning."},
         ]},
        {"id": "paint", "heading": "Paint makes a crowd",
         "intro": "From level 8, Paint turns up every few loops. It pops nothing itself: it turns bubbles one colour, "
                  "so a scattered board can become one big loop.",
         "steps": [
             {"title": "Loop Paint with a colour", "scene": p1, "check": "paint",
              "caption": "Loop Paint together with one mint bubble. The ten bubbles nearest the Paint that aren't mint "
                         "turn mint.",
              "alt": "A small loop round Paint and one mint bubble, both bursting. Ten bubbles of four colours around "
                     "them have turned mint, each with a white ring."},
             {"title": "Then loop the lot", "scene": p2, "check": "paint_loop",
              "caption": "Now ten mint bubbles sit together. One loop takes them all and, at seven or more, "
                         "leaves Lightning behind.",
              "alt": "One loop round ten mint bubbles, which burst, with Lightning appearing where they were and a "
                     "white pill reading 10 with Lightning."},
         ]},
        {"id": "urchin", "heading": "Steer round urchins",
         "intro": "From level 41 urchins sit in the water. Nothing pops them, and a loop with one inside is costly, "
                  "so plan the line before you draw.",
         "steps": [
             {"title": "Never loop an urchin", "scene": u1, "check": "urchin",
              "caption": "This round loop takes in the urchin too. A loop with an urchin inside pops nothing and costs "
                         "two loops, so the pill drops from 8 to 6.",
              "alt": "A red loop round three coral bubbles and a spiky urchin, with Urchin inside! and minus 2 loops "
                     "below it. The loops pill reads 6."},
             {"title": "Bend the line past it", "scene": u2, "check": "urchin_miss",
              "caption": "Keep the urchin outside the line. The three coral pop for one loop, and the pill reads 5.",
              "alt": "A white loop round the three coral bubbles that leaves the urchin outside. The coral bubbles "
                     "burst and the loops pill reads 5."},
         ]},
    ]


WALKTHROUGH = _walk_steps()
TRICKS = _tricks()


def guide(asset_url):
    """The guide dict (see guides/__init__.py). asset_url("loopo/urchin") gives the URL of
    images/loopo/urchin.png on the built site."""
    def steps(items):
        return [{"title": s["title"], "caption": s["caption"], "svg": render(s["scene"], asset_url)[0],
                 "alt": s["alt"]} for s in items]

    sections = [{
        "id": "walkthrough",
        "heading": "Play a level with us",
        "intro": "Each Journey level gives you a goal and a number of loops, and the bubbles wait for you. Here's a "
                 "small level, ten moments from the first look at the board to the win. In the game new bubbles drift "
                 "in after each pop; the pictures leave them out so every loop is easy to follow.",
        "steps": steps(WALKTHROUGH),
    }]
    for t in TRICKS:
        sections.append({"id": t["id"], "heading": t["heading"], "intro": t["intro"], "steps": steps(t["steps"])})
    return {
        "title": "Loopo, step by step",
        "lede": "Draw a loop round one colour and the bubbles pop. Here's a Journey level played moment by moment, "
                "with the thinking behind each loop, then the tricks: earning powers, Paint, and steering round urchins.",
        "sections": sections,
    }



# --- check() ----------------------------------------------------------------------------------
_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_GAME_SRC = os.path.join(os.path.dirname(_REPO), "loopo", "src")
_BRITISH = ("color", "center", "favorite", "gray", "realize", "organize", "neighbor", "behavior")
URCHIN_LEVEL = 41                    # src/content/journeyLevels.json: the first level with urchins


def _inside_lagoon(x, y, r, h, top):
    """True when a circle sits inside the lagoon's rounded rectangle and below the HUD."""
    rr = 24
    x0, x1, y0, y1 = FX, FX + FIELD_WIDTH, FY, h - FY
    if not (x0 + r <= x <= x1 - r and y0 + r <= y <= y1 - r and y - r >= top):
        return False
    if r >= rr:
        return True
    cx = min(max(x, x0 + rr), x1 - rr)
    cy = min(max(y, y0 + rr), y1 - rr)
    return math.hypot(x - cx, y - cy) <= rr - r


def _check_caption(step):
    cap, title = step["caption"], step["title"]
    words = len(cap.split())
    assert 0 < words <= 45, "%r has %d words" % (title, words)
    sentences = len(re.findall(r"[.!?](\s|$)", cap))
    assert 1 <= sentences <= 3, "%r has %d sentences" % (title, sentences)
    for text in (cap, title, step["alt"]):
        assert "—" not in text and "–" not in text and " - " not in text, "no dashes: %r" % text
        low = text.lower()
        for us in _BRITISH:
            assert us not in low, "British spelling please: %r in %r" % (us, text)
    assert 0 < len(title.split()) <= 6 and step["alt"]


def _check_svg(svg):
    import xml.etree.ElementTree as ET
    root = ET.fromstring(svg)
    assert root.tag.endswith("svg") and "viewBox" in root.attrib
    assert "width" not in root.attrib and "height" not in root.attrib
    w = float(root.attrib["viewBox"].split()[2])
    assert 360 <= w <= 480
    assert "url(#" not in svg
    for el in root.iter():
        tag = el.tag.split("}")[-1]
        assert "id" not in el.attrib, "no ids in pictures"
        assert tag not in ("defs", "clipPath", "linearGradient", "radialGradient", "filter", "mask", "use", "symbol")
        if tag == "text":
            assert el.attrib.get("font-family") == FONT
        if tag == "image":
            href = el.attrib.get("href", "")
            assert href.startswith("asset:loopo/"), href
            key = href[len("asset:"):]
            assert os.path.isfile(os.path.join(_REPO, "images", key + ".png")), key


def _check_scene(scene, res):
    """Every picture: things sit on the water without overlapping, the line never cuts a
    bubble or an urchin, and a closed loop's inside is exactly what the rules say it holds."""
    h, top = scene_height(scene), play_top(scene)
    b = scene["bubbles"]
    for k, x, y in b:
        assert k in ART and _inside_lagoon(x, y, BUBBLE_R, h, top), ("off the water", k, x, y)
    for i in range(len(b)):
        for j in range(i + 1, len(b)):
            assert math.hypot(b[i][1] - b[j][1], b[i][2] - b[j][2]) >= 2 * BUBBLE_R + 2, ("overlap", b[i], b[j])
    urchins = scene.get("urchins", ())
    for ux, uy in urchins:
        assert _inside_lagoon(ux, uy, URCHIN_R * URCHIN_SPAN / 2, h, top)
        for k, x, y in b:
            assert math.hypot(ux - x, uy - y) >= BUBBLE_R + 1.3 * URCHIN_R, ((ux, uy), (k, x, y))
    assert len(res["loops"]) <= 1, "one loop per picture"
    for lr in res["loops"]:
        path = lr["path"]
        for x, y in path:
            assert _inside_lagoon(x, y, 4, h, top), ("the line leaves the water", x, y)
        segs = [(path[i], path[i + 1]) for i in range(len(path) - 1)]
        if lr["close"] == "lift":
            segs.append((path[-1], path[0]))
        for i, (_, x, y) in enumerate(b):
            d = min(dist_to_segment(x, y, *p, *q) for p, q in segs)
            assert d >= BUBBLE_R + 3, "the line touches bubble %r (%.1f)" % (b[i], d)
        for ux, uy in urchins:
            d = min(dist_to_segment(ux, uy, *p, *q) for p, q in segs)
            assert d >= URCHIN_SPAN / 2 * URCHIN_R + 2, "the line touches an urchin (%.1f)" % d
        if lr["close"] == "cross":
            assert lr["closed_at"] >= len(path) - 12, "the loop should close at the end of the line"
        ring, r = lr["ring"], lr["result"]
        inside = {i for i in range(len(b)) if point_in_polygon(b[i][1], b[i][2], ring)}
        colours = {PLAIN[b[i][0]] for i in inside if has_colour(b[i][0])}
        urchin_in = any(point_in_polygon(ux, uy, ring) for ux, uy in urchins)
        if r["kind"] == "pop":
            assert inside == set(r["pops"]), (inside, r["pops"])
            assert not urchin_in and len(colours) == (1 if r["plain"] else 0)
        elif r["kind"] == "mixed":
            assert len(colours) == 2 and not urchin_in
        elif r["kind"] == "urchin":
            assert urchin_in
        else:
            raise AssertionError("a loop that holds nothing")
    # a picture never shows a bonus pop it doesn't explain: no group the settling grew to 4+
    if not scene.get("settle"):
        assert not res["bonus"]
    for _, (x0, y0), (x1, y1) in res["moved"]:
        for k, x, y in res["board"]:
            if (x, y) != (x1, y1):
                assert math.hypot(x - x1, y - y1) >= 2 * BUBBLE_R + 2, ("settles onto", (k, x, y))
    for flight in res["darts"]:
        for x, y in flight["path"]:
            assert _inside_lagoon(x, y, DART_RADIUS - 1, h, top), ("a dart leaves the water", x, y)


def _one_loop(res):
    assert len(res["loops"]) == 1
    return res["loops"][0]["result"]


def _step_checks(kind, step, res, ctx):
    """What each picture and its caption claim, against what play() computed."""
    scene, cap = step["scene"], step["caption"]
    hud = scene.get("hud")
    if kind == "read":
        assert not res["loops"] and hud == {"goal": GOAL_COLOUR, "left": GOAL_N, "loops": LOOPS_N}
        assert "%d mint" % GOAL_N in cap and "shows %d" % LOOPS_N in cap
        halo = {(x, y) for x, y in scene["halo"]}
        groups = [{(scene["bubbles"][i][1], scene["bubbles"][i][2]) for i in g}
                  for g in touching_groups(scene["bubbles"], set(range(len(scene["bubbles"]))))]
        assert halo in groups and len(halo) == 3, "the lit bubbles are one touching group of three"
    elif kind == "loop":
        r = _one_loop(res)
        assert r["kind"] == "pop" and r["main"] == "mint" and r["plain"] == 3 and r["perfect"]
        assert WORDS["perfect"] in cap and "drops to %d" % hud["left"] in cap and "to %d" % hud["loops"] in cap
    elif kind == "mixed":
        r = _one_loop(res)
        kinds = [scene["bubbles"][i][0] for i in r["offenders"]]
        assert r["kind"] == "mixed" and r["cost"] == 0 and kinds == ["c"]
        assert "costs no loop" in cap and ("Still %d" % hud["loops"]) in step["alt"]
    elif kind == "bent":
        r = _one_loop(res)
        assert scene["loops"][0]["close"] == "lift" and r["kind"] == "pop" and r["plain"] == 3
        assert all(scene["bubbles"][i][0] == "m" for i in r["pops"])
        assert "reads %d" % hud["left"] in cap
    elif kind == "earn_bomb":
        r = _one_loop(res)
        assert r["kind"] == "pop" and r["main"] == "lemon" and r["plain"] == 5 and r["earn"] == "B"
        assert scene["hud"]["goal"] != "l"
        (_, bx, by), = [e for e in res["earned"] if e[0] == "B"]
        board = res["board"]
        mint = [i for i in res["alive"] if board[i][0] == "m" and math.hypot(board[i][1] - bx, board[i][2] - by) <= BLAST_R]
        assert len(mint) >= 2, "the Bomb's blast reaches mint"
        for g in touching_groups(board, res["alive"]):
            assert len(g & set(mint)) <= 1, "those mint bubbles are too far apart to loop together"
        ctx["bomb"] = (bx, by)
    elif kind == "earn_dart":
        r = _one_loop(res)
        assert r["kind"] == "pop" and r["main"] == "sky" and r["plain"] == 4 and r["earn"] == "D"
        (_, dx, dy), = [e for e in res["earned"] if e[0] == "D"]
        assert math.hypot(dx - ctx["bomb"][0], dy - ctx["bomb"][1]) <= LINK_DISTANCE, "the Dart is joined to the Bomb"
    elif kind == "chain":
        r = _one_loop(res)
        assert r["kind"] == "pop" and r["plain"] == 0 and [scene["bubbles"][i][0] for i in r["pops"]] == ["B"]
        assert [f["kind"] for f in res["fired"]] == ["B", "D"]
        bomb = res["fired"][0]
        assert bomb["counts"].get("mint") == 3 and "three of them are mint, so %d are left" % hud["left"] in cap
        assert sorted(PLAIN[scene["bubbles"][i][0]] for i in bomb["pops"]) == ["coral", "mint", "mint", "mint"]
        path = res["darts"][0]["path"]
        assert path[-1][0] > path[0][0] and path[-1][1] < path[0][1], "the Dart flies up and to the right"
        assert res["fired"][1]["pops"], "the Dart's line pops something"
    elif kind == "bonus":
        assert not res["loops"] and len(res["bonus"]) == 1 and len(res["bonus"][0]) == AFTERSHOCK_MIN
        assert {scene["bubbles"][i][0] for i in res["bonus"][0]} == {"v"} and res["cost"] == 0
        assert len(scene["remove"]) == 2 and "two more" in cap and "costs no loop" in cap
    elif kind == "last":
        r = _one_loop(res)
        assert r["kind"] == "pop" and r["main"] == "mint" and r["plain"] == 3 and hud["left"] == 0
        assert "%d loops to spare" % hud["loops"] in cap
        ctx["spare"] = hud["loops"]
    elif kind == "win":
        n = len(scene["frenzy"])
        assert n == ctx["spare"] == step["spare"] and hud["loops"] == 0
        assert all(f["hits"] for f in res["darts"]), "every dart pops something"
        coins = min(FRENZY_COINS * n, FRENZY_COIN_CAP)
        assert "your %d spare loops" % n in cap and "%d bonus coins" % coins in cap
        assert WORDS["tap"] in [p[2] for p in scene["pills"]]
    elif kind == "earn":
        r = _one_loop(res)
        assert r["kind"] == "pop" and r["earn"] == lab_earn(r["plain"], scene.get("new_powers", True))
        word = {4: "Four", 5: "Five", 6: "Six", 7: "Seven"}[r["plain"]]
        assert step["title"] == "%s for %s" % (word, ("a " if r["earn"] in "DBC" else "") + POWER_NAME[r["earn"]])
        if r["earn"] == "Z":
            assert cap.startswith("From level %d" % LIGHTNING_LEVEL)
        if r["earn"] == "D":
            assert "four seconds" in cap and DART_SECONDS == 4
        if r["earn"] == "Z":
            assert "ten times" in cap and LIGHTNING_JUMPS == 10
    elif kind == "paint":
        r = _one_loop(res)
        assert r["kind"] == "pop" and r["plain"] == 1 and r["main"] == "mint"
        assert len(res["painted"]) == PAINT_COUNT == 10 and "ten bubbles" in cap
        assert all(res["board"][i][0] == "m" for i in res["painted"])
        assert len({v for v in res["painted"].values()}) >= 3
    elif kind == "paint_loop":
        r = _one_loop(res)
        assert r["kind"] == "pop" and r["plain"] == 10 and r["earn"] == "Z" and "seven or more" in cap
    elif kind == "urchin":
        r = _one_loop(res)
        assert r["kind"] == "urchin" and r["cost"] == URCHIN_LOOPS == 2
        assert hud["loops"] == ctx.setdefault("urchin_from", hud["loops"] + URCHIN_LOOPS) - URCHIN_LOOPS
        assert "from %d to %d" % (hud["loops"] + URCHIN_LOOPS, hud["loops"]) in cap and "two loops" in cap
    elif kind == "urchin_miss":
        r = _one_loop(res)
        assert r["kind"] == "pop" and r["plain"] == 3 and r["cost"] == 1
        assert hud["loops"] == ctx["urchin_from"] - URCHIN_LOOPS - 1 and "reads %d" % hud["loops"] in cap
    else:
        raise AssertionError("no check for %r" % kind)


def _source_number(text, name):
    m = re.search(r"\b%s\s*[:=]\s*([0-9][0-9_.]*)" % re.escape(name), text)
    assert m, "%s not found in the Loopo source" % name
    return float(m.group(1).replace("_", ""))


def _block(text, start):
    i = text.index(start)
    return text[i:text.index("\n};", i)]


def _check_source():
    """When the Loopo repo sits beside this one, its numbers must still be the ones above."""
    path = os.path.join(_GAME_SRC, "engine", "constants.ts")
    if not os.path.isfile(path):
        return
    with open(path, encoding="utf-8") as f:
        text = f.read()
    top = {"FIELD_WIDTH": FIELD_WIDTH, "PERFECT_RATIO": PERFECT_RATIO, "PERFECT_MULT": PERFECT_MULT,
           "PERFECT_MIN_SUM": PERFECT_MIN_SUM, "HULL_POINTS_PER_BUBBLE": HULL_POINTS,
           "STROKE_MIN_POINT_DIST": STROKE_MIN_POINT_DIST}
    feel = {"nearLine": NEAR_LINE, "deepInside": DEEP_INSIDE, "minLoopAreas": MIN_LOOP_AREAS,
            "closeGapMin": CLOSE_GAP_MIN, "closeGapShare": CLOSE_GAP_SHARE, "closeGapMax": CLOSE_GAP_MAX}
    lab = {"bubbleRadius": BUBBLE_R, "urchinRadius": URCHIN_R, "dartRadius": DART_RADIUS,
           "earnDartMin": EARN_DART_MIN, "earnBombMin": EARN_BOMB_MIN, "earnColourMin": EARN_COLOUR_MIN,
           "earnLightningMin": EARN_LIGHTNING_MIN, "linkDistance": LINK_DISTANCE, "aftershockMin": AFTERSHOCK_MIN,
           "aftershockGap": AFTERSHOCK_GAP, "urchinLoops": URCHIN_LOOPS, "frenzyCoins": FRENZY_COINS,
           "frenzyCoinCap": FRENZY_COIN_CAP}
    for name, value in top.items():
        assert abs(_source_number(text, name) - value) < 1e-9, "Loopo's %s changed" % name
    feel_block = _block(text, "export const FEEL_DEFAULTS")
    for name, value in feel.items():
        assert abs(_source_number(feel_block, name) - value) < 1e-9, "Loopo's FEEL_DEFAULTS.%s changed" % name
    lab_block = _block(text, "export const LAB_DEFAULTS")
    for name, value in lab.items():
        assert abs(_source_number(lab_block, name) - value) < 1e-9, "Loopo's LAB_DEFAULTS.%s changed" % name
    assert re.search(r"upgrades:\s*\{\s*dartTime:\s*1,\s*bombBlast:\s*1,\s*lightning:\s*1,\s*paint:\s*1", lab_block)
    steps = _block(text, "export const LAB_UPGRADE_STEPS")
    for name, value in (("dartTime", DART_SECONDS), ("bombBlast", BOMB_BLAST), ("lightning", LIGHTNING_JUMPS),
                        ("paint", PAINT_COUNT)):
        m = re.search(r"\b%s:\s*\[\s*([0-9.]+)" % name, steps)
        assert m and abs(float(m.group(1)) - value) < 1e-9, "Loopo's first %s step changed" % name
    assert re.search(r"COLOUR_ORDER[^=]*=\s*\['coral', 'mint', 'lemon', 'lavender', 'sky'\]", text)
    with open(os.path.join(_GAME_SRC, "content", "journeyLevels.json"), encoding="utf-8") as f:
        levels = json.load(f)
    assert min(l["id"] for l in levels if l.get("newPowers")) == PAINT_LEVEL
    assert min(l["id"] for l in levels if l.get("newPowers") and not l.get("noLightning")) == LIGHTNING_LEVEL
    assert min(l["id"] for l in levels if l.get("urchins")) == URCHIN_LEVEL
    assert len(levels) == 150
    with open(os.path.join(_GAME_SRC, "theme", "lagoon.ts"), encoding="utf-8") as f:
        assert _source_number(f.read(), "urchinPictureSpan") == URCHIN_SPAN
    with open(os.path.join(_GAME_SRC, "content", "strings.ts"), encoding="utf-8") as f:
        strings = f.read()
    for words in list(WORDS.values()) + ["No pop. Still ${n}.", "`\u2212${n} loops`", "`${n} loops`"]:
        assert words in strings, words


def check():
    """Raise AssertionError if any picture or caption teaches something false."""
    _check_source()
    assert abs(BLAST_R - 136.5) < 1e-9 and TOUCH == 56
    assert lab_earn(4, True) == "D" and lab_earn(5, True) == "B" and lab_earn(6, True) == "C"
    assert lab_earn(7, True) == "Z" and lab_earn(7, False) == "C" and lab_earn(3, True) is None
    g = guide(lambda key: "asset:" + key)
    assert g["title"] and g["lede"]
    ids = [s["id"] for s in g["sections"]]
    assert len(ids) == len(set(ids)) and all(re.fullmatch(r"[a-z0-9-]+", i) for i in ids)
    assert ids[0] == "walkthrough" and len(g["sections"][0]["steps"]) == 10
    for sec in g["sections"]:
        assert sec["heading"] and sec["steps"]
        for step in sec["steps"]:
            _check_svg(step["svg"])
    assert ("From level %d" % PAINT_LEVEL) in TRICKS[1]["intro"]
    assert ("From level %d" % URCHIN_LEVEL) in TRICKS[2]["intro"]
    ctx = {}
    left, loops = GOAL_N, LOOPS_N
    all_steps = [("walkthrough", s) for s in WALKTHROUGH] + [(t["id"], s) for t in TRICKS for s in t["steps"]]
    for sec_id, step in all_steps:
        try:
            _check_caption(step)
            svg, res = render(step["scene"], lambda key: "asset:" + key)
            _check_scene(step["scene"], res)
            if sec_id == "walkthrough":
                # the HUD replays the level: the goal counts down by the mint popped, the loops by what loops cost
                left = max(0, left - res["goal_popped"].get(PLAIN[GOAL_COLOUR], 0))
                loops -= res["cost"] + len(step["scene"].get("frenzy", ()))
                assert step["scene"]["hud"] == {"goal": GOAL_COLOUR, "left": left, "loops": loops}, (
                    step["scene"]["hud"], left, loops)
            _step_checks(step["check"], step, res, ctx)
        except AssertionError as e:
            raise AssertionError("%s / %s: %s" % (sec_id, step["title"], e)) from e
    for t in TRICKS:
        assert 2 <= len(t["steps"]) <= 4
    # the walk-through is one level: each picture's board is the one the last picture left
    for a, b in zip(WALKTHROUGH, WALKTHROUGH[1:-1]):
        assert b["scene"]["bubbles"] == board_after(a["scene"], play(a["scene"]))
    assert WALKTHROUGH[-1]["scene"]["bubbles"][:-len(W_FLOOD)] == board_after(
        WALKTHROUGH[-2]["scene"], play(WALKTHROUGH[-2]["scene"]))
