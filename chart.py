import csv
import glob
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).parent
COLOURS = ["#E4572E", "#2E86AB"]


def find_rscript():
    found = shutil.which("Rscript")
    if found:
        return found
    hits = sorted(glob.glob(r"C:\Program Files\R\R-*\bin\Rscript.exe"))
    return hits[-1] if hits else None


def _shares(r):
    p, c, f = r["protein_g"] * 4, r["carbs_g"] * 4, r["fat_g"] * 9
    t = (p + c + f) or 1
    return {"id": r["id"], "title": r["title"],
            "pct_protein": round(100 * p / t, 1),
            "pct_carbs": round(100 * c / t, 1),
            "pct_fat": round(100 * f / t, 1)}


def _matplotlib_chart(recipes, png):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    macros = ["Protein", "Carbs", "Fat"]
    width = 0.38
    fig, ax = plt.subplots(figsize=(8, 5))
    for i, r in enumerate(recipes):
        vals = [r["protein_g"], r["carbs_g"], r["fat_g"]]
        xs = [m + (i - 0.5) * width for m in range(3)]
        bars = ax.bar(xs, vals, width, label=r["title"], color=COLOURS[i])
        ax.bar_label(bars, fmt="%.1f", padding=2)
    ax.set_xticks(range(3))
    ax.set_xticklabels(macros)
    ax.set_ylabel("Grams per serving")
    ax.set_title("Macronutrient comparison per serving")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.08), frameon=False)
    fig.savefig(png, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def make_chart(recipes, out_png="macro_chart.png"):
    """recipes: the two dicts from recipes.best_two(). Returns a dict."""
    png = HERE / out_png
    csv_path = HERE / "chart_input.csv"
    shares_path = HERE / "chart_shares.csv"

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "title", "protein_g", "carbs_g", "fat_g", "calories"])
        for r in recipes:
            w.writerow([r["id"], r["title"], r["protein_g"],
                        r["carbs_g"], r["fat_g"], r["calories"]])

    note = None
    rscript = find_rscript()
    if rscript:
        if png.exists():
            png.unlink()
        res = subprocess.run(
            [rscript, str(HERE / "macro_chart.R"),
             str(csv_path), str(png), str(shares_path)],
            capture_output=True, text=True)
        if res.returncode == 0 and png.exists():
            with open(shares_path, newline="", encoding="utf-8") as f:
                shares = list(csv.DictReader(f))
            return {"png": str(png), "engine": "R (ggplot2)",
                    "shares": shares, "note": None}
        note = "R failed, used matplotlib instead. " + res.stderr[-300:]
    else:
        note = "R was not found, used matplotlib instead."

    _matplotlib_chart(recipes, png)
    return {"png": str(png), "engine": "matplotlib",
            "shares": [_shares(r) for r in recipes], "note": note}


if __name__ == "__main__":
    sample = [
        {"id": 1, "title": "Square Deviled Eggs", "protein_g": 18.5,
         "carbs_g": 4.0, "fat_g": 14.0, "calories": 212},
        {"id": 2, "title": "Peas And Tarragon With Fresh Goat Cheese",
         "protein_g": 2.5, "carbs_g": 5.0, "fat_g": 1.5, "calories": 38},
    ]
    result = make_chart(sample)
    print("Engine:", result["engine"])
    print("Image: ", result["png"])
    if result["note"]:
        print("Note:  ", result["note"])
    for s in result["shares"]:
        print(s)