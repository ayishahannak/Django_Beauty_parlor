
from django.shortcuts import get_object_or_404 , render, redirect
from django.views.decorators.http import require_POST
from .models import Booking ,Feedback , Treatment, Wishlist
from django.contrib.auth.decorators import login_required
from .forms import BookingForm , FeedbackForm
import razorpay
from django.conf import settings


# Customer Dashboard
def customer_dashboard(request):
    return render(request, 'customer/customer_dashboard.html')







@login_required(login_url='login')
def book(request):
    form = BookingForm(request.POST or None, user=request.user,
                       initial={'treatment': request.GET.get('treatment')}     )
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

    form = FeedbackForm(request.POST or None ,  request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        feedback = form.save(commit=False)
        feedback.booking = booking
        feedback.save()
        return redirect('my_bookings')

    return render(request, 'customer/feedback.html', {'form': form, 'booking': booking})






@login_required(login_url='login')
@require_POST
def toggle_wishlist(request, pk):
    treatment = get_object_or_404(Treatment, pk=pk)
    item, created = Wishlist.objects.get_or_create(
        customer=request.user, treatment=treatment)
    if not created:          # already saved, so remove it
        item.delete()
    return redirect(request.META.get('HTTP_REFERER', 'wishlist'))

@login_required(login_url='login')
def wishlist(request):
    items = Wishlist.objects.filter(customer=request.user)
    return render(request, 'customer/wishlist.html', {'items': items})


@login_required(login_url='login')
def receipt(request, pk):
    booking = get_object_or_404(
        Booking, pk=pk, customer=request.user, status='completed')
    return render(request, 'customer/receipt.html', {'b': booking})




@login_required(login_url='login')
def pay(request, pk):
    booking = get_object_or_404(
        Booking, pk=pk, customer=request.user,
        status__in=['accepted', 'completed'], paid=False)
    client = razorpay.Client(
        auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
    error = ''

    if request.method == 'POST':
        try:
            client.utility.verify_payment_signature({
                'razorpay_order_id': request.session.get(f'order_{pk}'),
                'razorpay_payment_id': request.POST.get('razorpay_payment_id'),
                'razorpay_signature': request.POST.get('razorpay_signature'),
            })
            booking.paid = True
            booking.payment_method = 'Razorpay'
            booking.save()
            return redirect('my_bookings')
        except razorpay.errors.SignatureVerificationError:
            error = 'Payment could not be verified.'

    price = booking.price or booking.treatment.price
    order = client.order.create({'amount': int(price * 100), 'currency': 'INR'})
    request.session[f'order_{pk}'] = order['id']

    return render(request, 'customer/pay.html', {
        'booking': booking, 'price': price, 'order': order,
        'key_id': settings.RAZORPAY_KEY_ID, 'error': error})