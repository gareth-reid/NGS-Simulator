import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "lims_project.settings")

app = Celery("lims_project")

# Pull CELERY_* keys from Django settings
app.config_from_object("django.conf:settings", namespace="CELERY")

# Explicitly register the core simulator modules (primary layer)
app.autodiscover_tasks(
    packages=[
        "ngs_simulator.novaseq",
        "ngs_simulator.pcr",
        "ngs_simulator.hamilton",
        "ngs_simulator.plate_reader",
    ],
    related_name="",   # modules ARE the tasks, no sub-module to look inside
)

# Discover any tasks.py inside Django apps (demo/helper layer)
app.autodiscover_tasks()
