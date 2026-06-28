from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import (
    Instrument, Run, Sample, Library, Pool,
    FastqFile, PipelineHandoff,
)
from .forms import InstrumentForm, SampleForm, LibraryForm, PoolForm, RunForm


# ── Instrument ────────────────────────────────────────────────────────────────

def instrument_list(request):
    instruments = Instrument.objects.all()
    if s := request.GET.get("status"):
        instruments = instruments.filter(status=s)
    if t := request.GET.get("type"):
        instruments = instruments.filter(instrument_type=t)
    return render(request, "instruments/instrument_list.html", {
        "instruments": instruments,
        "instrument_types": Instrument._meta.get_field("instrument_type").choices,
        "instrument_statuses": Instrument._meta.get_field("status").choices,
    })


def instrument_detail(request, pk):
    instrument = get_object_or_404(Instrument, pk=pk)
    runs = instrument.runs.select_related("pool", "flowcell").all()[:10]
    return render(request, "instruments/instrument_detail.html", {
        "instrument": instrument,
        "runs": runs,
    })


def instrument_create(request):
    form = InstrumentForm(request.POST or None)
    if form.is_valid():
        inst = form.save()
        messages.success(request, f"Instrument '{inst.name}' created.")
        return redirect("instrument_detail", pk=inst.pk)
    return render(request, "instruments/instrument_form.html", {"form": form, "title": "Add Instrument"})


def instrument_update(request, pk):
    instrument = get_object_or_404(Instrument, pk=pk)
    form = InstrumentForm(request.POST or None, instance=instrument)
    if form.is_valid():
        form.save()
        messages.success(request, f"Instrument '{instrument.name}' updated.")
        return redirect("instrument_detail", pk=instrument.pk)
    return render(request, "instruments/instrument_form.html", {
        "form": form, "title": f"Edit {instrument.name}", "instrument": instrument,
    })


def instrument_delete(request, pk):
    instrument = get_object_or_404(Instrument, pk=pk)
    if request.method == "POST":
        name = instrument.name
        instrument.delete()
        messages.success(request, f"Instrument '{name}' deleted.")
        return redirect("instrument_list")
    return render(request, "instruments/instrument_confirm_delete.html", {"instrument": instrument})


# ── Sample ────────────────────────────────────────────────────────────────────

def sample_list(request):
    samples = Sample.objects.all()
    if s := request.GET.get("status"):
        samples = samples.filter(status=s)
    if t := request.GET.get("type"):
        samples = samples.filter(sample_type=t)
    return render(request, "instruments/sample_list.html", {
        "samples": samples,
        "sample_types": Sample._meta.get_field("sample_type").choices,
        "sample_statuses": Sample._meta.get_field("status").choices,
    })


def sample_detail(request, pk):
    sample = get_object_or_404(Sample, pk=pk)
    libraries = sample.libraries.select_related("index").all()
    return render(request, "instruments/sample_detail.html", {
        "sample": sample,
        "libraries": libraries,
    })


def sample_create(request):
    form = SampleForm(request.POST or None)
    if form.is_valid():
        sample = form.save()
        messages.success(request, f"Sample '{sample.sample_id}' created.")
        return redirect("sample_detail", pk=sample.pk)
    return render(request, "instruments/sample_form.html", {"form": form, "title": "Add Sample"})


def sample_update(request, pk):
    sample = get_object_or_404(Sample, pk=pk)
    form = SampleForm(request.POST or None, instance=sample)
    if form.is_valid():
        form.save()
        messages.success(request, f"Sample '{sample.sample_id}' updated.")
        return redirect("sample_detail", pk=sample.pk)
    return render(request, "instruments/sample_form.html", {
        "form": form, "title": f"Edit {sample.sample_id}", "sample": sample,
    })


def sample_delete(request, pk):
    sample = get_object_or_404(Sample, pk=pk)
    if request.method == "POST":
        sid = sample.sample_id
        sample.delete()
        messages.success(request, f"Sample '{sid}' deleted.")
        return redirect("sample_list")
    return render(request, "instruments/sample_confirm_delete.html", {"sample": sample})


# ── Library ───────────────────────────────────────────────────────────────────

def library_list(request):
    libraries = Library.objects.select_related("sample", "index").all()
    if s := request.GET.get("status"):
        libraries = libraries.filter(status=s)
    return render(request, "instruments/library_list.html", {
        "libraries": libraries,
        "library_statuses": Library._meta.get_field("status").choices,
    })


def library_create(request):
    form = LibraryForm(request.POST or None)
    if form.is_valid():
        lib = form.save()
        messages.success(request, f"Library '{lib.library_id}' created.")
        return redirect("library_list")
    return render(request, "instruments/library_form.html", {"form": form, "title": "Create Library"})


# ── Pool ──────────────────────────────────────────────────────────────────────

def pool_list(request):
    pools = Pool.objects.prefetch_related("libraries").all()
    return render(request, "instruments/pool_list.html", {"pools": pools})


def pool_detail(request, pk):
    pool = get_object_or_404(Pool, pk=pk)
    runs = pool.runs.select_related("instrument", "flowcell").all()
    return render(request, "instruments/pool_detail.html", {"pool": pool, "runs": runs})


def pool_create(request):
    form = PoolForm(request.POST or None)
    if form.is_valid():
        pool = form.save()
        messages.success(request, f"Pool '{pool.pool_id}' created.")
        return redirect("pool_detail", pk=pool.pk)
    return render(request, "instruments/pool_form.html", {"form": form, "title": "Create Pool"})


# ── Run ───────────────────────────────────────────────────────────────────────

def run_list(request):
    runs = Run.objects.select_related("instrument", "pool", "flowcell").all()
    return render(request, "instruments/run_list.html", {"runs": runs})


def run_detail(request, pk):
    run = get_object_or_404(Run, pk=pk)
    fastqs = run.fastq_files.select_related("library").all()
    handoffs = run.pipeline_handoffs.select_related("pipeline").all()
    return render(request, "instruments/run_detail.html", {
        "run": run, "fastqs": fastqs, "handoffs": handoffs,
    })


def run_create(request):
    form = RunForm(request.POST or None)
    if form.is_valid():
        run = form.save()
        messages.success(request, f"Run '{run.run_id}' created.")
        return redirect("run_detail", pk=run.pk)
    return render(request, "instruments/run_form.html", {"form": form, "title": "Create Run"})
