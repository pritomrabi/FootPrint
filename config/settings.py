from pathlib import Path
from decouple import config, Csv
from urllib.parse import quote_plus
from decouple import config
from django.contrib.messages import constants as messages


BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = config("SECRET_KEY", default="django-insecure-dev-key")

DEBUG = config("DEBUG", default=True, cast=bool)

ALLOWED_HOSTS = config(
    "ALLOWED_HOSTS",
    default="127.0.0.1,localhost",
    cast=Csv(),
)


# Application definition

DJANGO_APPS = [
    "jazzmin",
    "nested_admin",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sites",
]

THIRD_PARTY_APPS = [
    "django_extensions",
    "cloudinary_storage",
    "cloudinary",

    # social auth / allauth
    "allauth",
    "allauth.account",
    "allauth.socialaccount",

     # API
    "rest_framework",
    "corsheaders",
    "django_filters",
]

LOCAL_APPS = [
    "accounts",

    # ecommerce apps - code later
    "core",
    "catalog",
    "marketing",
    "inventory",
    "pricing",
    "cart",
    "wishlist",
    "orders",
    "payments",
    "shipping",
    "reviews",
    "notifications",
    "analytics",
    "contact",
    "policy",
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS


MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",

    # CORS
    "corsheaders.middleware.CorsMiddleware",

    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",

    # required by django-allauth
    "allauth.account.middleware.AccountMiddleware",

    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]


REST_FRAMEWORK = {
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.AllowAny",
    ],
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
        "rest_framework.authentication.BasicAuthentication",
    ],
    "DEFAULT_FILTER_BACKENDS": [
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.SearchFilter",
        "rest_framework.filters.OrderingFilter",
    ],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 12,
}

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",

        # project-level templates folder
        "DIRS": [
            BASE_DIR / "templates",
        ],

        "APP_DIRS": True,

        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",

                # optional later
                "cart.context_processors.cart_summary",
                "wishlist.context_processors.wishlist_summary",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"


# Database - Supabase PostgreSQL

DB_USER = config("DB_USER", default="")
DB_PASSWORD = config("DB_PASSWORD", default="")
DB_HOST = config("DB_HOST", default="")
DB_PORT = config("DB_PORT", default="6543")
DB_NAME = config("DB_NAME", default="postgres")

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": DB_NAME,
        "USER": DB_USER,
        "PASSWORD": DB_PASSWORD,
        "HOST": DB_HOST,
        "PORT": DB_PORT,
        "OPTIONS": {
            "sslmode": "require", 
        },
    }
}
# Custom User

AUTH_USER_MODEL = "accounts.CustomUser"

AUTHENTICATION_BACKENDS = [
    "accounts.backends.EmailBackend",
    "django.contrib.auth.backends.ModelBackend",
    "allauth.account.auth_backends.AuthenticationBackend",
]


# Sites framework

SITE_ID = 1


# Allauth basic config

ACCOUNT_LOGIN_METHODS = {"email"}
ACCOUNT_SIGNUP_FIELDS = ["email*", "username*", "password1*", "password2*"]
ACCOUNT_EMAIL_VERIFICATION = "none"
LOGIN_REDIRECT_URL = "account_details"
LOGOUT_REDIRECT_URL = "login"


# Password validation

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]


# Internationalization

LANGUAGE_CODE = "en-us"

TIME_ZONE = "Asia/Dhaka"

USE_I18N = True

USE_TZ = True


# Static files

STATIC_URL = "static/"
STATICFILES_DIRS = [
    BASE_DIR / "static",
]
STATIC_ROOT = BASE_DIR / "staticfiles"


# Media / Cloudinary

CLOUDINARY_STORAGE = {
    "CLOUD_NAME": config("CLOUDINARY_CLOUD_NAME", default=""),
    "API_KEY": config("CLOUDINARY_API_KEY", default=""),
    "API_SECRET": config("CLOUDINARY_API_SECRET", default=""),
}

DEFAULT_FILE_STORAGE = "cloudinary_storage.storage.MediaCloudinaryStorage"

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# Email config

EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = config("EMAIL_HOST", default="smtp.gmail.com")
EMAIL_PORT = config("EMAIL_PORT", default=587, cast=int)
EMAIL_USE_TLS = config("EMAIL_USE_TLS", default=True, cast=bool)
EMAIL_HOST_USER = config("EMAIL_HOST_USER", default="")
EMAIL_HOST_PASSWORD = config("EMAIL_HOST_PASSWORD", default="")
DEFAULT_FROM_EMAIL = config("DEFAULT_FROM_EMAIL", default="footprint <noreply@footprint.com>")


# Messages


MESSAGE_TAGS = {
    messages.DEBUG: "debug",
    messages.INFO: "info",
    messages.SUCCESS: "success",
    messages.WARNING: "warning",
    messages.ERROR: "error",
}


# Security - production later

SESSION_COOKIE_HTTPONLY = True
CSRF_COOKIE_HTTPONLY = False



SESSION_COOKIE_SAMESITE = "None"
SESSION_COOKIE_SECURE = True

