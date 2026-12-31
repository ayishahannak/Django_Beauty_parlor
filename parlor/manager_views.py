from django.db.models import Q
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.core.exceptions import ValidationError
from django.shortcuts import render, redirect, get_object_or_404
from .models import Booking, StaffProfile ,CustomerProfile, Feedback , income
from django.db.models import Avg
from django.core.paginator import Paginator
from django.utils import timezone
from django.views.decorators.http import require_POST
from .forms import StaffAddForm, StaffDetailsForm, UserForm
from django.forms import modelform_factory
from datetime import date
from django.db.models import Avg, Count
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
    staff_ratings = []
    for s in StaffProfile.objects.filter(user__is_active=True):
        r = Feedback.objects.filter(booking__staff=s).aggregate(a=Avg('rating'), c=Count('id'))
        staff_ratings.append((s.user.username, round(r['a'] or 0, 1), r['c']))


    return render(request, 'manager/dashboard.html', {
        'cards': cards,
        'staff_ratings': staff_ratings,
        'staff_names': [row[0] for row in staff_ratings],
        'staff_scores': [row[1] for row in staff_ratings],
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
    bookings = Paginator(bookings, 10).get_page(request.GET.get('page'))
    for b in bookings:
        busy = Booking.objects.filter(
            date=b.date, time=b.time, status='accepted'
        ).values('staff')
        b.free_staff = StaffProfile.objects.filter(user__is_active=True).exclude(pk__in=busy)
        b.free_staff = [s for s in b.free_staff if not s.is_full(b.date)]
    return render(request, 'manager/bookings.html', {'bookings': bookings})


@require_POST
@user_passes_test(is_admin)
def mark_paid(request, pk):
    booking = get_object_or_404(
        Booking, pk=pk, status__in=['accepted', 'completed'], paid=False)
    booking.paid = True
    booking.payment_method = 'Cash'
    booking.save()
    return redirect('admin_bookings')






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