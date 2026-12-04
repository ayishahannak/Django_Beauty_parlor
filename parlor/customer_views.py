from django.shortcuts import render


# Customer Dashboard
def customer_dashboard(request):
    return render(request, 'dashboards/customer_dashboard.html')