# MyShop — upgraded Django e-commerce project

This is an upgrade of the supplied project. It preserves the existing Django app and SQLite database, and improves the storefront styling and several existing flows.

## Requirements
- Python matching the environment used for your original project
- Django (your original project used Django 6.1.1)

## Run in Windows PowerShell / VS Code

Open a terminal in the folder containing `manage.py`. Activate your existing virtual environment first, for example:

```powershell
cd C:\Users\Jaswanth\OneDrive\Desktop\Django
.\venv\Scripts\Activate.ps1
cd .\myshop
```

If you extracted this ZIP to a different folder, use that folder instead.

Back up your database before migrating:

```powershell
Copy-Item .\db.sqlite3 .\db.sqlite3.backup-before-upgrade
```

Create migrations for the additional models/fields in the supplied model file, then apply them:

```powershell
python manage.py check
python manage.py makemigrations shop
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/ for the storefront and http://127.0.0.1:8000/admin/ for administration.

## Included improvements
- Responsive homepage, categories, product cards, authentication, checkout and cart styling
- Product search across name, description, brand and category
- Cart add/update/remove actions use POST forms with CSRF protection
- Checkout uses a database transaction and rechecks inventory before creating an order
- Checkout form includes shipping fields and saves the selected payment method
- Product review list and verified-purchase review form
- Wishlist template cleaned up so Markdown fences do not render on the page
- Local timezone set to Asia/Kolkata

## Important limitations
- SQLite is retained for development.
- The UPI and card options are only order payment-method labels. No actual payment is processed. Integrate a provider such as Razorpay in test mode before accepting online payments.
- Shipping, returns, coupons and email workflows need business-specific configuration before production.
- `DEBUG` remains enabled for local development. Before deployment, set `DEBUG = False`, configure `ALLOWED_HOSTS`, move `SECRET_KEY` into an environment variable, use HTTPS, and run `python manage.py check --deploy`.
- Remote product images must use valid image URLs. A broken image URL is a product-data issue, not a CSS issue.
