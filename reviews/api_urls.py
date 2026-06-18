from django.urls import path

from . import api_views

app_name = "reviews_api"

urlpatterns = [
    # Public product review APIs
    path(
        "product/<slug:slug>/",
        api_views.ProductReviewListAPIView.as_view(),
        name="product_reviews",
    ),
    path(
        "product/<slug:slug>/summary/",
        api_views.ProductReviewSummaryAPIView.as_view(),
        name="product_review_summary",
    ),

    # Customer APIs
    path("my/", api_views.MyReviewListAPIView.as_view(), name="my_reviews"),
    path(
        "reviewable-items/",
        api_views.MyReviewableOrderItemListAPIView.as_view(),
        name="reviewable_items",
    ),
    path(
        "product/<slug:slug>/can-review/",
        api_views.CanReviewProductAPIView.as_view(),
        name="can_review_product",
    ),
    path(
        "product/<slug:slug>/submit/",
        api_views.SubmitProductReviewAPIView.as_view(),
        name="submit_product_review",
    ),
    path(
        "order-item/<int:order_item_id>/submit/",
        api_views.SubmitOrderItemReviewAPIView.as_view(),
        name="submit_order_item_review",
    ),

    # Common choices
    path("choices/", api_views.ReviewChoicesAPIView.as_view(), name="choices"),

    # Admin APIs
    path("admin/reviews/", api_views.AdminReviewListAPIView.as_view(), name="admin_reviews"),
    path(
        "admin/reviews/pending/",
        api_views.AdminPendingReviewListAPIView.as_view(),
        name="admin_pending_reviews",
    ),
    path(
        "admin/reviews/<int:pk>/",
        api_views.AdminReviewDetailAPIView.as_view(),
        name="admin_review_detail",
    ),
    path(
        "admin/reviews/<int:pk>/status/",
        api_views.AdminReviewStatusUpdateAPIView.as_view(),
        name="admin_review_status_update",
    ),
]