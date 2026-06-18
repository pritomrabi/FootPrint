from django.db.models import BooleanField, Case, Count, DecimalField, Min, Max, Q, Value, When
from django.db.models.functions import Coalesce
from django_filters import rest_framework as filters
from rest_framework import status
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db import models
from .models import (
    Category,
    Product,
    ProductAttribute,
    ProductCollection,
    ProductVariant,
)
from .selectors import (
    get_active_categories,
    get_active_product_queryset,
    get_best_sellers,
    get_featured_products,
    get_new_arrivals,
    get_product_by_slug,
    get_products_by_category,
    get_related_products,
)
from .serializers import (
    CategorySerializer,
    ProductAttributeSerializer,
    ProductCollectionSerializer,
    ProductDetailSerializer,
    ProductListSerializer,
)


class ProductFilter(filters.FilterSet):
    search = filters.CharFilter(method="filter_search")
    category = filters.CharFilter(method="filter_category")
    collection = filters.CharFilter(method="filter_collection")

    min_price = filters.NumberFilter(method="filter_min_price")
    max_price = filters.NumberFilter(method="filter_max_price")

    featured = filters.BooleanFilter(field_name="is_featured")
    new_arrival = filters.BooleanFilter(field_name="is_new_arrival")
    best_seller = filters.BooleanFilter(field_name="is_best_seller")
    sale = filters.BooleanFilter(method="filter_sale")

    material = filters.CharFilter(field_name="material", lookup_expr="icontains")
    attribute = filters.CharFilter(method="filter_attribute")

    class Meta:
        model = Product
        fields = [
            "search",
            "category",
            "collection",
            "min_price",
            "max_price",
            "featured",
            "new_arrival",
            "best_seller",
            "sale",
            "material",
            "attribute",
        ]

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset

        return queryset.filter(
            Q(name__icontains=value)
            | Q(short_description__icontains=value)
            | Q(description__icontains=value)
            | Q(material__icontains=value)
            | Q(category__name__icontains=value)
            | Q(variants__sku__icontains=value)
            | Q(variants__name__icontains=value)
        ).distinct()

    def filter_category(self, queryset, name, value):
        if not value:
            return queryset

        category = Category.objects.filter(slug=value, is_active=True).first()

        if not category:
            return queryset.none()

        child_ids = Category.objects.filter(
            parent=category,
            is_active=True,
        ).values_list("id", flat=True)

        category_ids = [category.id, *child_ids]

        return queryset.filter(category_id__in=category_ids)

    def filter_collection(self, queryset, name, value):
        if not value:
            return queryset

        return queryset.filter(
            collections__slug=value,
            collections__is_active=True,
        ).distinct()

    def filter_min_price(self, queryset, name, value):
        if value is None:
            return queryset

        return queryset.filter(
            variants__is_active=True,
            variants__regular_price__gte=value,
        ).distinct()

    def filter_max_price(self, queryset, name, value):
        if value is None:
            return queryset

        return queryset.filter(
            variants__is_active=True,
            variants__regular_price__lte=value,
        ).distinct()

    def filter_sale(self, queryset, name, value):
        if value is True:
            return queryset.filter(
                variants__is_active=True,
                variants__sale_price__isnull=False,
                variants__sale_price__lt=models.F("variants__regular_price"),
            ).distinct()

        return queryset

    def filter_attribute(self, queryset, name, value):
        """
        Example:
        /api/shop/products/?attribute=color:black
        /api/shop/products/?attribute=size:42
        """
        if not value or ":" not in value:
            return queryset

        attribute_slug, attribute_value = value.split(":", 1)

        return queryset.filter(
            attribute_values__attribute__slug=attribute_slug.strip(),
            attribute_values__value__iexact=attribute_value.strip(),
        ).distinct()


