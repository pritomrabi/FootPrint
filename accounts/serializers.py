from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.hashers import check_password, make_password
from django.utils import timezone
from rest_framework import serializers

from .models import PendingRegistration, UserAddress

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    avatar_url = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "username",
            "first_name",
            "last_name",
            "display_name",
            "phone",
            "avatar_url",
            "is_verified",
            "date_joined",
        ]
        read_only_fields = ["id", "email", "username", "is_verified", "date_joined"]

    def get_avatar_url(self, obj):
        request = self.context.get("request")
        image = getattr(obj, "avater", None)

        if not image:
            return None

        try:
            url = image.url
        except Exception:
            return None

        if request:
            return request.build_absolute_uri(url)

        return url


class UserUpdateSerializer(serializers.ModelSerializer):
    avatar_url = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "first_name",
            "last_name",
            "display_name",
            "phone",
            "avater",
            "avatar_url",
        ]
        read_only_fields = ["avatar_url"]

    def get_avatar_url(self, obj):
        request = self.context.get("request")
        image = getattr(obj, "avater", None)

        if not image:
            return None

        try:
            url = image.url
        except Exception:
            return None

        if request:
            return request.build_absolute_uri(url)

        return url


class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=6)

    def validate_email(self, value):
        email = value.lower().strip()

        if User.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError("This email is already registered.")

        return email

    def validate_username(self, value):
        username = value.strip()

        if User.objects.filter(username__iexact=username).exists():
            raise serializers.ValidationError("This username is already taken.")

        return username

    def create(self, validated_data):
        otp = self.context.get("otp")

        if not otp:
            raise serializers.ValidationError("OTP is required.")

        pending, created = PendingRegistration.objects.update_or_create(
            email=validated_data["email"],
            defaults={
                "username": validated_data["username"],
                "password_hash": make_password(validated_data["password"]),
                "otp_hash": make_password(otp),
            },
        )

        return pending


class VerifyOTPSerializer(serializers.Serializer):
    email = serializers.EmailField()
    otp = serializers.CharField(max_length=6)

    def validate(self, attrs):
        email = attrs["email"].lower().strip()
        otp = attrs["otp"].strip()

        try:
            pending = PendingRegistration.objects.get(email=email)
        except PendingRegistration.DoesNotExist:
            raise serializers.ValidationError("No pending registration found.")

        if not check_password(otp, pending.otp_hash):
            raise serializers.ValidationError("Invalid OTP.")

        attrs["pending"] = pending
        return attrs


class LoginSerializer(serializers.Serializer):
    identifier = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        identifier = attrs["identifier"].strip().lower()
        password = attrs["password"]

        user = authenticate(
            request=self.context.get("request"),
            username=identifier,
            password=password,
        )

        if not user:
            raise serializers.ValidationError("Invalid email/username or password.")

        if not user.is_active:
            raise serializers.ValidationError("This account is inactive.")

        attrs["user"] = user
        return attrs


class ForgotPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        email = value.lower().strip()

        if not User.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError("No account found with this email.")

        return email


class PasswordResetVerifySerializer(serializers.Serializer):
    email = serializers.EmailField()
    otp = serializers.CharField(max_length=6)

    def validate(self, attrs):
        email = attrs["email"].lower().strip()
        otp = attrs["otp"].strip()

        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            raise serializers.ValidationError("No account found.")

        if not user.otp_hash:
            raise serializers.ValidationError("No OTP found. Please request a new OTP.")

        if not check_password(otp, user.otp_hash):
            raise serializers.ValidationError("Invalid OTP.")

        attrs["user"] = user
        return attrs


class SetNewPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()
    otp = serializers.CharField(max_length=6)
    password = serializers.CharField(write_only=True, min_length=6)
    confirm_password = serializers.CharField(write_only=True, min_length=6)

    def validate(self, attrs):
        email = attrs["email"].lower().strip()
        otp = attrs["otp"].strip()

        if attrs["password"] != attrs["confirm_password"]:
            raise serializers.ValidationError(
                {"confirm_password": "Passwords do not match."}
            )

        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            raise serializers.ValidationError("No account found.")

        if not user.otp_hash:
            raise serializers.ValidationError("No OTP found. Please request a new OTP.")

        if not check_password(otp, user.otp_hash):
            raise serializers.ValidationError("Invalid OTP.")

        attrs["user"] = user
        return attrs


class UserAddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserAddress
        fields = [
            "id",
            "address_type",
            "full_name",
            "phone",
            "city",
            "area",
            "address_line",
            "post_code",
            "is_default",
        ]
        read_only_fields = ["id"]

    def create(self, validated_data):
        request = self.context.get("request")
        return UserAddress.objects.create(user=request.user, **validated_data)