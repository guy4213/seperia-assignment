# Product Catalog

A Flask web app that fetches products from the [DummyJSON API](https://dummyjson.com/products)
and displays them in a paginated, searchable table.

## Installation

```bash
git clone <repo>
cd seperia-assignment
pip install -r requirements.txt
python app.py
# Open http://localhost:5000
```

## How it works

- Flask serves all routes server-side.
- On each request, the backend calls dummyjson.com with the correct `limit` and `skip` params.
- Search also goes through the backend to `dummyjson.com/products/search`.
- Pagination is calculated server-side and passed to the template.
- The Gallery feature is the only client-side JS — it toggles an inline image gallery row.

## Assumptions & decisions

- 10 items per page (the DummyJSON API supports a `limit` param).
- Search resets to page 1.
- Gallery images are already included in the API response — no extra API call needed.
- No database — stateless, all data comes from dummyjson.com on each request.
- No authentication required.
