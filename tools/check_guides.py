"""Run every guide's check(): no picture may teach something false.

    python tools/check_guides.py

Each guide module proves its own claims (see guides/AUTHORING.md). This also checks every
picture is well-formed SVG that follows the page rules in guides/__init__.py.
"""

import os
import re
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def svg_rules(where, svg):
    root = ET.fromstring(svg)
    assert root.tag.endswith("svg"), f"{where}: not an <svg>"
    assert root.get("viewBox"), f"{where}: no viewBox"
    assert root.get("width") is None and root.get("height") is None, f"{where}: <svg> has width/height"
    assert not re.search(r'\sid="', svg), f"{where}: has an id attribute"
    assert "url(#" not in svg and 'href="#' not in svg, f"{where}: references something by id"


def main():
    import json
    import guides.inkbloom as ink
    failures = 0
    checked = []

    def run(name, fn):
        nonlocal failures
        try:
            fn()
            checked.append(name)
        except AssertionError as err:
            failures += 1
            print(f"FAIL {name}: {err}")

    run("inkbloom", ink.check)
    games = json.load(open(os.path.join(ROOT, "pages", "inkbloom", "games.json"), encoding="utf-8"))
    pictures = 0
    for game in games:
        g = ink.guide(game)
        for sec in g["sections"]:
            for k, st in enumerate(sec["steps"]):
                svg_rules(f'inkbloom/{game["slug"]}#{sec["id"]} step {k + 1}', st["svg"])
                pictures += 1
    for name in ("lumiwire", "shapelings", "loopo"):
        try:
            mod = __import__(f"guides.{name}", fromlist=["guide"])
        except ModuleNotFoundError:
            print(f"(no guide yet for {name})")
            continue
        if not (hasattr(mod, "guide") and hasattr(mod, "check")):
            print(f"(guide for {name} not finished yet)")
            continue
        run(name, mod.check)
        g = mod.guide(lambda key: f"assets/img/{key}.webp")
        for sec in g["sections"]:
            for k, st in enumerate(sec["steps"]):
                svg_rules(f'{name}#{sec["id"]} step {k + 1}', st["svg"])
                pictures += 1
    print(f"checked: {', '.join(checked)}; {pictures} pictures")
    if failures:
        print(f"{failures} check(s) FAILED")
        sys.exit(1)


if __name__ == "__main__":
    main()
