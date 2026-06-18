from .models import InventoryStock, StockMovement


def get_all_stock_items():
    return (
        InventoryStock.objects.select_related(
            "variant",
            "variant__product",
            "variant__product__category",
        )
        .order_by("variant__product__name", "variant__sku")
    )


def get_low_stock_items():
    return [
        stock
        for stock in get_all_stock_items()
        if stock.is_low_stock
    ]


def get_out_of_stock_items():
    return [
        stock
        for stock in get_all_stock_items()
        if stock.is_out_of_stock
    ]


def get_stock_by_variant(variant):
    return (
        InventoryStock.objects.select_related(
            "variant",
            "variant__product",
            "variant__product__category",
        )
        .filter(variant=variant)
        .first()
    )


def get_stock_movements(stock=None, variant=None, limit=50):
    queryset = (
        StockMovement.objects.select_related(
            "stock",
            "variant",
            "variant__product",
            "created_by",
        )
        .order_by("-created_at")
    )

    if stock is not None:
        queryset = queryset.filter(stock=stock)

    if variant is not None:
        queryset = queryset.filter(variant=variant)

    if limit:
        return queryset[:limit]

    return queryset