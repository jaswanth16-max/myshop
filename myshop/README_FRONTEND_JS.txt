MYSHOP FRONTEND + JAVASCRIPT

This package is based on your existing MyShop Django project and includes HTML templates, CSS, and static/js/main.js.

Before replacing files, back up shop/templates and shop/static/css/style.css. Copy the included shop/templates/ files and shop/static/css/style.css and shop/static/js/main.js into the same paths in your existing project.

Then run from the folder containing manage.py:
  python manage.py check
  python manage.py runserver

Open http://127.0.0.1:8000/ and press Ctrl+Shift+R.

JavaScript adds mobile navigation support, current-page product filtering where marked, sort auto-submit, quantity bounds, dismissible messages, copy-link feedback, and checkout double-submit prevention. Django still handles sessions, CSRF, database changes, inventory and checkout validation.

This package does not replace your database or backend code. If a template URL or context variable differs from your current project, use the exact files in this ZIP as a starting point and share the error for matching.
