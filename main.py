"""Write one iced matcha latte recipe, with every quantity in grams.

Six recipes are drafted, scored on ratio accuracy, clarity and ease at home,
and the strongest is written to /output/entry.txt. If /output is not writable
the entry goes to output/entry.txt instead.
"""

import re
from pathlib import Path

CONTEST_SLUG = "u-anhtan7d123-the-perfect-iced-matcha-latte-in-grams-115b8fd0"
MIN_CHARS = 380
MAX_CHARS = 470
OUTPUT_PATHS = (Path("/output/entry.txt"), Path("output/entry.txt"))

CANDIDATES = [
    {
        "name": "honey classic",
        "matcha_g": 4,
        "water_g": 80,
        "milk_g": 120,
        "sweet_g": 8,
        "ice_g": 100,
        "text": (
            "Whisk 4 g ceremonial matcha with 80 g of 80 C water, starting with "
            "20 g to make a smooth paste, then whisk in the rest. Sift the matcha "
            "first if it looks clumpy. Add 8 g honey while the bowl is still warm. "
            "Fill a tall glass with 100 g ice, pour in 120 g cold whole milk, then "
            "float the matcha on top and stir once. Tip: keep matcha to water at 1 "
            "to 20 by weight, and never use boiling water, which turns the tea "
            "bitter and flat."
        ),
    },
    {
        "name": "maple spoon layer",
        "matcha_g": 3,
        "water_g": 65,
        "milk_g": 140,
        "sweet_g": 10,
        "ice_g": 100,
        "text": (
            "Sift 3 g ceremonial matcha into a bowl, then whisk it with 65 g water "
            "at 80 C until no lumps remain. Stir 10 g maple syrup into the warm "
            "matcha. Add 100 g ice to a tall glass, pour in 140 g cold milk, then "
            "pour the matcha slowly over the back of a spoon so it layers. Tip: a 1 "
            "to 22 matcha to water ratio keeps the drink green and sweet as the ice "
            "melts, so use milk straight from the fridge."
        ),
    },
    {
        "name": "syrup shortcut",
        "matcha_g": 4,
        "water_g": 70,
        "milk_g": 130,
        "sweet_g": 9,
        "ice_g": 100,
        "text": (
            "Use 4 g ceremonial matcha, 70 g water at 80 C, 130 g cold milk and 9 g "
            "simple syrup. Whisk matcha and water into a paste, then thin it with "
            "the rest of the water until frothy. Sweeten while warm. Fill a glass "
            "with 100 g ice and the milk, then pour the matcha slowly over a spoon "
            "so it layers. Tip: chill the glass first and use 80 C water, since "
            "boiling water makes matcha bitter."
        ),
    },
    {
        "name": "honey froth",
        "matcha_g": 4,
        "water_g": 75,
        "milk_g": 125,
        "sweet_g": 7,
        "ice_g": 100,
        "text": (
            "Start with 4 g ceremonial matcha and 75 g water at 80 C. Whisk hard for "
            "20 seconds until frothy, then stir in 7 g honey. Pack a tall glass with "
            "100 g ice, add 125 g cold milk, then pour the matcha on top. Stir once "
            "before the first sip. Tip: matcha to water at 1 to 19 by weight is "
            "strong enough to taste through milk and ice, and 80 C water, never "
            "boiling, keeps it sweet rather than bitter."
        ),
    },
    {
        "name": "thin usucha pour",
        "matcha_g": 3,
        "water_g": 120,
        "milk_g": 120,
        "sweet_g": 10,
        "ice_g": 100,
        "text": (
            "Whisk 3 g ceremonial matcha into 120 g water at 80 C, starting with a "
            "splash to make a paste, then whisk the rest in hard. Stir in 10 g "
            "honey. Fill a glass with 100 g ice, pour 120 g cold whole milk, then "
            "float the matcha on top and stir once. Tip: water at 80 C, not 100 C, "
            "and a 1 to 20 matcha to water ratio by weight keeps the drink vivid and "
            "balanced for the whole glass, even as the ice melts."
        ),
    },
    {
        "name": "five gram sift",
        "matcha_g": 5,
        "water_g": 90,
        "milk_g": 140,
        "sweet_g": 8,
        "ice_g": 120,
        "text": (
            "Sift 5 g ceremonial matcha into a bowl to break up any lumps. Add 90 g "
            "water at 80 C, a splash at a time, whisking first to a thick paste and "
            "then to a fine froth. Stir in 8 g honey. Fill a glass with 120 g ice, "
            "pour in 140 g cold milk, then float the matcha on top. Tip: 80 C water "
            "and a 1 to 18 matcha to water ratio keep it vivid through milk and ice."
        ),
    },
]


