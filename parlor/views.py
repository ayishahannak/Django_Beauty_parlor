from django.shortcuts import render, redirect
from django.contrib.auth.models import User, Group
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.views.decorators.http import require_POST
from .forms import RegisterForm
from .models import CustomerProfile, StaffProfile , Booking ,Treatment, Feedback
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from django.forms import modelform_factory
from .forms import UserForm


def home(request):
    treatments = Treatment.objects.order_by('category', 'id')
    reviews = Feedback.objects.exclude(comment='').order_by('-id')[:3]
    return render(request, 'home.html', {
        'treatments': treatments,
        'reviews': reviews,
    })





# def register_view(request):
#     form = RegisterForm(request.POST or None)
#
#     if request.method == 'POST' and form.is_valid():
#         user = form.save()
#
#         if form.cleaned_data['role'] == 'staff':
#             Profile = StaffProfile
#         else:
#             Profile = CustomerProfile
#
#         Profile.objects.create(
#             user=user,
#             age=form.cleaned_data['age'],
#             phone=form.cleaned_data['phone'],
#             address=form.cleaned_data['address'],
#         )
#
#         messages.success(request, 'Registered successfully. Please login.')
#         return redirect('login')
#
#     return render(request, 'register.html', {'form': form})

def register_view(request):
    form = RegisterForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        user = form.save()

        CustomerProfile.objects.create(
            user=user,
            age=form.cleaned_data['age'],
            gender=form.cleaned_data['gender'],
            phone=form.cleaned_data['phone'],
            address=form.cleaned_data['address'],
        )

        customer_group, created = Group.objects.get_or_create(
            name='Customer'
        )
        user.groups.add(customer_group)

        messages.success(
            request,
            'Registered successfully. Please login.'
        )
        return redirect('login')

    return render(request, 'register.html', {'form': form})
# User Login


def login_view(request):
    form = AuthenticationForm(request, data=request.POST or None)

    if request.method == 'POST' and form.is_valid():
        login(request, form.get_user())
        return redirect('home')

    return render(request, 'login.html', {'form': form})


# User Logout
@require_POST
def logout_view(request):
    logout(request)
    messages.success(request, "You have logged out successfully.")
    return redirect('home')



@login_required(login_url='login')
def profile_view(request):
    user = request.user
    profile = None

    if user.is_superuser:
        role = "Admin"
    elif StaffProfile.objects.filter(user=user).exists():
        role = "Staff"
        profile = user.staffprofile
    else:
        role = "Customer"
        profile = CustomerProfile.objects.filter(user=user).first()

    return render(request, 'profile.html', {'profile': profile, 'role': role})





@login_required(login_url='login')
def edit_profile(request):
    user = request.user
    details = getattr(user, 'staffprofile', None) or getattr(user, 'customerprofile', None)
    if details is None:
        return redirect('profile')

    DetailsForm = modelform_factory(type(details), fields=['age', 'phone', 'address'])
    user_form = UserForm(request.POST or None, instance=user)
    details_form = DetailsForm(request.POST or None, instance=details)

    if request.method == 'POST' and user_form.is_valid() and details_form.is_valid():
        user_form.save()
        details_form.save()
        return redirect('profile')

    return render(request, 'edit_profile.html',
                  {'user_form': user_form, 'details_form': details_form})






@login_required(login_url='login')
def my_bookings(request):
    bookings = Booking.objects.filter(
        Q(customer=request.user) |
        Q(staff__user=request.user, status__in=['accepted', 'completed'])
    ).order_by('-date')
    return render(request, 'my_bookings.html', {'bookings': bookings})