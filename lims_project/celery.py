import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "lims_project.settings")

app = Celery("lims_project")

# Pull CELERY_* keys from Django settings
app.config_from_object("django.conf:settings", namespace="CELERY")

# Auto-discover tasks.py in every INSTALLED_APP
app.autodiscover_tasks()
