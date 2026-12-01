"""The eleven Inkbloom guides.

Each one is the app's own lesson (guides/lessons.json, exported from the Inkbloom repo with
tools/export_lessons.ts) told with website captions, followed by the tricks. Both live in
guides/inkbloom_tricks/<slug>.py; until a game has that file, its guide shows the app's
lesson with the app's captions and no tricks.
"""

import html
import importlib
import json
import os

from . import lessonboard

HERE = os.path.dirname(os.path.abspath(__file__))

# site slug -> key in lessons.json
LESSON_KEYS = {
    "nonogram": "nonogram", "sudoku": "sudoku", "word-search": "wordsearch", "cross-math": "crossmath",
    "block-puzzle": "blockpuzzle", "futoshiki": "futoshiki", "kakuro": "kakuro", "killer-sudoku": "killersudoku",
    "minesweeper": "minesweeper", "pipes": "pipes", "sun-and-moon": "sunmoon",
}

# Block Puzzle's lesson cut (apps/mobile/src/features/howto/lessons/blockpuzzle.ts: BLOCK_PIECES, BLOCK_ANCHORS),
# so the website can draw a seam between placed pieces.
_BLOCK_PIECES = [
    [(0, 0), (0, 1), (1, 0), (2, 0)],
    [(0, 0), (0, 1), (1, 0), (1, 1)],
    [(0, 0), (1, 0), (1, 1)],
    [(0, 3), (1, 0), (1, 1), (1, 2), (1, 3)],
]
_BLOCK_ANCHORS = [(0, 0), (0, 2), (1, 1), (2, 0)]


def _lessons():
    with open(os.path.join(HERE, "lessons.json"), encoding="utf-8") as f:
        return json.load(f)


def _module(slug):
    name = "guides.inkbloom_tricks." + slug.replace("-", "_")
    try:
        return importlib.import_module(name)
    except ModuleNotFoundError as err:
        if err.name == name:
            return None
        raise


def _plain(text):
    """The app's captions use em dashes; the website doesn't."""
    return text.replace(" — ", ": ").replace("—", ", ")


def _with_pieces(slug, board):
    """Only the app lesson's own boards: trick boards carry their own piece ids."""
    if slug != "block-puzzle":
        return board
    owner = {}
    for k, (cells, (ar, ac)) in enumerate(zip(_BLOCK_PIECES, _BLOCK_ANCHORS)):
        for r, c in cells:
            owner[(ar + r) * board["cols"] + ac + c] = k
    b = dict(board)
    b["cells"] = [dict(cell, piece=owner[i]) if cell.get("fill") and i in owner and "piece" not in cell else cell
                  for i, cell in enumerate(board["cells"])]
    return b


def _heading(text):
    """One style on every page: "Trick: the hidden single", lower case after the colon."""
    if text.startswith("Trick: ") and len(text) > 8 and not text[8:9].isupper():
        return "Trick: " + text[7].lower() + text[8:]
    return text


def _render_step(s, slug, lesson=False):
    alt = s.get("alt") or s.get("title") or s["caption"]
    board = _with_pieces(slug, s["board"]) if lesson else s["board"]
    out = {"caption": s["caption"], "svg": lessonboard.render(board, alt=alt), "alt": alt}
    if s.get("title"):
        out["title"] = s["title"]
    return out


def guide(game):
    """game: one entry of pages/inkbloom/games.json."""
    slug = game["slug"]
    name = html.unescape(game["name"])
    lesson = _lessons()[LESSON_KEYS[slug]]
    mod = _module(slug)
    walk = getattr(mod, "WALKTHROUGH", None) if mod else None
    steps = []
    for k, ls in enumerate(lesson["steps"]):
        web = walk["steps"][k] if walk else {}
        steps.append(_render_step({"board": ls["board"], "caption": web.get("caption") or _plain(ls["caption"]),
                                   "title": web.get("title"), "alt": web.get("alt")}, slug, lesson=True))
    sections = [{
        "id": "walkthrough",
        "heading": (walk or {}).get("heading", "Solve one with us"),
        "intro": (walk or {}).get("intro", f"This is the puzzle Inkbloom's own lesson uses for {name}. Follow it one picture at a time."),
        "steps": steps,
    }]
    for t in (getattr(mod, "TRICKS", None) or []) if mod else []:
        sections.append({"id": t["id"], "heading": _heading(t["heading"]), "intro": t.get("intro", ""),
                         "steps": [_render_step(s, slug) for s in t["steps"]]})
    return {
        "title": f"{name}, step by step",
        "lede": getattr(mod, "LEDE", None) or f"A {name} puzzle from Inkbloom, solved one move at a time, with the reason for every move. Then the tricks that crack the harder boards.",
        "sections": sections,
    }


def check():
    """Every game's own check(), and the walkthrough captions line up with the app's lesson."""
    lessons = _lessons()
    for slug, key in LESSON_KEYS.items():
        mod = _module(slug)
        if not mod:
            continue
        walk = getattr(mod, "WALKTHROUGH", None)
        if walk:
            assert len(walk["steps"]) == len(lessons[key]["steps"]), f"{slug}: {len(walk['steps'])} captions for {len(lessons[key]['steps'])} lesson steps"
        if hasattr(mod, "check"):
            mod.check()
