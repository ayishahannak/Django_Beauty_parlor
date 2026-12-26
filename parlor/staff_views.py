from django.shortcuts import render

from parlor.models import StaffProfile , Booking ,Feedback ,income
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, get_object_or_404 , render
from django.views.decorators.http import require_POST
from django.db.models import Avg

from django.utils import timezone




# Staff Dashboard
# def staff_dashboard(request):
#     done = mine.filter(status='completed')
#     today = timezone.localdate()
#     return render(request, 'staff/dashboard.html')

@login_required(login_url='login')
def staff_dashboard(request):
    if not hasattr(request.user, 'staffprofile'):
        return redirect('home')

    mine = Booking.objects.filter(staff__user=request.user)
    upcoming = mine.filter(status='accepted').order_by('date')
    done = mine.filter(status='completed')
    today = timezone.localdate()
    avg = Feedback.objects.filter(
        booking__staff__user=request.user
    ).aggregate(a=Avg('rating'))['a']

    return render(request, 'staff/dashboard.html', {
        'upcoming': upcoming,
        'completed': done.count(),
        'rating': f'{avg:.1f} ⭐' if avg else '-',
        'today_income': income(done.filter(date=today)),
        'month_income': income(done.filter(date__year=today.year, date__month=today.month)),
        'total_income': income(done),
    })


def specialists_view(request):
    specialists = StaffProfile.objects.select_related('user').all()

    return render(request, 'staff/specialists.html', {
        'specialists': specialists
    })




@login_required(login_url='login')
@require_POST
def complete_booking(request, pk):
    booking = get_object_or_404(
        Booking, pk=pk, staff__user=request.user, status='accepted'
    )
    booking.status = 'completed'
    booking.save()
    return redirect('my_bookings')





@login_required(login_url='login')
def staff_dashboard(request):
    if not hasattr(request.user, 'staffprofile'):
        return redirect('home')

    mine = Booking.objects.filter(staff__user=request.user)
    upcoming = mine.filter(status='accepted').order_by('date')
    avg = Feedback.objects.filter(
        booking__staff__user=request.user
    ).aggregate(a=Avg('rating'))['a']

    return render(request, 'staff/dashboard.html', {
        'upcoming': upcoming,
        'completed': mine.filter(status='completed').count(),
        'rating': f'{avg:.1f} ⭐' if avg else '-',
    })