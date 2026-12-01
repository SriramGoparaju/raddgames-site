"""Loopo, step by step: one Survival run told as ten moments, then the tricks.

Loopo is a real-time arcade, not a fixed puzzle, so its walk-through is a run: ten
moments from the first look at the lagoon to the end. Every picture is a scene kept
as data (bubble positions and colours, urchins, the control points of the finger's
line), and check() replays the game's own rules on it: which bubbles a loop holds,
whether it pops, what it scores and what it leaves behind. The pictures draw what the
rules compute, so a picture can't show a pop the game wouldn't make.

Pictures use the game's field units one to one: the lagoon is FIELD_WIDTH (390) units
wide, as on the phone, so the closing distance, the Bomb's blast and the Dart's reach
are the game's own numbers with no scaling.

Every rule and number below comes from the Loopo source (the sibling repo
../loopo/src). check() compares them with that source when it is there.
"""

import json
import math
import os
import re

# --- The game's numbers -------------------------------------------------------------
# src/engine/constants.ts unless noted.
FIELD_WIDTH = 390                    # FIELD_WIDTH
BUBBLE_R = 18                        # BUBBLE_RADIUS (every bubble, powers and Gold too)
URCHIN_R = 20                        # URCHIN_RADIUS
URCHIN_SPAN = 2.9                    # src/theme/lagoon.ts urchinPictureSpan (spikes reach 1.45 r)
PICTURE_SPAN = 128 / 56              # src/theme/lagoon.ts bubbleRecipe.pictureSpan
START_BUBBLES = 14                   # START_BUBBLES
COLOURS_START = 4                    # COLOURS_START (TIERS[0].colours)
SCORE_BASE = 10                      # SCORE_BASE: pop score = 10 x size^2 x combo x perfect
PERFECT_RATIO = 1.6                  # PERFECT_RATIO
PERFECT_MULT = 1.5                   # PERFECT_MULT
PERFECT_MIN_SUM = 2                  # PERFECT_MIN_SUM
HULL_POINTS = 16                     # HULL_POINTS_PER_BUBBLE
NEAR_LINE = 0.35                     # FEEL_DEFAULTS.nearLine   (capture.ts)
DEEP_INSIDE = 0.5                    # FEEL_DEFAULTS.deepInside (capture.ts)
MIN_LOOP_AREAS = 1.25                # FEEL_DEFAULTS.minLoopAreas (stroke.ts minLoopArea)
CLOSE_GAP_MIN = 40                   # FEEL_DEFAULTS.closeGapMin (device points)
CLOSE_GAP_SHARE = 0.2                # FEEL_DEFAULTS.closeGapShare (share of the line's length)
CLOSE_GAP_MAX = 100                  # FEEL_DEFAULTS.closeGapMax (device points)
STROKE_MIN_POINT_DIST = 3            # STROKE_MIN_POINT_DIST
COHESION_RANGE = 4                   # FEEL_DEFAULTS.cohesionRange (bubble widths, feel.ts D)
LADDER = (3, 5, 8, 12)               # ladderSweet, ladderBig, ladderHuge, ladderMassive
LADDER_NAMES = ("Sweet!", "Big Loop!", "HUGE!", "MASSIVE!")   # src/content/strings.ts game.*
BOMB_BLAST = 0.6                     # FEEL_DEFAULTS.bombBlast: the blast circle, share of the width across
EARN_COLOUR_MIN = 8                  # POWER_DEFAULTS.earnColourMin
EARN_DART_SPAN = 0.65                # POWER_DEFAULTS.earnDartSpan
EARN_DART_MIN = 3                    # POWER_DEFAULTS.earnDartMin
EARN_BOMB_MIN = 6                    # POWER_DEFAULTS.earnBombMin
DART_SECONDS = 3                     # POWER_DEFAULTS.dartSeconds
DART_SPEED = 300                     # POWER_DEFAULTS.dartSpeed (units a second)
DART_RADIUS = 12                     # POWER_DEFAULTS.dartRadius
DART_AIM_MIN = 24                    # DART_AIM_MIN
USES_PER_RUN = 3                     # POWER_DEFAULTS.usesPerRun (pocket powers a run)
GOLD_COINS = 3                       # GOLD_COINS
SURVIVAL_LIMIT = 30                  # SURVIVAL_DEFAULTS.limit
LIMIT_GRACE = 3                      # SURVIVAL_DEFAULTS.limitGrace (seconds)
LIMIT_WARN = 3                       # SURVIVAL_DEFAULTS.warn (amber from limit - warn)
KEY_CONTINUES_MAX = 2                # KEY_CONTINUES_MAX
MAX_HEARTS = 5                       # MAX_HEARTS
HEART_REGEN_MINUTES = 30             # HEART_REGEN_MINUTES
LEVELS_PER_POND = 10                 # src/content/ponds.ts LEVELS_PER_POND
BLAST_R = BOMB_BLAST * FIELD_WIDTH / 2
MIN_LOOP_AREA = MIN_LOOP_AREAS * math.pi * BUBBLE_R * BUBBLE_R
# Journey level 1, from src/content/levels.json.
LEVEL1 = {"duration": 75, "goal_colour": "mint", "goal_n": 8, "s2": 5000, "s3": 5880}
# A phone's field is 390 units across its width, so a device point is about one unit;
# the closing gaps are checked at every scale a phone or small tablet might use.
PHONE_SCALES = (0.9, 1.0, 1.1, 1.25, 1.5)

PLAIN = {"c": "coral", "m": "mint", "l": "lemon", "v": "lavender", "s": "sky"}
COLOUR_ORDER = ("coral", "mint", "lemon", "lavender", "sky")      # COLOUR_ORDER
POWERS = {"B": "bomb", "C": "colour", "D": "dart"}               # board specials bomb, prism, dart
ART = {"c": "bubble-coral", "m": "bubble-mint", "l": "bubble-lemon", "v": "bubble-lav",
       "s": "bubble-sky", "B": "power-bomb", "C": "power-colour", "D": "power-dart", "G": "coin"}
# The middle of each bubble's gradient (src/theme/lagoon.ts bubbleGradients): pop particles.
TINT = {"c": "#FF5A70", "m": "#2FDC9C", "l": "#FFD23A", "v": "#A678FF", "s": "#4CC6FF",
        "B": "#FFD43A", "C": "#FFFFFF", "D": "#FFD43A", "G": "#FFD43A"}

# --- The look (src/theme/lagoon.ts) ---------------------------------------------------
WATER = (("#2A6FD8", 0.0), ("#2450C0", 0.36), ("#1C3090", 0.74), ("#172268", 1.0))   # water.play
FONT = "Figtree, system-ui, sans-serif"
NAVY = "#17336F"          # panel.text
AMBER = "#FFD43A"         # toneMain.yellow: the closing preview, the blast circle
DANGER = "#FF3F6C"        # danger.main: a mixed loop's flash, the urchin warning
PILL = "#091A5C"          # pill.fill rgba(9,26,92,0.6)
VIEW_W = 400
FX, FY = 5, 5             # the lagoon's top-left corner in the picture
WALK_H = 440              # walk-through pictures
TRICK_H = 360             # trick pictures
HUD_H = 58                # the HUD row at the top of the lagoon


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


# --- The rules (src/engine/capture.ts, evaluate.ts, earn.ts, powers.ts, darts.ts) -------
DEEP, CAPTURED, IGNORED = "deep", "captured", "ignored"


def classify(x, y, r, ring):
    d = dist_to_polyline(x, y, ring, True)
    if point_in_polygon(x, y, ring):
        return DEEP if d >= DEEP_INSIDE * r else CAPTURED
    return CAPTURED if d < NEAR_LINE * r else IGNORED


def has_colour(kind):
    return kind in PLAIN


def spared_by_blast(kind):
    return kind in ("B", "C", "D", "G")


def ladder_rank(size):
    return sum(1 for step in LADDER if size >= step)


def earn_for(plain, span):
    if plain >= EARN_COLOUR_MIN:
        return "C"
    if span >= EARN_DART_SPAN and plain >= EARN_DART_MIN:
        return "D"
    return "B" if plain >= EARN_BOMB_MIN else None


def earn_given(earned, field_kinds):
    order = ["C", "D", "B"]
    if earned is None:
        return None
    for k in order[order.index(earned):]:
        if k not in field_kinds:
            return k
    return None


def loop_score(size, perfect=False, combo=1.0):
    return round(SCORE_BASE * size * size * combo * (PERFECT_MULT if perfect else 1))


def _hull_area(bubbles):
    pts = []
    for x, y in bubbles:
        for j in range(HULL_POINTS):
            a = 2 * math.pi * j / HULL_POINTS
            pts.append((x + BUBBLE_R * math.cos(a), y + BUBBLE_R * math.sin(a)))
    return polygon_area(convex_hull(pts))


