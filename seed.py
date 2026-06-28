"""
Run with: python manage.py shell < seed.py
"""
import os, django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "lims_project.settings")
django.setup()

from instruments.models import (
    Instrument, InstrumentType, InstrumentStatus,
    Sample, SampleType, SampleStatus,
    Index, IndexKit,
    Library, LibraryPrepKit, LibraryStatus,
    Pool, PoolStatus,
    Flowcell, FlowcellType,
    Run, FastqFile, ReadType,
    Pipeline, PipelineType, PipelineHandoff, HandoffStatus,
)

# ── Instruments ───────────────────────────────────────────────────────────────
instruments_data = [
    dict(name="NovaSeq 6000 #1", instrument_type=InstrumentType.NOVASEQ,
         serial_number="NS6K-001", model="NovaSeq 6000", manufacturer="Illumina",
         location="Lab 1, Bay A", status=InstrumentStatus.AVAILABLE, last_serviced="2026-04-10"),
    dict(name="NovaSeq X #1", instrument_type=InstrumentType.NOVASEQ,
         serial_number="NSX-001", model="NovaSeq X", manufacturer="Illumina",
         location="Lab 1, Bay B", status=InstrumentStatus.IN_USE),
    dict(name="QuantStudio 7 PCR", instrument_type=InstrumentType.PCR,
         serial_number="QS7-042", model="QuantStudio 7 Pro", manufacturer="Thermo Fisher",
         location="Lab 2, Bay C", status=InstrumentStatus.AVAILABLE, last_serviced="2026-03-15"),
    dict(name="CFX96 PCR", instrument_type=InstrumentType.PCR,
         serial_number="CFX-019", model="CFX96 Touch", manufacturer="Bio-Rad",
         location="Lab 2, Bay D", status=InstrumentStatus.MAINTENANCE),
    dict(name="Hamilton STAR #1", instrument_type=InstrumentType.HAMILTON,
         serial_number="HAM-STAR-001", model="STAR Line", manufacturer="Hamilton",
         location="Lab 3, Robotics Bay", status=InstrumentStatus.AVAILABLE, last_serviced="2026-05-01"),
    dict(name="Hamilton Vantage", instrument_type=InstrumentType.HAMILTON,
         serial_number="HAM-VAN-001", model="Vantage", manufacturer="Hamilton",
         location="Lab 3, Robotics Bay", status=InstrumentStatus.OFFLINE),
    dict(name="SpectraMax M5 Reader", instrument_type=InstrumentType.PLATE_READER,
         serial_number="SPX-M5-007", model="SpectraMax M5", manufacturer="Molecular Devices",
         location="Lab 4, Bench 1", status=InstrumentStatus.AVAILABLE, last_serviced="2026-02-20"),
]
for d in instruments_data:
    Instrument.objects.get_or_create(serial_number=d["serial_number"], defaults=d)

novaseq = Instrument.objects.get(serial_number="NS6K-001")

# ── Indexes ───────────────────────────────────────────────────────────────────
indexes_data = [
    dict(name="IDT-10f-i7-001", kit=IndexKit.IDT_XGEN, i7_sequence="ATTACTCG", i5_sequence="TATAGCCT", well_position="A01"),
    dict(name="IDT-10f-i7-002", kit=IndexKit.IDT_XGEN, i7_sequence="TCCGGAGA", i5_sequence="ATAGAGGC", well_position="B01"),
    dict(name="IDT-10f-i7-003", kit=IndexKit.IDT_XGEN, i7_sequence="CGCTCATT", i5_sequence="CCTATCCT", well_position="C01"),
    dict(name="IDT-10f-i7-004", kit=IndexKit.IDT_XGEN, i7_sequence="GAGATTCC", i5_sequence="GGCTCTGA", well_position="D01"),
]
idx_objs = []
for d in indexes_data:
    obj, _ = Index.objects.get_or_create(name=d["name"], defaults=d)
    idx_objs.append(obj)

# ── Samples ───────────────────────────────────────────────────────────────────
samples_data = [
    dict(sample_id="S-2026-001", name="Patient A gDNA", sample_type=SampleType.GDNA,
         status=SampleStatus.QC_PASS, submitter="Dr. Smith", project="CANCER-WGS-2026",
         concentration_ng_ul=45.2, volume_ul=50.0, received_at="2026-06-01"),
    dict(sample_id="S-2026-002", name="Patient B gDNA", sample_type=SampleType.GDNA,
         status=SampleStatus.QC_PASS, submitter="Dr. Smith", project="CANCER-WGS-2026",
         concentration_ng_ul=38.7, volume_ul=50.0, received_at="2026-06-01"),
    dict(sample_id="S-2026-003", name="Cell Line RNA", sample_type=SampleType.RNA,
         status=SampleStatus.QC_PASS, submitter="J. Lee", project="RNASEQ-PILOT",
         concentration_ng_ul=210.0, volume_ul=30.0, rin_score=9.2, received_at="2026-06-10"),
    dict(sample_id="S-2026-004", name="cfDNA Plasma", sample_type=SampleType.CFDNA,
         status=SampleStatus.RECEIVED, submitter="Dr. Chen", project="LIQUID-BIOPSY",
         concentration_ng_ul=2.1, volume_ul=200.0, received_at="2026-06-20"),
]
sample_objs = []
for d in samples_data:
    obj, _ = Sample.objects.get_or_create(sample_id=d["sample_id"], defaults=d)
    sample_objs.append(obj)

