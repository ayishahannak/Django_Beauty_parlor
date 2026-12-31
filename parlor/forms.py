from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Feedback, StaffProfile
from django.utils import timezone
from .models import Booking
from datetime import datetime

# class RegisterForm(UserCreationForm):
#     role = forms.ChoiceField(
#         choices=[('customer', 'Customer'), ('staff', 'Staff')],
#         widget=forms.RadioSelect,
#         label='Register as'
#     )
#     age = forms.IntegerField(required=False, min_value=1)
#     gender = forms.ChoiceField(
#         choices=[
#             ('', 'Select Gender'),
#             ('Female', 'Female'),
#             ('Male', 'Male'),
#             ('Other', 'Other'),
#         ],
#         required=False
#     )
#     phone = forms.CharField(max_length=15, required=False)
#     address = forms.CharField(required=False, widget=forms.Textarea(attrs={'rows': 3}))
#
#     class Meta:
#         model = User
#         fields = ['username', 'email',   'gender','password1', 'password2']
#
#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         for field in self.fields.values():
#             field.help_text = None


class RegisterForm(UserCreationForm):
    age = forms.IntegerField(required=False, min_value=1)

    gender = forms.ChoiceField(
        choices=[
            ('', 'Select Gender'),
            ('Female', 'Female'),
            ('Male', 'Male'),
            ('Other', 'Other'),
        ],
        required=False
    )

    phone = forms.CharField(max_length=15, required=False)
    address = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'rows': 3})
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.help_text = None




class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['treatment', 'date', 'time']
        widgets = {'date': forms.DateInput(attrs={'type': 'date'})}

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean_date(self):
        date = self.cleaned_data['date']
        if date < timezone.localdate():
            raise forms.ValidationError('Choose today or a future date.')
        return date

    def clean(self):
        data = super().clean()
        day = data.get('date')
        slot = data.get('time')

        # 1. past time today
        if day == timezone.localdate() and slot:
            if datetime.strptime(slot, '%I:%M %p').time() <= timezone.localtime().time():
                raise forms.ValidationError('That time has already passed today. Choose a later time.')

        # 2. same customer, same date and time
        already = Booking.objects.filter(
            customer=self.user, date=day, time=slot,
        ).exclude(status__in=['rejected', 'cancelled'])

        if already.exists():
            raise forms.ValidationError('You already have a booking at this date and time.')

        # 3. all staff full
        if day:
            capacity = sum(s.max_per_day for s in StaffProfile.objects.filter(user__is_active=True))
            booked = Booking.objects.filter(date=day).exclude(
                status__in=['rejected', 'cancelled']).count()
            if booked >= capacity:
                raise forms.ValidationError('Fully booked on this date. Choose another day.')

        return data




class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ['rating', 'comment','photo']
        widgets = {'comment': forms.Textarea(attrs={'rows': 3})}




class UserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'email']




class StaffAddForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['username', 'email']

class StaffDetailsForm(forms.ModelForm):
    class Meta:
        model = StaffProfile
        fields = ['age', 'phone', 'address', 'max_per_day']
