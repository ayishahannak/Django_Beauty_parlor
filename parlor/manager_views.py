from django.db.models import Q
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.core.exceptions import ValidationError
from django.shortcuts import render, redirect, get_object_or_404
from .models import Booking, StaffProfile ,CustomerProfile, Feedback
from django.db.models import Avg

# Manager Dashboard
def manager_dashboard(request):
    return render(request, 'manager/dashboard.html')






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