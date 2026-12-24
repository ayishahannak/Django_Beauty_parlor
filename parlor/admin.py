from django.contrib import admin
from .models import Treatment, StaffProfile, CustomerProfile, Feedback

admin.site.register(Treatment)
admin.site.register(CustomerProfile)
admin.site.register(StaffProfile)


from .models import Booking, StaffProfile

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['customer', 'treatment', 'date', 'time', 'staff', 'status']
    list_filter = ['status', 'date']

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        if obj:   # show only free staff
            busy = Booking.objects.filter(
                date=obj.date, time=obj.time, status='accepted'
            ).exclude(pk=obj.pk).values('staff')
            form.base_fields['staff'].queryset = StaffProfile.objects.filter(
                user__is_active=True
            ).exclude(pk__in=busy)
        return form





admin.site.register(Feedback)