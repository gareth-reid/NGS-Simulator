from django import forms
from .models import Instrument, Run


class InstrumentForm(forms.ModelForm):
    class Meta:
        model = Instrument
        fields = [
            "name",
            "instrument_type",
            "serial_number",
            "model",
            "manufacturer",
            "location",
            "status",
            "last_serviced",
            "notes",
        ]
        widgets = {
            "last_serviced": forms.DateInput(attrs={"type": "date"}),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }


class RunForm(forms.ModelForm):
    class Meta:
        model = Run
        fields = ["instrument", "run_id", "status", "operator", "notes"]
        widgets = {
            "notes": forms.Textarea(attrs={"rows": 3}),
        }
