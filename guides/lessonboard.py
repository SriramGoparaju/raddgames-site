"""Draw an Inkbloom lesson board (guides/lesson.py's dict, the app's LessonBoard) as one SVG.

The look follows the app's own lesson board (apps/mobile/src/features/howto/LessonBoard.tsx,
"Morning Paper" palette): cream paper, hairline grid, sage for the player's answers, clay for
mistakes, gold suns and indigo moons, dashed sage cages, Pipes' six pair colours and glyphs.
Everything is drawn with plain shapes: no ids, no <defs>, so many pictures can share a page.
"""

import html
import math

# The app's light palette (packages/ui/src/palettes.json)
SURFACE = "#F6F3EC"
RAISED = "#FDFBF6"
SUNKEN = "#EAE6DC"
RECESS = "#EFEBE2"
COVERED = "#D6CFC0"
INK = "#26241F"
MUTED = "#6E6A60"
LINE = "#DDD8CC"
SAGE = "#7C9873"
SAGE_DEEP = "#5E7A56"
SAGE_TEXT = "#597452"
INDIGO = "#6B7A99"
CLAY = "#B4655A"
CLAY_TEXT = "#A25B51"
GOLD = "#C9A24B"
GOLD_TEXT = "#866C32"
TEAL = "#6E938E"
PLUM = "#96788F"

MIST = "#C2CEBC"   # website-only: a pale sage for pieces placed in an earlier step
FILL = {"ink": INK, "sage": SAGE, "clay": CLAY, "gold": GOLD, "indigo": INDIGO, "mist": MIST}
TONE = {"ink": INK, "muted": MUTED, "sage": SAGE_TEXT, "clay": CLAY_TEXT, "gold": GOLD_TEXT, "indigo": INDIGO}
WASH = {  # a touch stronger than the app's, so a highlight still reads in a small picture
    "selection": (SAGE, 0.30),
    "drop": (SAGE, 0.30),
    "echo": (SAGE, 0.14),
    "violation": (CLAY, 0.30),
}
PIPES = [SAGE, INDIGO, CLAY, GOLD, TEAL, PLUM]
PIPE_GLYPHS = ["●", "▲", "■", "◆", "★", "▼"]
FONT = "Figtree, system-ui, sans-serif"

C = 44          # one square
PAD = 14        # paper margin
SIGN_GAP = 16   # the gutter Futoshiki's signs sit in
CLUE_UNIT = 17  # per Nonogram clue number


def _f(n):
    return f"{n:.1f}".rstrip("0").rstrip(".")


def _text(x, y, s, size, fill=INK, weight=600, anchor="middle", extra=""):
    return (f'<text x="{_f(x)}" y="{_f(y)}" font-size="{_f(size)}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}" dominant-baseline="central"{extra}>{html.escape(str(s))}</text>')


def _sun(cx, cy, size):
    s = size / 20
    return (f'<g transform="translate({_f(cx - size / 2)} {_f(cy - size / 2)}) scale({_f(s)})" fill="{GOLD}" stroke="{GOLD}">'
            '<circle cx="10" cy="10" r="4.2" stroke="none"/>'
            '<path d="M10 1.5v2.5M10 16v2.5M1.5 10H4M16 10h2.5M4 4l1.8 1.8M14.2 14.2 16 16M4 16l1.8-1.8M14.2 5.8 16 4" '
            'stroke-width="1.7" stroke-linecap="round" fill="none"/></g>')


def _moon(cx, cy, size):
    s = size / 20
    return (f'<g transform="translate({_f(cx - size / 2)} {_f(cy - size / 2)}) scale({_f(s)})">'
            f'<path d="M8.72 2.92A7.2 7.2 0 1 0 17.08 11.28A6 6 0 0 1 8.72 2.92Z" fill="{INDIGO}"/></g>')