def evaluate_ring(bubbles, alive, urchins, ring):
    """evaluateRing for the bubbles still `alive` (a set of indices). Combo x1 (the
    captions never count a combo), no Surge, no Fever."""
    res = {"ring": ring}
    for ux, uy in urchins:
        if point_in_polygon(ux, uy, ring):
            res["kind"] = "urchin"
            return res
    cls = {i: classify(bubbles[i][1], bubbles[i][2], BUBBLE_R, ring) for i in alive}
    held = [i for i in alive if cls[i] != IGNORED]
    counts = {c: 0 for c in COLOUR_ORDER}
    for i in held:
        if has_colour(bubbles[i][0]):
            counts[PLAIN[bubbles[i][0]]] += 1
    best, main, tie = 0, None, False
    for c in COLOUR_ORDER:
        if counts[c] > best:
            best, main, tie = counts[c], c, False
        elif counts[c] == best and counts[c] > 0:
            tie = True
    mixed = tie
    if not tie and main is not None:
        mixed = any(cls[i] == DEEP and has_colour(bubbles[i][0]) and PLAIN[bubbles[i][0]] != main for i in alive)
    res["deep_colours"] = sorted({PLAIN[bubbles[i][0]] for i in alive if cls[i] == DEEP and has_colour(bubbles[i][0])})
    res["held"] = held
    if mixed:
        res["kind"] = "mixed"
        res["offenders"] = [i for i in held if has_colour(bubbles[i][0]) and (
            main is None or tie or (cls[i] == DEEP and PLAIN[bubbles[i][0]] != main))]
        return res
    power = any(bubbles[i][0] in POWERS for i in held)
    gold = any(bubbles[i][0] == "G" for i in held)
    if not (best > 0 or power or gold):
        res["kind"] = "empty"
        return res
    pops = [i for i in held if bubbles[i][0] in POWERS or bubbles[i][0] == "G"
            or (has_colour(bubbles[i][0]) and PLAIN[bubbles[i][0]] == main)]
    size = sum(0 if bubbles[i][0] == "G" else 1 for i in pops)
    plain = sum(1 for i in pops if has_colour(bubbles[i][0]))
    span = 0.0
    for a in pops:
        span = max(span, 2 * BUBBLE_R)
        for b in pops:
            if b > a:
                span = max(span, math.hypot(bubbles[a][1] - bubbles[b][1], bubbles[a][2] - bubbles[b][2]) + 2 * BUBBLE_R)
    span /= FIELD_WIDTH
    perfect = size >= PERFECT_MIN_SUM and polygon_area(ring) <= PERFECT_RATIO * _hull_area(
        [(bubbles[i][1], bubbles[i][2]) for i in pops])
    rank = ladder_rank(size)
    extra = []
    pop_set = set(pops)
    for i in pops:
        kind = bubbles[i][0]
        if kind == "B":
            for j in alive:
                if j not in pop_set and j not in extra and not spared_by_blast(bubbles[j][0]) and math.hypot(
                        bubbles[j][1] - bubbles[i][1], bubbles[j][2] - bubbles[i][2]) <= BLAST_R:
                    extra.append(j)
        elif kind == "C":
            target = _colour_target(bubbles, alive, pop_set)
            res["colour_target"] = target
            for j in alive:
                if j not in pop_set and j not in extra and has_colour(bubbles[j][0]) and PLAIN[bubbles[j][0]] == target:
                    extra.append(j)
    size += sum(0 if bubbles[j][0] == "G" else 1 for j in extra)
    gone = pop_set | set(extra)
    left = {bubbles[j][0] for j in alive if j not in gone}
    earned = earn_given(earn_for(plain, span), left)
    px = sum(bubbles[i][1] for i in pops) / len(pops)
    py = sum(bubbles[i][2] for i in pops) / len(pops)
    res.update(kind="pop", main=main, pops=pops, extra=sorted(extra), size=size, plain=plain, span=span,
               perfect=perfect, rank=rank, score=loop_score(size, perfect), earn=earned, earn_at=(px, py),
               coins=GOLD_COINS * sum(1 for i in pops if bubbles[i][0] == "G"))
    return res


def _colour_target(bubbles, alive, pop_set):
    """evaluate.ts prismTarget: the colour with the most among the loop's own popping
    bubbles (ties: more on the field, then colour order); looped alone, the most on the field."""
    best, best_in, best_field = None, 0, 0
    for c in COLOUR_ORDER:
        on_field = sum(1 for j in alive if has_colour(bubbles[j][0]) and PLAIN[bubbles[j][0]] == c)
        in_loop = sum(1 for j in pop_set if has_colour(bubbles[j][0]) and PLAIN[bubbles[j][0]] == c)
        if on_field == 0:
            continue
        if in_loop > best_in or (in_loop == best_in and on_field > best_field):
            best, best_in, best_field = c, in_loop, on_field
    return best


def dart_flight(x, y, dx, dy, length, bounds):
    """darts.ts dartStep: straight, bouncing off the play area's edges. Returns the path's
    corner points (start, each bounce, end)."""
    l, t, r, b = bounds
    n = math.hypot(dx, dy)
    vx, vy = dx / n, dy / n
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


def dart_hits(bubbles, alive, path):
    """Plain bubbles the dart touches (centre within r + dartRadius of its path), in the
    order it meets them; it flies over powers, Gold and urchins."""
    hits = []
    walked = 0.0
    order = {}
    for k in range(1, len(path)):
        a, b = path[k - 1], path[k]
        seg = math.hypot(b[0] - a[0], b[1] - a[1])
        for i in alive:
            kind, bx, by = bubbles[i]
            if not has_colour(kind) or i in order:
                continue
            if dist_to_segment(bx, by, a[0], a[1], b[0], b[1]) <= BUBBLE_R + DART_RADIUS:
                vx, vy = (b[0] - a[0]) / seg, (b[1] - a[1]) / seg
                order[i] = walked + (bx - a[0]) * vx + (by - a[1]) * vy
        walked += seg
    hits = sorted(order, key=order.get)
    return hits


# --- One scene: replay its loops and powers --------------------------------------------
def play(scene):
    """Everything check() and the drawing need: each loop's ring and result, powers fired
    from the pocket, darts in flight, and what is left on the water."""
    bubbles = scene["bubbles"]
    alive = set(range(len(bubbles)))
    urchins = list(scene.get("urchins", ()))
    out = {"loops": [], "popping": set(), "lit": set()}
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
            if loop["close"] == "open":
                lr["would_close"] = ring is not None
                if ring is not None:
                    lr["warn"] = any(point_in_polygon(ux, uy, ring) for ux, uy in urchins)
                    if not lr["warn"]:
                        lr["preview"] = evaluate_ring(bubbles, alive, urchins, ring)
                lr["ring"] = ring
                out["loops"].append(lr)
                continue
            assert ring is not None, "this line ends too far from its start to close"
        lr["ring"] = ring
        res = evaluate_ring(bubbles, alive, urchins, ring)
        lr["result"] = res
        if res["kind"] == "pop":
            gone = set(res["pops"]) | set(res["extra"])
            out["popping"] |= gone
            alive -= gone
        out["loops"].append(lr)
    pocket = scene.get("pocket")
    if pocket:
        kind = pocket["kind"]
        if kind == "bomb":
            x, y = pocket["at"]
            lit = {i for i in alive if not spared_by_blast(bubbles[i][0])
                   and math.hypot(bubbles[i][1] - x, bubbles[i][2] - y) <= BLAST_R}
        elif kind == "colour":
            pick = bubbles[pocket["pick"]]
            assert has_colour(pick[0])
            lit = {i for i in alive if bubbles[i][0] == pick[0]}
        else:
            lit = set()
        out["lit"] = lit
        out["pocket_score"] = loop_score(len(lit))
    out["darts"] = []
    for dart in scene.get("darts", ()):
        if dart.get("to_bounce"):
            # the pocket Dart's aiming line: from the finger to the first bounce (darts.ts firstBounce)
            path = dart_flight(dart["x"], dart["y"], dart["dx"], dart["dy"], 1e5, dart_bounds(scene))[:2]
        else:
            path = dart_flight(dart["x"], dart["y"], dart["dx"], dart["dy"], dart["length"], dart_bounds(scene))
        hits = dart_hits(bubbles, alive, path)
        out["darts"].append({"spec": dart, "path": path, "hits": hits})
        if dart.get("fly", True):
            out["popping"] |= set(hits)
            alive -= set(hits)
    out["alive"] = alive
    out["count"] = sum(1 for i in alive)
    return out


def scene_height(scene):
    return scene.get("h", TRICK_H)


def play_top(scene):
    return FY + (HUD_H if scene.get("hud") else 0)


def dart_bounds(scene):
    """darts.ts dartBounds: the play area less the dart's radius."""
    return (FX + DART_RADIUS, play_top(scene) + DART_RADIUS,
            FX + FIELD_WIDTH - DART_RADIUS, scene_height(scene) - FY - DART_RADIUS)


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

    def counter(self, n):
        x, y, w, h = VIEW_W / 2 - 54, FY + 15, 108, 28
        if n >= SURVIVAL_LIMIT:
            fill, op, bar, text = "#B3123F", 1, "#FFFFFF", "#FFFFFF"
        elif n >= SURVIVAL_LIMIT - LIMIT_WARN:
            fill, op, bar, text = "#FFB000", 1, "#FFFFFF", "#5A2A00"
        else:
            fill, op, bar, text = PILL, 0.6, "#66DB45", "#FFFFFF"
        self.add('<rect x="%s" y="%s" width="%d" height="%d" rx="14" fill="%s" fill-opacity="%s" stroke="#FFFFFF" '
                 'stroke-opacity="0.7" stroke-width="2"/>' % (_n(x), _n(y), w, h, fill, _n(op)))
        self.add('<rect x="%s" y="%s" width="40" height="8" rx="4" fill="#0C1C66" fill-opacity="0.6"/>' % (_n(x + 12), _n(y + 10)))
        self.add('<rect x="%s" y="%s" width="%s" height="8" rx="4" fill="%s"/>' % (
            _n(x + 12), _n(y + 10), _n(max(8, 40 * min(1, n / SURVIVAL_LIMIT))), bar))
        self.add(_text(x + 78, y + 20, "%d/%d" % (n, SURVIVAL_LIMIT), 15, fill=text))

    def timer(self, seconds, of):
        x, y = FX + FIELD_WIDTH - 30, FY + 29
        self.dot(x, y, 17, PILL, 0.6)
        self.ring(x, y, 14, "#FFFFFF", 4, 0.35)
        frac = seconds / of
        a0 = -math.pi / 2
        a1 = a0 + 2 * math.pi * frac
        large = 1 if frac > 0.5 else 0
        self.add('<path d="M%s,%s A14,14 0 %d 1 %s,%s" fill="none" stroke="#FFFFFF" stroke-width="4" stroke-linecap="round"/>' % (
            _n(x + 14 * math.cos(a0)), _n(y + 14 * math.sin(a0)), large, _n(x + 14 * math.cos(a1)), _n(y + 14 * math.sin(a1))))
        self.add(_text(x, y + 5, str(seconds), 13))

    def goal_chip(self, kind, have, need):
        x, y, w, h = VIEW_W / 2 - 50, FY + 15, 100, 28
        self.add('<rect x="%s" y="%s" width="%d" height="%d" rx="14" fill="%s" fill-opacity="0.6" stroke="#FFFFFF" '
                 'stroke-opacity="0.7" stroke-width="2"/>' % (_n(x), _n(y), w, h, PILL))
        self.bubble(kind, x + 17, y + 14, scale=0.5)
        self.add(_text(x + 60, y + 20, "%d/%d" % (have, need), 15))

    def score_hud(self, value):
        self.add(_text(FX + 52, FY + 36, format(value, ","), 19, anchor="start",
                       extra=' stroke="#123A94" stroke-width="4" stroke-linejoin="round" paint-order="stroke"'))

    # overlays
    def dim(self):
        self.frame_shape("#080E3A", 0.5)

    def cancel(self):
        x, y, w, h = VIEW_W / 2 - 50, self.h - FY - 44, 100, 30
        self.add('<rect x="%s" y="%s" width="%d" height="%d" rx="15" fill="#FFFFFF"/>' % (_n(x), _n(y), w, h))
        self.add(_text(VIEW_W / 2, y + 20, "Cancel", 15, fill="#B3123F"))

    def countdown(self, n, x, y):
        self.dot(x, y, 38, "#091450", 0.85)
        self.ring(x, y, 31, "#FFFFFF", 5, 0.35)
        self.ring(x, y, 31, "#FFFFFF", 5, 1)
        self.add(_text(x + 2, y + 16, str(n), 40, fill="#B3123F"))
        self.add(_text(x, y + 14, str(n), 40))

    def panel(self, x, y, w, h):
        self.add('<rect x="%s" y="%s" width="%s" height="%s" rx="22" fill="#FFFFFF" stroke="#3B98F5" stroke-width="4"/>' % (
            _n(x), _n(y), _n(w), _n(h)))


