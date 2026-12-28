"""The words on the Shapelings website (build.py lays them out)."""

UPDATED = "3 December 2026"          # terms (hints are the one currency, vc4)
PRIVACY_UPDATED = "27 December 2026"  # privacy: when the rating prompt can come (build 11)
# The game pages below describe build 11 (25 December 2026, the first public release): 1,320 levels
# in 22 worlds, a Hard level every tenth, and the Challenge pack (196, open after World 4).
DELETE_UPDATED = "3 December 2026"
SUPPORT_EMAIL = "sriramgoparaju99@gmail.com"   # support@<domain> once the site has its own domain
PLAY_URL = "https://play.google.com/store/apps/details?id=com.shapelings.app"
APP_STORE_URL = ""                             # set on launch day (App Store Connect app id)

FEATURES = [
    ("One answer, always reachable",
     "Every board was solved by a computer before it shipped, so there is always a way to fill it. No luck, no timer, no lives."),
    ("22 worlds, three grids",
     "1,320 levels in eleven sweet places, two worlds each: Sugar Hills, Jelly Lagoon, Gumdrop Peaks, Toffee Triangles, Honeycomb Bay, Marshmallow Meadow, Caramel Canyon, Licorice Lake, Praline Plateau, Sugar Summit and Candyfloss Clouds. Squares first, then triangles and hexagons with hand-drawn animals and flowers to fill, colour dots that take only their own colour, and pieces that turn."),
    ("A gentle rhythm",
     "Every ten levels start very easy, go on to easy and medium, and end with one Hard level. Each new idea starts with a few very easy levels, and every puzzle shows how hard it is."),
    ("Hints that show, not tell",
     "A hint lights up where one piece goes, or which piece is in the way, and the tray slides to that piece. You start with a few and earn more as you play: every world you finish gives you 5."),
    ("The Challenge pack",
     "Finish World 4 and 196 tough puzzles open, easiest first. Hints work as usual; earn a Challenge badge for every 25 you solve."),
    ("A new puzzle every day",
     "One Daily puzzle, the same for everyone. Missed a day? Play it later; nothing is lost."),
    ("Calm and fair",
     "Ads only between levels, never in the middle of a puzzle, and a video only when you choose one. Pay once to remove the ads between levels for good."),
    ("Easy to read",
     "Every colour dot carries a symbol too, so colour is never the only clue. Big text, sound and haptics are your choice."),
]

RULES = [
    "Touch a piece anywhere in its slot in the tray and drag it onto the board. It snaps into place when it fits.",
    "Fill every empty cell of the shape. Pieces may not overlap or hang over the edge.",
    "Change your mind: drag a placed piece back to the tray, double-tap it (a turning piece goes back by dragging), or tap Undo.",
    "Colour dots (from World 3) take only a piece of their own colour.",
    "Pieces with the turn badge (from World 5) turn when you tap them.",
]

FAQ = [
    ("I'm stuck on a level. What can I do?",
     "Tap Hint: it lights up where one piece goes, or the piece that is in the way, and the tray slides to show that piece. Out of hints? Watch a short video for one (up to 10 a day), buy a hint pack in the Shop, or skip a Journey level for 5 hints from the Pause menu."),
    ("Is every puzzle really solvable?",
     "Yes. Every Journey level, Challenge puzzle and Daily puzzle was solved by a computer before the app shipped. A computer player who never looks ahead also tried every level, to sort it into Very easy, Easy, Medium or Hard."),
    ("How do I get more hints?",
     "You start with 3. Finishing a world gives you 5 more (and every second world a new block style), the first clear of each Hard level and each Daily puzzle gives 1, and a short video gives 1 (up to 10 a day). Hint packs are in the Shop."),
    ("What is the Challenge pack?",
     "196 tough puzzles that open when you finish World 4, easiest first. Each one opens once you reach its world on the Journey. Hints work as usual, but there is no skip and no hint reward, and every 25 you solve earns a Challenge badge."),
    ("I played an earlier version. Where is my progress?",
     "It came with you. Levels you finished stay finished, and you carry on from the matching place in the 22 worlds, with your hints and block styles. Puzzles you solved that moved to the Challenge pack count there too."),
    ("Where is my progress saved?",
     "On your phone. There is no account, and we keep no copy. On Android, if backup is switched on in your phone's settings, your progress and hints come back when you install the app again or move to a new phone, as they were at Android's last backup (usually about once a day). Without a backup they are lost if you uninstall the app or clear its data."),
    ("I bought Remove ads. How do I get it back on a new phone?",
     "Open Settings and tap Restore purchases, signed in to the same Google Play or App Store account. Hint packs are used up when you buy them and are not restored."),
    ("A purchase didn't arrive.",
     "Some payments take a while to clear; the app adds the item as soon as the store confirms it, also after a restart. If it still hasn't arrived, write to us with the date and the item."),
    ("How do I change what the ads may use?",
     "Where the law gives you a choice, Settings shows Privacy options, which opens Google's consent form again. See the privacy policy for the details."),
    ("Does it work offline?",
     "Yes. Everything plays without a connection. Videos for hints and purchases need the internet."),
]
