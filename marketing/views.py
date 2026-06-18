from django.http import Http404
from django.shortcuts import render

from .models import MarketingBanner
from .selectors import get_marketing_context


def marketing_preview_view(request):
    context = get_marketing_context()
    context["page_title"] = "Marketing Preview"

    return render(request, "marketing/home_marketing_preview.html", context)


def banner_detail_view(request, pk):
    banner = (
        MarketingBanner.objects.select_related(
            "product",
            "category",
            "collection",
        )
        .filter(pk=pk)
        .first()
    )

    if banner is None:
        raise Http404("Marketing banner not found")

    context = {
        "banner": banner,
        "page_title": banner.title,
    }

    return render(request, "marketing/banner_detail.html", context)