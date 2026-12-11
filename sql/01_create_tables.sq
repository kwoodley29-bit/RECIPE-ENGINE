

-- 1. Lookup tables (no dependencies)
CREATE TABLE IF NOT EXISTS public.food_categories (
  category_id       INTEGER GENERATED ALWAYS AS IDENTITY NOT NULL,
  category_name     TEXT NOT NULL,
  main_group        TEXT NOT NULL,
  sub_group         TEXT NULL,
  is_raw_ingredient BOOLEAN NOT NULL DEFAULT TRUE,
  CONSTRAINT food_categories_pkey PRIMARY KEY (category_id),
  CONSTRAINT food_categories_category_name_key UNIQUE (category_name)
);

CREATE TABLE IF NOT EXISTS public.meal_types (
  meal_type_id   INTEGER GENERATED ALWAYS AS IDENTITY NOT NULL,
  meal_type_name TEXT NOT NULL,
  CONSTRAINT meal_types_pkey PRIMARY KEY (meal_type_id),
  CONSTRAINT meal_types_meal_type_name_key UNIQUE (meal_type_name)
);

-- 2. foods (depends on food_categories)
CREATE TABLE IF NOT EXISTS public.foods (
  food_id         INTEGER GENERATED ALWAYS AS IDENTITY NOT NULL,
  food_name       TEXT NOT NULL,
  category_id     INTEGER NOT NULL,
  water_intake_ml INTEGER NOT NULL DEFAULT 0,
  CONSTRAINT foods_pkey PRIMARY KEY (food_id),
  CONSTRAINT foods_food_name_key UNIQUE (food_name),
  CONSTRAINT foods_category_id_fkey FOREIGN KEY (category_id)
    REFERENCES public.food_categories (category_id),
  CONSTRAINT foods_water_intake_ml_check CHECK (water_intake_ml >= 0)
);

CREATE INDEX IF NOT EXISTS idx_foods_category
  ON public.foods USING btree (category_id);

-- 3. Tables that depend on foods
CREATE TABLE IF NOT EXISTS public.food_nutrition (
  food_id          INTEGER NOT NULL,
  calories_kcal    NUMERIC(7, 2) NOT NULL,
  protein_g        NUMERIC(7, 2) NOT NULL,
  carbs_g          NUMERIC(7, 2) NOT NULL,
  fat_g            NUMERIC(7, 2) NOT NULL,
  fiber_g          NUMERIC(7, 2) NOT NULL,
  sugars_g         NUMERIC(7, 2) NOT NULL,
  sodium_mg        NUMERIC(8, 2) NOT NULL,
  cholesterol_mg   NUMERIC(8, 2) NOT NULL,
  CONSTRAINT food_nutrition_pkey PRIMARY KEY (food_id),
  CONSTRAINT food_nutrition_food_id_fkey FOREIGN KEY (food_id)
    REFERENCES public.foods (food_id) ON DELETE CASCADE,
  CONSTRAINT food_nutrition_calories_kcal_check CHECK (calories_kcal >= 0),
  CONSTRAINT food_nutrition_protein_g_check CHECK (protein_g >= 0),
  CONSTRAINT food_nutrition_carbs_g_check CHECK (carbs_g >= 0),
  CONSTRAINT food_nutrition_fat_g_check CHECK (fat_g >= 0),
  CONSTRAINT food_nutrition_fiber_g_check CHECK (fiber_g >= 0),
  CONSTRAINT food_nutrition_sugars_g_check CHECK (sugars_g >= 0),
  CONSTRAINT food_nutrition_sodium_mg_check CHECK (sodium_mg >= 0),
  CONSTRAINT food_nutrition_cholesterol_mg_check CHECK (cholesterol_mg >= 0)
);

-- 4. Junction table (depends on foods and meal_types)
CREATE TABLE IF NOT EXISTS public.food_meal_types (
  food_id      INTEGER NOT NULL,
  meal_type_id INTEGER NOT NULL,
  CONSTRAINT food_meal_types_pkey PRIMARY KEY (food_id, meal_type_id),
  CONSTRAINT food_meal_types_food_id_fkey FOREIGN KEY (food_id)
    REFERENCES public.foods (food_id) ON DELETE CASCADE,
  CONSTRAINT food_meal_types_meal_type_id_fkey FOREIGN KEY (meal_type_id)
    REFERENCES public.meal_types (meal_type_id)
);

CREATE INDEX IF NOT EXISTS idx_fmt_meal_type
  ON public.food_meal_types USING btree (meal_type_id);


