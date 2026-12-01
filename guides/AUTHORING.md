# Writing a step-by-step guide

Each game's "How to play" page stays short: the rules and a few tips. Beside it, a
**step-by-step guide** page teaches by showing. A real puzzle from the game is solved one
picture at a time in a carousel, with a short explanation of *why* each move is right.
After that come the tricks, each as its own short carousel.

The page format (a guide dict) is described in `guides/__init__.py`. This file is about
the content.

## What every guide has

1. **"Solve one with us"**: one real puzzle from the game, from the first picture to the
   finished board. Each picture shows one move (or one small group of moves that follow
   from the same reason). The caption says what to look at, why the move is forced or
   sensible, and what was placed.
2. **The tricks**: 3 to 6 short carousels, one per trick, each with 2 to 4 pictures:
   - *spot it*: the squares that matter are highlighted;
   - *reason*: candidates pencilled in, squares crossed out, the clash shown;
   - *play it*: the move made.
   The tricks should cover the tips on the game's How to play page, in more depth.

## Pictures

- Draw them in the game's own look (its colours and shapes), so a player recognises
  the board. Inkbloom pictures use `guides/lessonboard.py`, which draws the app's own
  lesson boards.
- A picture shows only what the caption talks about. Highlight the squares the caption
  names, and nothing else.
- Newly placed answers are drawn the way the game draws a player's entry (sage digits
  in Inkbloom).
- Keep boards small enough to read on a phone: up to 9×9 for Sudoku-like grids. For
  bigger games, prefer a smaller real level, or a part of a board.

## Captions

- Plain text, 1 to 3 short sentences, about 45 words at most.
- Explain the logic: "This row already has a 4, so…", "Only 9 is in both pairs, so…".
  Never just "Place a 4 here."
- Use the game's own words: Inkbloom says *square*, Lumiwire and Shapelings say *cell*.
- British spelling (colour, centre). No em dashes: use a full stop, a colon or a comma.
- Use controls the game really has (tap, long-press, drag) and nothing else.
- A step can have a `title` of a few words ("The only place for a 7").

## Truth

Every guide module has a `check()` that fails if any picture teaches something false.
Check the *reason* the caption gives, not just the answer. For example: if a caption
says "only one square in this box can take a 5", compute the candidates and assert
exactly that. Walk-throughs must end on a board that is a valid, complete solution, and
every step must agree with that solution. Run all checks with
`python tools/check_guides.py`.
