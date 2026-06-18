from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, update_session_auth_hash, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse 
from .models import *
from .utils import *
from .forms import *
from django.contrib.auth.forms import PasswordChangeForm

def register_view(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').lower().strip()
        if CustomUser.objects.filter(email=email).exists():
            messages.error(request, "This email already register. Please login")
            return redirect('login')
        
        if rate_limit_hit("reg_otp", email):
            messages.error(request, "Too many requests. Try later.")
            return redirect('register')
        
        otp = generate_otp()
        pending, _ = PendingRegistration.objects.update_or_create(
            email=email,
            defaults={
                'username': email.split('@')[0],
                'password_hash': make_password(request.POST.get('password')),
                'otp_hash': make_password(otp)
            }
        )
        
        if send_otp_email(email, otp):
            token = make_pending_token(pending.id)
            return redirect(f"{reverse('verify_otp')}?token={token}")
            
    return render(request, 'accounts/register.html')

def verify_otp_view(request):
    token = request.GET.get('token')
    pid = read_pending_token(token)
    
    if not pid: 
        return render(request, 'error.html', {'msg': 'Link Expired or Invalid'})
    
    if request.method == 'POST':
        pending = get_object_or_404(PendingRegistration, id=pid)
        user_otp = request.POST.get('otp')
        
        if check_password(user_otp, pending.otp_hash):
            user = CustomUser.objects.create_user(
                email=pending.email, 
                username=pending.username
            )
            user.password = pending.password_hash 
            user.is_verified = True
            user.save()
            
            pending.delete()
            login(request, user, backend='accounts.backends.EmailBackend')
            messages.success(request, "Account verified successfully!")
            return redirect('account_details')
        else:
            messages.error(request, "Invalid OTP code.")
            
    return render(request, 'accounts/verify.html')

def login_view(request):
    if request.user.is_authenticated:
        return redirect('account_details')

    if request.method == 'POST':
        identifier = request.POST.get('username', '').strip().lower() 
        password = request.POST.get('password', '')
        ip = client_ip(request)

        if login_is_locked(identifier, ip):
            messages.error(request, "Account locked. Try after 15 mins.")
            return render(request, 'accounts/login.html')

        # authenticate ফাংশন ইমেইল অথবা ইউজারনেম দিয়ে চেক করে নেবে
        user = authenticate(request, username=identifier, password=password)
        if user is not None:
            login(request, user)
            login_clear_failures(identifier, ip)
            messages.success(request, f"Welcome back!")
            return redirect('account_details')
        else:
            login_register_failure(identifier, ip)
            messages.error(request, "Invalid email/username or password.")
            
    return render(request, 'accounts/login.html')

# --- passowrd reset request (ধাপ ১) ---
def forgot_password_view(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').lower().strip()
        user = CustomUser.objects.filter(email=email).first()

        if user:
            otp = generate_otp()
            user.otp_hash = make_password(otp)
            user.otp_created_at = timezone.now()
            user.save()

            if send_otp_email(email, otp):
                token = make_pending_token(user.id) 
                messages.success(request, "A reset code has been sent to your email.")
                return redirect(f"{reverse('password_reset_verify')}?token={token}")
            else:
                messages.error(request, "Failed to send email. Try again.")
        else:
            messages.error(request, "No account found with this email.")

    return render(request, 'accounts/forgot_password.html')

# --- otp verified ---
def password_reset_verify_view(request):
    token = request.GET.get('token')
    uid = read_pending_token(token) # আপনার utils.py থেকে

    if not uid:
        return render(request, 'error.html', {'msg': 'Invalid or expired link.'})

    if request.method == 'POST':
        user = get_object_or_404(CustomUser, id=uid)
        otp = request.POST.get('otp')

        if check_password(otp, user.otp_hash):
            # ওটিপি সঠিক হলে নতুন পাসওয়ার্ড পেজে পাঠানো
            return redirect(f"{reverse('set_new_password')}?token={token}")
        else:
            messages.error(request, "Invalid reset code.")

    return render(request, 'accounts/verify_reset_otp.html')

# --- new password set ---
def set_new_password_view(request):
    token = request.GET.get('token')
    uid = read_pending_token(token)

    if not uid:
        return render(request, 'error.html', {'msg': 'Link expired.'})

    if request.method == 'POST':
        user = get_object_or_404(CustomUser, id=uid)
        new_pass = request.POST.get('password')
        confirm_pass = request.POST.get('confirm_password')

        if new_pass == confirm_pass:
            user.set_password(new_pass)
            user.otp_hash = None 
            user.save()
            messages.success(request, "Password reset successfully. Please login.")
            return redirect('login')
        else:
            messages.error(request, "Passwords do not match.")

    return render(request, 'accounts/set_new_password.html')


@login_required
def account_details_view(request):
    if request.method == 'POST' and 'update_all' in request.POST:
        profile_form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        
        # পাসওয়ার্ড পরিবর্তনের লজিক
        old_password = request.POST.get('old_password')
        new_password1 = request.POST.get('new_password1')
        new_password2 = request.POST.get('new_password2')

        # ১. প্রোফাইল আপডেট
        if profile_form.is_valid():
            profile_form.save()
            messages.success(request, "Profile updated successfully!")

        if old_password and new_password1:
            if not request.user.check_password(old_password):
                messages.error(request, "Current password is incorrect.")
            elif new_password1 != new_password2:
                messages.error(request, "New passwords do not match.")
            else:
                request.user.set_password(new_password1)
                request.user.save()
                update_session_auth_hash(request, request.user) # সেশন বজায় রাখা
                messages.success(request, "Password changed successfully!")
        
        return redirect('account_details')

    profile_form = UserProfileForm(instance=request.user)
    return render(request, 'accounts/account_details.html', {
        'profile_form': profile_form,
    })

@login_required
def address_list_view(request):
    addresses = request.user.addresses.all()
    form = UserAddressForm() 
    
    if request.method == 'POST':
        form = UserAddressForm(request.POST)
        if form.is_valid():
            new_addr = form.save(commit=False)
            new_addr.user = request.user
            new_addr.save()
            messages.success(request, "Address added successfully!")
            return redirect('address_list')
        else:
            messages.error(request, "Please correct the errors below.")
            
    return render(request, 'accounts/addresses.html', {'addresses': addresses, 'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, "Logged out successfully.")
    return redirect('login')