import os
from pathlib import Path
import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"), encoding="utf-8-sig")
DATABASE_URL = os.getenv("DATABASE_URL")

def get_conn():
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is missing. Check your .env file.")
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


def get_ingredients():
    """Raw ingredients for the checkbox list, grouped by food group."""
    sql = """
        SELECT f.food_id, f.food_name, c.main_group, c.category_name
        FROM foods f
        JOIN food_categories c USING (category_id)
        WHERE c.is_raw_ingredient
        ORDER BY c.main_group, f.food_name;
    """
    with get_conn() as conn:
        return conn.execute(sql).fetchall()


def get_selected_foods(food_ids):
    """Nutrition for the foods the user ticked. Uses a placeholder, never string-pasting."""
    if not food_ids:
        return []
    sql = """
        SELECT f.food_id, f.food_name, c.main_group,
               n.calories_kcal, n.protein_g, n.carbs_g, n.fat_g,
               n.fiber_g, n.sugars_g, n.sodium_mg, n.cholesterol_mg
        FROM foods f
        JOIN food_categories c USING (category_id)
        JOIN food_nutrition n USING (food_id)
        WHERE f.food_id = ANY(%s)
        ORDER BY f.food_name;
    """
    with get_conn() as conn:
        return conn.execute(sql, (list(food_ids),)).fetchall()


if __name__ == "__main__":
    items = get_ingredients()
    print(f"{len(items)} ingredients available (expect 256)")
    for row in items[:5]:
        print(row)

    picked = get_selected_foods([items[0]["food_id"], items[1]["food_id"]])
    print("\nSelected foods:")
    for row in picked:
        print(row["food_name"], "-", row["calories_kcal"], "kcal,", row["protein_g"], "g protein")