PLACE_PILL = {"bomb": "Tap where to blast", "colour": "Circle a bubble", "dart": "Swipe to aim"}  # strings.ts powers.place


def _pill_y(scene):
    """The placing pill sits at the top of the lagoon, below the HUD when there is one."""
    return FY + (HUD_H + 22 if scene.get("hud") else 24)


def _centre(pts):
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))


def render(scene, asset_url):
    """The picture of one scene, drawn from what play() says happens."""
    res = play(scene)
    bubbles = scene["bubbles"]
    pic = _Pic(scene_height(scene), asset_url)
    pic.water()
    dim = scene.get("dim")
    pocket = scene.get("pocket")

    for i in scene.get("reach", ()):
        _, x, y = bubbles[i]
        pic.blast(x, y)
    for lr in res["loops"]:
        r = lr.get("result")
        if r is None:
            continue
        if r["kind"] == "pop":
            pic.fill_poly(lr["ring"], "#FFFFFF", 0.12)
        elif r["kind"] in ("mixed", "urchin"):
            pic.fill_poly(lr["ring"], DANGER, 0.16)
    for i in scene.get("halo", ()):
        _, x, y = bubbles[i]
        pic.dot(x, y, BUBBLE_R + 10, "#FFFFFF", 0.16)

    offenders = set()
    for lr in res["loops"]:
        r = lr.get("result") or lr.get("preview") or {}
        offenders |= set(r.get("offenders", ()))
    for i, (kind, x, y) in enumerate(bubbles):
        if i in res["popping"]:
            pic.popping(kind, x, y, i)
        else:
            pic.bubble(kind, x, y)
            if i in offenders:
                pic.ring(x, y, BUBBLE_R + 3, DANGER, 3.5)
            if i in res["lit"] and not dim:
                pic.lit(x, y)
    for ux, uy in scene.get("urchins", ()):
        pic.urchin(ux, uy)

    for flight in res["darts"]:
        dart, path = flight["spec"], flight["path"]
        if dart.get("fly", True):
            d = _poly_d(path, False)
            pic.add('<path d="%s" fill="none" stroke="#FFD43A" stroke-opacity="0.35" stroke-width="9" '
                    'stroke-linecap="round" stroke-linejoin="round"/>' % d)
            pic.add('<path d="%s" fill="none" stroke="#FFF29A" stroke-width="3.5" stroke-linecap="round" '
                    'stroke-linejoin="round"/>' % d)
            pic.arrow(path[-2], path[-1], "#FFF29A", 3.5, 1, head=12)
        if dart.get("show_dart", True):
            pic.bubble("D", dart["x"], dart["y"])

    for lr in res["loops"]:
        path = lr["path"]
        r = lr.get("result")
        bad = r is not None and r["kind"] in ("mixed", "urchin")
        pic.line(path, DANGER if bad else "#FFFFFF")
        if lr["close"] == "lift":
            pic.dashed(path[-1], path[0], AMBER)
            pic.ring(path[0][0], path[0][1], 5, "#FFFFFF", 2.5)
        elif lr["close"] == "open":
            if lr.get("would_close"):
                warn = lr.get("warn") or (lr.get("preview") or {}).get("kind") == "mixed"
                pic.dashed(path[-1], path[0], DANGER if warn else AMBER)
            pic.fingertip(*path[-1])

    for lr in res["loops"]:
        r = lr.get("result")
        if not r or r["kind"] != "pop" or not r.get("earn"):
            continue
        ex, ey = r["earn_at"]
        pic.ring(ex, ey, BUBBLE_R + 6, AMBER, 3)
        pic.bubble(r["earn"], ex, ey)
        px, py = lr["spec"].get("pill", (ex, min(p[1] for p in lr["ring"]) - 20))
        pic.white_pill(px, py, "%d →" % r["plain"], icon=ART[r["earn"]])

    for lr in res["loops"]:
        r = lr.get("result")
        spec = lr["spec"]
        if not r:
            continue
        if r["kind"] == "pop" and spec.get("label", True) is not None:
            cx = _centre(lr["ring"])[0]
            lx, ly = spec.get("label") if isinstance(spec.get("label"), tuple) else (cx, min(p[1] for p in lr["ring"]) - 14)
            pic.shout(lx, ly, "+" + format(r["score"], ","))
        if r["kind"] == "mixed" and spec.get("label", True) is not None:
            cx = _centre(lr["ring"])[0]
            lx, ly = spec.get("label") if isinstance(spec.get("label"), tuple) else (cx, max(p[1] for p in lr["ring"]) + 28)
            pic.white_pill(lx, ly, "One colour only", fill="#B3123F")
        if r["kind"] == "urchin":
            cx, cy = _centre(lr["ring"])
            lx, ly = spec.get("label") if isinstance(spec.get("label"), tuple) else (cx, max(p[1] for p in lr["ring"]) + 34)
            pic.shout(lx, ly, "Urchin!", 26, fill="#FFFFFF")

    for (a, b) in scene.get("arrows", ()):
        pic.arrow(a, b, dash="1 6", width=3.5)
    for x, y, s in scene.get("notes", ()):
        pic.note(x, y, s)
    for x, y, s in scene.get("shouts", ()):
        pic.shout(x, y, s)
    for x, y, s, icon in scene.get("pills", ()):
        pic.white_pill(x, y, s, icon=icon)

    if dim:
        pic.dim()
        if pocket and pocket["kind"] == "bomb":
            pic.blast(*pocket["at"], opacity=0.14)
        for i in sorted(res["lit"]):
            kind, x, y = bubbles[i]
            pic.bubble(kind, x, y)
            pic.lit(x, y)
        if pocket:
            if "at" in pocket:
                pic.fingertip(*pocket["at"])
            pic.white_pill(VIEW_W / 2, _pill_y(scene), PLACE_PILL[pocket["kind"]])
            pic.cancel()

    hud = scene.get("hud")
    if hud:
        pic.pause_button()
        if hud == "survival":
            n = res["count"] + sum(1 for lr in res["loops"] if (lr.get("result") or {}).get("earn"))
            pic.counter(n)
            res["hud_count"] = n
        else:
            pic.score_hud(hud["score"])
            pic.goal_chip(hud["goal"], hud["have"], hud["need"])
            pic.timer(hud["seconds"], hud["of"])

    for flight in res["darts"]:
        dart, path = flight["spec"], flight["path"]
        if not dart.get("fly", True):
            pic.add('<path d="%s" fill="none" stroke="#FFFFFF" stroke-width="4" stroke-dasharray="0.5 9" '
                    'stroke-linecap="round"/>' % _poly_d(path, False))
            pic.fingertip(dart["x"], dart["y"])
    if scene.get("countdown"):
        pic.countdown(scene["countdown"], *scene.get("countdown_at", (VIEW_W / 2, FY + pic.lag_h / 2 + 20)))
    if scene.get("red_frame"):
        pic.red_frame()
    if scene.get("draw"):
        scene["draw"](pic)
    return pic.svg(), res



# --- The run (walk-through scenes) ---------------------------------------------------------
# Bubbles are (kind, x, y): c coral, m mint, l lemon, v lavender, s sky; B Bomb, C Colour,
# D Dart (the three powers); G Gold. Loops are control points of the finger's line.

W_START = [
    ("m", 118, 170), ("m", 161, 160), ("m", 128, 213), ("m", 171, 204),
    ("l", 300, 140), ("l", 343, 160), ("l", 290, 320),
    ("c", 262, 232), ("c", 70, 330), ("c", 200, 392),
    ("v", 318, 252), ("v", 355, 282), ("v", 62, 110), ("v", 112, 398),
]
W_LEMONS = [
    ("l", 196, 178), ("l", 240, 170), ("l", 282, 190), ("l", 186, 222), ("l", 230, 216),
    ("c", 282, 246),
    ("m", 72, 118), ("m", 90, 300), ("m", 130, 326), ("v", 340, 105), ("v", 350, 330),
    ("c", 160, 400), ("c", 310, 400), ("v", 60, 210), ("m", 236, 352), ("l", 60, 400),
]
W_CORAL = [
    ("c", 130, 236), ("c", 173, 230), ("c", 110, 276), ("c", 152, 272), ("c", 195, 268), ("c", 133, 313),
    ("l", 290, 115), ("l", 333, 135), ("m", 290, 300), ("m", 330, 330), ("v", 70, 120), ("v", 112, 108),
    ("m", 230, 395), ("l", 60, 395), ("v", 345, 225), ("c", 340, 400), ("l", 200, 120), ("m", 50, 190),
]
W_WAIT = [
    ("B", 112, 320),
    ("l", 180, 262), ("m", 66, 236), ("v", 196, 384),
    ("c", 60, 110), ("l", 150, 112), ("m", 226, 140), ("v", 290, 110), ("v", 335, 135), ("l", 330, 205),
    ("c", 268, 236), ("m", 350, 270), ("m", 300, 318), ("c", 345, 360), ("l", 290, 400), ("m", 252, 400),
    ("v", 250, 330),
]
W_URCHIN = [
    ("v", 250, 140), ("v", 293, 135), ("v", 262, 182), ("v", 305, 178),
    ("B", 100, 300),
    ("c", 60, 120), ("c", 102, 108), ("l", 170, 120), ("m", 200, 250), ("l", 300, 320), ("m", 350, 335),
    ("c", 230, 390), ("v", 60, 400), ("m", 170, 330), ("l", 60, 220), ("c", 350, 400),
]
W_BOMB = [
    ("B", 190, 262),
    ("m", 110, 263), ("l", 208, 328), ("c", 289, 279), ("v", 164, 347), ("m", 244, 184),
    ("c", 271, 327), ("c", 153, 188), ("l", 109, 320), ("v", 251, 235),
    ("v", 109, 120), ("l", 51, 217), ("c", 344, 347), ("c", 291, 158), ("m", 102, 388), ("l", 331, 114),
    ("v", 191, 115), ("m", 341, 273), ("m", 44, 290), ("v", 371, 150), ("c", 49, 161), ("l", 336, 397),
]
W_CROWD = [
    ("l", 360, 90), ("l", 281, 138), ("v", 331, 308), ("l", 323, 412), ("m", 110, 196), ("l", 346, 253),
    ("v", 172, 122), ("l", 222, 203), ("m", 232, 372), ("v", 34, 132), ("l", 87, 392), ("l", 266, 320),
    ("v", 127, 247), ("m", 354, 201), ("c", 143, 297), ("m", 33, 304), ("c", 130, 380), ("m", 282, 265),
    ("c", 227, 265), ("m", 286, 206), ("c", 82, 317), ("m", 122, 128), ("c", 172, 223), ("v", 36, 194),
    ("c", 337, 141), ("c", 188, 343), ("v", 31, 364), ("v", 333, 360),
]
W_FULL = [
    ("c", 186, 372), ("m", 39, 178), ("c", 359, 303), ("v", 331, 230), ("v", 38, 378), ("m", 73, 295),
    ("l", 241, 236), ("m", 359, 144), ("m", 236, 123), ("v", 330, 361), ("l", 137, 333), ("l", 106, 136),
    ("m", 100, 227), ("v", 52, 98), ("c", 303, 149), ("m", 172, 226), ("l", 289, 395), ("v", 191, 294),
    ("c", 349, 93), ("l", 280, 335), ("m", 163, 103), ("m", 33, 244), ("c", 251, 185), ("c", 191, 167),
    ("v", 98, 367), ("c", 282, 280), ("c", 229, 412), ("l", 277, 94), ("l", 369, 395), ("v", 225, 338),
]

