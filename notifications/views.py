from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render

from .selectors import get_failed_notification_logs, get_recent_notification_logs


@staff_member_required
def notification_overview_view(request):
    recent_logs = get_recent_notification_logs(limit=50)
    failed_logs = get_failed_notification_logs(limit=30)

    context = {
        "page_title": "Notification Overview",
        "recent_logs": recent_logs,
        "failed_logs": failed_logs,
    }

    return render(request, "notifications/notification_overview.html", context)