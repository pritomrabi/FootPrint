from django.urls import path

from . import api_views

app_name = "wishlist_api"

urlpatterns = [
    path("", api_views.WishlistDetailAPIView.as_view(), name="wishlist_detail"),
    path("summary/", api_views.WishlistSummaryAPIView.as_view(), name="wishlist_summary"),
    path("check/", api_views.WishlistCheckAPIView.as_view(), name="wishlist_check"),
    path("add/", api_views.WishlistAddAPIView.as_view(), name="add_to_wishlist"),
    path("remove/", api_views.WishlistRemoveAPIView.as_view(), name="remove_from_wishlist"),
    path("toggle/", api_views.WishlistToggleAPIView.as_view(), name="toggle_wishlist"),

    path("clear/", api_views.WishlistClearAPIView.as_view(), name="clear_wishlist"),
    path("sync/", api_views.WishlistSyncAPIView.as_view(), name="sync_wishlist"),
]