LOOP_MINT = {"close": "cross", "cps": [(85, 165), (106, 139), (140, 131), (175, 130), (195, 157), (203, 191),
                                        (197, 224), (166, 239), (132, 246), (101, 233), (91, 199)]}
LOOP_LEMON_ROUND = {"close": "cross", "cps": [(157, 176), (176, 148), (208, 136), (243, 133), (275, 145), (305, 162),
                                               (318, 193), (317, 228), (313, 261), (286, 280), (253, 271), (222, 259),
                                               (187, 259), (157, 243), (150, 210)]}
LOOP_LEMON_BENT = {"close": "lift", "gap": 28, "cps": [(154, 168), (175, 141), (208, 132), (242, 127), (274, 139),
                                                        (306, 155), (324, 183), (315, 216), (287, 220), (258, 236),
                                                        (238, 258), (204, 263), (170, 261), (146, 236), (146, 202)]}
LOOP_CORAL6 = {"close": "cross", "cps": [(89, 245), (104, 215), (133, 201), (166, 197), (197, 207), (214, 235),
                                          (228, 265), (215, 294), (184, 304), (163, 328), (136, 346), (107, 334),
                                          (89, 306), (77, 275)]}
LOOP_LAV = {"close": "lift", "gap": 26, "cps": [(219, 159), (218, 127), (242, 106), (274, 103), (306, 103),
                                                 (327, 127), (335, 159), (337, 190), (309, 201), (281, 215), (249, 214),
                                                 (228, 190)]}
LOOP_BOMB = {"close": "cross", "lead": 18, "tail": 16, "off": 6, "cps": [(190 + 34 * math.cos(math.radians(a)), 262 + 34 * math.sin(math.radians(a)))
                                        for a in range(200, 560, 40)]}

S_READ = {"h": WALK_H, "hud": "survival", "bubbles": W_START, "halo": [0, 1, 2, 3],
          "notes": [(146, 272, "4 mint, touching")]}
S_LOOP = {"h": WALK_H, "hud": "survival", "bubbles": W_START, "loops": [LOOP_MINT]}
S_MIXED = {"h": WALK_H, "hud": "survival", "bubbles": W_LEMONS, "loops": [LOOP_LEMON_ROUND]}
S_BENT = {"h": WALK_H, "hud": "survival", "bubbles": W_LEMONS, "loops": [LOOP_LEMON_BENT]}
S_EARN = {"h": WALK_H, "hud": "survival", "bubbles": W_CORAL, "loops": [dict(LOOP_CORAL6, label=(152, 186), pill=(270, 250))]}
S_WAIT = {"h": WALK_H, "hud": "survival", "bubbles": W_WAIT, "reach": [0]}
S_URCHIN = {"h": WALK_H, "hud": "survival", "bubbles": W_URCHIN, "urchins": [(327, 232)], "loops": [LOOP_LAV]}
S_BOMB = {"h": WALK_H, "hud": "survival", "bubbles": W_BOMB, "reach": [0], "loops": [dict(LOOP_BOMB, label=(190, 270))]}
S_POCKET = {"h": WALK_H, "hud": "survival", "bubbles": W_CROWD, "dim": True, "pocket": {"kind": "bomb", "at": (250, 295)}}
S_END = {"h": WALK_H, "hud": "survival", "bubbles": W_FULL, "countdown": 3, "red_frame": True,
         "countdown_at": (200, 290)}


# --- Small helpers for the checks -----------------------------------------------------------
def _loop(res, k=0):
    return res["loops"][k]


def _result(res, k=0):
    return res["loops"][k]["result"]


def _idx(scene, kind):
    return [i for i, b in enumerate(scene["bubbles"]) if b[0] == kind]


def _touching_groups(bubbles, alive=None):
    """Same-colour bubbles whose centres are within two radii plus the game's rest gap
    (8) and a little slack: the groups a player sees as touching."""
    alive = set(range(len(bubbles))) if alive is None else alive
    reach = 2 * BUBBLE_R + 10
    seen, groups = set(), []
    for i in sorted(alive):
        if i in seen or not has_colour(bubbles[i][0]):
            continue
        group, todo = [], [i]
        seen.add(i)
        while todo:
            a = todo.pop()
            group.append(a)
            for b in alive:
                if b not in seen and bubbles[b][0] == bubbles[a][0] and math.hypot(
                        bubbles[a][1] - bubbles[b][1], bubbles[a][2] - bubbles[b][2]) <= reach:
                    seen.add(b)
                    todo.append(b)
        groups.append(sorted(group))
    return sorted(groups, key=len, reverse=True)


def _in_reach(scene, bomb):
    _, x, y = scene["bubbles"][bomb]
    return [i for i, (k, bx, by) in enumerate(scene["bubbles"])
            if i != bomb and not spared_by_blast(k) and math.hypot(bx - x, by - y) <= BLAST_R]


def _says(caption, *phrases):
    for ph in phrases:
        assert ph in caption, "the caption should say %r" % ph


# --- The walk-through ------------------------------------------------------------------------
def _t_read(scene, res, cap):
    b = scene["bubbles"]
    assert len(b) == START_BUBBLES and len({k for k, _, _ in b}) == COLOURS_START
    _says(cap, "%d bubbles" % START_BUBBLES, "four colours", "four mint")
    groups = _touching_groups(b)
    assert groups[0] == _idx(scene, "m") and len(groups[0]) == 4 and len(groups[1]) < 4, groups[:2]
    assert scene["halo"] == groups[0]


def _t_loop(scene, res, cap):
    r = _result(res)
    assert _loop(res)["close"] == "cross" and r["kind"] == "pop"
    assert r["pops"] == _idx(scene, "m") and r["score"] == 160 == SCORE_BASE * 4 * 4 and not r["perfect"]
    _says(cap, "crosses itself", "10 × 4 × 4 = 160")


def _against_lemons(scene):
    """The coral bubble that has drifted in against the lemon group (within a bubble's width)."""
    b = scene["bubbles"]
    lemons = _idx(scene, "l")
    near = [i for i in _idx(scene, "c")
            if min(math.hypot(b[i][1] - b[j][1], b[i][2] - b[j][2]) for j in lemons) <= 4 * BUBBLE_R]
    assert len(near) == 1, near
    return near[0]


def _t_mixed(scene, res, cap):
    r = _result(res)
    assert r["kind"] == "mixed" and r["deep_colours"] == ["coral", "lemon"]
    assert r["offenders"] == [_against_lemons(scene)]
    _says(cap, "Two colours inside", "nothing pops", "no penalty")


def _t_bent(scene, res, cap):
    lr, r = _loop(res), _result(res)
    path = lr["path"]
    gap = math.hypot(path[-1][0] - path[0][0], path[-1][1] - path[0][1])
    length = path_length(path)
    # "within about a bubble's width": the gap is under one bubble's width, and a gap of
    # one bubble's width closes on every phone scale for a loop this long.
    assert gap <= 2 * BUBBLE_R <= min(close_tolerance(length, sc) for sc in PHONE_SCALES), (gap, length)
    coral = _against_lemons(scene)
    assert not point_in_polygon(scene["bubbles"][coral][1], scene["bubbles"][coral][2], lr["ring"])
    assert scene["bubbles"] is S_MIXED["bubbles"]          # the same moment, drawn again
    assert r["kind"] == "pop" and r["pops"] == _idx(scene, "l")[:5] and r["score"] == 250 and r["earn"] is None
    _says(cap, "bubble's width", "closes itself", "Five lemons pop for 250")


def _t_earn(scene, res, cap):
    r = _result(res)
    assert r["kind"] == "pop" and r["pops"] == _idx(scene, "c")[:6] and r["plain"] == 6
    assert r["score"] == 360 and earn_for(6, r["span"]) == "B" == r["earn"]
    assert "B" not in {k for k, _, _ in scene["bubbles"]}
    assert EARN_BOMB_MIN <= 6 < EARN_COLOUR_MIN and r["span"] < EARN_DART_SPAN
    _says(cap, "10 × 6 × 6 = 360", "six in one loop earn a Bomb", "where the loop was")


def _t_wait(scene, res, cap):
    bomb = _idx(scene, "B")[0]
    assert len(_in_reach(scene, bomb)) == 3 and not scene.get("loops")
    _says(cap, "only three bubbles")


def _t_urchin(scene, res, cap):
    lr, r = _loop(res), _result(res)
    (ux, uy), = scene["urchins"]
    assert not point_in_polygon(ux, uy, lr["ring"])
    assert r["kind"] == "pop" and r["pops"] == _idx(scene, "v")[:4]
    _says(cap, "urchin stays outside", "ends the run")


def _t_bomb(scene, res, cap):
    r = _result(res)
    bomb = _idx(scene, "B")[0]
    reach = _in_reach(scene, bomb)
    assert r["kind"] == "pop" and r["pops"] == [bomb] and r["extra"] == reach and len(reach) == 9
    assert len({scene["bubbles"][i][0] for i in reach}) == 4          # whatever its colour
    assert r["score"] == 1000 == loop_score(1 + 9)
    _says(cap, "nine bubbles", "on its own", "1,000 points")


def _t_pocket(scene, res, cap):
    assert res["count"] == 28 and SURVIVAL_LIMIT - LIMIT_WARN == 27 and len(res["lit"]) == 12
    assert scene["pocket"]["kind"] == "bomb" and USES_PER_RUN == 3
    _says(cap, "amber from 27", "reads 28", "Double-tap the water", "twelve bubbles", "three pocket powers a run")


def _t_end(scene, res, cap):
    assert res["count"] == SURVIVAL_LIMIT == 30 and LIMIT_GRACE == 3 and scene["countdown"] == LIMIT_GRACE
    _says(cap, "30 are on the water", "three-second countdown", "under 30")


