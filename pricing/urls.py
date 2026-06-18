from django.urls import path

from . import views

app_name = "pricing"

urlpatterns = [
    path("", views.pricing_overview_view, name="overview"),
    path("quote-test/", views.quote_test_view, name="quote_test"),
]