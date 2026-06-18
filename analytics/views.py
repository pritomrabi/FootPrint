from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render

from .services import get_analytics_dashboard_context


@staff_member_required
def analytics_dashboard_view(request):
    context = get_analytics_dashboard_context(request)
    return render(request, "analytics/dashboard.html", context)