CSRF_COOKIE_SAMESITE = "None"
CSRF_COOKIE_SECURE = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
if not DEBUG:
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True


# Default primary key field type

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# Project custom values

SITE_NAME = config("SITE_NAME", default="footprint")
SITE_URL = config("SITE_URL", default="http://127.0.0.1:8000")

CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "https://footprint.com",
    "https://www.footprint.com",
]


CORS_ALLOW_ALL_ORIGINS = False
CORS_ALLOW_CREDENTIALS = True


CSRF_TRUSTED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "https://footprint.com",
    "https://www.footprint.com",
    "https://api.footprint.com",
]

if DEBUG:
    CORS_ALLOWED_ORIGINS += [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]

    CSRF_TRUSTED_ORIGINS += [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "http://localhost:8001",
        "http://127.0.0.1:8001",
    ]


JAZZMIN_SETTINGS = {
    "site_title": "footprint Admin",
    "site_header": "footprint",
    "site_brand": "footprint",
    "welcome_sign": "Welcome to footprint Admin",
    "copyright": "footprint",
    "search_model": [
        "catalog.Product",
        "orders.Order",
        "accounts.CustomUser",
    ],

    "show_sidebar": True,
    "navigation_expanded": False,
    "show_ui_builder": False,

    "order_with_respect_to": [
        "accounts",
        "catalog",
        "inventory",
        "cart",
        "orders",
        "payments",
        "pricing",
        "shipping",
        "marketing",
        "reviews",
        "notifications",
        "contact",
        "policy",
        "analytics",
    ],

    "icons": {
        "accounts.CustomUser": "fas fa-user",
        "accounts.UserAddress": "fas fa-map-marker-alt",

        "catalog.Product": "fas fa-box",
        "catalog.ProductVariant": "fas fa-tags",
        "catalog.Category": "fas fa-layer-group",
        "catalog.ProductCollection": "fas fa-th-large",

        "cart.Cart": "fas fa-shopping-cart",
        "cart.CartItem": "fas fa-cart-plus",

        "orders.Order": "fas fa-receipt",
        "orders.OrderItem": "fas fa-list",
        "orders.OrderAddress": "fas fa-map-marked-alt",
        "orders.OrderStatusHistory": "fas fa-history",

        "payments.PaymentIntent": "fas fa-credit-card",
        "payments.PaymentTransaction": "fas fa-money-check-alt",
        "payments.PaymentEvent": "fas fa-bolt",

        "pricing.Coupon": "fas fa-ticket-alt",
        "pricing.Campaign": "fas fa-bullhorn",
        "pricing.CouponRedemption": "fas fa-percentage",

        "inventory.InventoryStock": "fas fa-warehouse",
        "inventory.StockMovement": "fas fa-exchange-alt",

        "shipping.Shipment": "fas fa-truck",
        "shipping.DeliveryZone": "fas fa-map",
        "shipping.CourierProvider": "fas fa-shipping-fast",

        "marketing.MarketingBanner": "fas fa-image",
        "marketing.AnnouncementBar": "fas fa-bullhorn",
        "marketing.PromoSection": "fas fa-ad",
        "marketing.CampaignBlock": "fas fa-tags",

        "reviews.ProductReview": "fas fa-star",
        "reviews.ReviewImage": "fas fa-images",

        "notifications.NotificationTemplate": "fas fa-envelope-open-text",
        "notifications.NotificationLog": "fas fa-paper-plane",

        "contact.ContactProfile": "fas fa-address-book",
        "contact.ContactFAQ": "fas fa-question-circle",
        "contact.ContactMessage": "fas fa-inbox",

        "policy.PolicyPage": "fas fa-file-alt",
        "policy.PolicySection": "fas fa-align-left",
    },

    "hide_apps": [],
    "hide_models": [],

    "changeform_format": "horizontal_tabs",
    "changeform_format_overrides": {
        "orders.Order": "horizontal_tabs",
        "catalog.Product": "horizontal_tabs",
        "marketing.MarketingBanner": "horizontal_tabs",
        "policy.PolicyPage": "horizontal_tabs",
    },
}



JAZZMIN_UI_TWEAKS = {
    "theme": "flatly",

    "navbar": "navbar-white navbar-light",
    "navbar_fixed": True,
    "no_navbar_border": True,

    "sidebar": "sidebar-light-primary",
    "sidebar_fixed": True,
    "sidebar_nav_flat_style": False,
    "sidebar_nav_child_indent": True,
    "sidebar_disable_expand": False,

    "brand_colour": "navbar-white",
    "accent": "accent-primary",

    "button_classes": {
        "primary": "btn-primary",
        "secondary": "btn-outline-secondary",
        "info": "btn-info",
        "warning": "btn-warning",
        "danger": "btn-danger",
        "success": "btn-success",
    },

    "body_small_text": False,
    "navbar_small_text": False,
    "sidebar_nav_small_text": False,
    "footer_small_text": True,
}

# python manage.py runserver_plus --cert-file cert.pem 127.0.0.1:8001