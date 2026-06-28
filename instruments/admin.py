from django.contrib import admin
from .models import Instrument, Run


@admin.register(Instrument)
class InstrumentAdmin(admin.ModelAdmin):
    list_display = ["name", "instrument_type", "serial_number", "location", "status", "last_serviced"]
    list_filter = ["instrument_type", "status"]
    search_fields = ["name", "serial_number", "location"]
    readonly_fields = ["created_at", "updated_at"]
    fieldsets = [
        ("Identity", {"fields": ["name", "instrument_type", "model", "manufacturer", "serial_number"]}),
        ("Location & Status", {"fields": ["location", "status", "last_serviced"]}),
        ("Notes", {"fields": ["notes"]}),
        ("Metadata", {"fields": ["created_at", "updated_at"], "classes": ["collapse"]}),
    ]


@admin.register(Run)
class RunAdmin(admin.ModelAdmin):
    list_display = ["run_id", "instrument", "status", "operator", "started_at", "completed_at"]
    list_filter = ["status", "instrument"]
    search_fields = ["run_id", "operator"]
    readonly_fields = ["created_at"]
    raw_id_fields = ["instrument"]
