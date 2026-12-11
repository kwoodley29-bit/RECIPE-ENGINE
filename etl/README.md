# ETL

**Source:** `data/raw/daily_nuitrition_dataset.csv` (651 rows, 12 columns, one per food/meal-type entry).

**Extract (`extract.py`)** reads the CSV with Python's csv module. Six rows have an unquoted comma
inside the food name (e.g. `Milk (2%, 1 cup)`), which shifts every column right by one; these are
detected by field count and the name is re-joined. A trailing empty column is dropped.

**Clean (`clean.py`)** converts numeric columns, trims text, and drops 54 exact duplicate rows
(650 -> 596 rows). Splits into tables: 46 categories, 5 meal types, 593 foods, 596 food/meal-type links.
A food listed under several meal types gets one `foods` row and several `food_meal_types` rows.

**Load (`load.py`)** upserts in dependency order (categories, meal types, foods, nutrition, junction)
with `ON CONFLICT DO NOTHING` inside one transaction, so reruns never create duplicates.

Run: `python etl/clean.py` (writes `data/clean/`), then `python etl/load.py` (needs `DATABASE_URL` in `.env`).


