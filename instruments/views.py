from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Instrument, Run
from .forms import InstrumentForm, RunForm


# ── Instrument views ──────────────────────────────────────────────────────────

def instrument_list(request):
    instruments = Instrument.objects.all()
    status_filter = request.GET.get("status")
    type_filter = request.GET.get("type")
    if status_filter:
        instruments = instruments.filter(status=status_filter)
    if type_filter:
        instruments = instruments.filter(instrument_type=type_filter)
    return render(request, "instruments/instrument_list.html", {
        "instruments": instruments,
        "instrument_types": Instrument._meta.get_field("instrument_type").choices,
        "instrument_statuses": Instrument._meta.get_field("status").choices,
    })


def instrument_detail(request, pk):
    instrument = get_object_or_404(Instrument, pk=pk)
    runs = instrument.runs.all()[:10]
    return render(request, "instruments/instrument_detail.html", {
        "instrument": instrument,
        "runs": runs,
    })


def instrument_create(request):
    form = InstrumentForm(request.POST or None)
    if form.is_valid():
        instrument = form.save()
        messages.success(request, f"Instrument '{instrument.name}' created.")
        return redirect("instrument_detail", pk=instrument.pk)
    return render(request, "instruments/instrument_form.html", {
        "form": form,
        "title": "Add Instrument",
    })


def instrument_update(request, pk):
    instrument = get_object_or_404(Instrument, pk=pk)
    form = InstrumentForm(request.POST or None, instance=instrument)
    if form.is_valid():
        form.save()
        messages.success(request, f"Instrument '{instrument.name}' updated.")
        return redirect("instrument_detail", pk=instrument.pk)
    return render(request, "instruments/instrument_form.html", {
        "form": form,
        "title": f"Edit {instrument.name}",
        "instrument": instrument,
    })


def instrument_delete(request, pk):
    instrument = get_object_or_404(Instrument, pk=pk)
    if request.method == "POST":
        name = instrument.name
        instrument.delete()
        messages.success(request, f"Instrument '{name}' deleted.")
        return redirect("instrument_list")
    return render(request, "instruments/instrument_confirm_delete.html", {
        "instrument": instrument,
    })


# ── Run views ─────────────────────────────────────────────────────────────────

def run_list(request):
    runs = Run.objects.select_related("instrument").all()
    return render(request, "instruments/run_list.html", {"runs": runs})


def run_create(request):
    form = RunForm(request.POST or None)
    if form.is_valid():
        run = form.save()
        messages.success(request, f"Run '{run.run_id}' created.")
        return redirect("run_list")
    return render(request, "instruments/run_form.html", {
        "form": form,
        "title": "Create Run",
    })
