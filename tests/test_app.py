"""
Tests for the product catalog Flask app.

External calls to dummyjson.com are mocked, so these tests run fully offline
and verify the backend pagination/search/error-handling logic plus the
rendered template output.
"""

import requests
import pytest
from unittest.mock import patch, MagicMock

import app as app_module


def make_product(i):
    return {
        "id": i,
        "title": f"Product {i}",
        "description": "Lorem ipsum dolor sit amet " * 5,  # > 80 chars
        "price": 10 + i,
        "rating": 4.5,
        "stock": 5,
        "brand": "BrandX",
        "category": "category-a",
        "thumbnail": f"https://example.com/{i}/thumbnail.jpg",
        "images": [
            f"https://example.com/{i}/1.jpg",
            f"https://example.com/{i}/2.jpg",
            f"https://example.com/{i}/3.jpg",
            f"https://example.com/{i}/4.jpg",
        ],
    }


def mock_response(products, total):
    resp = MagicMock()
    resp.raise_for_status.return_value = None
    resp.json.return_value = {
        "products": products,
        "total": total,
        "skip": 0,
        "limit": 10,
    }
    return resp


@pytest.fixture
def client():
    app_module.app.config["TESTING"] = True
    return app_module.app.test_client()


# ---------------------------------------------------------------------------
# Basic listing / pagination
# ---------------------------------------------------------------------------

def test_index_renders_products(client):
    products = [make_product(i) for i in range(1, 11)]
    with patch("app.requests.get", return_value=mock_response(products, 100)) as mock_get:
        resp = client.get("/")

    assert resp.status_code == 200
    html = resp.data.decode()

    # Correct endpoint used for default listing
    called_url = mock_get.call_args[0][0]
    called_params = mock_get.call_args[1]["params"]
    assert called_url == "https://dummyjson.com/products"
    assert called_params == {"limit": 10, "skip": 0}

    # Table rows rendered for each product
    for i in range(1, 11):
        assert f'id="row-{i}"' in html
        assert f"Product {i}" in html
        assert f'id="gallery-{i}"' in html

    # Pagination info
    assert "Showing 1&ndash;10 of 100 products" in html


def test_pagination_skip_calculation(client):
    products = [make_product(i) for i in range(21, 31)]
    with patch("app.requests.get", return_value=mock_response(products, 100)) as mock_get:
        resp = client.get("/?page=3")

    assert resp.status_code == 200
    called_params = mock_get.call_args[1]["params"]
    assert called_params["skip"] == 20  # (page-1) * 10

    html = resp.data.decode()
    assert "Showing 21&ndash;30 of 100 products" in html
    # Current page marked active
    assert '<span class="page-link active">3</span>' in html


def test_invalid_page_param_defaults_to_one(client):
    products = [make_product(i) for i in range(1, 11)]
    with patch("app.requests.get", return_value=mock_response(products, 100)) as mock_get:
        resp = client.get("/?page=not-a-number")

    assert resp.status_code == 200
    assert mock_get.call_args[1]["params"]["skip"] == 0


def test_page_zero_or_negative_clamped_to_one(client):
    products = [make_product(i) for i in range(1, 11)]
    with patch("app.requests.get", return_value=mock_response(products, 100)) as mock_get:
        resp = client.get("/?page=-5")

    assert resp.status_code == 200
    assert mock_get.call_args[1]["params"]["skip"] == 0


def test_pagination_window_for_many_pages(client):
    products = [make_product(i) for i in range(1, 11)]
    with patch("app.requests.get", return_value=mock_response(products, 200)):
        resp = client.get("/?page=10")

    html = resp.data.decode()
    # 20 total pages -> window should be 8..12, plus first/last with ellipsis
    assert '<span class="page-link active">10</span>' in html
    assert '>1</a>' in html
    assert '>20</a>' in html
    assert "&hellip;" in html
    # Page far outside the window (e.g. 5) should not be linked
    assert '?page=5&search=' not in html


def test_pagination_hidden_when_single_page(client):
    products = [make_product(i) for i in range(1, 6)]
    with patch("app.requests.get", return_value=mock_response(products, 5)):
        resp = client.get("/")

    html = resp.data.decode()
    assert "pagination" not in html