def _flag(cx, cy, size):
    x0, y0 = cx - size * 0.18, cy - size * 0.36
    return (f'<path d="M{_f(x0)} {_f(y0 + size * 0.72)}V{_f(y0)}" stroke="{INK}" stroke-width="{_f(size * 0.07)}" stroke-linecap="round"/>'
            f'<path d="M{_f(x0)} {_f(y0)}L{_f(x0 + size * 0.48)} {_f(y0 + size * 0.17)}L{_f(x0)} {_f(y0 + size * 0.34)}Z" fill="{CLAY}"/>')


def _cross(cx, cy, size, color=MUTED):
    d = size / 2
    return (f'<path d="M{_f(cx - d)} {_f(cy - d)}L{_f(cx + d)} {_f(cy + d)}M{_f(cx + d)} {_f(cy - d)}L{_f(cx - d)} {_f(cy + d)}" '
            f'stroke="{color}" stroke-width="2.2" stroke-linecap="round"/>')


def _sign(cx, cy, opens, size, color):
    """A Futoshiki sign. Its open side faces the larger number: opens='left' is '>', 'right' is '<',
    'up' is 'v' (larger above), 'down' is '^' (larger below)."""
    h = size / 2
    w = h * 0.62
    if opens == "left":      # '>' : point on the right
        pts = [(cx - w, cy - h), (cx + w, cy), (cx - w, cy + h)]
    elif opens == "right":   # '<' : point on the left
        pts = [(cx + w, cy - h), (cx - w, cy), (cx + w, cy + h)]
    elif opens == "up":      # 'v' : point at the bottom
        pts = [(cx - h, cy - w), (cx, cy + w), (cx + h, cy - w)]
    else:                    # '^' : point at the top
        pts = [(cx - h, cy + w), (cx, cy - w), (cx + h, cy + w)]
    d = "M" + "L".join(f"{_f(x)} {_f(y)}" for x, y in pts)
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'


def _wrap_rows(widths, max_w, gap):
    """Lay items of these widths into rows no wider than max_w. Returns [(row, [indices])]."""
    rows, cur, w = [], [], 0
    for i, iw in enumerate(widths):
        need = iw if not cur else w + gap + iw
        if cur and need > max_w:
            rows.append(cur)
            cur, w = [i], iw
        else:
            cur.append(i)
            w = need
    if cur:
        rows.append(cur)
    return rows


