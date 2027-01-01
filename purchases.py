"""What each game sells, what it does, and what its in-game currency is for.

One page per game at /<game>/purchases/. Every fact here was read from the game's own code on
27 November 2026 (Inkbloom: packages/monetize and apps/mobile/src/features; Lumiwire: src/economy,
src/services/iap.ts, src/state/adRules.ts, read again for vc9 on 4 December 2026; Shapelings: src/config, src/engine/economy;
Loopo: src/engine/constants.ts, src/services/iap.ts, src/game/adRules.ts; Rocketoon, read on 31 December 2026 for 0.9.0: src/content, src/screens/ShopScreen.tsx, src/economy; Cauldrop, read on 29 December 2026: src/config/products.ts, src/services/adRules.ts, src/services/save/tools.ts). Prices are not listed:
the stores set them, in each country's currency, and show them before anyone pays.

When a game's shop changes, change its block here, build, push.

A game that sells nothing has "sells": False: its page leaves out the notes about store prices and refunds.

Block kinds:
  ("h2", text)                         a heading
  ("p", text)                          a paragraph
  ("ul", [item, ...])                  a list; an item is text, or (bold lead, text)
  ("table", [headers], [[cells], ...]) a table
"""

STATUS = ("Nothing is on sale to the public yet: {name} is still in testing. This is what you'll find in it. "
          "The store shows every price, in your own currency, before you pay.")
