from django.shortcuts import render


# Staff Dashboard
def staff_dashboard(request):
    return render(request, 'dashboards/staff_dashboard.html')