from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('shop/', views.shop, name='products'),

    # Customer Auth
    path('register/customer/', views.register_customer, name='register_customer'),
    path('login/customer/', views.login_customer, name='login_customer'),
    path('logout/customer/', views.logout_customer, name='logout_customer'),

    # Cart & Checkout
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('add-full-look/<int:look_id>/', views.add_full_look, name='add_full_look'),
    path('cart/', views.cart_view, name='cart'),
    path('cart/increase/<int:cart_id>/', views.increase_cart, name='increase_cart'),
    path('cart/decrease/<int:cart_id>/', views.decrease_cart, name='decrease_cart'),
    path('cart/remove/<int:cart_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('checkout/', views.checkout_view, name='checkout'),
    path('orders/', views.my_orders, name='my_orders'),

    # Seller Auth & Upload
    path('register/seller/', views.register_seller, name='register_seller'),
    path('login/seller/', views.login_seller, name='login_seller'),
    path('logout/seller/', views.logout_seller, name='logout_seller'),
    path('seller/home/', views.seller_home, name='seller_home'),
    path('seller/add-product/', views.add_product, name='add_product'),
]