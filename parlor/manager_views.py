from django.shortcuts import render


# Manager Dashboard
def manager_dashboard(request):
    return render(request, 'dashboards/manager_dashboard.html')