"""Word Search: website captions for the app's lesson, and the tricks.

Each trick has its own 8x8 grid on one of the app's themes (packages/engines/src/wordsearch/
themes.ts), six words placed in the eight directions and the rest filled with letters drawn
by the engine's English letter weights. (The app's Easy board is 8 wide and 10 tall with
eight words; these are two rows shorter so they read on a phone.)

check() proves, for every board: each word on the list is spelled exactly once in the grid;
each strike runs in a straight line and spells its word from its first square to its last;
a chip is done exactly when its word is struck; and each caption's count (how many Q's, how
many doubled pairs, which S's have a P beside them, how many places an 8-letter word can lie)
is what the grid really holds. Every grid is also scanned in all eight directions against the
engine's profanity blocklist (packages/engines/src/wordsearch/blocklist.ts), held here only
as truncated SHA-256 digests so the words themselves are not in this file.
"""

import hashlib
import json
import os

from guides.lesson import cell_index, empty_board, board_from_art, put, merge, wash, with_, row_of, col_of, box_of, step

LESSON = "wordsearch"

DIRS = [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)]
N = 8
at = cell_index(N)


def _grid_board(art):
    return board_from_art(art, lambda ch, r, c: {"value": ch})


def occurrences(art, word):
    """Every (row, col, dRow, dCol) where word is spelled in a straight line."""
    rows, cols = len(art), len(art[0])
    out = []
    for r in range(rows):
        for c in range(cols):
            for dr, dc in DIRS:
                if all(0 <= r + dr * i < rows and 0 <= c + dc * i < cols and art[r + dr * i][c + dc * i] == ch
                       for i, ch in enumerate(word)):
                    out.append((r, c, dr, dc))
    return out


class Grid:
    def __init__(self, theme, art, words):
        self.theme, self.art, self.words = theme, art, words
        self.cols = len(art[0])
        self.place = {}
        for w in words:
            occ = occurrences(art, w)
            assert len(occ) == 1, f"{theme}: {w} appears {len(occ)} times"
            self.place[w] = occ[0]

    def strike(self, word):
        r, c, dr, dc = self.place[word]
        last = len(word) - 1
        return {"from": r * self.cols + c, "to": (r + dr * last) * self.cols + c + dc * last}

    def board(self, found=(), washes=()):
        b = _grid_board(self.art)
        b["strikes"] = [self.strike(w) for w in found]
        b["chips"] = [{"label": w, "done": w in found} for w in self.words]
        for squares, tone in washes:
            for i in squares:
                b["cells"][i] = {**b["cells"][i], "wash": tone}
        return b

    def squares_of(self, letter):
        return [r * self.cols + c for r, line in enumerate(self.art) for c, ch in enumerate(line) if ch == letter]


def neighbours(rows, cols, i):
    r, c = divmod(i, cols)
    return [(r + dr) * cols + c + dc for dr, dc in DIRS if 0 <= r + dr < rows and 0 <= c + dc < cols]


NIGHT_SKY = Grid("Night Sky", [
    "BNCOMETH",
    "AQAMUNVL",
    "HIUHFEEU",
    "TEFANTEN",
    "IUNUSLRA",
    "NNSARAUR",
    "EIADEHRT",
    "ZUTTIBRO",
], ["COMET", "QUASAR", "LUNAR", "ZENITH", "ORBIT", "VENUS"])

WINTER_MORNING = Grid("Winter Morning", [
    "NTHAWREW",
    "PRNBOAIO",
    "MITTENSO",
    "TNSHIHDL",
    "SECUOTPI",
    "ODASLEET",
    "RIRTGIOW",
    "FEFEUHST",
], ["FROST", "MITTENS", "SCARF", "WOOL", "SLEET", "THAW"])

