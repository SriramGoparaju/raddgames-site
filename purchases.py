"""What each game sells, what it does, and what its in-game currency is for.

One page per game at /<game>/purchases/. Every fact here was read from the game's own code on
27 November 2026 (Inkbloom: packages/monetize and apps/mobile/src/features; Lumiwire: src/economy,
src/services/iap.ts, src/state/adRules.ts; Shapelings: src/config, src/engine/economy;
Loopo: src/engine/constants.ts, src/services/iap.ts, src/game/adRules.ts). Prices are not listed:
the stores set them, in each country's currency, and show them before anyone pays.

When a game's shop changes, change its block here, build, push.

Block kinds:
  ("h2", text)                         a heading
  ("p", text)                          a paragraph
  ("ul", [item, ...])                  a list; an item is text, or (bold lead, text)
  ("table", [headers], [[cells], ...]) a table
"""

STATUS = ("Nothing is on sale to the public yet: {name} is still in testing. This is what you'll find in it. "
          "The store shows every price, in your own currency, before you pay.")
STATUS_PLAY_LIVE = ("{name} is out on Google Play; the iPhone version is still in testing. This is what you'll find in it. "
                    "The store shows every price, in your own currency, before you pay.")

GOOD_TO_KNOW = [
    ("Prices", "The Shop shows each price as the store sets it for your country. Nothing is charged until you confirm in the store's own payment sheet."),
    ("Children", "On a child's phone, Google Family Link and Apple's Ask to Buy can make every purchase wait for a parent's approval."),
    ("Refunds", "Refunds are handled by the store you paid: Google Play or the App Store, under its own refund policy."),
]

