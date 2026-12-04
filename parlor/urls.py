from django.urls import path

from parlor import customer_views, staff_views, manager_views, views

urlpatterns = [

    # Common Pages
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('profile/', views.profile_view, name='profile'),

    # Manager
    path('manager-dashboard/',
         manager_views.manager_dashboard,
         name='manager_dashboard'),

    # Staff
    path('staff-dashboard/',
         staff_views.staff_dashboard,
         name='staff_dashboard'),

    # Customer
    path('customer-dashboard/',
         customer_views.customer_dashboard,
         name='customer_dashboard'),

]