STATUS_PLAY_LIVE = ("{name} is out on Google Play; the iPhone version is not out yet. This is what you'll find in it. "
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
        "lede": "Every level can be played free. Hints help when you are stuck, and you collect them by playing. Purchases add hints, switch off the Ad breaks or open the premium themes.",
        "blocks": [
            ("h2", "What you can buy"),
            ("table", ["What", "How you pay", "What you get"], [
                ["Remove ads", "One payment, yours to keep.",
                 "No more Ad breaks, after Journey levels or after Blitz rounds. Videos you choose stay."],
                ["Hint packs", "5, 20 or 100 hints. Buy them as often as you like.",
                 "Hints to spend while you play."],
                ["All premium themes", "One payment, yours to keep.",
                 "Six themes: Candy, Neon, Gilt, Metro map, Arcade and Woodshop. Each has a dark and a light look."],
            ]),

            ("h2", "Hints"),
            ("p", "Hints are the one thing you collect in Lumiwire. You start with 5."),
            ("table", ["Collect them free", "Hints"], [
                ["Solving today's Daily puzzle, once a day", "1"],
                ["Beating a chapter's boss for the first time (the first three bosses also give a theme)", "2"],
                ["The Daily gift: every day you play, seven days in a row (a missed day starts it again)", "1 a day, 2 on day 7"],
                ["Welcome back, after three days or more away", "2"],
                ["A video in the Shop, three times a day, while you hold fewer than 10 hints", "1"],
            ]),
            ("table", ["Spend them on", "Hints"], [
                ["Reveal a wire (or watch a video). The level can then no longer be Perfect.", "1"],
                ["Start here: shows the trickiest pair to begin with. Free once on every level, and a Perfect is still possible.", "1"],
                ["Skip a level you've been stuck on for three minutes (or watch a video). Bosses can't be skipped.", "2"],
                ["Open a past Daily, once for each day (or watch a video)", "1"],
            ]),
            ("p", "When you have no hints, Reveal and Start here offer a video instead, so you are never stuck."),

            ("h2", "Themes"),
            ("p", "A theme changes the whole look: the background, the board, the wires, the sockets and the finish. Classic is everyone's. Blueprint, Sketchbook and Circuit board are earned by beating the bosses of chapters 1, 2 and 3; they can't be bought. The six premium themes come together with All premium themes. Every theme keeps the same wire colours and symbols."),

            ("h2", "Ads"),
            ("ul", [
                ("Ad breaks", "at the end of a Journey level from level 6, and after a Blitz round, never within two minutes of another ad or of opening the game. A short card comes first, with a Remove ads button."),
                ("No banners.", "Nothing ever covers the board."),
                ("Videos, only when you tap them:", "reveal a wire, Start here when you have no hints, skip a level, play a past Daily, 15 more seconds once a Blitz round, and a free hint in the Shop."),
            ]),

            ("h2", "Where to find it"),
            ("ul", [
                ("The Shop", "opens from Home's Shop tab or the hints counter. Offers holds Remove ads, the hint packs, the free hint video, All premium themes and Restore purchases. Themes shows all nine themes and how each one is unlocked."),
                ("During play,", "the Hint sheet and the skip offer show their hint and video choices."),
            ]),

            ("h2", "Restoring purchases"),
            ("p", "Restore purchases is in the Shop's Offers tab and in Settings. It brings back Remove ads and All premium themes on a new phone or after a reinstall. After a new installation, your hints, your earned themes and your progress come back only from your phone's own backup, if it is on. Hint packs you bought after that backup usually come back too, by themselves, a few minutes later."),
        ],
    },

    # ------------------------------------------------------------------ Shapelings
    "shapelings": {
        "lede": "Every level can be played free. You earn hints as you go; purchases add more of them and switch off the ads between levels.",
        "blocks": [
            ("h2", "What you can buy"),
            ("table", ["What", "How you pay", "What you get"], [
                ["Hints", "Packs of 10 or 30. Buy them as often as you like.",
                 "A hint shows where a piece goes."],
                ["Remove ads", "One payment, yours to keep.",
                 "No more ads between levels. The video for a free hint stays there if you want it."],
            ]),

            ("h2", "Hints"),
            ("p", "Hints are the game's only currency."),
            ("table", ["Earn hints free", "Hints"], [
                ["To start", "3"],
                ["Finishing a world (once for each world)", "5"],
                ["The first clear of each Hard level (every tenth level of a world)", "1"],
                ["The first solve of each Daily", "1"],
                ["A video, from the Out of hints box or the Shop, up to 10 a day (at most 5 of them from the Shop)", "1"],
            ]),
            ("table", ["Spend hints on", "Hints"], [
                ["A hint that shows where a piece goes", "1"],
                ["Skipping the Journey level you're on, from the Pause menu (not the Daily, a Challenge puzzle or a replay)", "5"],
            ]),
            ("p", "When a piece is in the way, the hint that says so is free. Challenge puzzles give no hints, but the hints you have work there as usual. Block styles change only how pieces look: every second world you finish gives you one (Worlds 1, 3, 5 and so on), World 22 gives Donut, and no style is sold."),

            ("h2", "Ads"),
            ("ul", [
                ("Between levels:", "an ad can come at the break after a level, never in your first ten levels, at most after every third level and at least two minutes apart."),
                ("Never during a puzzle,", "unless you choose the video for a free hint."),
                ("No banners.", "Nothing ever covers the board."),
            ]),

            ("h2", "Where to find it"),
            ("ul", [
                ("The Shop tab", "(also from the hint counter): hint packs, block styles and Remove ads."),
                ("The Out of hints box:", "watch a video for a hint, or tap Buy hints to open the Shop."),
            ]),

            ("h2", "Restoring purchases"),
            ("p", "Restore purchases is in Settings. It brings back Remove ads on a new phone or after a reinstall. Hints and styles are saved on your phone only, so they don't move with you."),
        ],
    },

    # ------------------------------------------------------------------ Loopo
    "loopo": {
        "lede": "Loopo is free to play. Coins buy upgrades, +5 loops, heart refills, and powers and Keys for Survival, and you earn them by playing. Purchases add coins, line skins and an end to the ads between rounds.",
        "blocks": [
            ("h2", "What you can buy"),
            ("table", ["What", "How you pay", "What you get"], [
                ["No ads", "One payment, yours to keep.",
                 "No more ads between rounds. Videos you choose stay."],
                ["Coins", "Packs of 500, 1,500 or 4,000 coins. Buy them as often as you like.",
                 "Coins for upgrades, +5 loops, hearts, powers, Keys and skins."],
                ["Starter pack", "One payment, once.",
                 "1,500 coins, one of each pocket power (Bomb, Colour and Dart, for Survival) and a day without ads between rounds."],
                ["All three skins", "One payment, yours to keep.",
                 "The Ember, Aurora and Violet line skins. Each can also be bought with 300 coins."],
            ]),

            ("h2", "Coins, upgrades, hearts and powers"),
            ("table", ["Earn coins free", "Coins"], [
                ["Clearing a Journey level for the first time", "10"],
                ["Each star, the first time you win it (up to three a level)", "5 each"],
                ["The win's darts, on a level's first win: 5 for each loop you had left", "up to 25"],
                ["The chest on every 10th level (with a Bomb and a Colour)", "100"],
                ["The boss chest on every 20th level, in its place (with a Bomb and a Colour)", "150"],
                ["Every 30 stars (with a Dart)", "50"],
                ["A Survival run: 1 per 1,500 points and 3 per Gold bubble, up to 15", "up to 15"],
                ["The Daily gift: coins on days 1 and 4; powers and a Key on the others. A video doubles it.", "50 and 100"],
            ]),
            ("table", ["Spend coins on", "Coins"], [
                ["An upgrade, one step up a track: Dart time, Bomb blast, Lightning or Paint", "75, 150, 300, 500, then 800"],
                ["The Colour bubble upgrade, one step", "400, then 1,200"],
                ["+5 loops on a level you're about to lose (once a try)", "100"],
                ["A full refill of hearts", "250"],
                ["A Bomb for your pocket", "50"],
                ["A Dart for your pocket", "60"],
                ["A Colour for your pocket", "75"],
                ["A Key: carry on a Survival run on cleared water with your score kept, up to twice a run", "80"],
                ["A line skin", "300"],
            ]),
            ("ul", [
                ("Upgrades", "make a power stronger in every level and in Survival, and they are yours to keep. Dart time goes from 4 to 6 seconds and Bomb blast to 129% of its first size, in four steps each; Lightning and Paint go from 10 bubbles to 15, in five steps (the fifth costs 800); the Colour bubble clears 2 colours, then 3."),
                ("Hearts:", "you have 5, and one comes back every 30 minutes. A Journey level you don't finish uses one, and so does leaving a level after its first 10 seconds; a win costs nothing, and Survival needs none. A video gives a heart back, three times a day."),
                ("Powers", "in a level come only from the loops you make there. Powers from gifts, chests, videos and the Shop wait in your pocket for Survival: double-tap the water or press pause to use one, up to three a run. Every player starts with a gift of two of each power and a Key."),
            ]),

            ("h2", "Ads"),
            ("ul", [
                ("Between rounds:", "when you move on from the end of a Survival run, or from a level's result from level 10. At most every third round, three minutes apart, never in your first 90 seconds of play and never straight after a video."),
                ("No banners.", "Nothing ever covers the water."),
                ("Videos, only when you choose them:", "+5 loops on a level you're about to lose, carry on a Survival run, a heart when you're out, a free power from pause in Survival, double coins after a level or a run, a doubled Daily gift, and a free power once a day in the Shop."),
            ]),
            ("p", "No ads and the starter pack's ad-free day remove the ads between rounds. The videos you choose stay."),

            ("h2", "Where to find it"),
            ("ul", [
                ("The Shop", "opens from Home's Shop button or the coin counter: upgrades, powers, Keys, a free power once a day, coins and No ads."),
                ("Skins and hearts,", "a page inside the Shop: the Starter pack, heart refills, line skins, All three skins and Restore purchases."),
                ("During play,", "+5 loops on the card when a level runs out of loops, and Buy coins when you're out of hearts."),
            ]),

            ("h2", "Restoring purchases"),
            ("p", "Restore purchases is in Settings, under Account, and on the Shop's Skins and hearts page. It brings back No ads, the three skins and the starter pack (whose coins and powers aren't paid twice)."),
        ],
    },

    # ------------------------------------------------------------------ Rocketoon
    "rocketoon": {
        "lede": "Rocketoon is free to play. No ad starts by itself, and two things can be bought once: all ships, and a credit doubler.",
        "blocks": [
            ("h2", "What you can buy"),
            ("table", ["What", "How you pay", "What you get"], [
                ["All ships", "One payment, yours to keep.", "All six ships at once. Each of them can also be earned by playing."],
                ["Credit doubler", "One payment, yours to keep.", "Every run from then on pays its credits twice, without the ad after the run. Missions, keys and score stay the same."],
            ]),

            ("h2", "Ads, only when you ask for one"),
            ("ul", [
                ("After a defeat:", "watch an ad to go on, once in each run."),
                ("After a run:", "watch an ad to get the credits of that run once more."),
            ]),

            ("h2", "Credits"),
            ("p", "Every run pays credits, and so do missions. Credits are not for sale. They buy two things:"),
            ("table", ["Spend credits on", "Credits"], [
                ["A ship: Interceptor, Guardian, Vanguard, Reactor or Harvester", "500, 1,000, 1,500, 2,200 or 2,800"],
                ["An upgrade, one step up for Repair, Shield, Warp, Multi-fire or Overcharge", "150, 350, 700, then 1,200"],
            ]),
            ("p", "Upgrades work for every ship, and they stay."),

            ("h2", "Keys"),
            ("p", "A key lets you carry on after a defeat, with a full hull. The first time in a run costs one key, the next time two, and so on. You start with three, and earn more by beating motherships and finishing missions."),

            ("h2", "Restoring purchases"),
            ("p", "With the same store account, what you bought comes back by itself on a new installation, or with Restore purchases in Settings."),

            ("h2", "Your credits, keys, ships and upgrades"),
            ("ul", [
                ("No cash value.", "Credits, keys, ships and upgrades are game items."),
                ("Where they are:", "Saved on your phone. On Android, with Google's backup on, they come back by themselves, usually from the last day or so. Without a backup they are gone when you remove the game."),
            ]),
        ],
    },

    # ------------------------------------------------------------------ Cauldrop
    "cauldrop": {
        "lede": "Cauldrop is free to play, and every level can be solved without buying anything. The shop has more helpers for when you're stuck, and one payment that ends the ads between levels for good.",
        "blocks": [
            ("h2", "What you can buy"),
            ("table", ["What", "How you pay", "What you get"], [
                ["8 Rewinds", "A pack. Buy it as often as you like.", "8 Rewinds."],
                ["4 Reveals", "A pack. Buy it as often as you like.", "4 Reveals."],
                ["2 Transfers", "A pack. Buy it as often as you like.", "2 Transfers."],
                ["Mixed Pack", "A pack. Buy it as often as you like.", "8 Rewinds, 4 Reveals and 2 Transfers."],
                ["No Forced Ads", "One payment, yours to keep.", "No more ads between levels. Ads you ask for stay."],
                ["Starter Bundle", "One payment, once.", "8 Rewinds, 4 Reveals and 2 Transfers, and no ads between levels, for good."],
            ]),

            ("h2", "Helpers"),
            ("p", "There are no coins in Cauldrop. There are three helpers, and you earn them by playing. Everyone starts with 3 Rewinds, 2 Reveals and 1 Transfer."),
            ("ul", [
                ("Rewind", "takes back the last step."),
                ("Reveal Path", "shows the way for one potion."),
                ("Transfer", "carries one potion to its cauldron, when the level can still be solved afterwards."),
            ]),
            ("table", ["Earn them free", "You get"], [
                ["Every 10th level you solve for the first time", "1 Rewind"],
                ["Level 50 of each world", "1 Reveal"],
                ["Level 100 of each world", "1 Transfer and 1 Reveal"],
                ["Watching an ad, when a helper is used up", "1 of that helper"],
            ]),

            ("h2", "Ads"),
            ("ul", [
                ("Between levels:", "never before you have solved ten levels, and then only after at least three more solved levels and two minutes of play. Never during a puzzle, and never after a mistake."),
                ("Ads you ask for:", "in the tools, for one more of a helper that is used up. You never have to."),
                ("No banners.", "Nothing ever covers the board."),
            ]),

            ("h2", "Restoring purchases"),
            ("p", "Restore purchases is at the end of the shop. It brings back No Forced Ads, alone or from the Starter Bundle, on a new phone or after a reinstall. Helpers belong to the save on your phone. They come back only with your save, from the backup of your phone."),
        ],
    },
}
