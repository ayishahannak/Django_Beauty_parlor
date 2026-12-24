from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError

class CustomerProfile(models.Model):
    GENDER_CHOICES = [
        ('Female', 'Female'),
        ('Male', 'Male'),
        ('Other', 'Other'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    age = models.PositiveIntegerField(null=True, blank=True)
    gender = models.CharField(
        max_length=10,
        choices=GENDER_CHOICES,
        blank=True
    )
    phone = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)

    def __str__(self):
        return self.user.username

class StaffProfile(models.Model):
    GENDER_CHOICES = [
        ('Female', 'Female'),
        ('Male', 'Male'),
        ('Other', 'Other'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    age = models.PositiveIntegerField(null=True, blank=True)
    gender = models.CharField(
        max_length=10,
        choices=GENDER_CHOICES,
        blank=True
    )
    phone = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)

    def __str__(self):
        return self.user.username



class Treatment(models.Model):
    category = models.CharField(max_length=50)   # Skin Care / Hair Care
    name = models.CharField(max_length=100)
    price = models.PositiveIntegerField()

    def __str__(self):
        return self.name







class Booking(models.Model):
    TIMES = [(t, t) for t in ['10:00 AM', '11:00 AM', '12:00 PM',
                              '02:00 PM', '03:00 PM', '04:00 PM']]
    STATUS = [('pending', 'Pending'), ('accepted', 'Accepted'),
              ('rejected', 'Rejected'), ('completed', 'Completed'),
              ('cancelled', 'Cancelled')]

    customer = models.ForeignKey(User, on_delete=models.CASCADE)
    treatment = models.ForeignKey(Treatment, on_delete=models.CASCADE)
    date = models.DateField()
    time = models.CharField(max_length=10, choices=TIMES)
    staff = models.ForeignKey(StaffProfile, on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS, default='pending')   # this was missing

    def clean(self):
        if self.status == 'accepted':
            if not self.staff:
                raise ValidationError('Select a staff member.')
            busy = Booking.objects.filter(
                staff=self.staff, date=self.date, time=self.time, status='accepted'
            ).exclude(pk=self.pk)
            if busy.exists():
                raise ValidationError('This staff is already booked at that time.')



class Feedback(models.Model):
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE)
    rating = models.IntegerField(choices=[(i, f'{i} ⭐') for i in range(1, 6)])
    comment = models.TextField(blank=True)

    def __str__(self):
        return f'{self.booking.customer} - {self.rating}'