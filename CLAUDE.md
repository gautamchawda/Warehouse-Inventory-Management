# Warehouse Inventory

A Django learning project for tracking warehouse inventory: products, categories,
suppliers, and stock movements.

## Who's working on this

The user is a **beginner learning Django as they go**. Prefer clear, plain
explanations over dense jargon. Keep code simple and functional rather than
clever — no premature abstractions, no styling polish, no advanced patterns
unless asked for. Explain *why* when introducing a Django concept they haven't
used yet in this project.

## Tech stack

- Python 3.12
- Django 6.0.8
- Database: **SQLite** (`db.sqlite3` in project root) — a switch to MySQL is
  planned for later but hasn't happened yet. Don't assume MySQL-specific
  behavior.
- No frontend framework — plain Django templates. One shared `base.html`
  layout with a top nav, and one plain CSS file
  (`inventory/static/inventory/style.css`) for all styling — no build step,
  no CSS framework.
- No `requirements.txt` yet — dependencies are just whatever's in `venv/`
  (Django only, as of now).

## Project structure

- `core/` — Django project config (settings, root `urls.py`, WSGI/ASGI).
- `inventory/` — the one app, holding all models/views/templates so far.
  - `models.py` — data models (see below).
  - `admin.py` — Django admin registrations.
  - `forms.py` — `ProductForm`, `StockMovementForm`.
  - `views.py` — function-based views for the product list, add/edit/delete
    product, and logging stock movements.
  - `urls.py` — routes, included from `core/urls.py` at the site root.
  - `templates/inventory/` — `product_list.html`, `product_edit.html`.
  - `migrations/` — includes a multi-step migration (0003–0006) that
    converted `Product.category` from a plain `CharField` to a `Category`
    ForeignKey without losing data.

## Models (as of now)

- **Category** — `name` (unique). Registered in admin.
- **Supplier** — `name`, `contact_info`, `address`. Registered in admin.
  Not yet linked to `Product`.
- **Product** — `name`, `barcode` (unique), `category` (FK → Category,
  PROTECT), `unit_price`, `reorder_level`. Has a `current_stock` property
  computed from its `StockTransaction`s (sum of IN minus OUT).
- **StockTransaction** — `product` (FK → Product, CASCADE), `quantity`,
  `type` (`IN`/`OUT`), `timestamp` (auto-set on create). Not registered in
  admin.

## Current functionality

The `/products/` page lists all products with their current stock, and
includes:
- An inline form to add a new product.
- Edit/Delete links per row.
- A small per-row form to log a stock movement (quantity + IN/OUT).

Forms are still plain Django forms rendered with `.as_p` — styled via CSS,
not restructured.

## Running the project

```bash
source venv/bin/activate
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py runserver
```

`collectstatic` is required even locally now: `DEBUG` defaults to `False`
(see `core/settings.py`), and WhiteNoise indexes `STATIC_ROOT` at startup
when `DEBUG` is off — if that directory doesn't exist yet, every request
(not just static ones) 500s. Run `collectstatic` once after pulling changes
that touch `inventory/static/`, or set `DEBUG=True` for a quick local run.
