from django.shortcuts import render
from django.utils import timezone

from .models import FeatureFlag
from .utils import get_site_setting, seed_default_feature_flags


def health_check_view(request):
    """
    Simple HTML health check page.

    URL:
        /core/health/
    """
    site_setting = get_site_setting()

    context = {
        "site_setting": site_setting,
        "status": "ok",
        "checked_at": timezone.now(),
    }

    return render(request, "core/health.html", context)


def settings_overview_view(request):
    """
    Internal HTML overview for active site setting and feature flags.

    URL:
        /core/settings/
    """
    site_setting = get_site_setting()
    seed_default_feature_flags()

    feature_flags = FeatureFlag.objects.all().order_by("key")

    context = {
        "site_setting": site_setting,
        "feature_flags": feature_flags,
        "checked_at": timezone.now(),
    }

    return render(request, "core/settings_overview.html", context)