from django.shortcuts import render


# Home Page
def home(request):
    return render(request, 'home.html')


# Login Page
def login_view(request):
    return render(request, 'login.html')


# Registration Page
def register_view(request):
    return render(request, 'register.html')


# Profile Page
def profile_view(request):
    return render(request, 'profile.html')