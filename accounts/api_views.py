import random

from django.conf import settings
from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.hashers import make_password
from django.core.mail import send_mail
from django.utils import timezone

from rest_framework import status
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import PendingRegistration, UserAddress
from .serializers import (
    ForgotPasswordSerializer,
    LoginSerializer,
    PasswordResetVerifySerializer,
    RegisterSerializer,
    SetNewPasswordSerializer,
    UserAddressSerializer,
    UserSerializer,
    UserUpdateSerializer,
    VerifyOTPSerializer,
)
from django.middleware.csrf import get_token


User = get_user_model()

class CSRFTokenAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        token = get_token(request)

        return Response(
            {
                "success": True,
                "csrfToken": token,
            },
            status=status.HTTP_200_OK,
        )


def generate_otp():
    return str(random.randint(100000, 999999))


def send_otp_email(email, otp, subject="Your OTP Code"):
    message = f"Your OTP code is {otp}. Please do not share this code with anyone."

    send_mail(
        subject=subject,
        message=message,
        from_email=getattr(settings, "DEFAULT_FROM_EMAIL", None),
        recipient_list=[email],
        fail_silently=False,
    )


def get_client_ip(request):
    forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")

    if forwarded_for:
        return forwarded_for.split(",")[0].strip()

    return request.META.get("REMOTE_ADDR")


class RegisterAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        otp = generate_otp()

        serializer = RegisterSerializer(
            data=request.data,
            context={
                "request": request,
                "otp": otp,
            },
        )
        serializer.is_valid(raise_exception=True)
        pending = serializer.save()

        send_otp_email(
            email=pending.email,
            otp=otp,
            subject="Verify your Buniadi account",
        )

        return Response(
            {
                "success": True,
                "message": "Registration OTP sent successfully.",
                "email": pending.email,
            },
            status=status.HTTP_201_CREATED,
        )


class VerifyOTPAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = VerifyOTPSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        pending = serializer.validated_data["pending"]

        user = User.objects.create(
            email=pending.email,
            username=pending.username,
            password=pending.password_hash,
            is_verified=True,
        )

        pending.delete()
        login(request, user)

        return Response(
            {
                "success": True,
                "message": "Account verified successfully.",
                "user": UserSerializer(user, context={"request": request}).data,
            },
            status=status.HTTP_201_CREATED,
        )


class LoginAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(
            data=request.data,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data["user"]
        user.last_login_ip = get_client_ip(request)
        user.save(update_fields=["last_login_ip"])

        login(request, user)

        return Response(
            {
                "success": True,
                "message": "Login successful.",
                "user": UserSerializer(user, context={"request": request}).data,
            },
            status=status.HTTP_200_OK,
        )


class LogoutAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        logout(request)

        return Response(
            {
                "success": True,
                "message": "Logout successful.",
            },
            status=status.HTTP_200_OK,
        )


class AccountDetailsAPIView(RetrieveUpdateAPIView):
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user

    def get_serializer_class(self):
        if self.request.method in ["PUT", "PATCH"]:
            return UserUpdateSerializer

        return UserSerializer

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["request"] = self.request
        return context


class ForgotPasswordAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = ForgotPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]
        user = User.objects.get(email__iexact=email)

        otp = generate_otp()

        user.otp_hash = make_password(otp)
        user.otp_created_at = timezone.now()
        user.save(update_fields=["otp_hash", "otp_created_at"])

        send_otp_email(
            email=user.email,
            otp=otp,
            subject="Reset your Buniadi password",
        )

        return Response(
            {
                "success": True,
                "message": "Password reset OTP sent successfully.",
                "email": user.email,
            },
            status=status.HTTP_200_OK,
        )


class PasswordResetVerifyAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        return Response(
            {
                "success": True,
                "message": "OTP verified successfully.",
            },
            status=status.HTTP_200_OK,
        )


class SetNewPasswordAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = SetNewPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data["user"]
        user.set_password(serializer.validated_data["password"])
        user.otp_hash = None
        user.otp_created_at = None
        user.save(update_fields=["password", "otp_hash", "otp_created_at"])

        return Response(
            {
                "success": True,
                "message": "Password changed successfully.",
            },
            status=status.HTTP_200_OK,
        )


class UserAddressListCreateAPIView(ListCreateAPIView):
    serializer_class = UserAddressSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return UserAddress.objects.filter(user=self.request.user).order_by(
            "-is_default",
            "-id",
        )

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["request"] = self.request
        return context


class UserAddressDetailAPIView(RetrieveUpdateDestroyAPIView):
    serializer_class = UserAddressSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return UserAddress.objects.filter(user=self.request.user)

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["request"] = self.request
        return context