WALKTHROUGH = [
    dict(scene=S_READ, test=_t_read, title="Read the lagoon",
         caption="A Survival run starts with 14 bubbles in four colours, drifting. Before you draw, find the colour "
                 "whose bubbles sit closest together. Here four mint bubbles touch with nothing between them: the "
                 "easiest loop on the water.",
         alt="The lagoon at the start of a run: fourteen bubbles, with four mint bubbles touching at the top left."),
    dict(scene=S_LOOP, test=_t_loop, title="One colour, one loop",
         caption="Draw a loop around the four mint bubbles and nothing else. The moment your line crosses itself the "
                 "loop closes, and since every bubble inside is mint, all four pop: 10 × 4 × 4 = 160 points.",
         alt="A white loop drawn round the four mint bubbles, crossing itself where it started. They burst, plus 160."),
    dict(scene=S_MIXED, test=_t_mixed, title="Two colours: nothing pops",
         caption="Next come the lemons, but a coral bubble has drifted in against them and this round loop takes it "
                 "in. Two colours inside, so the loop flashes red and nothing pops. There's no penalty: just draw again.",
         alt="A red loop round five lemon bubbles and one coral bubble. The coral one is ringed in red: One colour only."),
    dict(scene=S_BENT, test=_t_bent, title="Close enough closes",
         caption="This time bend the line in past the coral so it stays outside. You don't have to meet your start: "
                 "lift within about a bubble's width of it and the loop closes itself. Five lemons pop for 250.",
         alt="A loop with a dent that leaves the coral bubble out. A dashed yellow line joins its end to its start. "
             "The five lemons burst, plus 250."),
    dict(scene=S_EARN, test=_t_earn, title="A big loop leaves a power",
         caption="Six coral bubbles have gathered. One loop around all six scores 10 × 6 × 6 = 360, and six "
                 "in one loop earn a Bomb, which appears where the loop was. The pill shows it while you draw.",
         alt="A loop round six coral bubbles, which burst for plus 360. A Bomb appears in the middle, and a white "
             "pill reads 6, arrow, Bomb."),
    dict(scene=S_WAIT, test=_t_wait, title="Keep it for later",
         caption="The Bomb floats on the water until you loop it, so there's no hurry. Its blast reaches the dashed "
                 "circle, and only three bubbles sit inside it now. Leave it and keep looping groups.",
         alt="The Bomb floating at the lower left inside a dashed yellow circle that holds only three bubbles."),
    dict(scene=S_URCHIN, test=_t_urchin, title="Steer around the urchin",
         caption="An urchin has drifted in beside the lavender group. Loop the lavenders but bend the line so the "
                 "urchin stays outside, spikes and all. An urchin inside a closed loop ends the run.",
         alt="A loop round four lavender bubbles that curves away from a spiky black urchin just below them."),
    dict(scene=S_BOMB, test=_t_bomb, title="Now the Bomb is worth it",
         caption="Later, nine bubbles have drifted inside the Bomb's circle. Loop the Bomb on its own: a power never "
                 "breaks the one-colour rule. It blasts every bubble in the circle, whatever its colour, for 1,000 points.",
         alt="A small loop round the Bomb alone. All nine bubbles of four colours inside its dashed circle burst, "
             "plus 1,000."),
    dict(scene=S_POCKET, test=_t_pocket, title="A power from your pocket",
         caption="The counter turns amber from 27, and here it reads 28. Double-tap the water to pause, pick the Bomb "
                 "from your pocket and tap the busiest spot: the circle shows the twelve bubbles it will pop. You can "
                 "use three pocket powers a run.",
         alt="The lagoon dimmed, the counter at 28 of 30 in amber, a white pill saying Tap where to blast, and a "
             "dashed circle round twelve lit bubbles where the finger touched."),
    dict(scene=S_END, test=_t_end, title="How a run ends",
         caption="Bubbles keep coming, faster and faster. Once 30 are on the water a three-second countdown starts, "
                 "and any pop that takes you under 30 stops it. If it reaches zero the run is over, just as when you "
                 "loop an urchin.",
         alt="A crowded lagoon with a red frame, the counter red at 30 of 30, and a countdown ring showing 3."),
]


# --- The tricks: scenes ----------------------------------------------------------------------
def _ring_cps(x, y, r, start=200):
    return [(round(x + r * math.cos(math.radians(a)), 1), round(y + r * math.sin(math.radians(a)), 1))
            for a in range(start, start + 360, 40)]


SMALL = {"close": "cross", "lead": 18, "tail": 16, "off": 6}

CL_OTHERS = [("l", 320, 90), ("c", 60, 300), ("v", 335, 305), ("l", 200, 325), ("c", 300, 40), ("v", 55, 70)]
CL_APART = [("m", 110, 160), ("m", 152, 152), ("m", 126, 200), ("m", 236, 214), ("m", 278, 208), ("m", 256, 254)] + CL_OTHERS
CL_TOGETHER = [("m", 168, 170), ("m", 211, 165), ("m", 147, 208), ("m", 190, 205), ("m", 233, 201), ("m", 170, 246)] + CL_OTHERS
CL_SPOT = {"bubbles": CL_APART, "arrows": [((142, 174), (176, 186)), ((242, 228), (208, 216))],
           "notes": [(190, 106, "Same colour pulls together")]}
CL_NOW = {"bubbles": CL_APART, "loops": [
    {"close": "cross", "cps": [(77, 152), (97, 128), (129, 122), (160, 119), (184, 140), (181, 171), (163, 197),
                               (149, 226), (118, 233), (94, 213), (82, 183)], "label": (130, 104)},
    {"close": "cross", "cps": [(203, 206), (226, 181), (261, 175), (295, 178), (312, 208), (299, 239), (285, 272),
                               (255, 288), (226, 271), (210, 240)], "label": (258, 160)}]}
CL_WAIT = {"bubbles": CL_TOGETHER, "loops": [
    {"close": "cross", "cps": [(125, 177), (142, 148), (172, 134), (205, 130), (236, 141), (254, 169), (267, 200),
                               (253, 229), (221, 238), (200, 263), (172, 280), (142, 267), (125, 238), (113, 208)],
     "label": (190, 112), "pill": (318, 250)}]}

UR_BUBBLES = [("c", 140, 165), ("c", 183, 158), ("c", 120, 205), ("c", 163, 200), ("c", 206, 195),
              ("l", 320, 90), ("m", 60, 300), ("v", 330, 300), ("m", 200, 310), ("l", 50, 70), ("v", 290, 40)]
UR_ROUND = [(99, 160), (120, 133), (153, 123), (187, 121), (217, 138), (242, 162), (275, 170), (301, 191), (306, 225),
            (286, 252), (253, 259), (222, 245), (188, 239), (154, 242), (119, 242), (91, 225), (85, 192)]
UR_WARN = {"bubbles": UR_BUBBLES, "urchins": [(262, 214)], "loops": [{"close": "open", "gap": 44, "cps": UR_ROUND}],
           "notes": [(190, 92, "Lifting here won't close it")]}
UR_DENT = {"bubbles": UR_BUBBLES, "urchins": [(262, 214)], "loops": [
    {"close": "lift", "gap": 26, "cps": [(103, 162), (122, 135), (155, 128), (188, 124), (214, 142), (232, 170),
                                         (232, 200), (219, 227), (186, 232), (153, 236), (120, 240), (91, 224), (88, 192)]}]}
UR_CROSS = {"bubbles": UR_BUBBLES, "urchins": [(262, 214)], "loops": [{"close": "cross", "cps": UR_ROUND,
                                                                       "label": (196, 106)}]}

BO_BUBBLES = [("B", 200, 188),
              ("v", 306, 184), ("c", 202, 100), ("m", 228, 250), ("v", 104, 213), ("m", 158, 244), ("l", 136, 123),
              ("m", 262, 107), ("c", 281, 250), ("l", 268, 154), ("c", 135, 174),
              ("G", 187, 287), ("D", 256, 211),
              ("l", 358, 71), ("v", 36, 332), ("c", 91, 65), ("c", 358, 125), ("m", 264, 309), ("l", 272, 43)]
BO_REACH = {"bubbles": BO_BUBBLES, "reach": [0]}
BO_LOOP = {"bubbles": BO_BUBBLES, "reach": [0],
           "loops": [dict(SMALL, cps=_ring_cps(200, 188, 32), label=(200, 64))]}

CO_WITH = {"bubbles": [("C", 196, 160), ("v", 160, 198), ("v", 205, 206),
                       ("v", 60, 80), ("v", 340, 70), ("v", 330, 300), ("v", 70, 320), ("v", 250, 320),
                       ("l", 300, 170), ("m", 100, 100), ("c", 90, 250), ("m", 300, 240), ("l", 170, 300), ("c", 270, 90)],
           "loops": [{"close": "cross", "cps": [(139, 170), (163, 147), (187, 127), (218, 134), (231, 163), (238, 195),
                                                (233, 226), (205, 240), (172, 234), (141, 226), (126, 199)],
                      "label": (188, 112)}]}
CO_ALONE = {"bubbles": [("C", 200, 180),
                        ("l", 60, 80), ("l", 330, 60), ("l", 120, 300), ("l", 300, 290), ("l", 350, 190), ("l", 60, 200),
                        ("m", 140, 90), ("m", 260, 100), ("m", 210, 310), ("m", 40, 320),
                        ("c", 270, 230), ("c", 130, 200), ("c", 360, 330),
                        ("v", 240, 40), ("v", 120, 30)],
            "loops": [dict(SMALL, cps=_ring_cps(200, 180, 32), label=(200, 136))]}
CO_BUBBLES = [("s", 108, 258), ("s", 356, 283), ("s", 150, 90), ("s", 42, 130), ("s", 300, 30), ("s", 275, 325),
              ("c", 32, 62), ("v", 163, 236), ("m", 256, 70), ("c", 212, 164), ("l", 120, 300), ("m", 351, 150),
              ("v", 96, 128), ("c", 316, 329), ("l", 38, 251), ("c", 327, 226), ("v", 250, 282), ("l", 369, 88),
              ("m", 62, 327), ("m", 239, 221)]
CO_POCKET = {"bubbles": CO_BUBBLES, "dim": True, "pocket": {"kind": "colour", "pick": 2, "at": (150, 90)}}

DA_EARN = {"bubbles": [("l", 70, 190), ("l", 148, 182), ("l", 228, 192), ("l", 308, 184),
                       ("m", 90, 90), ("c", 200, 80), ("v", 320, 80), ("m", 120, 290), ("c", 250, 300), ("v", 340, 290)],
           "loops": [{"close": "cross", "cps": [(31, 188), (52, 155), (91, 150), (131, 142), (171, 144), (210, 150),
                                                (251, 151), (290, 146), (329, 151), (347, 186), (326, 219), (286, 224),
                                                (247, 231), (207, 230), (168, 224), (128, 224), (88, 229), (49, 223)],
                      "label": (190, 128), "pill": (190, 262)}]}
