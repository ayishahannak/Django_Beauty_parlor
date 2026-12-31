from django.urls import path, reverse_lazy
from django.contrib.auth import views as auth_views
from parlor import customer_views, staff_views, manager_views, views

urlpatterns = [
    # Common
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('category/<str:name>/', views.category, name='category'),
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    path('revenue/', views.revenue, name='revenue'),

    # Admin
    path('dashboard/', manager_views.dashboard, name='dashboard'),
    path('manage-bookings/', manager_views.admin_bookings, name='admin_bookings'),

    # Staff
    path('staff-dashboard/', staff_views.staff_dashboard, name='staff_dashboard'),
    path('complete/<int:pk>/', staff_views.complete_booking, name='complete_booking'),
    path('specialists/', staff_views.specialists_view, name='specialists'),

    # Customer
    path('customer-dashboard/', customer_views.customer_dashboard, name='customer_dashboard'),
    path('book/', customer_views.book, name='book'),
    path('cancel/<int:pk>/', customer_views.cancel_booking, name='cancel_booking'),
    path('feedback/<int:pk>/', customer_views.give_feedback, name='give_feedback'),
    path('wishlist/', customer_views.wishlist, name='wishlist'),
    path('wishlist/<int:pk>/', customer_views.toggle_wishlist, name='toggle_wishlist'),
path('reviews/', views.reviews, name='reviews'),

    # Password
    path('password/', auth_views.PasswordChangeView.as_view(
        success_url=reverse_lazy('profile')), name='password'),
    path('password-reset/', auth_views.PasswordResetView.as_view(), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(), name='password_reset_complete'),

path('beauticians/', manager_views.staff_list, name='staff_list'),
path('beauticians/add/', manager_views.staff_save, name='staff_add'),
path('beauticians/<int:pk>/', manager_views.staff_save, name='staff_edit'),
path('beauticians/<int:pk>/toggle/', manager_views.staff_toggle, name='staff_toggle'),


path('receipt/<int:pk>/', customer_views.receipt, name='receipt'),
path('pay/<int:pk>/', customer_views.pay, name='pay'),
path('mark-paid/<int:pk>/', manager_views.mark_paid, name='mark_paid'),

]