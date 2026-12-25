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
            full = [s.pk for s in StaffProfile.objects.all() if s.is_full(obj.date, obj.pk)]
            form.base_fields['staff'].queryset = form.base_fields['staff'].queryset.exclude(pk__in=full)
        return form





@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ['booking', 'rating', 'photo', 'photo_approved']
    list_editable = ['photo_approved']