"""Clean: types, standardize text, drop exact duplicates, split into the 3NF tables."""
import pandas as pd
from extract import extract

NUM = ["calories", "protein_g", "carbs_g", "fat_g", "fiber_g", "sugars_g", "sodium_mg", "cholesterol_mg"]


def clean():
    df = pd.DataFrame(extract())
    df[NUM] = df[NUM].apply(pd.to_numeric, errors="raise")
    df["water_ml"] = pd.to_numeric(df["water_ml"], errors="raise").astype(int)
    for c in ["food_item", "category", "meal_type"]:
        df[c] = df[c].str.strip()
    df = df.drop_duplicates()                      # removes the exact repeated rows

    categories = df[["category"]].drop_duplicates().rename(columns={"category": "category_name"})
    split = categories["category_name"].str.split("/", n=1, expand=True)
    categories["main_group"] = split[0].str.strip()
    categories["sub_group"] = split[1].str.strip() if 1 in split else None
    # assumption: prepared/processed items are not raw ingredients
    categories["is_raw_ingredient"] = ~(categories["main_group"].isin(["Meal", "Snack", "Dessert", "Supplement"])
                                        | (categories["sub_group"] == "Processed"))
    meal_types = df[["meal_type"]].drop_duplicates().rename(columns={"meal_type": "meal_type_name"})
    # one row per food; if a food appears under several meal types, keep its first nutrition row
    foods = df.drop_duplicates("food_item")[["food_item", "category"] + NUM + ["water_ml"]]
    food_meal_types = df[["food_item", "meal_type"]].drop_duplicates()
    return categories, meal_types, foods, food_meal_types


if __name__ == "__main__":
    from pathlib import Path
    out = Path(__file__).resolve().parent.parent / "data" / "clean"
    for name, t in zip(["categories", "meal_types", "foods", "food_meal_types"], clean()):
        t.to_csv(out / f"{name}.csv", index=False)
        print(name, len(t))
