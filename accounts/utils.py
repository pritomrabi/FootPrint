import secrets, logging
from datetime import timedelta
from django.utils import timezone
from django.core import signing
from django.conf import settings
from django.core.mail import send_mail
from django.contrib.auth.hashers import make_password, check_password
from django.core.cache import cache

logger = logging.getLogger(__name__)

def make_pending_token(pending_id):
    return signing.dumps({"pid": int(pending_id)}, salt="pending-user")

def read_pending_token(token):
    try:
        data = signing.loads(token, salt="pending-user", max_age=1800)
        return data.get("pid")
    except: return None

def generate_otp():
    return f"{secrets.randbelow(10000):04d}"

def send_otp_email(email, otp):
    subject = f"{otp} is your Buniadi verification code"

    plain_message = (
        f"Your Buniadi verification code is {otp}.\n\n"
        "This code will expire in 5 minutes.\n\n"
        "If you did not request this code, you can safely ignore this email.\n\n"
        "Thanks,\n"
        "The Buniadi Team"
    )

    html_message = f"""
    <!DOCTYPE html>
    <html>
    <body style="margin:0; padding:0; background:#f6f3ee; font-family:Arial, sans-serif; color:#2f2a24;">
        <table width="100%" cellpadding="0" cellspacing="0" style="background:#f6f3ee; padding:30px 0;">
            <tr>
                <td align="center">
                    <table width="100%" cellpadding="0" cellspacing="0" style="max-width:560px; background:#ffffff; border-radius:14px; overflow:hidden; border:1px solid #e6ded2;">
                        <tr>
                            <td style="padding:28px 32px; background:#4A5D4E; color:#ffffff;">
                                <h1 style="margin:0; font-size:26px; letter-spacing:0.5px;">Buniadi</h1>
                                <p style="margin:8px 0 0; font-size:14px; color:#f3eadf;">
                                    Premium handcrafted jute pieces for natural living.
                                </p>
                            </td>
                        </tr>

                        <tr>
                            <td style="padding:32px;">
                                <h2 style="margin:0 0 12px; font-size:22px; color:#2f2a24;">
                                    Verify your email address
                                </h2>

                                <p style="margin:0 0 18px; font-size:15px; line-height:1.6; color:#5f574f;">
                                    Use the verification code below to complete your Buniadi account registration.
                                </p>

                                <div style="margin:28px 0; text-align:center;">
                                    <div style="display:inline-block; padding:16px 30px; background:#f6f3ee; border:1px dashed #b89b5e; border-radius:12px; font-size:34px; font-weight:700; letter-spacing:8px; color:#4A5D4E;">
                                        {otp}
                                    </div>
                                </div>

                                <p style="margin:0 0 12px; font-size:14px; line-height:1.6; color:#5f574f;">
                                    This code will expire in <strong>5 minutes</strong>. Please do not share this code with anyone.
                                </p>

                                <p style="margin:0; font-size:14px; line-height:1.6; color:#8a8178;">
                                    If you did not request this code, you can safely ignore this email.
                                </p>
                            </td>
                        </tr>

                        <tr>
                            <td style="padding:22px 32px; background:#fbfaf7; border-top:1px solid #eee7dc;">
                                <p style="margin:0; font-size:13px; color:#8a8178;">
                                    Thanks,<br>
                                    <strong style="color:#4A5D4E;">The Buniadi Team</strong>
                                </p>
                            </td>
                        </tr>
                    </table>

                    <p style="margin:18px 0 0; font-size:12px; color:#9b9289;">
                        This is an automated email. Please do not reply.
                    </p>
                </td>
            </tr>
        </table>
    </body>
    </html>
    """

    try:
        send_mail(
            subject,
            plain_message,
            settings.DEFAULT_FROM_EMAIL,
            [email],
            html_message=html_message,
            fail_silently=False,
        )
        return True
    except Exception as e:
        logger.error(f"Email error: {e}")
        return False

def rate_limit_hit(action, ident, limit=5, window=60):
    key = f"rl:{action}:{ident.strip().lower()}"
    current = cache.get(key, 0)
    if current >= limit: return True
    cache.set(key, current + 1, window)
    return False

def client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip

def login_is_locked(email, ip):
    key = f"login_lock:{email}:{ip}"
    return cache.get(key) is not None

def login_register_failure(email, ip):
    key = f"login_fail:{email}:{ip}"
    fails = cache.get(key, 0) + 1
    cache.set(key, fails, 300)  
    if fails >= 5:
        lock_key = f"login_lock:{email}:{ip}"
        cache.set(lock_key, True, 900)  

def login_clear_failures(email, ip):
    cache.delete(f"login_fail:{email}:{ip}")