DA_FLY = {"bubbles": [("D", 100, 260),
                      ("m", 151, 228), ("c", 213, 190), ("l", 329, 118), ("v", 339, 58), ("c", 221, 50),
                      ("G", 174, 79),
                      ("l", 60, 130), ("m", 300, 300), ("v", 200, 320), ("c", 360, 220), ("l", 130, 160)],
          "urchins": [(270, 155)],
          "loops": [dict(SMALL, cps=_ring_cps(100, 260, 32), label=(100, 322))],
          "darts": [{"x": 100, "y": 260, "dx": 1, "dy": -0.62, "length": 600, "show_dart": False}]}
DA_AIM = {"bubbles": [("m", 108, 269), ("c", 170, 237), ("l", 233, 206), ("v", 295, 175), ("m", 353, 146),
                      ("m", 80, 120), ("c", 200, 90), ("v", 300, 60), ("l", 110, 330), ("c", 300, 290), ("l", 60, 200)],
          "dim": True, "pocket": {"kind": "dart"},
          "darts": [{"x": 45, "y": 300, "dx": 2, "dy": -1, "to_bounce": True, "fly": False, "show_dart": False}]}

EX_GOLD = {"bubbles": [("m", 150, 180), ("m", 192, 172), ("m", 170, 218), ("G", 213, 212),
                       ("l", 300, 100), ("c", 80, 290), ("v", 320, 280), ("c", 300, 210), ("v", 70, 90)],
           "loops": [{"close": "cross", "cps": [(117, 172), (137, 148), (169, 141), (201, 139), (225, 159), (240, 188),
                                                (246, 219), (227, 244), (195, 249), (162, 252), (138, 232), (123, 203)],
                      "label": (182, 120)}],
           "pills": [(298, 158, "+3", "coin")]}


def _draw_key(pic):
    pic.dim()
    pic.panel(58, 62, 284, 236)
    pic.add(_text(200, 100, "Run over", 24, fill=NAVY))
    pic.add(_text(200, 124, "Too many bubbles", 14, fill="#33508F", weight=700))
    pic.add(_text(200, 172, "4,210", 38, fill=NAVY))
    pic.add('<rect x="88" y="206" width="224" height="58" rx="29" fill="#1E7C1E"/>')
    pic.add('<rect x="88" y="200" width="224" height="58" rx="29" fill="#66DB45"/>')
    pic.image("key", 124, 229, 44)
    pic.add(_text(214, 226, "Continue", 19, fill="#0C380F"))
    pic.add(_text(214, 245, "Keep your score. Uses 1 Key of 2.", 10.5, fill="#0C380F", weight=700))


def _draw_stars(pic):
    pic.dim()
    pic.panel(48, 52, 304, 256)
    pic.add(_text(200, 90, "Level 1", 24, fill=NAVY))
    pic.add('<rect x="146" y="104" width="108" height="28" rx="14" fill="#D9EBFF"/>')
    pic.bubble("m", 166, 118, scale=0.55)
    pic.add(_text(214, 124, "Pop 8", 14, fill=NAVY))
    for x, y, size, label in ((112, 196, 64, "Goal met"), (200, 186, 80, "5,000"), (288, 196, 64, "5,880")):
        pic.image("star", x, y, size)
        pic.add(_text(x, 262, label, 15, fill=NAVY))
    pic.add(_text(200, 288, "points for the second and third", 12, fill="#33508F", weight=700))


KEY_BG = [b for b in W_FULL if b[2] <= 335]
EX_KEY = {"bubbles": KEY_BG, "draw": _draw_key}
EX_STARS = {"bubbles": CL_TOGETHER, "draw": _draw_stars}

MO_JOURNEY = {"bubbles": [("m", 120, 150), ("m", 162, 144), ("m", 140, 190), ("l", 300, 120), ("l", 330, 160),
                          ("c", 250, 230), ("v", 80, 280), ("m", 300, 300), ("c", 180, 310), ("v", 60, 100),
                          ("l", 210, 100)],
              "hud": {"score": 1240, "goal": "m", "have": 5, "need": LEVEL1["goal_n"], "seconds": 52,
                      "of": LEVEL1["duration"]}}
MO_SURVIVAL = {"bubbles": [("c", 186, 302), ("l", 39, 155), ("v", 359, 249), ("m", 331, 194), ("c", 38, 306),
                           ("c", 73, 244), ("m", 241, 199), ("m", 359, 129), ("l", 236, 114), ("c", 330, 293),
                           ("m", 137, 272), ("l", 106, 124), ("l", 100, 193), ("v", 187, 110), ("l", 52, 95),
                           ("c", 303, 134), ("m", 172, 192), ("v", 289, 319), ("c", 191, 243), ("m", 241, 268),
                           ("v", 33, 205), ("v", 106, 317)],
               "urchins": [(285, 245), (140, 152)], "hud": "survival"}


# --- The tricks: what each caption claims -------------------------------------------------------
def _t_cl_spot(scene, res, cap):
    groups = _touching_groups(scene["bubbles"])
    a, b = groups[0], groups[1]
    assert len(a) == len(b) == 3 and all(scene["bubbles"][i][0] == "m" for i in a + b)
    gap = min(math.hypot(scene["bubbles"][i][1] - scene["bubbles"][j][1], scene["bubbles"][i][2] - scene["bubbles"][j][2])
              for i in a for j in b)
    assert gap <= COHESION_RANGE * 2 * BUBBLE_R, gap
    _says(cap, "two groups of three mint", "four bubble widths")


def _t_cl_now(scene, res, cap):
    r1, r2 = _result(res, 0), _result(res, 1)
    assert r1["kind"] == r2["kind"] == "pop" and len(r1["pops"]) == len(r2["pops"]) == 3
    assert r1["score"] == r2["score"] == 90 and r1["earn"] is None and r2["earn"] is None
    _says(cap, "10 × 3 × 3 = 90", "180")


def _t_cl_wait(scene, res, cap):
    r = _result(res)
    assert r["kind"] == "pop" and r["pops"] == _idx(scene, "m") and len(r["pops"]) == 6
    assert r["score"] == 360 and 360 == 2 * (loop_score(3) + loop_score(3)) and r["earn"] == "B"
    _says(cap, "360", "twice", "Bomb")


def _t_ur_warn(scene, res, cap):
    lr = _loop(res)
    assert lr["close"] == "open" and lr["would_close"] and lr["warn"]
    _says(cap, "turns red", "won't close")


def _t_ur_dent(scene, res, cap):
    lr, r = _loop(res), _result(res)
    (ux, uy), = scene["urchins"]
    assert not point_in_polygon(ux, uy, lr["ring"])
    assert r["kind"] == "pop" and r["pops"] == _idx(scene, "c")[:5] and r["score"] == 250
    _says(cap, "all five pop")


def _t_ur_cross(scene, res, cap):
    lr, r = _loop(res), _result(res)
    assert lr["close"] == "cross" and r["kind"] == "urchin"
    _says(cap, "crosses itself", "the run is over")


def _t_bo_reach(scene, res, cap):
    bomb = _idx(scene, "B")[0]
    reach = _in_reach(scene, bomb)
    _, x, y = scene["bubbles"][bomb]
    spared = [i for i, (k, bx, by) in enumerate(scene["bubbles"]) if i != bomb and spared_by_blast(k)
              and math.hypot(bx - x, by - y) <= BLAST_R]
    assert len(reach) == 10 and sorted(scene["bubbles"][i][0] for i in spared) == ["D", "G"]
    assert BOMB_BLAST > 0.5
    _says(cap, "more than half the lagoon", "spares Gold and other powers", "ten bubbles")


def _t_bo_loop(scene, res, cap):
    r = _result(res)
    bomb = _idx(scene, "B")[0]
    assert r["kind"] == "pop" and r["pops"] == [bomb] and r["extra"] == _in_reach(scene, bomb)
    assert r["score"] == 1210 == loop_score(11)
    kept = [scene["bubbles"][i][0] for i in res["alive"] if scene["bubbles"][i][0] in ("G", "D")]
    assert sorted(kept) == ["D", "G"]
    _says(cap, "10 × 11 × 11 = 1,210", "one more bubble", "Gold and the Dart stay")


def _t_co_with(scene, res, cap):
    r = _result(res)
    lav = _idx(scene, "v")
    assert r["kind"] == "pop" and r["colour_target"] == "lavender" and len(lav) == 7
    assert sorted(set(r["pops"]) | set(r["extra"])) == sorted(_idx(scene, "C") + lav)
    _says(cap, "all seven lavender")


def _t_co_alone(scene, res, cap):
    r = _result(res)
    counts = {c: len(_idx(scene, k)) for k, c in PLAIN.items()}
    top = max(counts.values())
    assert r["pops"] == _idx(scene, "C") and r["colour_target"] == "lemon" == [c for c in counts if counts[c] == top][0]
    assert list(counts.values()).count(top) == 1 and top == 6 and r["extra"] == _idx(scene, "l")
    assert all(len(g) == 1 for g in _touching_groups(scene["bubbles"]) if scene["bubbles"][g[0]][0] == "l")
    _says(cap, "the most bubbles", "six lemons")


def _t_co_pocket(scene, res, cap):
    sky = _idx(scene, "s")
    assert sorted(res["lit"]) == sky and len(sky) == 6
    assert all(len(g) == 1 for g in _touching_groups(scene["bubbles"]) if scene["bubbles"][g[0]][0] == "s")
    _says(cap, "tap or circle one bubble", "singles")


def _t_da_earn(scene, res, cap):
    r = _result(res)
    assert r["kind"] == "pop" and r["plain"] == 4 and r["span"] >= EARN_DART_SPAN and r["earn"] == "D"
    assert EARN_DART_MIN == 3 <= r["plain"] < EARN_COLOUR_MIN == 8 and EARN_DART_SPAN == 0.65
    _says(cap, "at least three", "two thirds of the lagoon", "eight or more")


def _t_da_fly(scene, res, cap):
    r = _result(res)
    flight = res["darts"][0]
    assert r["pops"] == _idx(scene, "D") and path_length(flight["path"]) <= DART_SPEED * DART_SECONDS
    assert len(flight["hits"]) == 5 and all(has_colour(scene["bubbles"][i][0]) for i in flight["hits"])
    near = lambda x, y, rr: min(dist_to_segment(x, y, *a, *b) for a, b in zip(flight["path"], flight["path"][1:])) <= rr + DART_RADIUS
    (ux, uy), = scene["urchins"]
    gold = scene["bubbles"][_idx(scene, "G")[0]]
    assert near(ux, uy, URCHIN_R) and near(gold[1], gold[2], BUBBLE_R) and _idx(scene, "G")[0] in res["alive"]
    assert (flight["spec"]["x"], flight["spec"]["y"]) == scene["bubbles"][_idx(scene, "D")[0]][1:]
    _says(cap, "random direction", "three seconds", "over urchins, Gold")


