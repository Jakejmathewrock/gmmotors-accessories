from django.urls import path
from django.contrib.auth import views as auth_views
from . import views, admin_views

urlpatterns = [
    # Storefront endpoints
    path('', views.home, name='home'),
    path('shop/', views.product_list, name='product_list'),
    path('shop/<slug:slug>/', views.product_detail, name='product_detail'),
    
    # Authentication endpoints
    path('register/', views.register_user, name='register'),
    path('login/', views.login_user, name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
    path('profile/', views.profile, name='profile'),
    
    # Cart endpoints
    path('cart/', views.cart, name='cart'),
    path('cart/add/', views.add_to_cart_ajax, name='add_to_cart_ajax'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/update/<int:item_id>/', views.update_cart_quantity, name='update_cart_quantity'),
    
    # Wishlist endpoints
    path('wishlist/', views.wishlist, name='wishlist'),
    path('wishlist/toggle/', views.toggle_wishlist_ajax, name='toggle_wishlist_ajax'),
    
    # Notifications endpoints
    path('notifications/', views.notifications_list, name='notifications_list'),
    path('notifications/mark-read/', views.mark_notifications_read, name='mark_notifications_read'),
    
    # Orders and Checkout endpoints
    path('checkout/', views.checkout, name='checkout'),
    path('checkout/payment/<str:order_number>/', views.payment_view, name='payment_view'),
    path('checkout/payment/success/<str:order_number>/', views.payment_success, name='payment_success'),
    path('orders/', views.order_history, name='order_history'),
    path('orders/<str:order_number>/', views.order_detail, name='order_detail'),
    path('orders/<str:order_number>/invoice/', views.generate_pdf_invoice, name='generate_pdf_invoice'),

    # Admin Panel CRUD endpoints
    path('admin-panel/', admin_views.admin_dashboard, name='admin_dashboard'),
    
    # Admin Product endpoints
    path('admin-panel/products/', admin_views.admin_products, name='admin_products'),
    path('admin-panel/products/add/', admin_views.admin_product_create, name='admin_product_create'),
    path('admin-panel/products/<int:pk>/edit/', admin_views.admin_product_update, name='admin_product_update'),
    path('admin-panel/products/<int:pk>/delete/', admin_views.admin_product_delete, name='admin_product_delete'),
    
    # Admin Category endpoints
    path('admin-panel/categories/', admin_views.admin_categories, name='admin_categories'),
    path('admin-panel/categories/add/', admin_views.admin_category_create, name='admin_category_create'),
    path('admin-panel/categories/<int:pk>/edit/', admin_views.admin_category_update, name='admin_category_update'),
    
    # Admin Order endpoints
    path('admin-panel/orders/', admin_views.admin_orders, name='admin_orders'),
    path('admin-panel/orders/<int:pk>/', admin_views.admin_order_detail, name='admin_order_detail'),
]
