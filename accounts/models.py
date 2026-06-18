from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils.translation import gettext_lazy as _
import random
from django.dispatch import receiver
from allauth.socialaccount.signals import social_account_added

# --- Custom User Manager ---
class CustomUserManager(BaseUserManager):
    def create_user(self, email, username, password=None, **extra_fields):
        if not email:
            raise ValueError(_("Email must be set"))
        email = self.normalize_email(email).lower().strip()
        user = self.model(email=email,username=username,**extra_fields)
        if password:
            user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, email, username, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_verified', True) 

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(email, username, password, **extra_fields)
    
# --- Main User Model ---
class CustomUser(AbstractUser):
    email = models.EmailField(_('email_address'), unique=True)
    phone = models.CharField(max_length=15, blank=True, null=True)
    display_name = models.CharField(null=True, blank=True, max_length=100, help_text='Publicly visible name')
    avater = models.ImageField(upload_to='footprint/avaters', blank=True, null=True)
    
    # verification & security
    is_verified = models.BooleanField(default=False)
    last_login_ip = models.GenericIPAddressField(blank=True, null=True)

    # otp tracking (forgot password $ login)
    otp_hash = models.CharField(max_length=200, blank=True, null=True)
    otp_created_at = models.DateTimeField(blank=True,null=True)
    otp_resend_count = models.PositiveSmallIntegerField(default=0)
    otp_resend_window_started_at = models.DateTimeField(blank=True,null=True)
    objects = CustomUserManager()
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def save(self,*args, **kwargs):
        if not self.display_name:
            self.display_name = self.username
        if self.email:
            self.email = self.email.lower().strip()
        super().save(*args, **kwargs)
    def __str__(self):
        return self.display_name or self.username

# --- Address System ---
class UserAddress(models.Model):
    ADDRESS_TYPES = (
        ('BILLING', 'Billing Address'),
        ('SHIPPING', 'Shipping Address'),
    )
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="addresses")
    address_type = models.CharField(max_length=10, choices=ADDRESS_TYPES, default='SHIPPING')
    full_name = models.CharField(max_length=255)
    phone = models.CharField(max_length=20)
    city = models.CharField(max_length=100)
    area = models.CharField(max_length=100)
    address_line = models.TextField(help_text="House/Street info")
    post_code = models.CharField(max_length=20, blank=True, null=True)
    
    is_default = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        if self.is_default:
            UserAddress.objects.filter(user=self.user, address_type=self.address_type).update(is_default=False)
        super().save(*args, **kwargs)

    class Meta:
        verbose_name_plural = "User Addresses"

# --- Registration Helper ---
class PendingRegistration(models.Model):
    email = models.EmailField(unique=True)
    username = models.CharField(max_length=150)
    password_hash = models.CharField(max_length=255)
    otp_hash = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Pending: {self.email}"
    
@receiver(social_account_added)
def sync_social_data(request, sociallogin, **kwargs):
    user = sociallogin.user
    user.is_verified = True
    
    extra_data = sociallogin.account.extra_data
    if not user.display_name:
        user.display_name = extra_data.get('name', user.username)
        
    user.save()