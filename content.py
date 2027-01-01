"""The words and facts on raddgames.com (build.py lays them out).

Keep every claim true to the build that is in players' hands. Each game's facts
come from its own project: Inkbloom (Projects/inkbloom, docs/store-listing.md),
Lumiwire (content_lumiwire.py, copied from lumiwire-site), Shapelings
(content_shapelings.py, copied from shapelings-site), Loopo (its round 3 code, build 15) and
Rocketoon (Projects/space-shooter, store/). Cauldrop (Projects/potion-routing, store/).
"""
import content_lumiwire as lw
import content_shapelings as sh

SITE_NAME = "Radd Games"
SITE_ORIGIN = "https://raddgames.com"
SUPPORT_EMAIL = "support@raddgames.com"   # Cloudflare Email Routing -> the owner's inbox. Test it before go-live.
PUBLISHER = "Sriram Goparaju"                # the real name: only where the law or the stores need it
ALIAS = "Radd"                               # the name everything else uses (two d's, never "Raddi")
COUNTRY = "India"
YEAR = "2026"
MOVED = "26 November 2026"                # the day the legal pages moved to raddgames.com

# Legal pages revised after the move, to match the apps (approved 1 December 2026: _command-post/projects/legal-updates-2026-12-01.md). The end note on each page says so.
LEGAL_REVISED = {
    "inkbloom": {"terms": "31 December 2026", "privacy": "1 January 2027", "delete-account": "31 December 2026"},   # 31 Dec: eight corrected sentences
    "lumiwire": {"terms": "21 December 2026", "privacy": "1 January 2027", "delete-account": "4 December 2026"},   # 21 Dec: Ad breaks by time, Skip with hints for everyone (vc12); 1 Jan: the ad choice in some US states
    "shapelings": {"terms": "3 December 2026", "privacy": "1 January 2027", "delete-account": "3 December 2026"},   # 3 Dec: hints are the one currency (vc4); 1 Jan: the ad choice in some US states
    "loopo": {"terms": "28 December 2026", "privacy": "31 December 2026", "delete-account": "28 December 2026"},   # build 17: player ID, Skins and hearts, no So close! offer
}


# AdMob's line for every Radd Games app (one publisher account).
APP_ADS = "google.com, pub-8395918704114267, DIRECT, f08c47fec0942fa0"

TICKER = ["Six games", "Zero homework", "No ads mid-puzzle", "No sign-up", "One more level",
          "OK, one more", "Made in India", "Powered by tea"]

HOUSE_RULES = [
    ("No ads in the middle of a puzzle.",
     "Ads that start by themselves wait for a natural pause, like the end of a level, and you can pay once to switch them off. In Rocketoon no ad starts by itself."),
    ("No sign-up. Not even a tiny one.",
     "No email, no password, no profile picture. Open the game and play."),
    ("Your data, your call.",
     "Every game says plainly what it collects and gives you a way to delete it. The links are at the bottom of every page."),
    ("A real person reads the inbox.",
     "Stuck, confused, or found a bug wearing a tiny hat? Write to us. We usually reply within two working days."),
]

