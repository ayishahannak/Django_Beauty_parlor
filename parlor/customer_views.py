
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST
from .models import Booking ,Feedback
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from .forms import BookingForm , FeedbackForm


# Customer Dashboard
def customer_dashboard(request):
    return render(request, 'customer/customer_dashboard.html')







@login_required(login_url='login')
def book(request):
    form = BookingForm(request.POST or None, user=request.user)
    if request.method == 'POST' and form.is_valid():
        booking = form.save(commit=False)
        booking.customer = request.user
        booking.save()
        return redirect('my_bookings')
    return render(request, 'customer/book.html', {'form': form})



@login_required(login_url='login')
@require_POST
def cancel_booking(request, pk):
    booking = get_object_or_404(
        Booking, pk=pk, customer=request.user, status__in=['pending', 'accepted']
    )
    booking.status = 'cancelled'
    booking.save()
    return redirect('my_bookings')





@login_required(login_url='login')
def give_feedback(request, pk):
    booking = get_object_or_404(
        Booking, pk=pk, customer=request.user, status='completed'
    )
    if Feedback.objects.filter(booking=booking).exists():
        return redirect('my_bookings')

    form = FeedbackForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        feedback = form.save(commit=False)
        feedback.booking = booking
        feedback.save()
        return redirect('my_bookings')

    return render(request, 'customer/feedback.html', {'form': form, 'booking': booking})