def render(board, alt=""):
    rows, cols, cells = board["rows"], board["cols"], board["cells"]
    assert len(cells) == rows * cols, f"board has {len(cells)} cells, not {rows}x{cols}"
    gap = SIGN_GAP if board.get("signs") else 0
    pitch = C + gap
    row_clues, col_clues = board.get("rowClues"), board.get("colClues")
    gl = (max((len(c) for c in row_clues), default=0) * CLUE_UNIT + 10) if row_clues else 0
    gt = (max((len(c) for c in col_clues), default=0) * CLUE_UNIT + 8) if col_clues else 0
    grid_w = cols * C + (cols - 1) * gap
    grid_h = rows * C + (rows - 1) * gap
    bare_any = any(c.get("kind") == "bare" for c in cells)
    seamless = gap == 0 and not bare_any
    boxes = board.get("boxes")

    # what goes under the grid
    tray, chips, note = board.get("tray"), board.get("chips"), board.get("note")
    tray_unit = round(C * 0.4)
    tray_cards = []
    if tray:
        for p in tray:
            tray_cards.append((max(56, p["cols"] * tray_unit + 20), max(56, p["rows"] * tray_unit + 20)))
    chip_size = 14
    chip_ws = [len(ch["label"]) * chip_size * 0.6 + 26 for ch in (chips or [])]

    content_w = gl + grid_w
    under_w = max(content_w, 300)
    tray_rows = _wrap_rows([w for w, _ in tray_cards], under_w, 12) if tray else []
    chip_rows = _wrap_rows(chip_ws, under_w, 8) if chips else []
    tray_w = max((sum(tray_cards[i][0] for i in r) + 12 * (len(r) - 1) for r in tray_rows), default=0)
    chip_w = max((sum(chip_ws[i] for i in r) + 8 * (len(r) - 1) for r in chip_rows), default=0)
    note_w = len(note) * 13.5 * 0.56 + 16 if note else 0   # a note under a narrow board widens the picture
    inner_w = max(content_w, tray_w, chip_w, note_w)
    tray_h = sum(max(tray_cards[i][1] for i in r) for r in tray_rows) + 12 * max(0, len(tray_rows) - 1) if tray else 0
    chip_h = len(chip_rows) * 30 + 8 * max(0, len(chip_rows) - 1) if chips else 0

    ox = PAD + (inner_w - content_w) / 2 + gl     # grid origin
    oy = PAD + gt
    y_after = oy + grid_h
    extra_h = 0
    if tray:
        extra_h += 18 + tray_h
    if chips:
        extra_h += 18 + chip_h
    if note:
        extra_h += 30
    W = inner_w + 2 * PAD
    H = y_after + extra_h + PAD

    def x(i):
        return ox + (i % cols) * pitch

    def y(i):
        return oy + (i // cols) * pitch

    def centre(i):
        return x(i) + C / 2, y(i) + C / 2

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {_f(W)} {_f(H)}" role="img" aria-label="{html.escape(alt)}" '
           f'font-family="{FONT}">']
    if alt:
        out.append(f"<title>{html.escape(alt)}</title>")
    out.append(f'<rect width="{_f(W)}" height="{_f(H)}" rx="18" fill="{SURFACE}"/>')

    # squares
    for i, cell in enumerate(cells):
        kind = cell.get("kind")
        if kind == "bare":
            continue
        cx, cy = x(i), y(i)
        if kind == "block":
            bg = SUNKEN
        elif "fill" in cell:
            bg = FILL[cell["fill"]]
        elif kind == "clue":
            bg = RECESS
        elif kind == "covered":
            bg = COVERED
        else:
            bg = RAISED
        stroke = "" if seamless else f' stroke="{MUTED if kind == "covered" else LINE}" stroke-width="1"'
        out.append(f'<rect x="{_f(cx)}" y="{_f(cy)}" width="{C}" height="{C}" fill="{bg}"{stroke}/>')
        w = cell.get("wash")
        if w:
            col, a = WASH[w]
            if "fill" in cell:
                out.append(f'<rect x="{_f(cx + 2.5)}" y="{_f(cy + 2.5)}" width="{C - 5}" height="{C - 5}" fill="none" '
                           f'stroke="{CLAY if w == "violation" else SAGE_DEEP}" stroke-width="3"/>')
            else:
                out.append(f'<rect x="{_f(cx)}" y="{_f(cy)}" width="{C}" height="{C}" fill="{col}" fill-opacity="{a}"/>')
        if kind == "clue":
            out.append(f'<path d="M{_f(cx)} {_f(cy)}L{_f(cx + C)} {_f(cy + C)}" stroke="{LINE}" stroke-width="1.2"/>')
            if cell.get("across") is not None:
                out.append(_text(cx + C * 0.72, cy + C * 0.28, cell["across"], C * 0.28, INK, 700))
            if cell.get("down") is not None:
                out.append(_text(cx + C * 0.28, cy + C * 0.72, cell["down"], C * 0.28, INK, 700))

    # the grid's lines, for boards whose squares share hairlines
    if seamless:
        for r in range(1, rows):
            thick = boxes and r % boxes["rows"] == 0
            yy = oy + r * C
            out.append(f'<path d="M{_f(ox)} {_f(yy)}H{_f(ox + grid_w)}" stroke="{MUTED if thick else LINE}" stroke-width="{2 if thick else 1}"/>')
        for c in range(1, cols):
            thick = boxes and c % boxes["cols"] == 0
            xx = ox + c * C
            out.append(f'<path d="M{_f(xx)} {_f(oy)}V{_f(oy + grid_h)}" stroke="{MUTED if thick else LINE}" stroke-width="{2 if thick else 1}"/>')
        out.append(f'<rect x="{_f(ox)}" y="{_f(oy)}" width="{grid_w}" height="{grid_h}" fill="none" stroke="{MUTED}" '
                   f'stroke-width="{2 if boxes else 1.5}"/>')

    # website-only: a seam between neighbouring squares of different placed pieces ("piece" key)
    seams = []
    for i, cell in enumerate(cells):
        if "piece" not in cell:
            continue
        r, c = divmod(i, cols)
        if c < cols - 1 and "piece" in cells[i + 1] and cells[i + 1]["piece"] != cell["piece"]:
            seams.append(f"M{_f(x(i) + C)} {_f(y(i))}v{C}")
        if r < rows - 1 and "piece" in cells[i + cols] and cells[i + cols]["piece"] != cell["piece"]:
            seams.append(f"M{_f(x(i))} {_f(y(i) + C)}h{C}")
    if seams:
        out.append(f'<path d="{"".join(seams)}" stroke="{RAISED}" stroke-width="3.5"/>')

    # Word Search capsules and Pipes' pipes sit under the lettering
    strikes = board.get("strikes") or []
    for k, s in enumerate(strikes):
        (x1, y1), (x2, y2) = centre(s["from"]), centre(s["to"])
        a = 0.5 if k == len(strikes) - 1 else 0.32
        out.append(f'<path d="M{_f(x1)} {_f(y1)}L{_f(x2)} {_f(y2)}" stroke="{SAGE}" stroke-opacity="{a}" '
                   f'stroke-width="{_f(C * 0.74)}" stroke-linecap="round"/>')
    for p in board.get("paths") or []:
        pts = [centre(i) for i in p["cells"]]
        d = "M" + "L".join(f"{_f(a)} {_f(b)}" for a, b in pts)
        out.append(f'<path d="{d}" fill="none" stroke="{PIPES[p["pair"] % 6]}" stroke-width="{_f(C * 0.3)}" '
                   f'stroke-linecap="round" stroke-linejoin="round"/>')

    # cages
    first_of_cage = {}
    in_cage = {i for cage in board.get("cages") or [] for i in cage["cells"]}
    for cage in board.get("cages") or []:
        inset = 3.5
        members = set(cage["cells"])
        segs = []
        for i in cage["cells"]:
            r, c = divmod(i, cols)
            x0, y0 = x(i), y(i)
            up = r > 0 and (i - cols) in members
            dn = r < rows - 1 and (i + cols) in members
            lf = c > 0 and (i - 1) in members
            rt = c < cols - 1 and (i + 1) in members
            L = x0 + (0 if lf else inset)
            R = x0 + C - (0 if rt else inset)
            T = y0 + (0 if up else inset)
            B = y0 + C - (0 if dn else inset)
            if not up:
                segs.append(f"M{_f(L)} {_f(T)}H{_f(R)}")
            if not dn:
                segs.append(f"M{_f(L)} {_f(B)}H{_f(R)}")
            if not lf:
                segs.append(f"M{_f(L)} {_f(T)}V{_f(B)}")
            if not rt:
                segs.append(f"M{_f(R)} {_f(T)}V{_f(B)}")
        out.append(f'<path d="{"".join(segs)}" fill="none" stroke="{SAGE_DEEP}" stroke-width="1.3" stroke-dasharray="3.5 2.5"/>')
        first = min(cage["cells"])
        first_of_cage[first] = True
        out.append(_text(x(first) + 6, y(first) + 10, cage["sum"], 10.5, INK, 700, "start"))

    # what each square holds
    for i, cell in enumerate(cells):
        cx, cy = centre(i)
        kind = cell.get("kind")
        on_fill = cell.get("fill") in ("ink", "sage", "clay", "indigo")
        ghost = cell.get("ghost")   # website-only: a trial entry, drawn faint inside a dashed outline
        if ghost:
            out.append(f'<rect x="{_f(x(i) + 4)}" y="{_f(y(i) + 4)}" width="{C - 8}" height="{C - 8}" rx="6" fill="none" '
                       f'stroke="{MUTED}" stroke-width="1.4" stroke-dasharray="4 3"/><g opacity="0.5">')
        if cell.get("value") not in (None, "") and kind != "clue":
            v = str(cell["value"])
            size = C * (0.5 if len(v) == 1 else 0.42 if len(v) == 2 else 0.33)
            if kind == "bare":
                size = C * 0.5
            color = RAISED if on_fill else TONE.get(cell.get("tone", "ink"), INK)
            weight = 600 if cell.get("tone") == "muted" else 700
            out.append(_text(cx, cy + 1, v, size, color, weight))
        if cell.get("symbol") == "sun":
            out.append(_sun(cx, cy, C * 0.62))
        elif cell.get("symbol") == "moon":
            out.append(_moon(cx, cy, C * 0.62))
        if cell.get("pencil"):
            marks = str(cell["pencil"]).split()
            # under a cage's sum, or inside its dashed border, the marks drop so nothing touches
            top = y(i) + (21.5 if i in first_of_cage else 12 if i in in_cage else 8)
            fs = 10.5 if len(marks) <= 4 else 9
            step_x = (C - 8) / max(4, len(marks))
            for k, m in enumerate(marks):
                out.append(_text(x(i) + 4 + step_x * k + step_x / 2, top, m, fs, MUTED, 700))
        if cell.get("mark") == "cross":
            out.append(_cross(cx, cy, C * 0.34))
        elif cell.get("mark") == "flag":
            out.append(_flag(cx, cy, C * 0.8))
        if cell.get("marker") is not None:
            p = cell["marker"]
            out.append(f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="{_f(C * 0.35)}" fill="{PIPES[p % 6]}"/>')
            out.append(_text(cx, cy + 0.5, PIPE_GLYPHS[p % 6], C * 0.34, SURFACE, 700))
        if ghost:
            out.append("</g>")

    # Futoshiki's signs, in the gutters
    for s in board.get("signs") or []:
        (x1, y1), (x2, y2) = centre(s["a"]), centre(s["b"])
        horizontal = s["a"] // cols == s["b"] // cols
        a_first = s["a"] < s["b"]
        # the open side faces the larger square
        if horizontal:
            larger_left = s["aGreater"] == a_first
            opens = "left" if larger_left else "right"
        else:
            larger_up = s["aGreater"] == a_first
            opens = "up" if larger_up else "down"
        broken = cells[s["a"]].get("wash") == "violation" and cells[s["b"]].get("wash") == "violation"
        out.append(_sign((x1 + x2) / 2, (y1 + y2) / 2, opens, SIGN_GAP - 4, CLAY_TEXT if broken else INK))

    # Nonogram clues
    focus = {(f["axis"], f["index"]) for f in board.get("clueFocus") or []}
    if row_clues:
        for r, clue in enumerate(row_clues):
            on = ("row", r) in focus
            yy = oy + r * C + C / 2
            for k, n in enumerate(reversed(clue)):
                out.append(_text(ox - 10 - k * CLUE_UNIT - CLUE_UNIT / 2 + 4, yy, n, 14, SAGE_TEXT if on else INK, 800 if on else 600))
            if on:
                out.append(f'<rect x="{_f(ox - gl + 2)}" y="{_f(oy + r * C + 4)}" width="{_f(gl - 6)}" height="{C - 8}" rx="8" '
                           f'fill="{SAGE}" fill-opacity="0.16"/>')
    if col_clues:
        for c, clue in enumerate(col_clues):
            on = ("col", c) in focus
            xx = ox + c * C + C / 2
            for k, n in enumerate(reversed(clue)):
                out.append(_text(xx, oy - 10 - k * CLUE_UNIT, n, 14, SAGE_TEXT if on else INK, 800 if on else 600))
            if on:
                out.append(f'<rect x="{_f(ox + c * C + 4)}" y="{_f(oy - gt + 2)}" width="{C - 8}" height="{_f(gt - 4)}" rx="8" '
                           f'fill="{SAGE}" fill-opacity="0.16"/>')

    # website-only pointers: a curved arrow from one square to another
    for a in board.get("arrows") or []:
        (x1, y1), (x2, y2) = centre(a["from"]), centre(a["to"])
        dx, dy = x2 - x1, y2 - y1
        dist = math.hypot(dx, dy) or 1
        ux, uy = dx / dist, dy / dist
        near = dist <= C * 1.5              # neighbours: a short straight arrow, or it curls into a squiggle
        sx, sy = x1 + ux * C * (0.4 if near else 0.32), y1 + uy * C * (0.4 if near else 0.32)
        ex, ey = x2 - ux * C * (0.12 if near else 0.36), y2 - uy * C * (0.12 if near else 0.36)
        bend = 0 if near else min(26, dist * 0.18)
        mx, my = (sx + ex) / 2 - uy * bend, (sy + ey) / 2 + ux * bend
        out.append(f'<path d="M{_f(sx)} {_f(sy)}Q{_f(mx)} {_f(my)} {_f(ex)} {_f(ey)}" fill="none" stroke="{INDIGO}" '
                   f'stroke-width="2.4" stroke-linecap="round"/>')
        tx, ty = ex - mx, ey - my
        tl = math.hypot(tx, ty) or 1
        tx, ty = tx / tl, ty / tl
        hx1, hy1 = ex - tx * 9 - ty * 5.5, ey - ty * 9 + tx * 5.5
        hx2, hy2 = ex - tx * 9 + ty * 5.5, ey - ty * 9 - tx * 5.5
        out.append(f'<path d="M{_f(hx1)} {_f(hy1)}L{_f(ex)} {_f(ey)}L{_f(hx2)} {_f(hy2)}" fill="none" stroke="{INDIGO}" '
                   f'stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>')

    # under the grid: Block Puzzle's tray, Word Search's word list, a note
    yy = y_after
    if tray:
        yy += 18
        for r in tray_rows:
            rw = sum(tray_cards[i][0] for i in r) + 12 * (len(r) - 1)
            rh = max(tray_cards[i][1] for i in r)
            xx = PAD + (inner_w - rw) / 2
            for i in r:
                cw, ch = tray_cards[i]
                p = tray[i]
                op = ' opacity="0.3"' if p.get("placed") else ""
                out.append(f'<g{op}><rect x="{_f(xx)}" y="{_f(yy)}" width="{_f(cw)}" height="{_f(ch)}" rx="10" fill="{RAISED}" '
                           f'stroke="{LINE}"/>')
                px = xx + (cw - p["cols"] * tray_unit) / 2
                py = yy + (ch - p["rows"] * tray_unit) / 2
                for pr, pc in p["cells"]:
                    out.append(f'<rect x="{_f(px + pc * tray_unit + 1)}" y="{_f(py + pr * tray_unit + 1)}" '
                               f'width="{tray_unit - 2}" height="{tray_unit - 2}" rx="2" fill="{SAGE}"/>')
                out.append("</g>")
                xx += cw + 12
            yy += rh + 12
        yy -= 12
    if chips:
        yy += 18
        for r in chip_rows:
            rw = sum(chip_ws[i] for i in r) + 8 * (len(r) - 1)
            xx = PAD + (inner_w - rw) / 2
            for i in r:
                ch = chips[i]
                done = ch.get("done")
                struck = done and board.get("strikes") is not None   # Word Search's found words; elsewhere "done" is just sage
                out.append(f'<rect x="{_f(xx)}" y="{_f(yy)}" width="{_f(chip_ws[i])}" height="30" rx="15" fill="{RAISED}" '
                           f'stroke="{SAGE_DEEP if done else LINE}" stroke-width="1.2"/>')
                extra = ' text-decoration="line-through"' if struck else ""
                out.append(_text(xx + chip_ws[i] / 2, yy + 15.5, ch["label"], chip_size, SAGE_TEXT if done else INK, 600, extra=extra))
                if struck:  # SVG text-decoration is patchy in browsers: draw the strike as well
                    tw = len(ch["label"]) * chip_size * 0.6
                    out.append(f'<path d="M{_f(xx + chip_ws[i] / 2 - tw / 2)} {_f(yy + 15.5)}h{_f(tw)}" stroke="{SAGE_TEXT}" stroke-width="1.3"/>')
                xx += chip_ws[i] + 8
            yy += 38
        yy -= 8
    if note:
        out.append(_text(W / 2, yy + 20, note, 13.5, MUTED, 600))

    out.append("</svg>")
    return "".join(out)
