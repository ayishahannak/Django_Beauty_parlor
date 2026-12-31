from datetime import timedelta
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from .forms import BookingForm
from .models import Booking, StaffProfile, Treatment, Wishlist


class ParlorTests(TestCase):
    def setUp(self):
        self.staff_user = User.objects.create_user('anu', password='test12345')
        self.staff = StaffProfile.objects.create(
            user=self.staff_user, age=25, phone='9999999999',
            address='Test', max_per_day=1)
        self.sara = User.objects.create_user('sara', password='test12345')
        self.meena = User.objects.create_user('meena', password='test12345')
        self.facial = Treatment.objects.create(
            category='Skin Care', name='Basic Facial', price=500, duration=60)
        self.tomorrow = timezone.localdate() + timedelta(days=1)
        self.booking = Booking.objects.create(
            customer=self.sara, treatment=self.facial, staff=self.staff,
            date=self.tomorrow, time='10:00 AM', status='accepted')

    def make_booking(self, time):
        return Booking(customer=self.meena, treatment=self.facial,
                       staff=self.staff, date=self.tomorrow,
                       time=time, status='accepted')

    def test_home_opens(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)

    def test_dashboard_needs_admin(self):
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 302)

    def test_no_double_booking(self):
        with self.assertRaises(ValidationError):
            self.make_booking('10:00 AM').full_clean()

    def test_daily_limit(self):
        with self.assertRaises(ValidationError):
            self.make_booking('11:00 AM').full_clean()

    def test_past_date_refused(self):
        form = BookingForm(data={
            'treatment': self.facial.id,
            'date': timezone.localdate() - timedelta(days=1),
            'time': '10:00 AM'}, user=self.meena)
        self.assertFalse(form.is_valid())

    def test_staff_can_complete(self):
        self.booking.date = timezone.localdate()
        self.booking.save()
        self.client.force_login(self.staff_user)
        self.client.post(reverse('complete_booking', args=[self.booking.id]))
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, 'completed')
        self.assertEqual(self.booking.price, 500)

    def test_cannot_cancel_others_booking(self):
        self.client.force_login(self.meena)
        response = self.client.post(
            reverse('cancel_booking', args=[self.booking.id]))
        self.assertEqual(response.status_code, 404)

    def test_wishlist_add_remove(self):
        self.client.force_login(self.sara)
        url = reverse('toggle_wishlist', args=[self.facial.id])
        self.client.post(url)
        self.assertEqual(Wishlist.objects.count(), 1)
        self.client.post(url)
        self.assertEqual(Wishlist.objects.count(), 0)