# ---------------------------------------------------------------------------
# Search
# ---------------------------------------------------------------------------

def test_search_uses_search_endpoint(client):
    products = [make_product(1)]
    with patch("app.requests.get", return_value=mock_response(products, 1)) as mock_get:
        resp = client.get("/?search=phone")

    assert resp.status_code == 200
    called_url = mock_get.call_args[0][0]
    called_params = mock_get.call_args[1]["params"]
    assert called_url == "https://dummyjson.com/products/search"
    assert called_params == {"q": "phone", "limit": 10, "skip": 0}

    html = resp.data.decode()
    # Search value reflected in input and a "Clear" link is shown
    assert 'value="phone"' in html
    assert 'href="/">Clear</a>' in html


def test_search_with_page_param(client):
    products = [make_product(11)]
    with patch("app.requests.get", return_value=mock_response(products, 21)) as mock_get:
        resp = client.get("/?search=phone&page=2")

    called_params = mock_get.call_args[1]["params"]
    assert called_params == {"q": "phone", "limit": 10, "skip": 10}


def test_empty_search_falls_back_to_listing(client):
    products = [make_product(i) for i in range(1, 11)]
    with patch("app.requests.get", return_value=mock_response(products, 100)) as mock_get:
        resp = client.get("/?search=")

    called_url = mock_get.call_args[0][0]
    assert called_url == "https://dummyjson.com/products"

    html = resp.data.decode()
    # No "Clear" link when search is empty
    assert 'Clear</a>' not in html


def test_no_results_message(client):
    with patch("app.requests.get", return_value=mock_response([], 0)):
        resp = client.get("/?search=zzznotfound")

    html = resp.data.decode()
    assert "No products found for &#39;zzznotfound&#39;." in html or \
        "No products found for 'zzznotfound'." in html


# ---------------------------------------------------------------------------
# Error handling
# ---------------------------------------------------------------------------

def test_api_connection_error_shows_friendly_message(client):
    with patch("app.requests.get", side_effect=requests.exceptions.ConnectionError):
        resp = client.get("/")

    assert resp.status_code == 200
    html = resp.data.decode()
    assert "Unable to fetch products right now" in html
    # Should not attempt to render a table when there's an error
    assert "<table>" not in html


def test_api_timeout_shows_friendly_message(client):
    with patch("app.requests.get", side_effect=requests.exceptions.Timeout):
        resp = client.get("/")

    assert resp.status_code == 200
    assert "Unable to fetch products right now" in resp.data.decode()


def test_api_http_error_shows_friendly_message(client):
    bad_resp = MagicMock()
    bad_resp.raise_for_status.side_effect = requests.exceptions.HTTPError
    with patch("app.requests.get", return_value=bad_resp):
        resp = client.get("/")

    assert resp.status_code == 200
    assert "Unable to fetch products right now" in resp.data.decode()


# ---------------------------------------------------------------------------
# Row content / gallery markup
# ---------------------------------------------------------------------------

def test_description_truncation(client):
    long_description = "x" * 100
    product = make_product(1)
    product["description"] = long_description

    with patch("app.requests.get", return_value=mock_response([product], 1)):
        resp = client.get("/")

    html = resp.data.decode()
    assert ("x" * 80 + "...") in html
    assert ("x" * 81) not in html


def test_short_description_not_truncated(client):
    product = make_product(1)
    product["description"] = "short description"

    with patch("app.requests.get", return_value=mock_response([product], 1)):
        resp = client.get("/")

    html = resp.data.decode()
    assert "short description</td>" in html
    assert "short description..." not in html


def test_gallery_button_and_row_markup(client):
    product = make_product(1)
    with patch("app.requests.get", return_value=mock_response([product], 1)):
        resp = client.get("/")

    html = resp.data.decode()
    assert 'class="gallery-btn"' in html
    assert 'data-id="1"' in html
    assert "data-images=" in html
    assert 'id="gallery-1"' in html
    assert 'style="display:none;"' in html
    assert 'id="gallery-container-1"' in html


def test_price_and_rating_formatting(client):
    product = make_product(1)
    with patch("app.requests.get", return_value=mock_response([product], 1)):
        resp = client.get("/")

    html = resp.data.decode()
    assert "$11" in html  # price = 10 + 1
    assert "4.5 ⭐" in html