PURCHASES = {
    # ------------------------------------------------------------------ Inkbloom
    "inkbloom": {
        "lede": "Today's page, the last seven days of the archive and the first three packs of every Library track are free for everyone. Purchases take the ads away, open more puzzles and make hints free. None of them is needed to finish a page.",
        "blocks": [
            ("h2", "What you can buy"),
            ("table", ["What", "How you pay", "What you get"], [
                ["Inkbloom Plus", "A subscription, monthly or yearly. No free trial.",
                 "No ads at all. Unlimited hints and Quick Pencil. Every Library pack open. Every past page, back to day one. A broken streak repaired for you automatically (one missed day, once a month)."],
                ["Ad-free", "A subscription, monthly or yearly, or Ad-free forever: one payment that never renews.",
                 "No banner and no ad between Library puzzles. Videos for Ink Drops stay there if you want them. Included with Plus."],
                ["Ink Drops", "Bundles of 20, 60 or 150 drops. Buy them as often as you like.",
                 "Drops to spend on hints, Quick Pencil, Library packs and streak repairs."],
            ]),
            ("p", "If you bought Remove Ads before 18 October 2026, it is now called Ad-free forever, and it is still yours. Moving from Ad-free to Plus replaces the Ad-free subscription, so you never pay for both."),

            ("h2", "Ink Drops"),
            ("p", "Drops are Inkbloom's only currency. You earn them by playing, and you can buy more. Plus members never need them: everything drops pay for is free with Plus."),
            ("table", ["Earn them free", "Drops"], [
                ["A welcome gift, once", "10"],
                ["Every day: paid when you open the app, or tap Daily claim on the drops sheet", "5"],
                ["A Perfect Day: all eight puzzles of a page", "5"],
                ["Watch a video on the drops sheet, up to 10 a day", "1 each"],
            ]),
            ("table", ["Spend them on", "Drops"], [
                ["A hint (every game except Sun & Moon, which has none)", "1"],
                ["Quick Pencil, which pencils in every empty square's possible digits (Sudoku and Killer Sudoku)", "2"],
                ["Opening a locked Library pack of five puzzles (the first three packs of every track are free)", "10"],
                ["Repairing a broken streak: one missed day, once a calendar month", "5"],
            ]),
            ("p", "Playing a puzzle never costs drops, and Kakuro's Run helper is always free."),

            ("h2", "Ads"),
            ("ul", [
                ("A banner", "at the bottom of Today, the Library, the Archive and the track pages. Never on a puzzle, and never under a sheet."),
                ("An ad between puzzles", "only on the way out of a finished Library or past-page puzzle: at most after every third one, at least two minutes apart, never in today's puzzles and never on your first day."),
                ("Videos", "only when you choose one, on the drops sheet, for 1 drop each, up to 10 a day."),
            ]),
            ("p", "Ad-free removes the banner and the ads between puzzles. Plus removes every ad."),

            ("h2", "Where to find it"),
            ("ul", [
                ("You tab, then Shop:", "Inkbloom Plus, Ad-free, Ink Drops and Restore purchases."),
                ("The drops counter", "at the top of Today, the Library and each track opens the drops sheet: the daily claim, videos and bundles."),
                ("The Plus offer", "can also appear, from your third day, when you tap a locked page in the Archive or after several paid hints in one sitting. Not now always closes it."),
            ]),

            ("h2", "Restoring purchases"),
            ("p", "Restore purchases is in You, then Shop, and on the Plus and Ad-free screens. It brings back Plus and Ad-free on a new phone or after a reinstall. Plus and Ad-free renew until you cancel them in your store's subscription settings, and stay on until the end of the period you have paid for."),
        ],
    },

    # ------------------------------------------------------------------ Lumiwire
    "lumiwire": {
        "lede": "Every level can be played free. Coins buy hints, skips and new looks for the board, and you earn plenty of them by playing. Purchases add coins and switch off the Ad breaks.",
        "blocks": [
            ("h2", "What you can buy"),
            ("table", ["What", "How you pay", "What you get"], [
                ["Remove ads", "One payment, yours to keep.",
                 "No more Ad breaks, after Journey levels or after Blitz rounds. Videos you choose stay. It also lets you skip a stuck level for 120 coins instead of a video."],
                ["Coins", "Packs of 500, 1,500 or 4,000 coins. Buy them as often as you like.",
                 "Coins to spend in the game and the Shop."],
                ["Starter bundle", "One payment, offered only in your first 48 hours.",
                 "600 coins and the Copper trace wire style."],
            ]),

            ("h2", "Coins"),
            ("p", "Coins are Lumiwire's only currency. You start with 100."),
            ("table", ["Earn them free", "Coins"], [
                ["Finishing a Journey level for the first time (a Challenge pays double, a boss triple)", "10"],
                ["Each new star", "10"],
                ["Levels in a row drawn in one stroke each", "+5, rising to +25"],
                ["Beating a chapter's boss for the first time (some chapters add a style)", "200"],
                ["The Daily puzzle (20 more if you're quick)", "30"],
                ["Blitz, per board, up to 30 a day", "2"],
                ["The Daily gift, seven days in a row (a missed day starts it again)", "20, 30, 40, 50, 60, 80, 150"],
                ["Welcome back, after three days or more away", "100"],
                ["Achievements", "25 to 100"],
                ["Free coins in the Shop: a video, three times a day", "20"],
            ]),
            ("table", ["Spend them on", "Coins"], [
                ["Reveal a wire (or watch a video). A level with a revealed wire earns at most two stars.", "60"],
                ["Start here: shows where to begin", "25"],
                ["Skip a level you've been stuck on for three minutes: a video for everyone, or coins with Remove ads. Bosses can't be skipped.", "120"],
                ["Play a past Daily (or watch a video)", "40"],
                ["Boards, wires and effects in the Shop's Styles tab", "300 to 1,500"],
            ]),
            ("p", "Styles change only how the board looks. The styles chapters give as rewards can't be bought."),

            ("h2", "Ads"),
            ("ul", [
                ("Ad breaks", "after every third Journey level from level 6, and after a Blitz round, never within two minutes of another ad. A short card comes first, with a Remove ads button."),
                ("No banners.", "Nothing ever covers the board."),
                ("Videos, only when you tap them:", "reveal a wire, skip a level, double a level's coins, double the Daily gift, play a past Daily, 15 more seconds once a Blitz round, and free coins."),
            ]),

            ("h2", "Where to find it"),
            ("ul", [
                ("The Shop", "opens from Home's Shop tab or the coin counter. Offers holds the Starter bundle, Remove ads, coins, free coins and Restore purchases. Styles holds boards, wires and effects."),
                ("During play,", "the Hint sheet, the skip offer, the level result and the Daily gift show their video and coin choices."),
            ]),

            ("h2", "Restoring purchases"),
            ("p", "Restore purchases is in the Shop's Offers tab and in Settings, under Account. It brings back Remove ads and the starter's Copper trace. Your coins and styles are kept in your cloud save."),
        ],
    },

    # ------------------------------------------------------------------ Shapelings
    "shapelings": {
        "lede": "Every level can be played free. You earn hints and gems as you go; purchases add more of them and switch off the ads between levels.",
        "blocks": [
            ("h2", "What you can buy"),
            ("table", ["What", "How you pay", "What you get"], [
                ["Hints", "Packs of 10 or 30. Buy them as often as you like.",
                 "A hint shows where a piece goes."],
                ["Gems", "Packs of 50 or 150. Buy them as often as you like.",
                 "Gems for hints, skips and the Donut block style."],
                ["Remove ads", "One payment, yours to keep.",
                 "No more ads between levels. The video for a free hint stays there if you want it."],
            ]),

            ("h2", "Hints and gems"),
            ("table", ["Earn hints free", "Hints"], [
                ["To start", "3"],
                ["The first clear of each Hard level (every fifth level of a world)", "1"],
                ["The first solve of each Daily", "1"],
                ["A video, from the Out of hints box, up to 10 a day", "1"],
            ]),
            ("p", "A hint that shows where a piece goes costs 1 hint. When a piece is in the way, the hint that says so is free."),
            ("table", ["Spend gems on", "Gems"], [
                ["5 hints", "10"],
                ["Skipping the Journey level you're on, from the Pause menu (not the Daily or a replay)", "15"],
                ["The Donut block style", "30"],
            ]),
            ("p", "You earn 5 gems for every world you finish. Block styles change only how pieces look: every world gives you one free, and no style is sold for money."),

            ("h2", "Ads"),
            ("ul", [
                ("Between levels:", "an ad can come at the break after a level, after your first few levels, and never more than every few levels."),
                ("Never during a puzzle,", "unless you choose the video for a free hint."),
                ("No banners.", "Nothing ever covers the board."),
            ]),

            ("h2", "Where to find it"),
            ("ul", [
                ("The Shop tab", "(also from the hint and gem counters): hints, gems, block styles and Remove ads."),
                ("The Out of hints box:", "watch a video for a hint, or swap 10 gems for 5 hints."),
            ]),

            ("h2", "Restoring purchases"),
            ("p", "Restore purchases is in Settings. It brings back Remove ads on a new phone or after a reinstall. Hints, gems and styles are saved on your phone only, so they don't move with you."),
        ],
    },

    # ------------------------------------------------------------------ Loopo
    "loopo": {
        "lede": "Loopo is free to play. Coins buy powers, Keys and heart refills, and you earn them by playing. Purchases add coins, line skins and an end to the ads between rounds.",
        "blocks": [
            ("h2", "What you can buy"),
            ("table", ["What", "How you pay", "What you get"], [
                ["No ads", "One payment, yours to keep.",
                 "No more ads between rounds. Videos you choose stay."],
                ["Coins", "Packs of 500, 1,500 or 4,000 coins. Buy them as often as you like.",
                 "Coins for powers, Keys, hearts, extra time and skins."],
                ["Starter pack", "One payment, once.",
                 "800 coins, one of each power (Bomb, Colour and Dart) and a day without ads between rounds."],
                ["All three skins", "One payment, yours to keep.",
                 "The Ember, Aurora and Violet line skins. Each can also be bought with 300 coins."],
                ["So close!", "A one-off payment, offered for 10 seconds when a Journey level fails with its goal at least 80% done.",
                 "15 more seconds, a Bomb and 3 hearts."],
            ]),

            ("h2", "Coins, hearts, powers and Keys"),
            ("table", ["Earn coins free", "Coins"], [
                ["Clearing a Journey level for the first time", "10"],
                ["Three stars on a level for the first time", "20"],
                ["A pond's chest (with a Bomb and a Colour)", "100"],
                ["Every 30 stars (with a Dart)", "50"],
                ["A Survival run: 1 per 300 points and 3 per Gold bubble, up to 15", "up to 15"],
                ["The Daily gift: coins on days 1 and 4; powers and a Key on the others. A video doubles it.", "50 and 100"],
            ]),
            ("table", ["Spend coins on", "Coins"], [
                ["A Bomb", "50"],
                ["A Dart", "60"],
                ["A Colour", "75"],
                ["A Key: carry on a Survival run with a fresh lagoon and your score kept, up to twice a run", "80"],
                ["15 more seconds on a level", "80"],
                ["A full refill of hearts", "150"],
                ["A line skin", "300"],
            ]),
            ("ul", [
                ("Hearts:", "you have 5, and one comes back every 30 minutes. A failed Journey level costs one, and so does leaving a level after its first 10 seconds; a win costs nothing, and Survival needs none. A video gives a heart back, three times a day."),
                ("Powers", "you get from gifts, chests, videos and the Shop wait in your pocket: double-tap the water or press pause to use one, up to three a run. A power made by a big loop floats on the water until you loop it. Every player starts with a gift of two of each power and a Key."),
            ]),

            ("h2", "Ads"),
            ("ul", [
                ("Between rounds:", "when you move on from the end of a Survival run, or from a level's result from level 6. At most every second round, two minutes apart, never in your first 90 seconds of play and never straight after a video."),
                ("No banners.", "Nothing ever covers the water."),
                ("Videos, only when you choose them:", "carry on a run, 15 more seconds and your heart back, a heart when you're out, a free power on hard levels or from pause, double coins, a doubled Daily gift, and a free power once a day in the Shop."),
            ]),
            ("p", "No ads and the starter pack's ad-free day remove the ads between rounds. The videos you choose stay."),

            ("h2", "Where to find it"),
            ("ul", [
                ("The Shop", "opens from Home's Shop button or the coin counter: powers, Keys, a free power once a day, coins and No ads."),
                ("Skins, lives and restore,", "a page inside the Shop: the Starter pack, heart refills, line skins, All three skins and Restore purchases."),
                ("During play,", "the So close! card after a near miss, and Buy coins when you're out of hearts."),
            ]),

            ("h2", "Restoring purchases"),
            ("p", "Restore purchases is in Settings, under Account, and on the Shop's Skins, lives and restore page. It brings back No ads, the three skins and the starter pack (whose coins and powers aren't paid twice)."),
        ],
    },
}
