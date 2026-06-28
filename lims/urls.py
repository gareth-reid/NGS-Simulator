from django.urls import path
from . import views

urlpatterns = [
    # Instruments
    path("", views.instrument_list, name="instrument_list"),
    path("instruments/new/", views.instrument_create, name="instrument_create"),
    path("instruments/<int:pk>/", views.instrument_detail, name="instrument_detail"),
    path("instruments/<int:pk>/edit/", views.instrument_update, name="instrument_update"),
    path("instruments/<int:pk>/delete/", views.instrument_delete, name="instrument_delete"),
    # Samples
    path("samples/", views.sample_list, name="sample_list"),
    path("samples/new/", views.sample_create, name="sample_create"),
    path("samples/<int:pk>/", views.sample_detail, name="sample_detail"),
    path("samples/<int:pk>/edit/", views.sample_update, name="sample_update"),
    path("samples/<int:pk>/delete/", views.sample_delete, name="sample_delete"),
    # Libraries
    path("libraries/", views.library_list, name="library_list"),
    path("libraries/new/", views.library_create, name="library_create"),
    # Pools
    path("pools/", views.pool_list, name="pool_list"),
    path("pools/new/", views.pool_create, name="pool_create"),
    path("pools/<int:pk>/", views.pool_detail, name="pool_detail"),
    # Runs
    path("runs/", views.run_list, name="run_list"),
    path("runs/new/", views.run_create, name="run_create"),
    path("runs/<int:pk>/", views.run_detail, name="run_detail"),
]
