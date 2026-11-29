import os 

from celery import Celery

from settings.conf import ENV_ID


assert ENV_ID, "ENV_ID is not set."

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    f"settings.env.{ENV_ID}"
)

app = Celery("settings")

app.config_from_object("django.conf:settings", namespace = "CELERY")

app.autodiscover_tasks()