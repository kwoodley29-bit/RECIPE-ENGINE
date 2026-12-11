"""Load: rerunnable upserts into Supabase Postgres. Safe to run many times, no duplicates.
Rows that already exist are left untouched (ON CONFLICT DO NOTHING)."""
import os
import psycopg2
from psycopg2.extras import execute_values
from dotenv import load_dotenv
from clean import clean

load_dotenv()


def main():
    categories, meal_types, foods, fmt = clean()
    conn = psycopg2.connect(os.environ["DATABASE_URL"])
    try:
        with conn, conn.cursor() as cur:       # one transaction: all or nothing
            execute_values(cur, """INSERT INTO public.food_categories
                (category_name, main_group, sub_group, is_raw_ingredient) VALUES %s
                ON CONFLICT (category_name) DO NOTHING""",
                [(r.category_name, r.main_group, r.sub_group if isinstance(r.sub_group, str) else None,
                  bool(r.is_raw_ingredient))
                 for r in categories.itertuples()])
            execute_values(cur, """INSERT INTO public.meal_types (meal_type_name) VALUES %s
                ON CONFLICT (meal_type_name) DO NOTHING""",
                [(n,) for n in meal_types["meal_type_name"]])

            cur.execute("SELECT category_name, category_id FROM public.food_categories")
            cat_id = dict(cur.fetchall())
            execute_values(cur, """INSERT INTO public.foods (food_name, category_id, water_intake_ml) VALUES %s
                ON CONFLICT (food_name) DO NOTHING""",
                [(r.food_item, cat_id[r.category], int(r.water_ml)) for r in foods.itertuples()])

            cur.execute("SELECT food_name, food_id FROM public.foods")
            food_id = dict(cur.fetchall())
            execute_values(cur, """INSERT INTO public.food_nutrition
                (food_id, calories_kcal, protein_g, carbs_g, fat_g, fiber_g, sugars_g, sodium_mg, cholesterol_mg)
                VALUES %s ON CONFLICT (food_id) DO NOTHING""",
                [(food_id[r.food_item], r.calories, r.protein_g, r.carbs_g, r.fat_g, r.fiber_g,
                  r.sugars_g, r.sodium_mg, r.cholesterol_mg) for r in foods.itertuples()])

            cur.execute("SELECT meal_type_name, meal_type_id FROM public.meal_types")
            mt_id = dict(cur.fetchall())
            execute_values(cur, """INSERT INTO public.food_meal_types (food_id, meal_type_id) VALUES %s
                ON CONFLICT (food_id, meal_type_id) DO NOTHING""",
                [(food_id[r.food_item], mt_id[r.meal_type]) for r in fmt.itertuples()])
    finally:
        conn.close()


if __name__ == "__main__":
    main()
