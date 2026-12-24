from django.shortcuts import render

from parlor.models import StaffProfile , Booking ,Feedback
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, get_object_or_404 , render
from django.views.decorators.http import require_POST
from django.db.models import Avg





# Staff Dashboard
def staff_dashboard(request):
    return render(request, 'staff/dashboard.html')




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