from django.urls import path
from parlor import customer_views, staff_views, manager_views, views
from django.contrib.auth import views as auth_views

urlpatterns = [

    # Common Pages
    path('', views.home, name='home'),
path('login/', views.login_view, name='login'),
path('register/', views.register_view, name='register'),
path('logout/', views.logout_view, name='logout'),
path('profile/', views.profile_view, name='profile'),
path('profile/edit/', views.edit_profile, name='edit_profile'),

    # Manager
    path('manager-dashboard/',
         manager_views.manager_dashboard,
         name='manager_dashboard'),

    # Staff
    path('staff-dashboard/',
         staff_views.staff_dashboard,
         name='staff_dashboard'),
path('specialists/', staff_views.specialists_view, name='specialists'),

    # Customer
    path('customer-dashboard/',
         customer_views.customer_dashboard,
         name='customer_dashboard'),
    path('book/', customer_views.book, name='book'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),

path('complete/<int:pk>/', staff_views.complete_booking, name='complete_booking'),
path('cancel/<int:pk>/', customer_views.cancel_booking, name='cancel_booking'),
path('manage-bookings/', manager_views.admin_bookings, name='admin_bookings'),
path('dashboard/', manager_views.dashboard, name='dashboard'),
path('staff-dashboard/', staff_views.staff_dashboard, name='staff_dashboard'),
path('feedback/<int:pk>/', customer_views.give_feedback, name='give_feedback'),






path('password-reset/', auth_views.PasswordResetView.as_view(), name='password_reset'),
path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(), name='password_reset_done'),
path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
path('reset/done/', auth_views.PasswordResetCompleteView.as_view(), name='password_reset_complete'),

]