# ── Libraries ─────────────────────────────────────────────────────────────────
libraries_data = [
    dict(library_id="LIB-2026-001", sample=sample_objs[0], index=idx_objs[0],
         prep_kit=LibraryPrepKit.KAPA_HYPERPLUS, status=LibraryStatus.QC_PASS,
         concentration_nm=4.2, avg_fragment_size_bp=380, prepared_by="J. Lee", prepared_at="2026-06-05"),
    dict(library_id="LIB-2026-002", sample=sample_objs[1], index=idx_objs[1],
         prep_kit=LibraryPrepKit.KAPA_HYPERPLUS, status=LibraryStatus.QC_PASS,
         concentration_nm=3.9, avg_fragment_size_bp=365, prepared_by="J. Lee", prepared_at="2026-06-05"),
    dict(library_id="LIB-2026-003", sample=sample_objs[2], index=idx_objs[2],
         prep_kit=LibraryPrepKit.TRUSEQ_STRANDED, status=LibraryStatus.QC_PASS,
         concentration_nm=5.1, avg_fragment_size_bp=290, prepared_by="M. Park", prepared_at="2026-06-12"),
    dict(library_id="LIB-2026-004", sample=sample_objs[3], index=idx_objs[3],
         prep_kit=LibraryPrepKit.SWIFT_ACCEL, status=LibraryStatus.IN_PREP,
         prepared_by="M. Park"),
]
lib_objs = []
for d in libraries_data:
    obj, _ = Library.objects.get_or_create(library_id=d["library_id"], defaults=d)
    lib_objs.append(obj)

# ── Flowcell ──────────────────────────────────────────────────────────────────
fc, _ = Flowcell.objects.get_or_create(
    flowcell_id="FC-H5WWKDRX3",
    defaults=dict(flowcell_type=FlowcellType.S2, lot_number="20521364", expiry_date="2026-12-31"),
)

# ── Pool ──────────────────────────────────────────────────────────────────────
pool, _ = Pool.objects.get_or_create(
    pool_id="POOL-2026-001",
    defaults=dict(status=PoolStatus.LOADED, concentration_pm=250.0,
                  loading_volume_ul=20.0, created_by="J. Lee"),
)
pool.libraries.set(lib_objs[:3])

# ── Run ───────────────────────────────────────────────────────────────────────
run, _ = Run.objects.get_or_create(
    run_id="RUN-2026-001",
    defaults=dict(instrument=novaseq, pool=pool, flowcell=fc,
                  status=Run.RunStatus.COMPLETE, read_length="2x150bp",
                  operator="Dr. Smith", started_at="2026-06-15T08:00:00Z",
                  completed_at="2026-06-16T20:00:00Z"),
)

# ── FastqFiles ────────────────────────────────────────────────────────────────
fastqs = [
    dict(run=run, library=lib_objs[0], read_type=ReadType.R1,
         file_path="s3://lims-data/RUN-2026-001/LIB-2026-001_S1_L001_R1_001.fastq.gz",
         file_size_bytes=4_500_000_000, read_count=30_000_000, md5_checksum="a3f1b2c4d5e6f7a8b9c0d1e2f3a4b5c6"),
    dict(run=run, library=lib_objs[0], read_type=ReadType.R2,
         file_path="s3://lims-data/RUN-2026-001/LIB-2026-001_S1_L001_R2_001.fastq.gz",
         file_size_bytes=4_700_000_000, read_count=30_000_000),
    dict(run=run, library=lib_objs[1], read_type=ReadType.R1,
         file_path="s3://lims-data/RUN-2026-001/LIB-2026-002_S2_L001_R1_001.fastq.gz",
         file_size_bytes=4_200_000_000, read_count=28_000_000),
    dict(run=run, library=lib_objs[1], read_type=ReadType.R2,
         file_path="s3://lims-data/RUN-2026-001/LIB-2026-002_S2_L001_R2_001.fastq.gz",
         file_size_bytes=4_400_000_000, read_count=28_000_000),
]
for d in fastqs:
    FastqFile.objects.get_or_create(file_path=d["file_path"], defaults=d)

# ── Pipeline & Handoff ────────────────────────────────────────────────────────
pipeline, _ = Pipeline.objects.get_or_create(
    name="DRAGEN WGS", pipeline_type=PipelineType.WGS,
    defaults=dict(version="4.2.4",
                  description="Illumina DRAGEN whole genome alignment and variant calling",
                  config_path="/pipelines/dragen/wgs_v4.2.4.cfg"),
)
PipelineHandoff.objects.get_or_create(
    run=run, pipeline=pipeline,
    defaults=dict(status=HandoffStatus.COMPLETE,
                  input_path="s3://lims-data/RUN-2026-001/",
                  output_path="s3://analysis-results/RUN-2026-001/dragen/",
                  submitted_by="Dr. Smith", job_id="SLURM-49821",
                  submitted_at="2026-06-16T21:00:00Z",
                  completed_at="2026-06-17T09:30:00Z"),
)

print(f"Instruments: {Instrument.objects.count()}")
print(f"Samples:     {Sample.objects.count()}")
print(f"Indexes:     {Index.objects.count()}")
print(f"Libraries:   {Library.objects.count()}")
print(f"Pools:       {Pool.objects.count()}")
print(f"Flowcells:   {Flowcell.objects.count()}")
print(f"Runs:        {Run.objects.count()}")
print(f"FASTQs:      {FastqFile.objects.count()}")
print(f"Pipelines:   {Pipeline.objects.count()}")
print(f"Handoffs:    {PipelineHandoff.objects.count()}")
