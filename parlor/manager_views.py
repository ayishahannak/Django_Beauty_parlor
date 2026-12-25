from django.db.models import Q
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.core.exceptions import ValidationError
from django.shortcuts import render, redirect, get_object_or_404
from .models import Booking, StaffProfile ,CustomerProfile, Feedback , income
from django.db.models import Avg
from django.utils import timezone
from django.views.decorators.http import require_POST
from .forms import StaffAddForm, StaffDetailsForm, UserForm
from django.forms import modelform_factory

# Manager Dashboard

def is_admin(user):
    return user.is_superuser

@user_passes_test(is_admin, login_url='login')
def dashboard(request):
    avg = Feedback.objects.aggregate(a=Avg('rating'))['a']
    done = Booking.objects.filter(status='completed')
    today = timezone.localdate()

    cards = [
        ('Total Customers', CustomerProfile.objects.count()),
        ('Total Staff', StaffProfile.objects.count()),
        ('Pending Bookings', Booking.objects.filter(status='pending').count()),
        ('Completed Bookings', done.count()),
        ('Average Rating', f'{avg:.1f} ⭐' if avg else '-'),
    ]

    return render(request, 'manager/dashboard.html', {
        'cards': cards,
        'today_income': income(done.filter(date=today)),
        'month_income': income(done.filter(date__year=today.year, date__month=today.month)),
        'total_income': income(done),
    })



@user_passes_test(is_admin, login_url='login')
def staff_list(request):
    return render(request, 'manager/staff_list.html',
                  {'staff': StaffProfile.objects.all()})

@user_passes_test(is_admin, login_url='login')
def staff_save(request, pk=None):
    profile = get_object_or_404(StaffProfile, pk=pk) if pk else None
    if profile:       # update
        user_form = UserForm(request.POST or None, instance=profile.user)
    else:             # add
        user_form = StaffAddForm(request.POST or None)
    details = StaffDetailsForm(request.POST or None, instance=profile)

    if request.method == 'POST' and user_form.is_valid() and details.is_valid():
        user = user_form.save()
        staff = details.save(commit=False)
        staff.user = user
        staff.save()
        return redirect('staff_list')

    return render(request, 'manager/staff_form.html',
                  {'user_form': user_form, 'details': details})

@user_passes_test(is_admin, login_url='login')
@require_POST
def staff_toggle(request, pk):
    user = get_object_or_404(StaffProfile, pk=pk).user
    user.is_active = not user.is_active     # remove or restore
    user.save()
    return redirect('staff_list')



def is_admin(user):
    return user.is_superuser

@user_passes_test(is_admin, login_url='login')
def admin_bookings(request):
    if request.method == 'POST':
        booking = get_object_or_404(Booking, pk=request.POST.get('booking_id'))
        booking.status = 'accepted' if request.POST.get('action') == 'accept' else 'rejected'
        booking.staff_id = None
        if booking.status == 'accepted':
            booking.staff_id = request.POST.get('staff') or None
        try:
            booking.full_clean()
            booking.save()
            messages.success(request, 'Booking updated.')
        except ValidationError as e:
            messages.error(request, ' '.join(e.messages))
        return redirect('admin_bookings')
    bookings = Booking.objects.order_by('-date')

    q = request.GET.get('q', '')
    status = request.GET.get('status', '')
    date = request.GET.get('date', '')

    if q:
        bookings = bookings.filter(
            Q(customer__username__icontains=q) | Q(treatment__name__icontains=q)
        )
    if status:
        bookings = bookings.filter(status=status)
    if date:
        bookings = bookings.filter(date=date)

    bookings = list(bookings)
    for b in bookings:
        busy = Booking.objects.filter(
            date=b.date, time=b.time, status='accepted'
        ).values('staff')
        b.free_staff = StaffProfile.objects.filter(user__is_active=True).exclude(pk__in=busy)
        b.free_staff = [s for s in b.free_staff if not s.is_full(b.date)]
    return render(request, 'manager/bookings.html', {'bookings': bookings})




@user_passes_test(is_admin, login_url='login')
def dashboard(request):
    avg = Feedback.objects.aggregate(a=Avg('rating'))['a']

    cards = [
        ('Total Customers', CustomerProfile.objects.count()),
        ('Total Staff', StaffProfile.objects.count()),
        ('Pending Bookings', Booking.objects.filter(status='pending').count()),
        ('Completed Bookings', Booking.objects.filter(status='completed').count()),
        ('Average Rating', f'{avg:.1f} ⭐' if avg else '-'),
    ]
    return render(request, 'manager/dashboard.html', {'cards': cards})




@user_passes_test(is_admin, login_url='login')
def staff_list(request):
    return render(request, 'manager/staff_list.html',
                  {'staff': StaffProfile.objects.all()})

@user_passes_test(is_admin, login_url='login')
def staff_save(request, pk=None):
    profile = get_object_or_404(StaffProfile, pk=pk) if pk else None
    if profile:       # update
        user_form = UserForm(request.POST or None, instance=profile.user)
    else:             # add
        user_form = StaffAddForm(request.POST or None)
    details = StaffDetailsForm(request.POST or None, instance=profile)

    if profile:
        user_form = None
        details = modelform_factory(StaffProfile, fields=['max_per_day'])(
            request.POST or None, instance=profile)

    if request.method == 'POST' and details.is_valid() and (profile or user_form.is_valid()):
        user = profile.user if profile else user_form.save()
        staff = details.save(commit=False)
        staff.user = user
        staff.save()
        return redirect('staff_list')

    return render(request, 'manager/staff_form.html',
                  {'user_form': user_form, 'details': details})

@user_passes_test(is_admin, login_url='login')
@require_POST
def staff_toggle(request, pk):
    user = get_object_or_404(StaffProfile, pk=pk).user
    user.is_active = not user.is_active     # remove or restore
    user.save()
    return redirect('staff_list')