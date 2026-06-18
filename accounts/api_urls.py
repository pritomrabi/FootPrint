from django.urls import path

from . import api_views

app_name = "accounts_api"

urlpatterns = [
    path("csrf/", api_views.CSRFTokenAPIView.as_view(), name="csrf"),
    path("register/", api_views.RegisterAPIView.as_view(), name="register"),
    path("verify-otp/", api_views.VerifyOTPAPIView.as_view(), name="verify_otp"),

    path("login/", api_views.LoginAPIView.as_view(), name="login"),
    path("logout/", api_views.LogoutAPIView.as_view(), name="logout"),

    path("me/", api_views.AccountDetailsAPIView.as_view(), name="me"),

    path("forgot-password/", api_views.ForgotPasswordAPIView.as_view(), name="forgot_password"),
    path(
        "password-reset-verify/",
        api_views.PasswordResetVerifyAPIView.as_view(),
        name="password_reset_verify",
    ),
    path(
        "set-new-password/",
        api_views.SetNewPasswordAPIView.as_view(),
        name="set_new_password",
    ),

    path("addresses/", api_views.UserAddressListCreateAPIView.as_view(), name="address_list_create"),
    path("addresses/<int:pk>/", api_views.UserAddressDetailAPIView.as_view(), name="address_detail"),
]