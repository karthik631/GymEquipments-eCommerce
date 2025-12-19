from django.urls import path
from . import views

urlpatterns = [
    path('', views.HOME, name='home'),
    path('about/', views.about, name='about'),
    path('login/', views.login_view, name='login'),
    path('register/', views.REGISTER, name='register'),
    path('logout/', views.do_logout, name='logout'),
    path('createcategory/', views.create_category, name='create_category'),
    path('viewcategory/', views.view_category, name='view_category'),
    path('category/edit/<int:category_id>/', views.edit_category, name='edit_category'),
    path('category/delete/<int:category_id>/', views.delete_category, name='delete_category'),
    path('add-product/', views.add_product, name='add_product'),

    # Product Management
    path('manage-products/', views.manage_products, name='manage_products'),
    path('products/add/', views.add_product, name='add_product'),
    path('product/edit/<int:id>/', views.edit_product, name='edit_product'),
    path('product/delete/<int:id>/', views.delete_product, name='delete_product'),
    path('manageusers/', views.manage_users, name='manage_users'),
    path('vieworders/', views.view_orders, name='view_orders'),
    path('viewfeedback/', views.view_feedback, name='view_feedback'),
    path('respond-feedback/<int:feedback_id>/', views.respond_feedback, name='respond_feedback'),

    # New User Feature
    path('submitfeedback/', views.submit_feedback, name='submit_feedback'),

    # User Profile
    path('profile/', views.profile, name='profile'),

    # Product, Cart & Orders
    path('product/<int:id>/', views.product_detail, name='product_detail'),
    path('add_to_cart/<int:id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.cart, name='cart'),
    path('buy_now/<int:product_id>/', views.buy_now, name='buy_now'),
    path('buy_now_confirm/<int:product_id>/', views.buy_now_confirm, name='buy_now_confirm'),
    path('process_buy_now/<int:product_id>/', views.process_buy_now, name='process_buy_now'),
    path('update_cart_item/<int:item_id>/', views.update_cart_item, name='update_cart_item'),
    path('remove_cart_item/<int:item_id>/', views.remove_cart_item, name='remove_cart_item'),
    path('checkout/<int:product_id>/', views.buy_now, name='checkout'),
    path('checkout/', views.checkout_cart, name='checkout_cart'),
]