# Each game: where it stands in the stores. Flip the *_live flags on launch day and rebuild.
GAMES = [
    {
        "slug": "inkbloom",
        "name": "Inkbloom",
        "full": "Inkbloom: Nonogram Puzzles",
        "genre": "Daily logic puzzles",
        "tagline": "A calm page of puzzles, every day.",
        "blurb": "Eight fresh puzzles every day, drawn from eleven logic games: nonogram, sudoku, word search and more. "
                 "No timers shouting at you, and no ads while you solve.",
        "goofy": "For people who solve to think. And to avoid the dishes.",
        "facts": [("11", "logic games"), ("8", "new puzzles a day"), ("2,365", "puzzles that play offline")],
        "status": "On Google Play",
        "status_note": "Out now on Android. The iPhone version is still in testing.",
        "play_id": "com.inkbloom.app", "play_live": True,
        "appstore_url": "", "appstore_live": False,
        "shots": [
            ("screen-1", "The Library: one card for each of the eleven games."),
            ("screen-3", "A nonogram part-way through: the numbers describe a hidden picture."),
            ("screen-4", "A solved nonogram. It's a bear!"),
            ("screen-6", "Today's page: eight puzzles, new every day."),
            ("screen-5", "Sudoku with the number lock on 5."),
            ("screen-7", "Word search: one theme, hidden eight ways."),
            ("screen-2", "A track page: carry on where you left off."),
            ("screen-8", "Killer sudoku in the Evening Ink theme."),
        ],
        "hero_shot": "screen-3",
        "hero_shots": ("screen-3", "screen-6"),   # the two phones at the top of the game page
        "card_shots": ("screen-1", "screen-3"),   # the two phones on the home page card
        "framed": True,
        "features": [
            ("One page a day", "A fresh page arrives every day with eight puzzles on it: four easy, three medium and one hard. Solve all eight and the day is perfect."),
            ("Keep the streak", "Perfect days build a streak, the only number the app asks you to care about. Miss a day and it says so kindly, once."),
            ("Plays anywhere", "Every puzzle is on your phone before you open it. Plane, train or basement: no signal needed. Progress syncs when you're back online."),
            ("A Library that doesn't run out", "Over two thousand puzzles across eleven games and three difficulties. The first fifteen in every track are free."),
            ("Compete only if you want to", "Leaderboards are there if you go looking. You see a percentile, like \"top 20% today\", never a rank thrown at you."),
            ("Ads that know their place", "No ad ever interrupts a puzzle. A small banner sits at the foot of some screens, and the Library's ads wait between puzzles. Go ad-free any time."),
            ("Easy on the eyes", "Two themes, Morning Paper and Evening Ink, in warm paper tones rather than glare. Type sized for reading."),
        ],
        "how_intro": "Inkbloom has eleven games. Five are on every daily page and the other six take turns. Pick one for its rules, controls and tips.",
        "delete_label": "Delete your account",
        "legal_dates": {},   # the dates are inside the carried-over texts
    },
    {
        "slug": "lumiwire",
        "name": "Lumiwire",
        "full": "Lumiwire: Connect Wire Puzzle",
        "genre": "Wire puzzle",
        "tagline": "Join every pair. Cross nothing. Fill the board.",
        "blurb": "A calm circuit puzzle. Drag a wire from each socket to its twin, never cross another wire, and cover every cell. "
                 "Every board has exactly one answer, so careful thinking always gets you there.",
        "goofy": "Like untangling your earphones, except this time you win.",
        "facts": [("750", "levels in fifteen chapters"), ("1", "answer for every board"), ("60", "seconds in a Blitz round")],
        "status": "On Google Play",
        "status_note": "Out now on Android. iPhone to follow.",
        "play_id": "com.lumiwire.app", "play_live": True,
        "appstore_url": "", "appstore_live": False,
        "shots": [
            ("screen-1", "Join every pair. Cross nothing."),
            ("screen-3", "No joined wire redrawn? That's Perfect."),
            ("screen-2", "The Daily puzzle, in Classic's dark mode."),
            ("screen-4", "750 levels in fifteen chapters."),
            ("screen-5", "Nine themes: three to earn, six in one pack."),
            ("screen-6", "Neon, one of the six premium themes."),
            ("screen-7", "Blueprint: beat the chapter 1 boss to earn it."),
            ("screen-8", "Hints when you want them."),
        ],
        "hero_shot": "screen-1",
        "hero_shots": ("screen-1", "screen-3"),
        "card_shots": ("screen-1", "screen-4"),
        "framed": True,    # plain phone screenshots (store/raw/phone), drawn in the site's phone frame
        "features": lw.FEATURES,
        "rules": lw.RULES,
        "obstacles": [(o["name"], o["chapter"], o["level"], o["rule"]) for o in lw.OBSTACLES],
        "perfect": lw.PERFECT,
        "hints_from": lw.HINTS_FROM,
        "modes": lw.MODES,
        "chapters": lw.CHAPTERS,
        "faq": lw.FAQ,
        "delete_label": "Delete your account",
        "legal_dates": {"privacy": lw.PRIVACY_UPDATED, "terms": lw.UPDATED, "delete-account": lw.DELETE_UPDATED},
        "shop_live": lw.SHOP_LIVE,
    },
    {
        "slug": "shapelings",
        "name": "Shapelings",
        "full": "Shapelings: Block Puzzle",
        "genre": "Block jigsaw",
        "tagline": "Every piece fits. You just have to find where.",
        "blurb": "1,320 calm block puzzles in 22 worlds, and a new one every day. Drag candy-coloured pieces into a shape "
                 "until it is full. Every puzzle has an answer, and you never have to rush.",
        "goofy": "Tetris's calmer cousin, who brought snacks.",
        "facts": [("1,320", "levels in 22 worlds"), ("3", "grids: squares, triangles, hexagons"), ("1", "Daily puzzle, same for everyone")],
        "status": "On Google Play",
        "status_note": "Out now on Android. iPhone to follow.",
        "play_id": "com.shapelings.app", "play_live": True,
        "appstore_url": "", "appstore_live": False,
        "shots": [
            ("screen-1", "Drag the pieces in until the shape is full. The first levels are very easy."),
            ("screen-2", "Gumdrop Peaks: tap a piece with the turn arrow to turn it."),
            ("screen-3", "Every puzzle shows how hard it is. This hexagon one is Medium."),
            ("screen-4", "The Journey: 1,320 levels in 22 worlds, each with its own candy landscape."),
            ("screen-5", "Jelly Lagoon: a dot takes only a piece of its own colour and symbol."),
            ("screen-6", "The Challenge pack: 196 tough puzzles, and a badge for every 25."),
            ("screen-7", "Twelve candy styles for your pieces. You earn them by playing."),
        ],
        "hero_shot": "screen-1",
        "hero_shots": ("screen-1", "screen-3"),
        "card_shots": ("screen-1", "screen-4"),
        "framed": True,
        "features": sh.FEATURES,
        "rules": sh.RULES,
        "faq": sh.FAQ,
        "delete_label": "Delete your data",
        "legal_dates": {"privacy": sh.PRIVACY_UPDATED, "terms": sh.UPDATED, "delete-account": sh.DELETE_UPDATED},
    },
    {
        "slug": "loopo",
        "name": "Loopo",
        "full": "Loopo",
        "genre": "Bubble arcade",
        "tagline": "Draw a loop. Pop the bubbles.",
        "blurb": "Bubbles rest on calm water. Loop a group of one colour and they pop. "
                 "150 levels give you a number of loops, not a timer, with powers to earn and 18 obstacles to meet.",
        "goofy": "Lasso practice for people who don't own a horse.",
        "facts": [("1", "finger is all you need"), ("150", "levels in 15 ponds"), ("18", "obstacles, one at a time")],
        "status": "On Google Play",
        "status_note": "Out now on Android. iPhone to follow.",
        "play_id": "com.loopo.app", "play_live": True,
        "appstore_url": "", "appstore_live": False,
        "shots": [
            ("screen-1", "Loop a group of one colour and it pops. Nine in one loop leave a Colour bubble here."),
            ("screen-2", "Two Colour bubbles and a Dart: loop powers together for a bigger blast."),
            ("screen-3", "The Journey map: 150 levels in 15 ponds, with chests along the way."),
            ("screen-4", "Every new obstacle starts with a short demo. This one is the urchin."),
            ("screen-5", "Goal met: the loops you have left fly as darts and add to your score."),
            ("screen-6", "Survival: endless and in real time. Keep the water under 30 bubbles."),
        ],
        "hero_shot": "screen-1",
        "hero_shots": ("screen-1", "screen-2"),
        "card_shots": ("screen-1", "screen-2"),
        "framed": True,
        "features": [
            ("One finger, one rule", "Draw a loop around bubbles of one colour. That's the whole game, and it's surprisingly hard to stop."),
            ("Calm water, no timer", "The bubbles rest and wait for you. Each level gives you a number of loops instead of a clock, so look before you draw."),
            ("150 levels, 18 obstacles", "Fish to free, ice to crack, urchins to steer round, dark water and more, each brought in with a short demo. Every 20th level is a puffer fish boss."),
            ("Powers and chain reactions", "Big loops earn a Dart, a Bomb, a Colour bubble or Lightning, and Paint turns up as you play. Loop powers together for a bigger blast. Four touching bubbles of one colour pop by themselves."),
            ("Loops to spare fly as darts", "Meet the goal and every loop you have left becomes a dart across the board, adding to your score. On a first win they pay bonus coins, to spend in the Upgrades shop."),
            ("Survival for one more go", "Endless and real time, on the same rules and with your upgrades. Keep the water under 30 bubbles, and chase this week's best score."),
            ("Ads when you choose", "Videos for a reward only play when you ask for one. A short ad may show between rounds, and one purchase removes those."),
        ],
        "rules": [
            "Bubbles rest on calm water. Draw a loop around bubbles of one colour and lift your finger: they pop.",
            "One colour per loop. If another colour is inside, nothing pops and the loop costs nothing, so just try again.",
            "Each level gives you a goal and a number of loops. Meet the goal before the loops run out for one star; a higher score earns two or three.",
            "A loop doesn't have to be neat. Finish close to where you started and it closes itself.",
            "Draw a loop tight round its bubbles and it says PERFECT: that loop scores one and a half times the points. "
            "In a level, points decide your stars; in Survival they are your score.",
            "Big loops leave powers behind, and four bubbles of one colour that end up touching pop by themselves.",
            "Never loop an urchin, the spiky one with the frown. In a level it costs two loops; in Survival it ends the run.",
        ],
        "powers": [
            ("power-dart", "Dart", "Four bubbles of one colour in one loop leave one. Loop it and it flies off, bouncing round the board and popping the bubbles it touches."),
            ("power-bomb", "Bomb", "Five in one loop leave one. It pops every bubble in its circle, whatever the colour, and breaks stone."),
            ("power-colour", "Colour bubble", "Six in one loop leave one. Loop it with a colour and every bubble of that colour pops, wherever it is."),
            ("power-lightning", "Lightning", "From level 9, seven in one loop leave it. It jumps through the nearest bubbles and pops each one."),
            ("power-paint", "Paint", "From level 8, it turns up every few loops. Loop it with a colour and the bubbles around it turn that colour, ready for one big loop."),
        ],
        "pocket": "In a level you use only the powers you earn there. Powers from chests, gifts and the Shop wait in your pocket for Survival: "
                  "double-tap the water, or press pause, to use one, up to three a run. Upgrades, bought with coins, make every power stronger in both modes.",
        "extras": [
            ("urchin", "Urchin", "Nothing pops it. In a level, a loop with an urchin inside pops nothing and costs two loops; in Survival it ends the run."),
            ("coin", "Gold", "A coin bubble. In Survival, catch it in any loop and it pays 3 coins."),
            ("key", "Key", "Carries on a Survival run that has just ended, with your score kept."),
            ("star", "Stars", "Every Journey level gives one to three. Meet the goal for one; reach the level's two score lines for two and three. The lines are on the card before you play and on a thin bar at the top. Loops you have left fly as darts and add to your score."),
        ],
        "modes": [
            ("Journey", "150 levels on a map, in 15 ponds of 10. Each level has a goal and a number of loops, with no timer, and every 20th is a puffer fish boss. "
                        "Out of loops? Take +5 loops for coins or a video, or try again. A level you don't finish uses a heart; hearts come back with time."),
            ("Survival", "Real time and endless, on the same rules, with your powers and upgrades. Bubbles keep coming and things speed up. "
                         "If 30 bubbles crowd the water for three seconds, the run is over. Your best score of the week goes on the Ranks board."),
        ],
        "obstacles": [
            ("Fish", 11, "Loop a fish bubble with others of its colour to set the fish free."),
            ("Seaweed", 16, "Pop bubbles on or beside a patch to clear it."),
            ("Puffer fish boss", 20, "Pop bubbles next to the puffer to take its number down, and get it to 0 before your loops run out. Every 20th level."),
            ("Ice", 21, "The first loop cracks the ice. The next loop pops it."),
            ("Stone", 26, "You can't loop a stone. Only a power can break it."),
            ("Countdown bubble", 31, "It drops by 1 after each loop. At 0 it costs you 2 loops."),
            ("Pearl clams", 36, "A clam opens every other loop. Pop bubbles beside an open clam to take its pearl."),
            ("Urchins", 41, "Never loop round one: it costs 2 loops. Go past it."),
            ("Nets", 46, "Your line stops at a net. Loop round the whole net instead."),
            ("Thick seaweed", 51, "It needs two pops beside it to clear."),
            ("Coral walls", 56, "A loop can't cross a coral wall. Loop on one side."),
            ("Mystery bubbles", 61, "A ? bubble hides its colour until a bubble beside it pops."),
            ("Geysers", 66, "After each loop a geyser adds a bubble of its colour."),
            ("Whirlpools", 71, "After each loop a whirlpool turns, carrying its bubbles round."),
            ("Moving water", 76, "After each loop the water moves bubbles one step along its arrows."),
            ("Chained pairs", 81, "Loop both chained bubbles together to set them free."),
            ("Shrinking walls", 86, "Every few loops the walls close in a little."),
            ("Dark water", 91, "You only see colours near your last loop."),
        ],
        "faq": [
            ("I drew a loop and nothing popped. Why?",
             "A loop pops only when every bubble inside it is the same colour. If a bubble of another colour is inside, the loop flashes red and nothing pops. "
             "A loop that pops nothing costs no loop, so draw again and leave the odd one out. A loop across a coral wall, or round a hidden mystery bubble, does the same."),
            ("I played the test version. Why am I back at level 1?",
             "The Journey was rebuilt in December 2026, before Loopo came out: 150 new levels on new rules, so everyone who tested it earlier starts again at level 1. "
             "Your coins, hearts, purchases and name are kept."),
            ("What happens when I run out of loops?",
             "The level stops. Take +5 loops for coins or by watching a video and carry on, or try again. A level you don't finish uses a heart."),
            ("How do hearts work?",
             "You have five. A Journey level you don't finish uses one, a win costs none, and one comes back every 30 minutes. You can also buy a refill with coins. "
             "Survival never uses hearts, so you can always play that while you wait."),
            ("What are the powers, and how do I get them?",
             "Dart, Bomb, Colour bubble, Lightning and Paint. In a level, a loop of 4 bubbles of one colour leaves a Dart, 5 a Bomb, 6 a Colour bubble and, from level 9, 7 Lightning; "
             "from level 8, Paint turns up every few loops. The pops a power makes can earn one more. Powers from chests, gifts and the Shop wait in your pocket for Survival."),
            ("What does PERFECT mean?",
             "A loop drawn tight round the bubbles it pops (two or more) says PERFECT, and that loop scores one and a half times the points. "
             "In the Journey, points decide your stars: meet the goal for one, and reach the level's two score lines for two and three. Coins come from clears, new stars and the win's darts. "
             "In Survival, points are your score for the Ranks board, and they pay coins: 1 for every 1,500, up to 15 a run with Gold."),
            ("What are upgrades?",
             "Five tracks in the Shop, bought with coins: Dart time, Bomb blast, Lightning, Paint and Colour bubble. Each step makes that power stronger in every level and in Survival."),
            ("Do I need an account?",
             "No. Loopo has no sign-up and no login. The game gives you an anonymous player ID so your progress can be backed up; the privacy policy has the details."),
            ("How do I delete my data?",
             "Loopo has no accounts, so deletion is done by email. The delete-your-data page explains what to send and what is removed."),
            ("Loopo looks different from the pictures here.",
             "This page describes the first public version, from December 2026. If yours looks different, look for an update on Google Play. If it still does, write to us."),
        ],
        "delete_label": "Delete your data",
        "legal_dates": {},
    },
    {
        # Facts, texts and pictures: the game's repository (space-shooter), store/site/README.md and store/google-play.md.
        "slug": "rocketoon",
        "name": "Rocketoon",
        "full": "Rocketoon: Space Shooter",
        "genre": "Space shooter",
        "tagline": "Slide. Dodge. Blast.",
        "blurb": "A cartoon space shooter for one finger. Your ship flies where your finger is and fires by itself. "
                 "Slip between the bullets and beat three alien bosses in every sector.",
        "goofy": "I dodged everything. Except the asteroid. And the other asteroid.",
        "facts": [("1", "finger is all you need"), ("6", "ships to earn"), ("10", "painted regions")],
        "status": "In closed testing",
        "status_note": "In closed testing on Android since 28 December 2026. Pictures and rules here describe the current build.",
        "play_id": "com.rocketoon.app", "play_live": False,
        "appstore_url": "", "appstore_live": False,
        "in_testing": True,   # its closed test opened on 28 December 2026
        "shots": [
            ("screen-1", "Slide to fly. The ship fires by itself, and you slip between the bullets."),
            ("screen-2", "The mothership, the last of the three bosses in every sector."),
            ("screen-3", "Beaten aliens and rocks can leave a power behind. Catch it."),
            ("screen-4", "Six ships: you start with the Pioneer and earn the others."),
            ("screen-5", "Upgrades make the five powers stronger, for every ship."),
            ("screen-6", "Home: three missions are open at any time."),
        ],
        "hero_shot": "screen-2",
        "hero_shots": ("screen-6", "screen-2"),
        "card_shots": ("screen-6", "screen-1"),
        "framed": True,
        "features": [
            ("Three bosses in every sector", "First the leader, then the commander, then the mothership, each behind a shield. They load their guns where you can see it. Beat the mothership and the next sector begins, a little harder."),
            ("One finger, one special", "Slide to fly. The special fills up while you play. Lift your finger, press, hold still and lift again: it flies. Prefer a button? Choose one in the settings."),
            ("Powers to catch", "Repair, Shield, Warp, Multi-fire and Overcharge. Credits make each of them stronger, for every ship and for good."),
            ("Six ships, six ways to play", "Start with the dependable Pioneer, then unlock the others with credits. Every ship can be earned by playing."),
            ("Ten regions", "From the Deep frontier through the Asteroid belt and the Frozen orbit to the Dark fleet: every region has its own painted sky and its own obstacles."),
            ("Made to be comfortable", "Switch sound, music, vibration and screen shake on or off, one by one. \"Less motion\" calms the picture."),
            ("Plays offline", "No account, no sign-up. No ad starts by itself. Your game is saved on your phone."),
        ],
        "rules": [
            "Slide your finger to fly. The ship fires by itself.",
            "Slip between the bullets and shoot down aliens and rocks. A hit costs hull, and when the hull is gone the run is over.",
            "Three bosses block the way in every sector: the leader, the commander and the mothership. Beat the mothership and the next sector begins.",
            "The special fills up while you play. When it is ready, lift your finger, press, hold still and lift again: it flies. Or choose a button for it in the settings, on the left or on the right.",
            "Catch the powers that beaten aliens and rocks leave behind.",
            "There is no last level. Every sector is a little harder than the one before. How far can you get?",
        ],
        "powers": [
            ("Repair", "Gives back hull."),
            ("Shield", "Takes one hit of any strength."),
            ("Warp", "Flies ahead, and nothing can hit you."),
            ("Multi-fire", "Shoots to the sides and back as well."),
            ("Overcharge", "Refills the special three times as fast."),
        ],
        "ships": [   # name, strength, weakness: as the game's Ships screen says them
            ("Pioneer", "Balanced and dependable. Yours from the start.", "No speciality"),
            ("Interceptor", "Small target, fast twin shots", "Fragile hull"),
            ("Guardian", "Strong hull, a shield in every new sector", "Large target, slow fire"),
            ("Vanguard", "Special flies through several targets", "Narrow fire, slow refill"),
            ("Reactor", "Special is ready sooner, larger pulse", "Slower ordinary fire"),
            ("Harvester", "Wide shots, wide pickup reach, more credits", "Weak against one target"),
        ],
        "extras": [
            ("Credits", "Every run pays credits, and so do missions. Spend them on ships and on upgrades of the five powers."),
            ("Missions", "Three are open at any time. Finish one and another takes its place."),
            ("Keys", "A key lets you carry on after a defeat, with a full hull. The first time in a run costs one key, the next time two, and so on. You start with three and earn more by beating motherships and finishing missions."),
        ],
        "faq": [
            ("How do I fire the special?",
             "Wait until it is full. Then lift your finger, press, hold still and lift again. If you prefer a button, open Settings, choose Button, and put it on the left or on the right."),
            ("The game is too restless for me. Can I calm it?",
             "Yes. In Settings, switch on Less motion for calmer stars and explosions, and switch off Screen shake and Vibration if you like. Sound and music have their own switches."),
            ("How do I pause?",
             "Tap the pause button at the top right. Leaving the app pauses the run too, and it goes on only when you tap. If you end a run, you keep everything it earned."),
            ("How do I get the other ships?",
             "With credits, which you earn in every run and with missions. Or get all ships at once in the shop."),
            ("Do I need an account, or the internet?",
             "Neither. There is no sign-up, and the game plays offline. Only the ads and the shop need the internet."),
            ("I have a new phone. Can I move my progress?",
             "On Android, if Google's backup is on in your phone's settings, your progress comes back by itself, usually from the last day or so. Without it, your progress is gone when you remove the game. "
             "What you bought comes back from the store. On an iPhone your progress comes back when you set up a phone from your backup."),
            ("How do I delete my data?",
             "Want your record at RevenueCat deleted too? Copy your player number in Settings, Privacy first. Then uninstall the game, or clear its storage. The delete-your-data page shows the steps."),
            ("When can I play it?",
             "On Android, now, as a tester: the closed test on Google Play is open. Write to us with the Gmail address you use there, and we send you the link. The iPhone version comes later."),
        ],
        "delete_label": "Delete your data",
        "legal_dates": {},
        "legal_moved": False,   # written for raddgames.com, so no "this page moved" note
        "legal_descs": {"privacy": "What Rocketoon saves on your phone, what Google and RevenueCat receive, and how to delete it."},
    },
    {
        # Facts, texts and pictures: the game's repository (potion-routing), store/site/README.md and store/google-play.md.
        "slug": "cauldrop",
        "name": "Cauldrop",
        "full": "Cauldrop: Potion Puzzle",
        "genre": "Logic puzzle",
        "tagline": "Pour. Turn. Think.",
        "blurb": "A calm logic puzzle about potions and pipes. Open the flasks, turn the crystals and bring every colour "
                 "to its own cauldron, without letting two of them meet.",
        "goofy": "I only wanted to pour one. Now there are three, and they are not friends.",
        "facts": [("300", "levels in three worlds"), ("0", "countdowns, and no lives"), ("3", "helpers for when you're stuck")],
        "status": "In the workshop",
        "status_note": "Not in the stores yet: the first closed test on Android is being prepared. Pictures and rules here describe the current build.",
        "play_id": "com.cauldrop.app", "play_live": False,
        "appstore_url": "", "appstore_live": False,
        "in_testing": False,   # True on the day its closed test opens on Google Play (then update status_note too)
        "shots": [
            ("screen-1", "Tap a crystal to change where the pipe leads, and watch the potion run there."),
            ("screen-2", "Three colours share the same pipes. Who goes first?"),
            ("screen-3", "Later boards bring circles that hold potion, gates and more."),
            ("screen-4", "Three worlds, each with a winding path of 100 levels."),
            ("screen-5", "Every potion in its own cauldron: brew complete."),
            ("screen-6", "Home, in a garden at night."),
        ],
        "hero_shot": "screen-2",
        "hero_shots": ("screen-6", "screen-2"),
        "card_shots": ("screen-6", "screen-1"),
        "framed": True,
        "features": [
            ("Tap, then watch", "Tap a flask to pour. Tap a crystal to change where the pipe leads. The potion runs down through the glass, and you see where every drop goes."),
            ("The order is the puzzle", "Two colours must never meet. The thinking is in what you do first."),
            ("300 levels in three worlds", "The Elder Grove, Moonlit Ruins and Crystal Caverns, in one garden at night. You begin with a single potion. Later, three colours share the same pipes and take their turns."),
            ("No hurry", "No countdown and no lives. Think as long as you like, and start a level again as often as you want."),
            ("Help when you want it", "Rewind, Reveal Path and Transfer get you out of a corner. You start with a few of each and earn more by solving levels. Every level can be solved without them."),
            ("Easy to read", "Each colour also has its own sign: a leaf, a moon or a flower. Settings give you less motion, stronger contrast, and separate switches for sound, music and vibration."),
            ("Plays offline", "No account and no sign-up. The puzzles work without the internet, and your game is saved on your phone."),
        ],
        "rules": [
            "Every colour has one cauldron it belongs to. Bring each potion there.",
            "Tap a flask to pour it. The potion runs down through the pipes by itself.",
            "Tap a crystal to turn it: that changes where the pipe leads.",
            "Two colours must never meet, and no potion may end in the wrong cauldron. Think about who goes first.",
            "If it goes wrong, nothing is lost: start the level again, or take back a step with a Rewind.",
        ],
        "ideas": [
            ("Flasks in the way", "A flask blocks the pipe until it is empty."),
            ("Circles", "They hold the potion until you tap them."),
            ("Signs", "Only the potion with the same sign may pass."),
            ("Locks", "The right potion opens them."),
            ("Linked crystals", "They turn together."),
            ("Portals", "What goes in at one comes out at the other."),
            ("Counting cauldrons", "They need only so many drops."),
            ("Thin pipes", "They break after a few uses."),
            ("Pressure gates", "They are open while their circle is full."),
        ],
        "helpers": [
            ("Rewind", "Takes back the last step."),
            ("Reveal Path", "Shows the way for one potion."),
            ("Transfer", "Carries one potion to its cauldron, when the level can still be solved afterwards."),
        ],
        "faq": [
            ("I'm stuck. What can I do?",
             "Start the level again as often as you like: it costs nothing. Or open the tools at the top right: Rewind takes back a step, Reveal Path shows the way for one potion, and Transfer carries one potion to its cauldron."),
            ("How do I get more helpers?",
             "You start with 3 Rewinds, 2 Reveals and 1 Transfer. Every tenth level you solve gives a Rewind. Level 50 of each world gives a Reveal, and level 100 a Transfer and a Reveal. When one is used up, you can watch an ad for one more, or buy a pack in the shop."),
            ("When do ads come?",
             "Never during a puzzle, and never before you have solved ten levels. After that an ad can come between two levels. \"No Forced Ads\" in the shop ends them for good; ads you ask for stay."),
            ("I bought No Forced Ads. How do I get it on a new phone?",
             "Open the shop and tap Restore purchases, with the same store account. That does not bring helpers back: they come back only with your save."),
            ("I paid, but nothing came.",
             "Some payments take a while. What you bought comes by itself as soon as the store confirms it; open the game with the internet on. If it is still missing after a day, write to us with the order number from your receipt."),
            ("I find it hard to tell the colours apart.",
             "Each colour also has its own sign: a leaf, a moon or a flower, on the flasks and on the cauldrons. Settings also has a switch for stronger contrast."),
            ("Do I need an account, or the internet?",
             "Neither, to play. The internet is only used for ads and purchases; the game also asks at the first start what you own."),
            ("I have a new phone. Can I move my progress?",
             "On Android, if Google's backup is on in your phone's settings, your progress comes back by itself, usually from the last day or so. If you copy your old phone straight to a new one, the save can move with it. On an iPhone, the save can be part of the backup of your phone, if you have switched backups on. "
             "Without a backup, the save is gone when you uninstall the game or clear its data. We have no copy."),
            ("How do I delete my data?",
             "First keep your player number: it is in the game, in Settings, under Privacy. With it we can delete your record at RevenueCat, also if you never bought anything. Then uninstall the game, or clear its storage in the settings of your phone. If your phone's backup is on, a copy can stay in it until you delete it there. The delete-your-data page shows the steps, and what Google and RevenueCat keep."),
            ("When can I play it?",
             "Cauldrop is not in the stores yet. A closed test on Android comes first. Write to us if you would like to join it."),
        ],
        "delete_label": "Delete your data",
        "legal_dates": {},
        "legal_moved": False,   # written for raddgames.com, so no "this page moved" note
    },
]

# Games whose privacy, terms and delete page must be online before the game itself is shown here: the store and the
# app link to these three addresses. Nothing else on the site names or links them. When the game gets its own pages,
# its block moves to GAMES ("A new game" in README.md).
LEGAL_ONLY = [
    {
        # Texts: the game's repository (little-hearth), docs/store/site/legal.
        "slug": "little-hearth",
        "name": "Little Hearth",
        "delete_label": "Delete your data",
        "legal_dates": {},
        "legal_moved": False,   # written for raddgames.com, so no "this page moved" note
        "legal_only": True,
    },
]

BY_SLUG = {g["slug"]: g for g in GAMES}

LEGAL_TITLES = {
    "privacy": ("Privacy policy", "privacy policy"),
    "terms": ("Terms of use", "terms of use"),
    "delete-account": (None, None),   # uses the game's delete_label
}
