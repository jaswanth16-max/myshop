from django.urls import path
from django.contrib.auth import views as auth_views

from . import views


urlpatterns = [

    path(
        "",
        views.home,
        name="home"
    ),

    path(
        "products/",
        views.products,
        name="products"
    ),

    path(
        "products/<int:pk>/",
        views.product_detail,
        name="product_detail"
    ),

    path(
        "cart/",
        views.cart,
        name="cart"
    ),

    path(
        "cart/add/<int:pk>/",
        views.add_to_cart,
        name="add_to_cart"
    ),

    path(
        "cart/update/<int:pk>/",
        views.update_cart,
        name="update_cart"
    ),

    path(
        "cart/remove/<int:pk>/",
        views.remove_from_cart,
        name="remove_from_cart"
    ),

    path(
        "checkout/",
        views.checkout,
        name="checkout"
    ),

    path(
        "orders/",
        views.orders,
        name="orders"
    ),

    path(
        "register/",
        views.register,
        name="register"
    ),

    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="login.html"
        ),
        name="login"
    ),

    path(
        "logout/",
        auth_views.LogoutView.as_view(),
        name="logout"
    ),
    path("account/", views.account, name="account"),
path("wishlist/", views.wishlist, name="wishlist"),
path(
    "wishlist/toggle/<int:pk>/",
    views.wishlist_toggle,
    name="wishlist_toggle",
),
path(
    "products/<int:pk>/review/",
    views.add_review,
    name="add_review",
),
]