from django.urls import path
from . import views
urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('verify-otp/', views.verify_otp_view, name='verify_otp'),
    
    path('forgot-password/', views.forgot_password_view, name='forgot_password'),
    path('password-reset-verify/', views.password_reset_verify_view, name='password_reset_verify'),
    path('set-new-password/', views.set_new_password_view, name='set_new_password'),
    # Authentication
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # User Profile/Dashboard
    path('details/', views.account_details_view, name='account_details'),
    path('addresses/', views.address_list_view, name='address_list'),
]