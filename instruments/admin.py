from django.contrib import admin
from .models import (
    Instrument, Run,
    Sample, Index, Library, Pool, Flowcell,
    FastqFile, Pipeline, PipelineHandoff,
)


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


@admin.register(Sample)
class SampleAdmin(admin.ModelAdmin):
    list_display = ["sample_id", "name", "sample_type", "status", "submitter", "project", "received_at"]
    list_filter = ["sample_type", "status"]
    search_fields = ["sample_id", "name", "submitter", "project"]
    readonly_fields = ["created_at", "updated_at"]
    fieldsets = [
        ("Identity", {"fields": ["sample_id", "name", "sample_type", "submitter", "project"]}),
        ("QC", {"fields": ["status", "concentration_ng_ul", "volume_ul", "rin_score"]}),
        ("Dates", {"fields": ["received_at"]}),
        ("Notes", {"fields": ["notes"]}),
        ("Metadata", {"fields": ["created_at", "updated_at"], "classes": ["collapse"]}),
    ]


@admin.register(Index)
class IndexAdmin(admin.ModelAdmin):
    list_display = ["name", "kit", "i7_sequence", "i5_sequence", "well_position"]
    list_filter = ["kit"]
    search_fields = ["name", "i7_sequence", "i5_sequence"]


@admin.register(Library)
class LibraryAdmin(admin.ModelAdmin):
    list_display = ["library_id", "sample", "index", "prep_kit", "status",
                    "concentration_nm", "avg_fragment_size_bp", "prepared_by"]
    list_filter = ["status", "prep_kit"]
    search_fields = ["library_id", "sample__sample_id", "prepared_by"]
    raw_id_fields = ["sample", "index"]
    readonly_fields = ["created_at"]


class LibraryInline(admin.TabularInline):
    model = Pool.libraries.through
    extra = 1
    verbose_name = "library"
    verbose_name_plural = "libraries in pool"


@admin.register(Pool)
class PoolAdmin(admin.ModelAdmin):
    list_display = ["pool_id", "status", "library_count", "concentration_pm", "created_by", "created_at"]
    list_filter = ["status"]
    search_fields = ["pool_id", "created_by"]
    filter_horizontal = ["libraries"]
    readonly_fields = ["created_at"]


@admin.register(Flowcell)
class FlowcellAdmin(admin.ModelAdmin):
    list_display = ["flowcell_id", "flowcell_type", "lot_number", "expiry_date"]
    list_filter = ["flowcell_type"]
    search_fields = ["flowcell_id", "lot_number"]


@admin.register(Run)
class RunAdmin(admin.ModelAdmin):
    list_display = ["run_id", "instrument", "pool", "flowcell", "status",
                    "read_length", "operator", "started_at", "completed_at"]
    list_filter = ["status", "instrument"]
    search_fields = ["run_id", "operator"]
    readonly_fields = ["created_at"]
    raw_id_fields = ["instrument", "pool", "flowcell"]


@admin.register(FastqFile)
class FastqFileAdmin(admin.ModelAdmin):
    list_display = ["__str__", "run", "library", "read_type", "file_size_mb", "read_count", "created_at"]
    list_filter = ["read_type"]
    search_fields = ["file_path", "library__library_id", "run__run_id"]
    raw_id_fields = ["run", "library"]
    readonly_fields = ["created_at"]


@admin.register(Pipeline)
class PipelineAdmin(admin.ModelAdmin):
    list_display = ["name", "pipeline_type", "version", "config_path"]
    list_filter = ["pipeline_type"]
    search_fields = ["name", "version"]


@admin.register(PipelineHandoff)
class PipelineHandoffAdmin(admin.ModelAdmin):
    list_display = ["__str__", "pipeline", "status", "submitted_by", "job_id", "submitted_at", "completed_at"]
    list_filter = ["status", "pipeline"]
    search_fields = ["run__run_id", "job_id", "submitted_by"]
    raw_id_fields = ["run", "pipeline"]
    readonly_fields = ["created_at"]
