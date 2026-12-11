# Recipe Engine

Pick ingredients, get the two best recipe matches with a macro chart.

## Setup
1. Create a Supabase project and copy `.env.example` to `.env`, then fill in your `DATABASE_URL` and `SPOONACULAR_API_KEY`.
2. Run `sql/01_create_tables.sql` in the Supabase SQL Editor.
3. Install dependencies: `pip install -r requirements.txt`
4. Load the data: `python etl/clean.py` then `python etl/load.py`
5. Start the app: `python app.py` and open http://127.0.0.1:5000

## ETL
See `etl/README.md`. Raw data is in `data/raw/`, cleaned tables in `data/clean/`.