def annotate_product_queryset(queryset):
    return queryset.annotate(
        min_price=Min(
            Case(
                When(
                    variants__sale_price__isnull=False,
                    variants__sale_price__lt=models.F("variants__regular_price"),
                    then="variants__sale_price",
                ),
                default="variants__regular_price",
                output_field=DecimalField(max_digits=10, decimal_places=2),
            ),
            filter=Q(variants__is_active=True),
        ),
        max_price=Max(
            Case(
                When(
                    variants__sale_price__isnull=False,
                    variants__sale_price__lt=models.F("variants__regular_price"),
                    then="variants__sale_price",
                ),
                default="variants__regular_price",
                output_field=DecimalField(max_digits=10, decimal_places=2),
            ),
            filter=Q(variants__is_active=True),
        ),
        has_sale=Case(
            When(
                variants__is_active=True,
                variants__sale_price__isnull=False,
                variants__sale_price__lt=models.F("variants__regular_price"),
                then=Value(True),
            ),
            default=Value(False),
            output_field=BooleanField(),
        ),
    ).distinct()


class ProductListAPIView(ListAPIView):
    """
    Product list with search/filter/order.

    Examples:
    /api/shop/products/
    /api/shop/products/?search=sneaker
    /api/shop/products/?category=mens-sneakers
    /api/shop/products/?min_price=1000&max_price=3000
    /api/shop/products/?featured=true
    /api/shop/products/?new_arrival=true
    /api/shop/products/?best_seller=true
    /api/shop/products/?sale=true
    /api/shop/products/?ordering=price_low
    """

    serializer_class = ProductListSerializer
    permission_classes = [AllowAny]
    filterset_class = ProductFilter

    def get_queryset(self):
        queryset = get_active_product_queryset()
        queryset = annotate_product_queryset(queryset)

        ordering = self.request.query_params.get("ordering", "featured")

        if ordering == "newest":
            return queryset.order_by("-created_at")

        if ordering == "price_low":
            return queryset.order_by("min_price", "-created_at")

        if ordering == "price_high":
            return queryset.order_by("-min_price", "-created_at")

        if ordering == "best_sellers":
            return queryset.order_by("-is_best_seller", "-created_at")

        if ordering == "sale":
            return queryset.order_by("-has_sale", "-created_at")

        return queryset.order_by("-is_featured", "-created_at")


class ProductDetailAPIView(RetrieveAPIView):
    serializer_class = ProductDetailSerializer
    permission_classes = [AllowAny]
    lookup_field = "slug"

    def get_queryset(self):
        queryset = get_active_product_queryset()
        return annotate_product_queryset(queryset)

    def retrieve(self, request, *args, **kwargs):
        product = self.get_object()

        # get_related_products(product, limit=4) already sliced.
        # So do not pass it into annotate_product_queryset().
        related_products = get_related_products(product, limit=4)

        data = ProductDetailSerializer(
            product,
            context={"request": request},
        ).data

        data["related_products"] = ProductListSerializer(
            related_products,
            many=True,
            context={"request": request},
        ).data

        return Response(data, status=status.HTTP_200_OK)


class CategoryListAPIView(ListAPIView):
    serializer_class = CategorySerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def get_queryset(self):
        return (
            get_active_categories()
            .annotate(
                product_count=Count(
                    "products",
                    filter=Q(products__is_active=True),
                    distinct=True,
                )
            )
            .order_by("sort_order", "name")
        )


class CategoryDetailAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, slug):
        category, products = get_products_by_category(slug)

        if category is None:
            return Response(
                {"detail": "Category not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        products = annotate_product_queryset(products)

        data = {
            "category": CategorySerializer(
                category,
                context={"request": request},
            ).data,
            "products": ProductListSerializer(
                products,
                many=True,
                context={"request": request},
            ).data,
        }

        return Response(data, status=status.HTTP_200_OK)


class CollectionListAPIView(ListAPIView):
    serializer_class = ProductCollectionSerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def get_queryset(self):
        return (
            ProductCollection.objects.filter(is_active=True)
            .annotate(
                product_count=Count(
                    "products",
                    filter=Q(products__is_active=True),
                    distinct=True,
                )
            )
            .order_by("sort_order", "name")
        )


class FilterOptionsAPIView(APIView):
    """
    Sidebar filter data.
    Frontend e image er moto sidebar banate eta use korben.
    """

    permission_classes = [AllowAny]

    def get(self, request):
        categories = (
            get_active_categories()
            .annotate(
                product_count=Count(
                    "products",
                    filter=Q(products__is_active=True),
                    distinct=True,
                )
            )
            .order_by("sort_order", "name")
        )

        collections = (
            ProductCollection.objects.filter(is_active=True)
            .annotate(
                product_count=Count(
                    "products",
                    filter=Q(products__is_active=True),
                    distinct=True,
                )
            )
            .order_by("sort_order", "name")
        )

        attributes = ProductAttribute.objects.filter(is_filterable=True).order_by(
            "sort_order",
            "name",
        )

        price_data = ProductVariant.objects.filter(
            is_active=True,
            product__is_active=True,
            product__category__is_active=True,
        ).aggregate(
            min_price=Min(
                Case(
                    When(
                        sale_price__isnull=False,
                        sale_price__lt=models.F("regular_price"),
                        then="sale_price",
                    ),
                    default="regular_price",
                    output_field=DecimalField(max_digits=10, decimal_places=2),
                )
            ),
            max_price=Max(
                Case(
                    When(
                        sale_price__isnull=False,
                        sale_price__lt=models.F("regular_price"),
                        then="sale_price",
                    ),
                    default="regular_price",
                    output_field=DecimalField(max_digits=10, decimal_places=2),
                )
            ),
        )

        data = {
            "categories": CategorySerializer(
                categories,
                many=True,
                context={"request": request},
            ).data,
            "collections": ProductCollectionSerializer(
                collections,
                many=True,
                context={"request": request},
            ).data,
            "price_range": {
                "min": price_data["min_price"] or 0,
                "max": price_data["max_price"] or 0,
            },
            "availability": [
                {
                    "key": "in_stock",
                    "label": "In Stock",
                    "value": True,
                }
            ],
            "badges": [
                {
                    "key": "featured",
                    "label": "Featured",
                },
                {
                    "key": "new_arrival",
                    "label": "New Arrival",
                },
                {
                    "key": "best_seller",
                    "label": "Best Seller",
                },
                {
                    "key": "sale",
                    "label": "Sale",
                },
            ],
            "attributes": ProductAttributeSerializer(
                attributes,
                many=True,
                context={"request": request},
            ).data,
            "sort_options": [
                {
                    "value": "featured",
                    "label": "Featured",
                },
                {
                    "value": "newest",
                    "label": "Newest",
                },
                {
                    "value": "price_low",
                    "label": "Price: Low to High",
                },
                {
                    "value": "price_high",
                    "label": "Price: High to Low",
                },
                {
                    "value": "best_sellers",
                    "label": "Best Sellers",
                },
                {
                    "value": "sale",
                    "label": "Sale",
                },
            ],
        }

        return Response(data, status=status.HTTP_200_OK)


class ShopBootstrapAPIView(APIView):
    """
    Shop page er jonno combined endpoint.
    Frontend e first load e ekta API call diye products + filters + sections paben.
    """

    permission_classes = [AllowAny]

    def get(self, request):
        products = annotate_product_queryset(get_active_product_queryset().order_by("-is_featured", "-created_at")[:24])
        featured_products = annotate_product_queryset(get_featured_products(limit=8))
        new_arrivals = annotate_product_queryset(get_new_arrivals(limit=8))
        best_sellers = annotate_product_queryset(get_best_sellers(limit=8))

        categories = (
            get_active_categories()
            .annotate(
                product_count=Count(
                    "products",
                    filter=Q(products__is_active=True),
                    distinct=True,
                )
            )
            .order_by("sort_order", "name")
        )

        data = {
            "categories": CategorySerializer(
                categories,
                many=True,
                context={"request": request},
            ).data,
            "products": ProductListSerializer(
                products,
                many=True,
                context={"request": request},
            ).data,
            "featured_products": ProductListSerializer(
                featured_products,
                many=True,
                context={"request": request},
            ).data,
            "new_arrivals": ProductListSerializer(
                new_arrivals,
                many=True,
                context={"request": request},
            ).data,
            "best_sellers": ProductListSerializer(
                best_sellers,
                many=True,
                context={"request": request},
            ).data,
        }

        return Response(data, status=status.HTTP_200_OK)