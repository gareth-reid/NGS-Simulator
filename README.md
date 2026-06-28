# NGS Simulator

NGS workflow manager — a simulation LIMS feed for agentic feedback loops POC.

The core package is the **Celery instrument simulator** (`ngs_simulator`). The Django LIMS and UI are a demo/helper layer that consumes it.

## Instruments modelled

| Type | Example hardware |
|---|---|
| NovaSeq (NGS) | Illumina NovaSeq 6000 / X |
| PCR Thermocycler | Thermo QuantStudio, Bio-Rad CFX96 |
| Hamilton Liquid Handler | STAR Line, Vantage |
| Plate Reader | Molecular Devices SpectraMax |

## Architecture

```
ngs_simulator/          PRIMARY — pure Python Celery simulation engine
  novaseq.py            sequence_run task (clustering → sequencing → demux)
  pcr.py                run_protocol task (Ct values, amplification QC)
  hamilton.py           run_protocol task (liquid transfers, LLD errors)
  plate_reader.py       read_plate task (absorbance/fluorescence → ng/µL)
  bridge.py             optional Django ORM adapter (labelled demo glue)

lims/                   SECONDARY — Django demo layer (ORM + UI)
  models.py             Instrument, Sample, Index, Library, Pool,
                        Flowcell, Run, FastqFile, Pipeline, PipelineHandoff
  views.py              function-based views (list/detail/create/update/delete)
  admin.py              auto-generated CRUD with fieldsets and filters
  forms.py              ModelForms
  urls.py               named URL routing
  templates/lims/       HTML templates (base + per-entity)

lims_project/           Django project config
  celery.py             registers ngs_simulator.* tasks first, then Django apps
  settings.py           CELERY_* config; django_celery_results backend
```

## Dependency direction

```
ngs_simulator  →  bridge.py  →  lims (Django ORM)
     ↑
  Celery worker
```

`ngs_simulator` modules only import from `celery` and `ngs_simulator.bridge`. The bridge does lazy Django ORM imports inside functions, so the core simulator is importable without Django.

## NGS workflow chain (data model)

```
Sample → Library (+ Index) → Pool → Run (NovaSeq) → FastqFile → PipelineHandoff → Pipeline
```

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install django celery[redis] django-celery-results

python manage.py migrate
python manage.py shell < seed.py          # load sample data
python manage.py createsuperuser
python manage.py runserver
```

## Running the Celery worker

Requires Redis on `localhost:6379`.

```bash
celery -A lims_project worker --loglevel=info
```

## Triggering a simulator task

```python
from ngs_simulator.novaseq import sequence_run
result = sequence_run.delay("RUN-2026-001", "POOL-2026-001", "FC-H5WWKDRX3")
result.get(timeout=30)
```

Task results are stored in the Django DB (`django_celery_results`) and visible at `/admin/` under **Task Results**.

## URLs

| Path | Description |
|---|---|
| `/` | Instrument list |
| `/samples/` | Sample list |
| `/libraries/` | Library list |
| `/pools/` | Pool list |
| `/runs/` | Run list |
| `/admin/` | Django admin (full CRUD for all models + task results) |
