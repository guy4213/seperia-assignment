import math

import requests
from flask import Flask, render_template, request

app = Flask(__name__)

DUMMYJSON_BASE_URL = "https://dummyjson.com/products"
ITEMS_PER_PAGE = 10


@app.route("/")
def index():
    page = request.args.get("page", 1, type=int)
    search = request.args.get("search", "", type=str).strip()

    if page < 1:
        page = 1

    skip = (page - 1) * ITEMS_PER_PAGE

    products = []
    total = 0
    error = None

    try:
        if search:
            url = f"{DUMMYJSON_BASE_URL}/search"
            params = {"q": search, "limit": ITEMS_PER_PAGE, "skip": skip}
        else:
            url = DUMMYJSON_BASE_URL
            params = {"limit": ITEMS_PER_PAGE, "skip": skip}

        response = requests.get(url, params=params, timeout=5)
        response.raise_for_status()
        data = response.json()

        products = data.get("products", [])
        total = data.get("total", 0)
    except requests.exceptions.RequestException:
        error = "Unable to fetch products right now. Please try again later."

    total_pages = math.ceil(total / ITEMS_PER_PAGE) if total else 0

    return render_template(
        "index.html",
        products=products,
        total=total,
        page=page,
        total_pages=total_pages,
        search=search,
        error=error,
    )


if __name__ == "__main__":
    app.run(debug=True)
