import base64
import threading
from pathlib import Path

import requests
from flask import Flask, jsonify, request, send_from_directory

from chart import make_chart
from db import get_ingredients, get_selected_foods
from recipes import best_two

HERE = Path(__file__).parent
app = Flask(__name__)
chart_lock = threading.Lock()   # the R step writes shared temp files
MAX_SELECTED = 15


@app.get("/")
def home():
    return send_from_directory(HERE, "index.html")


@app.get("/api/ingredients")
def ingredients():
    return jsonify(get_ingredients())


@app.post("/api/match")
def match():
    data = request.get_json(silent=True) or {}
    try:
        ids = [int(i) for i in data.get("food_ids", [])]
    except (TypeError, ValueError):
        return jsonify(error="food_ids must be numbers."), 400
    ids = list(dict.fromkeys(ids))
    if not ids:
        return jsonify(error="Pick at least one ingredient."), 400
    if len(ids) > MAX_SELECTED:
        return jsonify(error=f"Pick at most {MAX_SELECTED} ingredients."), 400

    foods = get_selected_foods(ids)          # SQL step
    if not foods:
        return jsonify(error="None of those foods were found."), 404
    names = [f["food_name"] for f in foods]

    try:
        recipes, mode = best_two(names)      # API step
    except requests.HTTPError as e:
        code = e.response.status_code
        msg = {401: "The Spoonacular key is missing or wrong. Check .env.",
               402: "The free Spoonacular quota is used up for today.",
               429: "Too many requests. Wait a moment and try again."
               }.get(code, f"Spoonacular returned error {code}.")
        return jsonify(error=msg), 502
    except requests.RequestException:
        return jsonify(error="Could not reach Spoonacular."), 502

    if not recipes:
        return jsonify(error="No recipes matched those ingredients. "
                             "Try adding a few more."), 404

    with chart_lock:                         # R step
        chart = make_chart(recipes)
        image = base64.b64encode(Path(chart["png"]).read_bytes()).decode()

    return jsonify(mode=mode, selected=names, recipes=recipes,
                   chart={"image": image, "engine": chart["engine"],
                          "note": chart["note"], "shares": chart["shares"]})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)