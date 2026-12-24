from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Feedback
from django.utils import timezone
from .models import Booking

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
        already = Booking.objects.filter(
            customer=self.user,
            date=data.get('date'),
            time=data.get('time'),
        ).exclude(status__in=['rejected', 'cancelled'])

        if already.exists():
            raise forms.ValidationError('You already have a booking at this date and time.')
        return data




class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ['rating', 'comment']
        widgets = {'comment': forms.Textarea(attrs={'rows': 3})}




class UserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'email']