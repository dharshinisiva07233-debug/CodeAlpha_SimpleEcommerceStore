from django.urls import path
from . import views as v
urlpatterns = [
    path("", v.landing, name="landing"),
    path("shop/", v.home, name="home"),
    path("product/<int:pk>/", v.product, name="product"),
    path("cart/", v.cart, name="cart"),
    path("cart/<int:pk>/", v.cart_update, name="cart_update"),
    path("checkout/", v.checkout, name="checkout"),
    path("orders/", v.orders, name="orders"),
    path("orders/<int:pk>/cancel/", v.cancel, name="cancel"),
    path("wishlist/", v.wishlist, name="wishlist"),
    path("wishlist/<int:pk>/", v.wish, name="wish"),
    path("register/", v.register, name="register"),
]
