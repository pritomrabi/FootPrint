from rest_framework import status
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import PolicyPage
from .selectors import get_policy_by_slug, get_published_policies
from .serializers import (
    PolicyLinkSerializer,
    PolicyPageSerializer,
)


class PolicyBootstrapAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        policies = get_published_policies()

        data = {
            "links": PolicyLinkSerializer(policies, many=True).data,
            "policies": PolicyPageSerializer(policies, many=True).data,
        }

        return Response(data, status=status.HTTP_200_OK)


class PolicyLinkListAPIView(ListAPIView):
    serializer_class = PolicyLinkSerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def get_queryset(self):
        return get_published_policies()


class PolicyPageListAPIView(ListAPIView):
    serializer_class = PolicyPageSerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def get_queryset(self):
        return get_published_policies()


class PolicyPageDetailAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, slug):
        policy = get_policy_by_slug(slug)

        if not policy:
            return Response(
                {
                    "detail": "Policy not found.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(
            PolicyPageSerializer(policy).data,
            status=status.HTTP_200_OK,
        )


class PolicyPageAdminListAPIView(ListAPIView):
    serializer_class = PolicyPageSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        return (
            PolicyPage.objects.all()
            .prefetch_related("sections")
            .order_by("sort_order", "title")
        )