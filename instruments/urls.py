from django.urls import path
from . import views

urlpatterns = [
    # Instruments
    path("", views.instrument_list, name="instrument_list"),
    path("instruments/new/", views.instrument_create, name="instrument_create"),
    path("instruments/<int:pk>/", views.instrument_detail, name="instrument_detail"),
    path("instruments/<int:pk>/edit/", views.instrument_update, name="instrument_update"),
    path("instruments/<int:pk>/delete/", views.instrument_delete, name="instrument_delete"),
    # Runs
    path("runs/", views.run_list, name="run_list"),
    path("runs/new/", views.run_create, name="run_create"),
]
