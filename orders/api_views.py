from django.core.exceptions import ValidationError
from django.db.models import Q

from rest_framework import status
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Order
from .selectors import get_order_detail, get_orders_for_user, get_recent_orders
from .serializers import (
    CheckoutSerializer,
    OrderDetailSerializer,
    OrderListSerializer,
    OrderStatusUpdateSerializer,
)
from .services import cancel_order, change_order_status, create_order_from_cart


def validation_error_message(error):
    if hasattr(error, "messages") and error.messages:
        return error.messages[0]

    return str(error)


def can_view_order(request, order):
    if request.user.is_authenticated and request.user.is_staff:
        return True

    if request.user.is_authenticated and order.user_id == request.user.id:
        return True

    # Guest checkout er jonno order number diye success/detail dekhte allow.
    # Production e chaile ekhane phone/email verification add korte paren.
    if order.user_id is None:
        return True

    return False


class CheckoutAPIView(APIView):
    """
    Cart theke order create korbe.

    POST /api/orders/checkout/

    Body:
    {
        "full_name": "Niloy Ashraf",
        "email": "test@example.com",
        "phone": "01700000000",
        "division": "Dhaka",
        "city": "Dhaka",
        "area": "Mirpur",
        "address_line": "House 1, Road 2",
        "post_code": "1216",
        "delivery_note": "",
        "payment_method": "cod",
        "customer_note": ""
    }
    """

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = CheckoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            order = create_order_from_cart(
                request=request,
                form_data=serializer.validated_data,
            )

        except ValidationError as error:
            return Response(
                {
                    "success": False,
                    "message": validation_error_message(error),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        except Exception as error:
            return Response(
                {
                    "success": False,
                    "message": f"Could not place order: {error}",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {
                "success": True,
                "message": f"Order {order.order_number} placed successfully.",
                "order": OrderDetailSerializer(
                    order,
                    context={"request": request},
                ).data,
            },
            status=status.HTTP_201_CREATED,
        )


class MyOrderListAPIView(ListAPIView):
    serializer_class = OrderListSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return get_orders_for_user(self.request.user)


class OrderDetailAPIView(RetrieveAPIView):
    serializer_class = OrderDetailSerializer
    permission_classes = [AllowAny]
    lookup_field = "order_number"
    lookup_url_kwarg = "order_number"

    def get_queryset(self):
        return (
            Order.objects.select_related(
                "user",
                "address",
            )
            .prefetch_related(
                "items",
                "status_history",
                "status_history__changed_by",
            )
            .all()
        )

    def retrieve(self, request, *args, **kwargs):
        order = self.get_object()

        if not can_view_order(request, order):
            return Response(
                {
                    "success": False,
                    "message": "You do not have permission to view this order.",
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        return Response(
            {
                "success": True,
                "order": OrderDetailSerializer(
                    order,
                    context={"request": request},
                ).data,
            },
            status=status.HTTP_200_OK,
        )


class OrderCancelAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, order_number):
        order = get_order_detail(order_number)

        if order is None:
            return Response(
                {
                    "success": False,
                    "message": "Order not found.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        if not can_view_order(request, order):
            return Response(
                {
                    "success": False,
                    "message": "You do not have permission to cancel this order.",
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        reason = request.data.get("reason", "").strip()

        try:
            cancel_order(
                order=order,
                user=request.user if request.user.is_authenticated else None,
                reason=reason or "Order cancelled by customer.",
            )
        except ValidationError as error:
            return Response(
                {
                    "success": False,
                    "message": validation_error_message(error),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        order = get_order_detail(order_number)

        return Response(
            {
                "success": True,
                "message": "Order cancelled successfully.",
                "order": OrderDetailSerializer(
                    order,
                    context={"request": request},
                ).data,
            },
            status=status.HTTP_200_OK,
        )


class StaffOrderListAPIView(ListAPIView):
    serializer_class = OrderListSerializer
    permission_classes = [IsAdminUser]

    search_fields = [
        "order_number",
        "customer_name",
        "customer_email",
        "customer_phone",
    ]
    ordering_fields = [
        "created_at",
        "placed_at",
        "total",
        "status",
        "payment_status",
    ]
    ordering = ["-created_at"]

    def get_queryset(self):
        queryset = (
            Order.objects.select_related("user")
            .prefetch_related("items")
            .all()
            .order_by("-created_at")
        )

        order_status = self.request.query_params.get("status", "").strip()
        payment_status = self.request.query_params.get("payment_status", "").strip()
        search = self.request.query_params.get("search", "").strip()

        if order_status:
            queryset = queryset.filter(status=order_status)

        if payment_status:
            queryset = queryset.filter(payment_status=payment_status)

        if search:
            queryset = queryset.filter(
                Q(order_number__icontains=search)
                | Q(customer_name__icontains=search)
                | Q(customer_email__icontains=search)
                | Q(customer_phone__icontains=search)
            )

        return queryset


class StaffOrderDetailAPIView(RetrieveAPIView):
    serializer_class = OrderDetailSerializer
    permission_classes = [IsAdminUser]
    lookup_field = "order_number"
    lookup_url_kwarg = "order_number"

    def get_queryset(self):
        return (
            Order.objects.select_related(
                "user",
                "address",
            )
            .prefetch_related(
                "items",
                "status_history",
                "status_history__changed_by",
            )
            .all()
        )


class StaffOrderStatusUpdateAPIView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, order_number):
        order = get_order_detail(order_number)

        if order is None:
            return Response(
                {
                    "success": False,
                    "message": "Order not found.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = OrderStatusUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        new_status = serializer.validated_data["status"]
        message = serializer.validated_data.get("message", "")

        change_order_status(
            order=order,
            new_status=new_status,
            user=request.user,
            message=message or "Status updated from API.",
        )

        order = get_order_detail(order_number)

        return Response(
            {
                "success": True,
                "message": f"Order {order.order_number} status updated.",
                "order": OrderDetailSerializer(
                    order,
                    context={"request": request},
                ).data,
            },
            status=status.HTTP_200_OK,
        )


class OrderStatusChoicesAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response(
            {
                "statuses": [
                    {
                        "value": value,
                        "label": label,
                    }
                    for value, label in Order.Status.choices
                ],
                "payment_statuses": [
                    {
                        "value": value,
                        "label": label,
                    }
                    for value, label in Order.PaymentStatus.choices
                ],
                "payment_methods": [
                    {
                        "value": value,
                        "label": label,
                    }
                    for value, label in Order.PaymentMethod.choices
                ],
            },
            status=status.HTTP_200_OK,
        )