def clamp(value, low=0.0, high=1.0):
    return max(low, min(high, value))


def ratio_points(recipe):
    """A concentrate near 1 part matcha to 20 parts water by weight."""
    water_per_matcha = recipe["water_g"] / recipe["matcha_g"]
    return 40.0 * clamp(1.0 - abs(water_per_matcha - 20.0) / 10.0)


def strength_points(recipe):
    """Matcha near 1.9 percent of the drink tastes through milk and ice."""
    drink_g = recipe["water_g"] + recipe["milk_g"] + recipe["sweet_g"]
    share = recipe["matcha_g"] / drink_g
    return 25.0 * clamp(1.0 - abs(share - 0.019) / 0.008)


def sweet_points(recipe):
    """Sweetener near 4 percent of the drink reads sweet without cloying."""
    drink_g = recipe["water_g"] + recipe["milk_g"] + recipe["sweet_g"]
    share = recipe["sweet_g"] / drink_g
    return 10.0 * clamp(1.0 - abs(share - 0.04) / 0.03)


def craft_points(recipe):
    """Every quantity in grams, a real whisking step, a layered pour, a tip."""
    text = recipe["text"]
    low = text.lower()
    grams = {int(n) for n in re.findall(r"(\d+)\s*g\b", text)}
    needed = {recipe[key] for key in ("matcha_g", "water_g", "milk_g", "sweet_g", "ice_g")}
    checks = (
        grams >= needed,
        "80 c" in low,
        "boil" in low,
        "whisk" in low,
        "ice" in low,
        "float" in low or "layer" in low,
        "tip" in low,
    )
    return 15.0 * sum(checks) / len(checks)


def fit_points(recipe):
    """Prefer entries that sit comfortably inside the character window."""
    size = len(recipe["text"])
    drift = max(0, MIN_CHARS - size, size - MAX_CHARS)
    return 10.0 * clamp(1.0 - drift / 90.0)


def score(recipe):
    return (
        ratio_points(recipe)
        + strength_points(recipe)
        + sweet_points(recipe)
        + craft_points(recipe)
        + fit_points(recipe)
    )


def is_valid(text):
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        return False
    if any(dash in text for dash in ("-", "\u2013", "\u2014")):
        return False
    return "http" not in text.lower()


def pick():
    ranked = sorted(CANDIDATES, key=lambda recipe: (-score(recipe), len(recipe["text"])))
    for recipe in ranked:
        if is_valid(recipe["text"]):
            return recipe, ranked
    raise SystemExit("no candidate met the contest rules")


def write_entry(text):
    for path in OUTPUT_PATHS:
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text + "\n", encoding="utf-8")
            return path
        except OSError:
            continue
    raise SystemExit("could not write entry.txt")


def main():
    winner, ranked = pick()
    for recipe in ranked:
        print(f"{score(recipe):6.2f}  {len(recipe['text']):3d}  {recipe['name']}")
    path = write_entry(winner["text"])
    print(f"\nchosen: {winner['name']}")
    print(winner["text"])
    print(f"\ncharacters: {len(winner['text'])}")
    print(f"written to: {path}")


if __name__ == "__main__":
    main()
