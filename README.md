#  NGS Simulator 

NGS workflow manager - more a simulation LIMS feed for agentic feedback loops POC

## Instruments modelled

| Type | Example hardware |
|---|---|
| NovaSeq (NGS) | Illumina NovaSeq 6000 / X |
| PCR Thermocycler | Thermo QuantStudio, Bio-Rad CFX96 |
| Hamilton Liquid Handler | STAR Line, Vantage |
| Plate Reader | Molecular Devices SpectraMax |


## Project layout

```
LIMS/
├── instruments/
│   ├── models.py
│   ├── forms.py
│   ├── views.py
│   ├── urls.py
│   ├── admin.py
│   ├── migrations/
│   └── templates/instruments/
│       ├── base.html
│       ├── instrument_list.html
│       ├── instrument_detail.html
│       ├── instrument_form.html
│       ├── instrument_confirm_delete.html
│       ├── run_list.html
│       └── run_form.html
├── lims_project/        # Django project config (settings, root urls, wsgi)
├── seed.py              # Loads sample instruments and runs
├── manage.py
└── venv/
```

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install django

python manage.py migrate
python manage.py shell < seed.py          # optional: load sample data
python manage.py createsuperuser
python manage.py runserver
```

## URLs

| Path | Description |
|---|---|
| `/` | Instrument list (filterable by type/status) |
| `/instruments/<id>/` | Instrument detail + recent runs |
| `/instruments/new/` | Add instrument |
| `/instruments/<id>/edit/` | Edit instrument |
| `/instruments/<id>/delete/` | Delete instrument |
| `/runs/` | All runs |
| `/runs/new/` | Create run |
| `/admin/` | Django admin (full CRUD for all models) |
