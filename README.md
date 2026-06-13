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

## Running tests

The test suite mocks all calls to dummyjson.com, so it runs fully offline.

```bash
pip install -r requirements-dev.txt
pytest
```

It covers:
- Default product listing and the correct `limit`/`skip` params sent to the API
- Pagination math (skip calculation, active page, ±2 page window with ellipses, hidden when only one page)
- Invalid/zero/negative `page` values being handled gracefully
- Search using `dummyjson.com/products/search`, search resetting to page 1, "Clear" link, empty-search fallback, "no results" message
- Friendly error message on connection errors, timeouts, and HTTP errors (no 500 crash)
- Description truncation, gallery button/row markup, and price/rating formatting

## Assumptions & decisions

- 10 items per page (the DummyJSON API supports a `limit` param).
- Search resets to page 1.
- Gallery images are already included in the API response — no extra API call needed.
- No database — stateless, all data comes from dummyjson.com on each request.
- No authentication required.