BIRDWATCHING = Grid("Birdwatching", [
    "RNESITRE",
    "OIFINCHS",
    "BPAOLNHO",
    "ISWIFTON",
    "NWORRAPS",
    "POBLSTAN",
    "DHERONIS",
    "FODNNERW",
], ["SPARROW", "ROBIN", "SWIFT", "HERON", "FINCH", "WREN"])

GARDEN_BEDS = Grid("Garden Beds", [
    "GCEOIHSM",
    "NEOTIVYU",
    "IEAMTATL",
    "LTSNPREC",
    "DOPRIOHH",
    "ESAENHSE",
    "ELDFFIIT",
    "SBLOSSOM",
], ["SEEDLING", "COMPOST", "MULCH", "BLOSSOM", "FERN", "IVY"])

AUTUMN_WOODS = Grid("Autumn Woods", [
    "BMAPLESP",
    "ATENMGSN",
    "CAHSARAL",
    "OTHCERAE",
    "RDRBRLCZ",
    "NIMONIFA",
    "IAESTRBH",
    "OHSGIWTF",
], ["MAPLE", "ACORN", "HAZEL", "TWIGS", "AMBER", "BIRCH"])

GRIDS = [NIGHT_SKY, WINTER_MORNING, BIRDWATCHING, GARDEN_BEDS, AUTUMN_WOODS]

# ---------------------------------------------------------------------------
# The walkthrough: the app's lesson, told for the web
# ---------------------------------------------------------------------------

WALKTHROUGH = {
    "heading": "Solve one with us",
    "intro": "This is the puzzle Inkbloom's own lesson uses: five fruit in a 5 × 5 grid, one for each way a word can lie. Follow it one picture at a time.",
    "steps": [
        {
            "title": "Five fruit, one grid",
            "caption": "The theme is fruit, and five are hidden in this grid: PEAR, PLUM, LIME, LEMON and FIG. Each runs in a straight line, across, down or diagonally, and some read backwards.",
            "alt": "A 5 by 5 grid of letters with the word list below it: PEAR, PLUM, LIME, LEMON, FIG.",
        },
        {
            "title": "Across the top",
            "caption": "PEAR reads left to right along the top row. Drag from its first letter to its last: the word is claimed and crossed off the list.",
            "alt": "PEAR is marked along the top row and crossed off the list.",
        },
        {
            "title": "Down from the same P",
            "caption": "Words run down too. PLUM starts on the same P as PEAR and drops straight down the left edge. Words can share letters, so a letter already used is still worth reading.",
            "alt": "PLUM is marked down the left edge, sharing its P with PEAR.",
        },
        {
            "title": "On a diagonal",
            "caption": "Diagonals count as well. LIME starts on the L just below that P and steps down and to the right, one square at a time, ending on an E in the bottom row.",
            "alt": "LIME is marked on a diagonal from the second row down to the bottom row.",
        },
        {
            "title": "Backwards",
            "caption": "Some words run backwards. Read the bottom row from right to left and it spells LEMON, sharing its E with LIME. Drag from the L at the right end to the N.",
            "alt": "LEMON is marked along the bottom row, reading right to left.",
        },
        {
            "title": "The last one",
            "caption": "FIG sits in the second row, reading left to right, and with it the list is done. Every word was in the grid, each in one of the eight directions.",
            "alt": "All five words are marked in the grid and crossed off the list.",
        },
    ],
}

# ---------------------------------------------------------------------------
# The tricks
# ---------------------------------------------------------------------------

