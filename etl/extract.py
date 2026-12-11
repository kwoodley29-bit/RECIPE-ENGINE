"""Extract: read the raw CSV, repairing rows where an unquoted comma split a food name."""
import csv
from pathlib import Path

RAW = Path(__file__).resolve().parent.parent / "data" / "raw" / "daily_nuitrition_dataset.csv"
COLS = ["food_item", "category", "calories", "protein_g", "carbs_g", "fat_g",
        "fiber_g", "sugars_g", "sodium_mg", "cholesterol_mg", "meal_type", "water_ml"]


def extract(path=RAW):
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        next(reader)  # header
        for line in reader:
            line = [c.strip() for c in line]
            while line and line[-1] == "":      # trailing empty column from the export
                line.pop()
            if len(line) == len(COLS) + 1:      # unquoted comma inside the name, e.g. Milk (2%, 1 cup)
                line = [f"{line[0]}, {line[1]}"] + line[2:]
            if len(line) != len(COLS):
                raise ValueError(f"Unrepairable row: {line}")
            rows.append(dict(zip(COLS, line)))
    return rows