def _t_da_aim(scene, res, cap):
    flight = res["darts"][0]
    first = dart_flight(flight["spec"]["x"], flight["spec"]["y"], flight["spec"]["dx"], flight["spec"]["dy"], 5000,
                        dart_bounds(scene))[:2]
    assert [tuple(map(lambda v: round(v, 6), p)) for p in flight["path"]] == [tuple(map(lambda v: round(v, 6), p)) for p in first]
    assert len(flight["hits"]) == 5 and math.hypot(flight["spec"]["dx"], flight["spec"]["dy"]) * 24 >= DART_AIM_MIN
    _says(cap, "swipe the way it should fly", "row of bubbles")


def _t_ex_gold(scene, res, cap):
    r = _result(res)
    assert r["kind"] == "pop" and sorted(r["pops"]) == sorted(_idx(scene, "m") + _idx(scene, "G"))
    assert r["size"] == 3 and r["score"] == 90 and r["coins"] == GOLD_COINS == 3
    _says(cap, "3 coins", "score 90", "never spoils a loop")


def _t_ex_key(scene, res, cap):
    assert KEY_CONTINUES_MAX == 2
    _says(cap, "score kept", "twice")


def _t_ex_stars(scene, res, cap):
    _says(cap, "%d %s" % (LEVEL1["goal_n"], LEVEL1["goal_colour"]), format(LEVEL1["s2"], ","), format(LEVEL1["s3"], ","))


def _t_mo_journey(scene, res, cap):
    hud = scene["hud"]
    assert hud["need"] == LEVEL1["goal_n"] and hud["of"] == LEVEL1["duration"] and LEVELS_PER_POND == 10
    _says(cap, "ponds of ten", "timer", "costs a heart")


def _t_mo_survival(scene, res, cap):
    assert res["count"] < SURVIVAL_LIMIT and len(scene["urchins"]) == 2
    _says(cap, "no timer", "30 crowd the lagoon for three seconds", "Ranks")


TRICKS = [
    dict(id="clusters", heading="Wait for clusters",
         intro="A loop scores 10 × its size × its size, so one big loop beats two small ones. Patience "
               "pays, as long as the counter isn't close to 30.",
         steps=[
             dict(scene=CL_SPOT, test=_t_cl_spot, title="Two groups, one colour",
                  caption="Here are two groups of three mint bubbles. Bubbles of one colour pull towards each other "
                          "when they're within about four bubble widths, so these two are drifting together.",
                  alt="Two groups of three mint bubbles a little apart, with dotted arrows pointing towards each other."),
             dict(scene=CL_NOW, test=_t_cl_now, title="Loop them now...",
                  caption="Loop them now and each loop scores 10 × 3 × 3 = 90, so 180 for the pair.",
                  alt="Two small loops, one round each group of three mint bubbles, each marked plus 90."),
             dict(scene=CL_WAIT, test=_t_cl_wait, title="...or wait",
                  caption="Wait a few seconds and they meet. One loop of all six scores 360, twice as much as the "
                          "two small loops, and earns a Bomb too.",
                  alt="The six mint bubbles together inside one loop, bursting for plus 360, with a Bomb appearing."),
         ]),
    dict(id="urchins", heading="Steer around the urchin",
         intro="Urchins drift in once a run gets going. No power pops them, so the only way past is around.",
         steps=[
             dict(scene=UR_WARN, test=_t_ur_warn, title="Too close to go round",
                  caption="This urchin sits right against the coral group. Draw round both and the game warns you: "
                          "the closing line turns red, and lifting there won't close the loop.",
                  alt="A line drawn round five coral bubbles and an urchin, with a red dashed closing line."),
             dict(scene=UR_DENT, test=_t_ur_dent, title="Bend the line between",
                  caption="Bend the line between them instead, leaving room for the spikes. Only coral is inside, "
                          "so all five pop.",
                  alt="A loop that curves in between the coral bubbles and the urchin. The five coral bubbles burst."),
             dict(scene=UR_CROSS, test=_t_ur_cross, title="Never cross round it",
                  caption="Lifting is safe, but a line that crosses itself closes on the spot, whatever is inside. "
                          "If an urchin is in that loop, the run is over.",
                  alt="A red loop that crosses itself with the urchin inside, and the word Urchin!"),
         ]),
    dict(id="bomb", heading="The Bomb",
         intro="Bombs float in by themselves now and then, and big loops leave them behind. Use one when it has "
               "a crowd around it.",
         steps=[
             dict(scene=BO_REACH, test=_t_bo_reach, title="Its reach",
                  caption="A Bomb's blast fills the dashed circle, more than half the lagoon across. It pops every "
                          "plain bubble inside, any colour, but spares Gold and other powers. Here that's ten bubbles.",
                  alt="A Bomb in the middle of a dashed yellow circle holding ten bubbles, a Gold coin and a Dart."),
             dict(scene=BO_LOOP, test=_t_bo_loop, title="Loop it on its own",
                  caption="Loop the Bomb by itself and all ten go at once: 10 × 11 × 11 = 1,210 points, "
                          "because the Bomb counts as one more bubble. Gold and the Dart stay for later.",
                  alt="A small loop round the Bomb. The ten bubbles in its circle burst for plus 1,210; the Gold coin "
                      "and the Dart are still there."),
         ]),
    dict(id="colour", heading="The Colour power",
         intro="A loop of eight or more leaves a Colour bubble, unless one is already on the water. It has no "
               "colour of its own: it takes the colour you loop it with.",
         steps=[
             dict(scene=CO_WITH, test=_t_co_with, title="Loop it with a colour",
                  caption="Loop the Colour bubble together with bubbles of one colour. Every bubble of that colour on "
                          "the lagoon pops, near or far: here all seven lavender.",
                  alt="A loop round the Colour bubble and two lavender bubbles. All seven lavender bubbles on the "
                      "lagoon burst."),
             dict(scene=CO_ALONE, test=_t_co_alone, title="Or loop it alone",
                  caption="Looped on its own, it picks the colour with the most bubbles on the lagoon. That's six "
                          "lemons here, scattered too widely to loop.",
                  alt="A small loop round the Colour bubble alone. The six lemon bubbles, spread all over, burst."),
             dict(scene=CO_POCKET, test=_t_co_pocket, title="From your pocket",
                  caption="From your pocket it's simpler still: pick Colour, then tap or circle one bubble and every "
                          "bubble of its colour pops. Save it for a colour spread out in singles.",
                  alt="The lagoon dimmed with a white pill saying Circle a bubble. A finger touches one sky bubble "
                      "and all six sky bubbles light up."),
         ]),
    dict(id="dart", heading="The Dart",
         intro="The Dart pops in a line, not a circle, so it's best along a row of bubbles.",
         steps=[
             dict(scene=DA_EARN, test=_t_da_earn, title="A long loop earns one",
                  caption="A Dart doesn't need a crowd. A loop of at least three bubbles that reach across two thirds "
                          "of the lagoon's width earns one, unless it holds eight or more: that's a Colour bubble.",
                  alt="A long loop round four lemon bubbles spread across the lagoon. They burst and a Dart appears."),
             dict(scene=DA_FLY, test=_t_da_fly, title="Loop it and it flies",
                  caption="Loop a Dart and it flies off in a random direction for three seconds, bouncing off the "
                          "edges and popping every plain bubble it touches. It flies over urchins, Gold and other "
                          "powers.",
                  alt="A Dart's bright trail bouncing off the right edge and the top, bursting five bubbles and "
                      "passing over an urchin and a Gold coin."),
             dict(scene=DA_AIM, test=_t_da_aim, title="Aim it from your pocket",
                  caption="From your pocket you choose the line: put your finger where it should start and swipe the "
                          "way it should fly. The dotted line runs to its first bounce, so line it up with a row of "
                          "bubbles.",
                  alt="The lagoon dimmed with a white pill saying Swipe to aim, and a dotted line from the finger "
                      "through a row of five bubbles to the right edge."),
         ]),
    dict(id="extras", heading="Gold, Keys and Stars",
         intro="Three more things you'll meet in a game of Loopo.",
         steps=[
             dict(scene=EX_GOLD, test=_t_ex_gold, title="Gold",
                  caption="Gold has no colour, so it never spoils a loop: catch it with any group, or on its own, for "
                          "3 coins. It doesn't add to the loop's size, so these three mint still score 90.",
                  alt="A loop round three mint bubbles and a Gold coin bubble. They burst for plus 90 and plus 3 coins."),
             dict(scene=EX_KEY, test=_t_ex_key, title="Keys",
                  caption="When a Survival run ends, a Key carries it on with your score kept. The lagoon clears to a "
                          "fresh start and soon speeds back up. You can continue a run twice.",
                  alt="The Run over panel with a score of 4,210 and a green Continue button with a key: Keep your "
                      "score."),
             dict(scene=EX_STARS, test=_t_ex_stars, title="Stars",
                  caption="Every Journey level gives up to three stars: one for meeting its goal, the others for your "
                          "score. Level 1 asks you to pop 8 mint; 5,000 points earns the second star and 5,880 the third.",
                  alt="Level 1's result: three gold stars, labelled goal met, 5,000 and 5,880."),
         ]),
    dict(id="modes", heading="Journey and Survival",
         intro="Loopo has two ways to play: a map of levels, and one long run for the week's Ranks board.",
         steps=[
             dict(scene=MO_JOURNEY, test=_t_mo_journey, title="Journey",
                  caption="Journey levels sit on a map in ponds of ten. Each shows its goal at the top and runs on a "
                          "timer, and meeting the goal early doesn't end it, so keep looping for stars. A failed level "
                          "costs a heart.",
                  alt="A level in play: the score, a goal chip reading mint 5 of 8, and a timer ring at 52."),
             dict(scene=MO_SURVIVAL, test=_t_mo_survival, title="Survival",
                  caption="Survival has no timer and no hearts. Bubbles come faster and urchins join in until 30 crowd "
                          "the lagoon for three seconds. Your best score of the week goes on the Ranks board.",
                  alt="A Survival run: the counter at 22 of 30, a busy lagoon and two urchins."),
         ]),
]