_q = NIGHT_SKY.squares_of("Q")[0]
_z = NIGHT_SKY.squares_of("Z")[0]
_u = [i for i in neighbours(N, N, _q) if NIGHT_SKY.art[i // N][i % N] == "U"]

_pairs = [(at(1, 7), at(2, 7)), (at(2, 2), at(2, 3)), (at(5, 5), at(5, 6))]  # OO, TT, EE
_pair_squares = sorted(i for p in _pairs for i in p)

_s_all = BIRDWATCHING.squares_of("S")
_sp = [at(3, 1), at(2, 1), at(4, 7), at(4, 6)]  # two S's and the P beside each

_edge_s = [i for i in GARDEN_BEDS.squares_of("S") if i // N in (0, N - 1) or i % N in (0, N - 1)]
_seedling_ends = [at(7, 0), at(0, 0)]

_autumn_found = ["MAPLE", "ACORN", "HAZEL", "TWIGS", "AMBER"]

TRICKS = [
    {
        "id": "rare-letters",
        "heading": "Trick: hunt the rare letters",
        "intro": "Q, Z, X, J and K stand out in a grid. Find them first and check the words that use them.",
        "steps": [
            {
                "title": "Look for the rare letters",
                "caption": "Q, Z, X, J and K are rare in a grid. This one has a single Q and a single Z, and the list has a word for each: QUASAR and ZENITH. Start from them.",
                "alt": "An 8 by 8 Night Sky grid with its one Q and its one Z highlighted.",
                "board": NIGHT_SKY.board(washes=[([_q, _z], "selection")]),
            },
            {
                "title": "Read out from the Q",
                "caption": "QUASAR's next letter is U. Of the eight squares around the Q, only one holds a U, down and to the right, so the word must run that way.",
                "alt": "The Q and the U below and to its right highlighted, with the Q's other neighbours lightly shaded.",
                "board": NIGHT_SKY.board(washes=[([i for i in neighbours(N, N, _q) if i not in _u], "echo"), ([_q] + _u, "selection")]),
            },
            {
                "title": "Two words found",
                "caption": "Drag from the Q to the R to claim QUASAR. The Z works the same way: its only E neighbour is straight above it, and ZENITH reads up the left edge.",
                "alt": "QUASAR marked on a diagonal and ZENITH marked up the left edge, both crossed off the list.",
                "board": NIGHT_SKY.board(found=["QUASAR", "ZENITH"]),
            },
        ],
    },
    {
        "id": "doubled-letters",
        "heading": "Trick: spot doubled letters",
        "intro": "Pairs like LL, EE or OO are easy to see and narrow a word down fast.",
        "steps": [
            {
                "title": "Find the pairs",
                "caption": "Look for the same letter twice in a row. Three words on the list have a pair, WOOL, MITTENS and SLEET, and this grid has exactly three: OO, TT and EE.",
                "alt": "A Winter Morning grid with three doubled pairs highlighted: OO, TT and EE.",
                "board": WINTER_MORNING.board(washes=[(_pair_squares, "selection")]),
            },
            {
                "title": "Read along the pair",
                "caption": "Start with the OO, the middle of WOOL. Read along its line: a W above it and an L below. Drag from the W to the L.",
                "alt": "WOOL marked down the right edge and crossed off the list.",
                "board": WINTER_MORNING.board(found=["WOOL"]),
            },
            {
                "title": "Three pairs, three words",
                "caption": "The TT opens up MITTENS along the third row, and the EE opens up SLEET along the sixth. Three pairs, three words found.",
                "alt": "WOOL, MITTENS and SLEET marked in the grid and crossed off the list.",
                "board": WINTER_MORNING.board(found=["WOOL", "MITTENS", "SLEET"]),
            },
        ],
    },
    {
        "id": "letter-pairs",
        "heading": "Trick: search for the first two letters",
        "intro": "Looking for a pair of letters side by side is quicker than looking for one letter.",
        "steps": [
            {
                "title": "One letter is slow",
                "caption": "Hunting SPARROW by its first letter means checking every S, and this grid has six, each with up to eight directions to read.",
                "alt": "A Birdwatching grid with all six S squares highlighted.",
                "board": BIRDWATCHING.board(washes=[(_s_all, "selection")]),
            },
            {
                "title": "Two letters are fast",
                "caption": "Look for S and P side by side instead. Only two S's have a P next to them, so there are two places to look, not six.",
                "alt": "Two S squares highlighted, each with the P beside it.",
                "board": BIRDWATCHING.board(washes=[(_sp, "selection")]),
            },
            {
                "title": "Follow the right one",
                "caption": "The pair on the left runs into an I, not an A. The one on the right carries on A R R O W, backwards along the fifth row. Drag from the S to the W.",
                "alt": "SPARROW marked along the fifth row, reading right to left, and crossed off the list.",
                "board": BIRDWATCHING.board(found=["SPARROW"]),
            },
        ],
    },
    {
        "id": "longest-first",
        "heading": "Trick: longest words first",
        "intro": "Long words have the fewest places to fit, so they are often the easiest to find.",
        "steps": [
            {
                "title": "Pick the longest",
                "caption": "Start with the longest word. SEEDLING has eight letters, the full width of the grid, so it can only lie along a whole row, a whole column or a corner-to-corner diagonal: 36 places, against 336 for IVY.",
                "alt": "A Garden Beds grid with its word list: SEEDLING, COMPOST, MULCH, BLOSSOM, FERN, IVY.",
                "board": GARDEN_BEDS.board(),
            },
            {
                "title": "Edge to edge",
                "caption": "So it starts on one edge and ends on the opposite one. Check each S around the edge for a G at the far end of its line: only the bottom-left S has one.",
                "alt": "The S squares around the edge lightly shaded. The bottom-left S and the G in the top-left corner are highlighted.",
                "board": GARDEN_BEDS.board(washes=[([i for i in _edge_s if i not in _seedling_ends], "echo"), (_seedling_ends, "selection")]),
            },
            {
                "title": "Found",
                "caption": "Read between them: S E E D L I N G, up the left edge. Then BLOSSOM and COMPOST at seven letters, and the short words last.",
                "alt": "SEEDLING marked up the left edge and crossed off the list.",
                "board": GARDEN_BEDS.board(found=["SEEDLING"]),
            },
        ],
    },
    {
        "id": "backwards-and-diagonals",
        "heading": "Trick: check backwards and diagonals",
        "intro": "When a word won't turn up, it is usually running up, left or on a diagonal. Sweep in order so nothing gets skipped.",
        "steps": [
            {
                "title": "One word hiding",
                "caption": "Five found, one to go: BIRCH. It doesn't read left to right or top to bottom anywhere, and when a word won't turn up, it's usually running up, left or on a diagonal.",
                "alt": "An Autumn Woods grid with five words marked. BIRCH is still on the list.",
                "board": AUTUMN_WOODS.board(found=_autumn_found),
            },
            {
                "title": "Sweep in order",
                "caption": "Sweep in order so nothing gets skipped: go through the grid a row at a time, and at each B read outward in all eight directions. There are three B's.",
                "alt": "The grid's three B squares highlighted.",
                "board": AUTUMN_WOODS.board(found=_autumn_found, washes=[(AUTUMN_WOODS.squares_of("B"), "selection")]),
            },
            {
                "title": "Up and to the left",
                "caption": "The first two B's have no I next to them. The third, near the bottom right, does: B I R C H, reading up and to the left. Every word found.",
                "alt": "BIRCH marked on a diagonal running up and to the left. Every word is crossed off the list.",
                "board": AUTUMN_WOODS.board(found=_autumn_found + ["BIRCH"]),
            },
        ],
    },
]

# ---------------------------------------------------------------------------
# Truth
# ---------------------------------------------------------------------------

# packages/engines/src/wordsearch/blocklist.ts, each word as sha256(word)[:16]
_BLOCKED = {
    "097f8de5f33c014a", "0a95cb4d07983c2c", "0ae6537d8181a5a1", "165e01facf03d133", "16a22f11396e6e5d",
    "1c087c0605dbcec8", "20a1fbb65025acdc", "28e6c3ce00022446", "290f25f9ff1481ca", "2be050ed0f9d76e7",
    "2be3ccdca106617d", "2f3e615dc8c9f996", "3468d38ae8251ab1", "36554ba6a538d1d5", "38720132ef684f14",
    "3f587540ed117c1e", "449bfafc3a0e54e4", "4d015adf283be0b5", "5446b5f517a5d158", "55e8c486588384e8",
    "5a4faafed6c71a21", "66ddb1a35b144479", "68c80caaad4c2494", "760dff990d99a85f", "78dfa7086feffa21",
    "79229fd540438adf", "79814c55209b7eda", "79837c4bdffab08d", "7ef6b853d43ddec4", "7f929ab330b29b16",
    "82d90c204cf37b6c", "8359e1f9fbac6f59", "840b0d7373cb3646", "84ae6897726227ca", "87a2718045882e57",
    "88a83e6ed021f0d1", "8e38f23ddefe3e9d", "8f5a91bbc3f768a2", "928bc31aefe754d9", "993f907ee6e6fe6c",
    "9e67f19f29227659", "9fe91d3688b20efc", "a1d554b3a56af3bb", "a42fd2abd2189bae", "a5e0714a5f3952ca",
    "a5ec6b399546703f", "a675f911f1af1028", "a6c3f60e36e8f31a", "a6f203b8b592e02c", "b161e5bf4be28200",
    "b30321ade6e4e8b4", "b3a07bb4cb9c11bd", "bb52863e7745b473", "bde274fa5e50a230", "c1cc6916090070ec",
    "c54c62da78d47919", "c63aaa37ff6cd40a", "c69e6e7d00c797de", "ca9e21a7857061e2", "ccc429ffec9b32de",
    "d0a055c81fc049a8", "d5f1f77356eb04ce", "da1914f222be2bab", "dae2315b0b42716d", "db30093cd24bcb59",
    "de943ffea32e74d2", "e00f6ca37c4f6df0", "e067de713561fc62", "e43b4556cd096462", "e7e0e8b007f2fa5e",
    "e8cb1aa1892a380e", "eec60ef3e273f32a", "f38bd01e0e703955", "f5130899c8338e7e", "f5e03ebb7d45056c",
}
_BLOCKED_LENGTHS = range(3, 9)


def _clean(art):
    rows, cols = len(art), len(art[0])
    for r in range(rows):
        for c in range(cols):
            for dr, dc in DIRS:
                s = ""
                for i in range(max(_BLOCKED_LENGTHS)):
                    rr, cc = r + dr * i, c + dc * i
                    if not (0 <= rr < rows and 0 <= cc < cols):
                        break
                    s += art[rr][cc]
                    if len(s) in _BLOCKED_LENGTHS and hashlib.sha256(s.encode()).hexdigest()[:16] in _BLOCKED:
                        return False
    return True


def _lesson():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(here, "lessons.json"), encoding="utf-8") as f:
        return json.load(f)[LESSON]


def _art_of(b):
    return ["".join(b["cells"][r * b["cols"] + c]["value"] for c in range(b["cols"])) for r in range(b["rows"])]


def _spelled(b, strike):
    """The letters a strike covers, first to last, or None if it is not a straight line."""
    cols = b["cols"]
    (r1, c1), (r2, c2) = divmod(strike["from"], cols), divmod(strike["to"], cols)
    dr, dc = r2 - r1, c2 - c1
    steps = max(abs(dr), abs(dc))
    if steps == 0 or (dr and dc and abs(dr) != abs(dc)):
        return None
    sr, sc = dr // steps, dc // steps
    return "".join(b["cells"][(r1 + sr * i) * cols + c1 + sc * i]["value"] for i in range(steps + 1))


def _check_board(b, where):
    assert len(b["cells"]) == b["rows"] * b["cols"], f"{where}: {len(b['cells'])} cells for {b['rows']}x{b['cols']}"
    art = _art_of(b)
    assert all(len(line) == b["cols"] and line.isalpha() and line.isupper() for line in art), f"{where}: not a letter grid"
    assert _clean(art), f"{where}: the grid spells a blocklisted word"
    words = [ch["label"] for ch in b["chips"]]
    assert len(set(words)) == len(words), f"{where}: a word is listed twice"
    for w in words:
        n = len(occurrences(art, w))
        assert n == 1, f"{where}: {w} is spelled {n} times"
    struck = []
    for s in b["strikes"]:
        word = _spelled(b, s)
        assert word is not None, f"{where}: strike {s} is not a straight line"
        assert word in words, f"{where}: strike {s} spells {word}, which is not on the list"
        struck.append(word)
    assert len(set(struck)) == len(struck), f"{where}: a word is struck twice"
    for ch in b["chips"]:
        assert ch["done"] == (ch["label"] in struck), f"{where}: chip {ch['label']} done={ch['done']}"
    for i, cell in enumerate(b["cells"]):
        if "wash" in cell:
            assert cell["wash"] in ("selection", "echo", "violation", "drop"), f"{where}: wash at {i}"
    return art, struck


def _washed(b, tone=None):
    return sorted(i for i, c in enumerate(b["cells"]) if c.get("wash") and (tone is None or c["wash"] == tone))


def _direction(art, word):
    ((r, c, dr, dc),) = occurrences(art, word)
    return (dr, dc)


def check_walkthrough():
    lesson = _lesson()
    steps = lesson["steps"]
    assert len(WALKTHROUGH["steps"]) == len(steps), f"{len(WALKTHROUGH['steps'])} captions for {len(steps)} lesson steps"
    for k, s in enumerate(WALKTHROUGH["steps"]):
        assert s["caption"] and s["alt"] and s["title"], f"walkthrough step {k} is missing text"
    boards = [s["board"] for s in steps]
    struck = []
    for k, b in enumerate(boards):
        art, struck_k = _check_board(b, f"walkthrough {k}")
        assert not _washed(b), f"walkthrough {k} has a wash the caption doesn't mention"
        assert struck_k[:len(struck)] == struck, f"walkthrough {k}: earlier finds were lost"
        struck = struck_k
    assert [len(_check_board(b, "w")[1]) for b in boards] == [0, 1, 2, 3, 4, 5]
    art = _art_of(boards[0])
    la = cell_index(5)
    assert [ch["label"] for ch in boards[0]["chips"]] == ["PEAR", "PLUM", "LIME", "LEMON", "FIG"]
    dirs = {w: _direction(art, w) for w in ["PEAR", "PLUM", "LIME", "LEMON", "FIG"]}
    assert dirs == {"PEAR": (0, 1), "PLUM": (1, 0), "LIME": (1, 1), "LEMON": (0, -1), "FIG": (0, 1)}, dirs
    last = [b["strikes"][-1] for b in boards[1:]]
    # 1: PEAR along the top row, left to right
    assert last[0] == {"from": la(0, 0), "to": la(0, 3)}
    # 2: PLUM from the same P, straight down the left edge
    assert last[1] == {"from": la(0, 0), "to": la(3, 0)} and last[1]["from"] == last[0]["from"]
    # 3: LIME from the L just below that P, down and right, to an E in the bottom row
    assert last[2]["from"] == la(1, 0) and last[2]["to"] // 5 == 4 and art[4][last[2]["to"] % 5] == "E"
    # 4: LEMON along the bottom row from the L at the right end to the N, sharing LIME's E
    assert last[3] == {"from": la(4, 4), "to": la(4, 0)} and art[4][4] == "L" and art[4][0] == "N"
    assert last[2]["to"] in [la(4, c) for c in range(5)]
    # 5: FIG in the second row, left to right; the list is done
    assert last[4] == {"from": la(1, 2), "to": la(1, 4)}
    assert all(ch["done"] for ch in boards[5]["chips"])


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
            _check_board(s["board"], f"{t['id']} {k}")
            assert s["board"]["rows"] == s["board"]["cols"] == N
    for g in GRIDS:
        assert len(g.words) == 6 and _clean(g.art)

    by = {t["id"]: [s["board"] for s in t["steps"]] for t in TRICKS}

    def letter_count(art, ch):
        return "".join(art).count(ch)

    # --- hunt the rare letters ---------------------------------------------------------
    b = by["rare-letters"]
    art = NIGHT_SKY.art
    assert letter_count(art, "Q") == 1 and letter_count(art, "Z") == 1
    assert [w for w in NIGHT_SKY.words if "Q" in w] == ["QUASAR"] and [w for w in NIGHT_SKY.words if "Z" in w] == ["ZENITH"]
    assert _washed(b[0]) == sorted([_q, _z])
    nb = neighbours(N, N, _q)
    assert len(nb) == 8 and _u == [_q + N + 1]  # one U, down and to the right
    assert _direction(art, "QUASAR") == (1, 1) and NIGHT_SKY.place["QUASAR"][:2] == divmod(_q, N)
    assert _washed(b[1], "selection") == sorted([_q] + _u) and _washed(b[1], "echo") == sorted(set(nb) - set(_u))
    z_e = [i for i in neighbours(N, N, _z) if art[i // N][i % N] == "E"]
    assert z_e == [_z - N]  # straight above
    assert NIGHT_SKY.place["ZENITH"] == (_z // N, _z % N, -1, 0) and _z % N == 0  # up the left edge
    assert _check_board(b[2], "rare 2")[1] == ["QUASAR", "ZENITH"] and not _washed(b[2])
    assert NIGHT_SKY.art[6][6] == "R"  # QUASAR ends on its R

    # --- spot doubled letters ----------------------------------------------------------
    b = by["doubled-letters"]
    art = WINTER_MORNING.art
    doubles = []
    for r in range(N):
        for c in range(N):
            for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
                rr, cc = r + dr, c + dc
                if 0 <= rr < N and 0 <= cc < N and art[r][c] == art[rr][cc]:
                    doubles.append((r * N + c, rr * N + cc))
    assert sorted(doubles) == sorted(_pairs), f"doubled pairs in the grid: {doubles}"
    assert sorted(art[i // N][i % N] for i, _ in _pairs) == ["E", "O", "T"]
    with_double = [w for w in WINTER_MORNING.words if any(a == b2 for a, b2 in zip(w, w[1:]))]
    assert sorted(with_double) == ["MITTENS", "SLEET", "WOOL"]
    assert _washed(b[0]) == _pair_squares

    def covers(word, squares):
        r, c, dr, dc = WINTER_MORNING.place[word]
        return set(squares) <= {(r + dr * i) * N + c + dc * i for i in range(len(word))}

    assert covers("WOOL", _pairs[0]) and covers("MITTENS", _pairs[1]) and covers("SLEET", _pairs[2])
    assert WINTER_MORNING.place["WOOL"] == (0, 7, 1, 0) and art[0][7] == "W" and art[3][7] == "L"  # W above, L below
    assert _check_board(b[1], "doubles 1")[1] == ["WOOL"]
    assert WINTER_MORNING.place["MITTENS"][:1] == (2,) and _direction(art, "MITTENS") == (0, 1)  # third row
    assert WINTER_MORNING.place["SLEET"][:1] == (5,) and _direction(art, "SLEET") == (0, 1)  # sixth row
    assert _check_board(b[2], "doubles 2")[1] == ["WOOL", "MITTENS", "SLEET"]

    # --- search for the first two letters ------------------------------------------------
    b = by["letter-pairs"]
    art = BIRDWATCHING.art
    assert len(_s_all) == 6 and _washed(b[0]) == sorted(_s_all)
    with_p = [s for s in _s_all if any(art[i // N][i % N] == "P" for i in neighbours(N, N, s))]
    assert with_p == sorted([at(3, 1), at(4, 7)])
    assert art[2][1] == "P" and art[4][6] == "P"
    assert _washed(b[1]) == sorted(_sp)
    # the left pair (S below P) runs into an I; the right one is SPARROW, backwards on the fifth row
    assert at(3, 1) - at(2, 1) == N and art[1][1] == "I"
    assert at(3, 1) % N < at(4, 7) % N
    assert BIRDWATCHING.place["SPARROW"] == (4, 7, 0, -1)
    assert BIRDWATCHING.strike("SPARROW") == {"from": at(4, 7), "to": at(4, 1)} and art[4][1] == "W"
    assert _check_board(b[2], "pairs 2")[1] == ["SPARROW"]

    # --- longest words first -------------------------------------------------------------
    b = by["longest-first"]
    art = GARDEN_BEDS.art
    assert max(GARDEN_BEDS.words, key=len) == "SEEDLING" and len("SEEDLING") == N
    assert sorted(GARDEN_BEDS.words, key=len)[0] == "IVY"

    def places(length):
        n = 0
        for r in range(N):
            for c in range(N):
                for dr, dc in DIRS:
                    if 0 <= r + dr * (length - 1) < N and 0 <= c + dc * (length - 1) < N:
                        n += 1
        return n

    assert places(8) == 36 and places(3) == 336
    assert not _washed(b[0])
    full = []
    for r in range(N):
        for c in range(N):
            for dr, dc in DIRS:
                er, ec = r + dr * (N - 1), c + dc * (N - 1)
                if 0 <= er < N and 0 <= ec < N:
                    full.append(((r, c), (er, ec)))
    assert len(full) == 36
    assert all(s[0] in (0, N - 1) or s[1] in (0, N - 1) for s, e in full)  # an 8-letter word starts on an edge
    s_to_g = [(s, e) for s, e in full if art[s[0]][s[1]] == "S" and art[e[0]][e[1]] == "G"]
    assert s_to_g == [((7, 0), (0, 0))], s_to_g
    assert _edge_s == sorted([at(0, 6), at(7, 0), at(7, 4), at(7, 5)])
    assert _washed(b[1], "selection") == sorted(_seedling_ends) and _washed(b[1], "echo") == sorted(set(_edge_s) - {at(7, 0)})
    assert GARDEN_BEDS.place["SEEDLING"] == (7, 0, -1, 0)  # up the left edge
    assert _check_board(b[2], "longest 2")[1] == ["SEEDLING"]
    assert sorted(len(w) for w in GARDEN_BEDS.words if w != "SEEDLING")[-2:] == [7, 7]
    assert {w for w in GARDEN_BEDS.words if len(w) == 7} == {"BLOSSOM", "COMPOST"}

    # --- check backwards and diagonals ---------------------------------------------------
    b = by["backwards-and-diagonals"]
    art = AUTUMN_WOODS.art
    assert _check_board(b[0], "back 0")[1] == _autumn_found and not _washed(b[0])
    assert [ch["label"] for ch in b[0]["chips"] if not ch["done"]] == ["BIRCH"]
    assert _direction(art, "BIRCH") == (-1, -1)  # not left to right, not top to bottom
    bs = AUTUMN_WOODS.squares_of("B")
    assert len(bs) == 3 and _washed(b[1]) == bs
    with_i = [s for s in bs if any(art[i // N][i % N] == "I" for i in neighbours(N, N, s))]
    assert with_i == [bs[2]] and bs[2] == at(6, 6)  # the third in reading order, near the bottom right
    assert AUTUMN_WOODS.place["BIRCH"][:2] == (6, 6)
    assert _check_board(b[2], "back 2")[1] == _autumn_found + ["BIRCH"]
    assert all(ch["done"] for ch in b[2]["chips"])


def check():
    check_walkthrough()
    check_tricks()
