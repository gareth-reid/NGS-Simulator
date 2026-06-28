from django import forms
from .models import Instrument, Run, Sample, Library, Pool


class InstrumentForm(forms.ModelForm):
    class Meta:
        model = Instrument
        fields = ["name", "instrument_type", "serial_number", "model",
                  "manufacturer", "location", "status", "last_serviced", "notes"]
        widgets = {
            "last_serviced": forms.DateInput(attrs={"type": "date"}),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }


class SampleForm(forms.ModelForm):
    class Meta:
        model = Sample
        fields = ["sample_id", "name", "sample_type", "status", "submitter", "project",
                  "concentration_ng_ul", "volume_ul", "rin_score", "received_at", "notes"]
        widgets = {
            "received_at": forms.DateInput(attrs={"type": "date"}),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }


class LibraryForm(forms.ModelForm):
    class Meta:
        model = Library
        fields = ["library_id", "sample", "index", "prep_kit", "status",
                  "concentration_nm", "avg_fragment_size_bp", "prepared_by",
                  "prepared_at", "notes"]
        widgets = {
            "prepared_at": forms.DateInput(attrs={"type": "date"}),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }


class PoolForm(forms.ModelForm):
    class Meta:
        model = Pool
        fields = ["pool_id", "libraries", "status", "concentration_pm",
                  "loading_volume_ul", "created_by", "notes"]
        widgets = {
            "libraries": forms.CheckboxSelectMultiple,
            "notes": forms.Textarea(attrs={"rows": 3}),
        }


class RunForm(forms.ModelForm):
    class Meta:
        model = Run
        fields = ["run_id", "instrument", "pool", "flowcell", "status",
                  "read_length", "operator", "notes"]
        widgets = {
            "notes": forms.Textarea(attrs={"rows": 3}),
        }
