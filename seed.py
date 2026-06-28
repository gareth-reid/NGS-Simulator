"""
Run with: python manage.py shell < seed.py
Seeds the DB with representative LIMS instruments and runs.
"""
import os, django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "lims_project.settings")
django.setup()

from instruments.models import Instrument, Run, InstrumentType, InstrumentStatus

INSTRUMENTS = [
    dict(name="NovaSeq 6000 #1", instrument_type=InstrumentType.NOVASEQ,
         serial_number="NS6K-001", model="NovaSeq 6000", manufacturer="Illumina",
         location="Lab 1, Bay A", status=InstrumentStatus.AVAILABLE,
         last_serviced="2026-04-10"),
    dict(name="NovaSeq X #1", instrument_type=InstrumentType.NOVASEQ,
         serial_number="NSX-001", model="NovaSeq X", manufacturer="Illumina",
         location="Lab 1, Bay B", status=InstrumentStatus.IN_USE),
    dict(name="QuantStudio 7 PCR", instrument_type=InstrumentType.PCR,
         serial_number="QS7-042", model="QuantStudio 7 Pro", manufacturer="Thermo Fisher",
         location="Lab 2, Bay C", status=InstrumentStatus.AVAILABLE,
         last_serviced="2026-03-15"),
    dict(name="CFX96 PCR", instrument_type=InstrumentType.PCR,
         serial_number="CFX-019", model="CFX96 Touch", manufacturer="Bio-Rad",
         location="Lab 2, Bay D", status=InstrumentStatus.MAINTENANCE),
    dict(name="Hamilton STAR #1", instrument_type=InstrumentType.HAMILTON,
         serial_number="HAM-STAR-001", model="STAR Line", manufacturer="Hamilton",
         location="Lab 3, Robotics Bay", status=InstrumentStatus.AVAILABLE,
         last_serviced="2026-05-01"),
    dict(name="Hamilton Vantage", instrument_type=InstrumentType.HAMILTON,
         serial_number="HAM-VAN-001", model="Vantage", manufacturer="Hamilton",
         location="Lab 3, Robotics Bay", status=InstrumentStatus.OFFLINE),
    dict(name="SpectraMax M5 Reader", instrument_type=InstrumentType.PLATE_READER,
         serial_number="SPX-M5-007", model="SpectraMax M5", manufacturer="Molecular Devices",
         location="Lab 4, Bench 1", status=InstrumentStatus.AVAILABLE,
         last_serviced="2026-02-20"),
]

for data in INSTRUMENTS:
    Instrument.objects.get_or_create(serial_number=data["serial_number"], defaults=data)

# Seed a few runs
novaseq = Instrument.objects.get(serial_number="NS6K-001")
hamilton = Instrument.objects.get(serial_number="HAM-STAR-001")

RUNS = [
    dict(instrument=novaseq, run_id="RUN-2026-001", status=Run.RunStatus.COMPLETE,
         operator="Dr. Smith", notes="WGS batch, 48 samples"),
    dict(instrument=novaseq, run_id="RUN-2026-002", status=Run.RunStatus.RUNNING,
         operator="Dr. Smith", notes="RNA-seq, 24 samples"),
    dict(instrument=hamilton, run_id="RUN-2026-003", status=Run.RunStatus.QUEUED,
         operator="J. Lee", notes="Library prep normalization"),
]

for data in RUNS:
    Run.objects.get_or_create(run_id=data["run_id"], defaults=data)

print("Seeded", Instrument.objects.count(), "instruments and", Run.objects.count(), "runs.")
