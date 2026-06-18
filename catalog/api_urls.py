from django.urls import path

from . import api_views

app_name = "catalog_api"

urlpatterns = [
    path("products/", api_views.ProductListAPIView.as_view(), name="product_list"),
    path("products/<slug:slug>/", api_views.ProductDetailAPIView.as_view(), name="product_detail"),

    path("categories/", api_views.CategoryListAPIView.as_view(), name="category_list"),
    path("categories/<slug:slug>/", api_views.CategoryDetailAPIView.as_view(), name="category_detail"),

    path("collections/", api_views.CollectionListAPIView.as_view(), name="collection_list"),

    path("filters/", api_views.FilterOptionsAPIView.as_view(), name="filters"),
    path("bootstrap/", api_views.ShopBootstrapAPIView.as_view(), name="shop_bootstrap"),
]