from settings.base import *

DEBUG = True

ALLOWED_HOSTS = []
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

DEFAULT_FROM_EMAIL = "noreply@blog.local"

DATABASES = {
    'default'   : {
        'ENGINE'    : 'django.db.backends.sqlite3',
        'NAME'      : 'db.sqlite3',
    }
}