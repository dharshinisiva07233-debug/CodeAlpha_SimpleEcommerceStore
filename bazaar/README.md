# Bazaar Lane: Django e-commerce store

Needs Python 3.10+. Run these inside this folder:

    python -m venv venv
    venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
    pip install -r requirements.txt
    python manage.py makemigrations shop
    python manage.py migrate
    python manage.py seed
    python manage.py createsuperuser
    python manage.py runserver

Store: http://127.0.0.1:8000  |  Admin: http://127.0.0.1:8000/admin

## Features
Product listing, search, category filter, price sorting, details page, related items,
reviews and ratings, wishlist, cart, coupon (WELCOME10), delivery charge, checkout
(cash on delivery), stock control, order history and cancellation, register/login,
admin panel, dark mode, mobile layout. Database: SQLite.

## Files
shop/models.py (database), shop/views.py (logic), templates/ (HTML), static/ (CSS, JS).
