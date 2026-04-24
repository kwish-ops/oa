from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = "django-insecure-#d(+ulesept17x=9x0bivd&jvvu^2y_u--o9*!gy%9t#e+(v!q"

DEBUG = True

ALLOWED_HOSTS = ["*"]

INSTALLED_APPS = [
    "simpleui",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "users",
    "organization",
    "approval",
    "admin_office",
    "hr",
    "collaboration",
    "documents",
    "finance",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "oa.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "oa.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "zh-hans"
TIME_ZONE = "Asia/Shanghai"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

AUTH_USER_MODEL = "users.User"

LOGIN_URL = "/admin/login/"
LOGIN_REDIRECT_URL = "/admin/"

SIMPLEUI_HOME_INFO = False
SIMPLEUI_ANALYSIS = False
SIMPLEUI_DEFAULT_THEME = "element.css"

SIMPLEUI_CONFIG = {
    "system_keep": False,
    "menu_display": ["OA系统", "流程审批", "行政办公", "人事管理", "协同沟通", "文件资料", "财务行政", "系统设置"],
    "dynamic": True,
    "menus": [
        {
            "app": "users",
            "name": "OA系统",
            "icon": "fas fa-home",
            "models": [
                {"name": "仪表盘", "url": "/admin/", "icon": "fas fa-tachometer-alt"},
            ],
        },
        {
            "app": "approval",
            "name": "流程审批",
            "icon": "fas fa-tasks",
        },
        {
            "app": "admin_office",
            "name": "行政办公",
            "icon": "fas fa-building",
        },
        {
            "app": "hr",
            "name": "人事管理",
            "icon": "fas fa-users",
        },
        {
            "app": "collaboration",
            "name": "协同沟通",
            "icon": "fas fa-comments",
        },
        {
            "app": "documents",
            "name": "文件资料",
            "icon": "fas fa-folder-open",
        },
        {
            "app": "finance",
            "name": "财务行政",
            "icon": "fas fa-money-bill-wave",
        },
        {
            "app": "organization",
            "name": "系统设置",
            "icon": "fas fa-cogs",
        },
    ],
}
