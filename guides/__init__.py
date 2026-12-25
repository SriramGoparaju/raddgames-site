"""Step-by-step guides: a real puzzle solved one picture at a time, plus the tricks.

Every guide is a plain dict that build.py turns into a page of carousels
(one picture and its explanation per slide):

    {
      "title":  "Sudoku, step by step",                 # the page's h1
      "lede":   "One or two sentences under the title.",
      "sections": [
        {
          "id":      "walkthrough",                     # url-safe, unique on the page
          "heading": "Solve one with us",
          "intro":   "One or two sentences before the carousel (optional).",
          "steps": [
            {
              "title":   "The top row is nearly full",  # optional, a few words
              "caption": "Plain text. What the picture shows and WHY the move is right.",
              "svg":     "<svg ...>...</svg>",           # the picture, self-contained
              "alt":     "Short description of the picture for screen readers.",
            },
          ],
        },
      ],
    }

Rules for every picture (`svg`):
  * One self-contained <svg> with a viewBox and no width/height attributes (the page sizes it).
  * No id attributes and no <defs> referenced by id: many pictures share one page.
  * No external images unless they are files under images/ in this repo and referenced
    through the `asset_url` callable passed to the guide builder.
  * Text in the picture uses font-family="Figtree, system-ui, sans-serif".

Every guide module also has a `check()` that raises AssertionError if any
step teaches something false (tools/check_guides.py runs them all).

Where each guide lives:
  guides/inkbloom.py          the eleven Inkbloom puzzles (walk-throughs from lessons.json,
                              tricks from guides/inkbloom_tricks/<slug>.py)
  guides/lumiwire.py          Lumiwire
  guides/shapelings.py        Shapelings
  guides/loopo.py             Loopo
  (Rocketoon has no guide yet)
"""
