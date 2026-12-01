import os
import re
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"), encoding="utf-8-sig")
API_KEY = os.getenv("SPOONACULAR_API_KEY")
BASE = "https://api.spoonacular.com/recipes"

# ranking weights (change these if you like): must add up to 1.0
W_COVERAGE, W_PROTEIN, W_SPEED = 0.60, 0.25, 0.15


def clean_name(food_name):
    """'Steamed Broccoli (1 cup)' -> 'steamed broccoli'"""
    return re.sub(r"\(.*?\)", "", food_name).strip().lower()


def _get(path, params):
    r = requests.get(f"{BASE}/{path}", params=params,
                     headers={"x-api-key": API_KEY}, timeout=20)
    r.raise_for_status()
    return r.json()


def _nutrient(nutrients, name):
    for n in nutrients:
        if n["name"] == name:
            return n["amount"]
    return 0.0


def _shape(info, used, total):
    """Turn one Spoonacular recipe into the fields our app uses."""
    nut = info.get("nutrition", {}).get("nutrients", [])
    steps = []
    for block in info.get("analyzedInstructions", []):
        steps += [s["step"] for s in block.get("steps", [])]
    servings = info.get("servings") or 1
    per_serving = round(info.get("pricePerServing", 0) / 100, 2)   # cents -> dollars
    return {
        "id": info["id"],
        "title": info["title"],
        "image": info.get("image"),
        "minutes": info.get("readyInMinutes"),
        "servings": servings,
        "cost_per_serving": per_serving,
        "cost_total": round(per_serving * servings, 2),
        "calories": round(_nutrient(nut, "Calories")),
        "protein_g": round(_nutrient(nut, "Protein"), 1),
        "carbs_g": round(_nutrient(nut, "Carbohydrates"), 1),
        "fat_g": round(_nutrient(nut, "Fat"), 1),
        "steps": steps,
        "coverage": used / total if total else 0,
    }


def _score(recipes):
    """60% ingredient coverage, 25% protein per calorie, 15% speed."""
    if not recipes:
        return recipes
    ppc = [r["protein_g"] / r["calories"] if r["calories"] else 0 for r in recipes]
    max_ppc = max(ppc) or 1
    mins = [r["minutes"] or 999 for r in recipes]
    fastest = min(mins)
    for r, p, m in zip(recipes, ppc, mins):
        r["score"] = round(W_COVERAGE * r["coverage"]
                           + W_PROTEIN * (p / max_ppc)
                           + W_SPEED * (fastest / m), 4)
    return sorted(recipes, key=lambda r: r["score"], reverse=True)


# ---------- real API ----------
def find_recipes_live(food_names):
    ingredients = ",".join(clean_name(n) for n in food_names)
    # call 1: candidate recipes
    found = _get("findByIngredients", {"ingredients": ingredients, "number": 10,
                                       "ranking": 2, "ignorePantry": "true"})
    if not found:
        return []
    ids = ",".join(str(f["id"]) for f in found)
    # call 2: photos, time, price, steps, nutrition for all candidates at once
    details = {d["id"]: d for d in _get("informationBulk",
                                        {"ids": ids, "includeNutrition": "true"})}
    out = []
    for f in found:
        d = details.get(f["id"])
        if d:
            used = f["usedIngredientCount"]
            out.append(_shape(d, used, used + f["missedIngredientCount"]))
    return out


# ---------- demo mode (no key needed) ----------
DEMO = [
    {"id": 1, "title": "Veggie Stir Fry", "ingredients": ["broccoli", "carrot", "rice", "onion"],
     "minutes": 25, "cost": 2.10, "cal": 380, "p": 11, "c": 62, "f": 9,
     "steps": ["Chop the vegetables.", "Stir fry on high heat for 6 minutes.", "Serve over rice."]},
    {"id": 2, "title": "Chicken and Rice Bowl", "ingredients": ["chicken", "rice", "broccoli"],
     "minutes": 35, "cost": 3.40, "cal": 520, "p": 38, "c": 55, "f": 14,
     "steps": ["Season and cook the chicken.", "Steam the broccoli.", "Assemble over rice."]},
    {"id": 3, "title": "Egg Scramble", "ingredients": ["egg", "spinach", "cheese", "onion"],
     "minutes": 10, "cost": 1.60, "cal": 300, "p": 20, "c": 4, "f": 22,
     "steps": ["Whisk the eggs.", "Cook the spinach and onion.", "Add eggs and cheese."]},
    {"id": 4, "title": "Banana Oat Bowl", "ingredients": ["banana", "oat", "milk", "almond"],
     "minutes": 5, "cost": 1.20, "cal": 340, "p": 11, "c": 55, "f": 9,
     "steps": ["Slice the banana.", "Warm the oats with milk.", "Top and serve."]},
]


def find_recipes_demo(food_names):
    names = [clean_name(n) for n in food_names]
    out = []
    for d in DEMO:
        used = sum(any(i in n for n in names) for i in d["ingredients"])
        if used == 0:
            continue
        out.append({"id": d["id"], "title": d["title"], "image": None,
                    "minutes": d["minutes"], "servings": 2,
                    "cost_per_serving": d["cost"], "cost_total": round(d["cost"] * 2, 2),
                    "calories": d["cal"], "protein_g": d["p"], "carbs_g": d["c"],
                    "fat_g": d["f"], "steps": d["steps"],
                    "coverage": used / len(d["ingredients"])})
    return out


def best_two(food_names):
    live = bool(API_KEY)
    recipes = find_recipes_live(food_names) if live else find_recipes_demo(food_names)
    return _score(recipes)[:2], ("live" if live else "demo")


if __name__ == "__main__":
    from db import get_ingredients
    items = get_ingredients()
    # pick a few foods by name to try
    wanted = ["broccoli", "chicken", "rice", "egg", "banana", "cheese"]
    picked = [i["food_name"] for i in items
              if any(w in i["food_name"].lower() for w in wanted)][:8]
    print("Selected:", picked)
    top, mode = best_two(picked)
    print("Mode:", mode)
    for r in top:
        print(f"\n{r['title']}  ({r['minutes']} min, ${r['cost_per_serving']}/serving, "
              f"{r['calories']} kcal, {r['protein_g']}g protein, score {r['score']})")
        print("  steps:", len(r["steps"]))