def guide(asset_url):
    """The guide dict (see guides/__init__.py). asset_url("loopo/urchin") gives the URL of
    images/loopo/urchin.png on the built site."""
    def steps(items):
        return [{"title": s["title"], "caption": s["caption"], "svg": render(s["scene"], asset_url)[0],
                 "alt": s["alt"]} for s in items]

    sections = [{
        "id": "walkthrough",
        "heading": "Play a run with us",
        "intro": "Loopo never sits still, so instead of one puzzle here's one Survival run, ten moments from the "
                 "first look at the lagoon to the end. Each picture shows the line your finger draws.",
        "steps": steps(WALKTHROUGH),
    }]
    for t in TRICKS:
        sections.append({"id": t["id"], "heading": t["heading"], "intro": t["intro"], "steps": steps(t["steps"])})
    return {
        "title": "Loopo, step by step",
        "lede": "Draw a loop round one colour and the bubbles pop. Here's a Survival run played moment by moment, "
                "with the thinking behind each loop, then the tricks: waiting for clusters, steering round urchins "
                "and when each power pays off.",
        "sections": sections,
    }


# --- check() ----------------------------------------------------------------------------------
_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_GAME_SRC = os.path.join(os.path.dirname(_REPO), "loopo", "src")
_BRITISH = ("color", "center", "favorite", "gray", "realize", "organize", "neighbor", "behavior")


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
    """Every picture: things sit on the water without overlapping, lines never cut a bubble
    or an urchin, and each closed loop's inside is exactly what the rules say it holds."""
    h, top = scene_height(scene), play_top(scene)
    b = scene["bubbles"]
    for k, x, y in b:
        assert k in ART and _inside_lagoon(x, y, BUBBLE_R, h, top), (k, x, y)
    for i in range(len(b)):
        for j in range(i + 1, len(b)):
            assert math.hypot(b[i][1] - b[j][1], b[i][2] - b[j][2]) >= 2 * BUBBLE_R + 2, (b[i], b[j])
    urchins = scene.get("urchins", ())
    for ux, uy in urchins:
        assert _inside_lagoon(ux, uy, URCHIN_R * URCHIN_SPAN / 2, h, top)
        for k, x, y in b:
            assert math.hypot(ux - x, uy - y) >= BUBBLE_R + 1.3 * URCHIN_R, ((ux, uy), (k, x, y))
    alive = set(range(len(b)))
    for lr in res["loops"]:
        path = lr["path"]
        for x, y in path:
            assert _inside_lagoon(x, y, 4, h, top), (x, y)
        drawn = list(path)
        segs = [(path[i], path[i + 1]) for i in range(len(path) - 1)]
        if lr["close"] == "lift" or (lr["close"] == "open" and lr.get("would_close")):
            segs.append((path[-1], path[0]))
        for i in alive:
            _, x, y = b[i]
            d = min(dist_to_segment(x, y, *p, *q) for p, q in segs)
            assert d >= BUBBLE_R + 3, "the line touches bubble %d %r (%.1f)" % (i, b[i], d)
        for ux, uy in urchins:
            d = min(dist_to_segment(ux, uy, *p, *q) for p, q in segs)
            assert d >= URCHIN_SPAN / 2 * URCHIN_R + 2, "the line touches an urchin (%.1f)" % d
        if lr["close"] == "cross":
            assert lr["closed_at"] >= len(drawn) - 12, "the loop should close at the end of the line"
        ring = lr.get("ring")
        r = lr.get("result")
        if ring is None or r is None:
            continue
        inside = {i for i in alive if point_in_polygon(b[i][1], b[i][2], ring)}
        colours = {PLAIN[b[i][0]] for i in inside if has_colour(b[i][0])}
        urchin_in = any(point_in_polygon(ux, uy, ring) for ux, uy in urchins)
        if r["kind"] == "pop":
            # caught bubbles are inside, the rest outside; one colour; no urchin
            assert inside == set(r["pops"]), (inside, r["pops"])
            assert not urchin_in and len(colours) == (1 if r["plain"] else 0)
            alive -= set(r["pops"]) | set(r["extra"])
        elif r["kind"] == "mixed":
            assert len(colours) == 2 and not urchin_in
        elif r["kind"] == "urchin":
            assert urchin_in
    if scene.get("pocket"):
        text = PLACE_PILL[scene["pocket"]["kind"]]
        pw, py = len(text) * 15 * 0.55 + 24, _pill_y(scene)
        for k, x, y in b:
            assert abs(x - VIEW_W / 2) >= pw / 2 + BUBBLE_R or abs(y - py) >= 15 + BUBBLE_R, ("under the pill", x, y)
            assert abs(x - VIEW_W / 2) >= 50 + BUBBLE_R or abs(y - (h - FY - 29)) >= 15 + BUBBLE_R, ("under Cancel", x, y)
    count = res["count"] + sum(1 for lr in res["loops"] if (lr.get("result") or {}).get("earn"))
    if scene.get("hud") == "survival":
        assert res.get("hud_count", count) == count


def _source_number(text, name):
    m = re.search(r"\b%s\s*[:=]\s*([0-9][0-9_.]*)" % re.escape(name), text)
    assert m, "%s not found in the Loopo source" % name
    return float(m.group(1).replace("_", ""))


def _check_source():
    """When the Loopo repo sits beside this one, its numbers must still be the ones above."""
    path = os.path.join(_GAME_SRC, "engine", "constants.ts")
    if not os.path.isfile(path):
        return
    with open(path, encoding="utf-8") as f:
        text = f.read()
    expect = {
        "FIELD_WIDTH": FIELD_WIDTH, "BUBBLE_RADIUS": BUBBLE_R, "URCHIN_RADIUS": URCHIN_R,
        "START_BUBBLES": START_BUBBLES, "COLOURS_START": COLOURS_START, "SCORE_BASE": SCORE_BASE,
        "PERFECT_RATIO": PERFECT_RATIO, "PERFECT_MULT": PERFECT_MULT, "PERFECT_MIN_SUM": PERFECT_MIN_SUM,
        "HULL_POINTS_PER_BUBBLE": HULL_POINTS, "nearLine": NEAR_LINE, "deepInside": DEEP_INSIDE,
        "minLoopAreas": MIN_LOOP_AREAS, "closeGapMin": CLOSE_GAP_MIN, "closeGapShare": CLOSE_GAP_SHARE,
        "closeGapMax": CLOSE_GAP_MAX, "STROKE_MIN_POINT_DIST": STROKE_MIN_POINT_DIST,
        "cohesionRange": COHESION_RANGE, "ladderSweet": LADDER[0], "ladderBig": LADDER[1],
        "ladderHuge": LADDER[2], "ladderMassive": LADDER[3], "bombBlast": BOMB_BLAST,
        "earnColourMin": EARN_COLOUR_MIN, "earnDartSpan": EARN_DART_SPAN, "earnDartMin": EARN_DART_MIN,
        "earnBombMin": EARN_BOMB_MIN, "dartSeconds": DART_SECONDS, "dartSpeed": DART_SPEED,
        "dartRadius": DART_RADIUS, "DART_AIM_MIN": DART_AIM_MIN, "usesPerRun": USES_PER_RUN,
        "GOLD_COINS": GOLD_COINS, "limit": SURVIVAL_LIMIT, "limitGrace": LIMIT_GRACE, "warn": LIMIT_WARN,
        "KEY_CONTINUES_MAX": KEY_CONTINUES_MAX, "MAX_HEARTS": MAX_HEARTS,
        "HEART_REGEN_MINUTES": HEART_REGEN_MINUTES,
    }
    for name, value in expect.items():
        got = _source_number(text, name)
        assert abs(got - value) < 1e-9, "Loopo's %s is now %s, the guide says %s" % (name, got, value)
    assert re.search(r"COLOUR_ORDER[^=]*=\s*\['coral', 'mint', 'lemon', 'lavender', 'sky'\]", text)
    assert re.search(r"ONE_AT_A_TIME[^=]*=\s*\['bomb', 'prism', 'dart'\]", text)
    with open(os.path.join(_GAME_SRC, "content", "levels.json"), encoding="utf-8") as f:
        level = json.load(f)[0]
    assert level["duration"] == LEVEL1["duration"] and level["stars"] == {"s2": LEVEL1["s2"], "s3": LEVEL1["s3"]}
    assert level["goals"] == [{"type": "popColour", "colour": LEVEL1["goal_colour"], "n": LEVEL1["goal_n"]}]
    with open(os.path.join(_GAME_SRC, "content", "ponds.ts"), encoding="utf-8") as f:
        assert _source_number(f.read(), "LEVELS_PER_POND") == LEVELS_PER_POND
    with open(os.path.join(_GAME_SRC, "theme", "lagoon.ts"), encoding="utf-8") as f:
        lagoon = f.read()
    assert _source_number(lagoon, "urchinPictureSpan") == URCHIN_SPAN
    with open(os.path.join(_GAME_SRC, "content", "strings.ts"), encoding="utf-8") as f:
        strings = f.read()
    for words in ("Tap where to blast", "Circle a bubble", "Swipe to aim", "One colour only", "Run over",
                  "Too many bubbles", "Keep your score. Uses 1 Key of", "Continue", "Urchin!", "Cancel"):
        assert words in strings, words


def check():
    """Raise AssertionError if any picture or caption teaches something false."""
    _check_source()
    assert BLAST_R == 117 and MIN_LOOP_AREA > 0
    assert earn_for(6, 0.3) == "B" and earn_for(8, 0.3) == "C" and earn_for(3, 0.7) == "D" and earn_for(5, 0.3) is None
    assert earn_given("C", {"C"}) == "D" and earn_given("B", {"B"}) is None
    g = guide(lambda key: "asset:" + key)
    assert g["title"] and g["lede"]
    ids = [s["id"] for s in g["sections"]]
    assert len(ids) == len(set(ids)) and all(re.fullmatch(r"[a-z0-9-]+", i) for i in ids)
    assert ids[0] == "walkthrough" and 8 <= len(g["sections"][0]["steps"]) <= 10
    for sec in g["sections"]:
        assert sec["heading"] and sec["steps"]
        for step in sec["steps"]:
            _check_svg(step["svg"])
    all_steps = [("walkthrough", s) for s in WALKTHROUGH] + [(t["id"], s) for t in TRICKS for s in t["steps"]]
    for sec_id, step in all_steps:
        _check_caption(step)
        svg, res = render(step["scene"], lambda key: "asset:" + key)
        _check_scene(step["scene"], res)
        try:
            step["test"](step["scene"], res, step["caption"])
        except AssertionError as e:
            raise AssertionError("%s / %s: %s" % (sec_id, step["title"], e)) from e
    for t in TRICKS:
        assert 2 <= len(t["steps"]) <= 4
    # the walk-through is one run: it starts at the start and ends at the limit
    assert len(WALKTHROUGH[0]["scene"]["bubbles"]) == START_BUBBLES
    assert play(WALKTHROUGH[-1]["scene"])["count"] == SURVIVAL_LIMIT

