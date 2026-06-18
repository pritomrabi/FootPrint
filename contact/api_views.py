from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import ContactMessage
from .selectors import get_active_contact_faqs, get_active_contact_profile
from .serializers import (
    ContactFAQSerializer,
    ContactMessageCreateSerializer,
    ContactMessageSerializer,
    ContactProfileSerializer,
)
from .services import create_contact_message


class ContactBootstrapAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        profile = get_active_contact_profile()
        faqs = get_active_contact_faqs()

        data = {
            "profile": ContactProfileSerializer(profile).data if profile else None,
            "faqs": ContactFAQSerializer(faqs, many=True).data,
            "inquiry_options": [
                {
                    "value": value,
                    "label": label,
                }
                for value, label in ContactMessage.InquiryType.choices
            ],
        }

        return Response(data, status=status.HTTP_200_OK)


class ContactProfileAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        profile = get_active_contact_profile()

        if not profile:
            return Response(None, status=status.HTTP_200_OK)

        return Response(
            ContactProfileSerializer(profile).data,
            status=status.HTTP_200_OK,
        )


class ContactFAQListAPIView(ListAPIView):
    serializer_class = ContactFAQSerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def get_queryset(self):
        return get_active_contact_faqs()


class ContactMessageCreateAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = ContactMessageCreateSerializer(data=request.data)

        if serializer.is_valid():
            message = create_contact_message(
                data=serializer.validated_data,
                request=request,
            )

            return Response(
                {
                    "success": True,
                    "message": "Your message has been received.",
                    "contact_message": ContactMessageSerializer(message).data,
                },
                status=status.HTTP_201_CREATED,
            )

        return Response(
            {
                "success": False,
                "errors": serializer.errors,
            },
            status=status.HTTP_400_BAD_REQUEST,
        )


class ContactMessageAdminListAPIView(ListAPIView):
    serializer_class = ContactMessageSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        queryset = ContactMessage.objects.all().order_by("-created_at")

        status_value = self.request.query_params.get("status")
        inquiry_type = self.request.query_params.get("inquiry_type")

        if status_value:
            queryset = queryset.filter(status=status_value)

        if inquiry_type:
            queryset = queryset.filter(inquiry_type=inquiry_type)

        return queryset