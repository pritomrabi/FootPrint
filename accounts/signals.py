from django.dispatch import receiver
from allauth.socialaccount.signals import social_account_added, pre_social_login
from django.contrib.auth import get_user_model

User = get_user_model()

@receiver(social_account_added)
def sync_social_data(request, sociallogin, **kwargs):
    user = sociallogin.user
    extra_data = sociallogin.account.extra_data # গুগল থেকে পাওয়া ডাটা

    if sociallogin.account.provider == 'google':
        user.display_name = extra_data.get('name')
        user.is_verified = True 
        
        picture_url = extra_data.get('picture')
        
        user.save()