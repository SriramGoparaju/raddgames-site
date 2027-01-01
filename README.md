# raddgames.com

The Radd Games studio site: one home for Inkbloom, Lumiwire, Shapelings, Loopo, Rocketoon and Cauldrop.
Plain static files, no framework, no cookies, no trackers, nothing loaded from other companies.

## Build

    pip install pillow
    python build.py                 # writes docs/ (what GitHub Pages serves)
    python build.py preview --preview   # a copy you can open from disk: preview/index.html

The build stops if any link or picture in the built pages points at a file that isn't there.

## Where things live

| What | Where |
| --- | --- |
| Words, facts, store links, the support email | `content.py` |
| Lumiwire's and Shapelings' facts (copied from their old sites) | `content_lumiwire.py`, `content_shapelings.py` |
| Privacy policy, terms, delete page for each game | `legal/<game>/` (body only, with `{{EMAIL}}` style placeholders) |
| Inkbloom's eleven how-to pages and its FAQ | `pages/inkbloom/` |
| Step-by-step guides (a real puzzle solved in pictures, then the tricks) | `guides/` (see `guides/AUTHORING.md`) |
| Each game's purchases page (products, currency, ads, restore) | `purchases.py` |
| Pictures (PNG sources; the build makes WebP) | `images/<game>/` |
| Look and scripts ("Gallery": one white look on every page; a game brings only its screenshots, all in the same phone frame, and one accent colour) | `src/site.css`, `src/site.js` |
| Favicon, share cards, files copied as they are | `static/` (drawn by `tools/make_brand.py`) |
| Fonts (self-hosted, SIL Open Font License) | `fonts/` |

## The addresses (don't change these: stores and apps link to them)

    /<game>/                  about the game
    /<game>/how-to-play/
    /<game>/how-to-play/guide/          step by step (Inkbloom: /inkbloom/how-to-play/<puzzle>/guide/)
    /<game>/purchases/                  what the game sells, what it does, and its currency
    /<game>/support/
    /<game>/privacy/
    /<game>/terms/
    /<game>/delete-account/
    /app-ads.txt              one AdMob line for every game

`<game>` is `inkbloom`, `lumiwire`, `shapelings`, `loopo`, `rocketoon` or `cauldrop`. Rocketoon and Cauldrop have no guide yet.

## Common jobs

- **A new game's closed test opens:** a game that is not in any store yet has `"in_testing": False` in `content.py`: no store badges, and "comes next" on the front page. On the day its test opens, set it to `True`, update its `status_note` and its last FAQ, build, push.
- **A game goes live in a store:** in `content.py` set `play_live` / `appstore_live` (and `appstore_url`), build, push.
- **New screenshots:** replace `images/<game>/screen-N.png` (same names), build, push. Captions are in `content.py` (`shots`).
- **A policy changes:** edit `legal/<game>/<page>.html`, update its date, build, push. The same text must be what the store listing links to.
- **A new game:** add a block to `GAMES` in `content.py`, its accent colour in `src/site.css` (`[data-game="<slug>"]`), `hero_shots` and `card_shots` in its block, pictures in `images/<slug>/`, three files in `legal/<slug>/`, then `python tools/make_brand.py` for its share card.
- **Only a game's legal pages must be online** (Google asks for the privacy page before it looks at the first file): a block in `LEGAL_ONLY` in `content.py`, its accent colour, `images/<slug>/icon.png` and three files in `legal/<slug>/`. Nothing else on the site names the game. Later its block moves to `GAMES`. Little Hearth is there since 1 January 2027.
- **A game's shop changes** (a new product, a new price rule, a currency cost): edit its block in `purchases.py`, build, push. Keep it to what the game's code does; prices stay out (the stores set them per country).
- **The support email:** `SUPPORT_EMAIL` in `content.py`. It appears on every page and in every policy.

## Step-by-step guides

Every How to play page links to a guide: a real puzzle from the game solved one picture at a time,
with the reason for every move, then the tricks, each as a short carousel. The pictures are SVG,
drawn by the build from data, so they stay sharp and match the game.

- Inkbloom: the boards come from the app's own lessons. `guides/lessons.json` is exported from the
  Inkbloom repo with `tools/export_lessons.ts` (run it with the Inkbloom repo's `tsx`). The website's
  captions and the tricks are in `guides/inkbloom_tricks/<puzzle>.py`; the drawing is `guides/lessonboard.py`.
- Lumiwire, Shapelings, Loopo: `guides/<game>.py` (content, pictures and checks in one file).
- `python tools/check_guides.py` proves every picture teaches something true (each guide's `check()`).
  Run it after changing a guide.

## Legal texts

The policies, terms and delete pages were carried over on 26 November 2026 from each game's own site
(inkbloompuzzles.com, lumiwire-site, shapelings-site, loopo-privacy), word for word. Only the contact address changed.
Rocketoon's, Cauldrop's and Little Hearth's were written for this site in their own repositories (`space-shooter` and `potion-routing`, `store/site/legal`; `little-hearth`, `docs/store/site/legal`), so they have no "this page moved" note (`"legal_moved": False`).

## The look (redesigned 26 November 2026)

Option 1, "Gallery", chosen by Sriram from five options. Rules that keep it coherent:

- One header, one footer, one type pair (Bricolage Grotesque for headings, Figtree for text) and one phone frame on every page.
- A game never changes the page colours. It brings its screenshots and one accent colour, used only for the dot before its kind label, the underline under the current tab, and its share card.
- Screenshots sit in a carousel inside the page width, with arrows, dots and a "1–4 of 8" count. Four at a time on a computer, one at a time on a phone. Every screenshot is a plain phone screen; the site draws the frame.
