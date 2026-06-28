from django.db import models


# ── Instrument ────────────────────────────────────────────────────────────────

class InstrumentType(models.TextChoices):
    NOVASEQ = "novaseq", "NovaSeq (NGS)"
    PCR = "pcr", "PCR Thermocycler"
    HAMILTON = "hamilton", "Hamilton Liquid Handler"
    PLATE_READER = "plate_reader", "Plate Reader"


class InstrumentStatus(models.TextChoices):
    AVAILABLE = "available", "Available"
    IN_USE = "in_use", "In Use"
    MAINTENANCE = "maintenance", "Under Maintenance"
    OFFLINE = "offline", "Offline"


class Instrument(models.Model):
    """A physical lab instrument tracked by the LIMS."""

    name = models.CharField(max_length=100)
    instrument_type = models.CharField(max_length=20, choices=InstrumentType.choices)
    serial_number = models.CharField(max_length=100, unique=True)
    model = models.CharField(max_length=100, blank=True)
    manufacturer = models.CharField(max_length=100, blank=True)
    location = models.CharField(max_length=200, blank=True,
                                help_text="Physical location, e.g. 'Lab 3, Bay 2'")
    status = models.CharField(max_length=20, choices=InstrumentStatus.choices,
                               default=InstrumentStatus.AVAILABLE)
    last_serviced = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.get_instrument_type_display()})"


# ── Sample ────────────────────────────────────────────────────────────────────

class SampleType(models.TextChoices):
    GDNA = "gdna", "gDNA"
    RNA = "rna", "RNA"
    CFDNA = "cfdna", "cfDNA"
    AMPLICON = "amplicon", "Amplicon"
    OTHER = "other", "Other"


class SampleStatus(models.TextChoices):
    RECEIVED = "received", "Received"
    QC_PASS = "qc_pass", "QC Pass"
    QC_FAIL = "qc_fail", "QC Fail"
    IN_PROGRESS = "in_progress", "In Progress"
    COMPLETE = "complete", "Complete"
    FAILED = "failed", "Failed"


class Sample(models.Model):
    """
    A biological sample submitted for sequencing.
    Top of the NGS workflow chain: Sample → Library → Pool → Run.
    """
    sample_id = models.CharField(max_length=100, unique=True)
    name = models.CharField(max_length=200)
    sample_type = models.CharField(max_length=20, choices=SampleType.choices)
    status = models.CharField(max_length=20, choices=SampleStatus.choices,
                               default=SampleStatus.RECEIVED)
    submitter = models.CharField(max_length=100, blank=True)
    project = models.CharField(max_length=200, blank=True,
                                help_text="Project or study name")
    concentration_ng_ul = models.FloatField(null=True, blank=True,
                                             verbose_name="Concentration (ng/µL)")
    volume_ul = models.FloatField(null=True, blank=True,
                                   verbose_name="Volume (µL)")
    rin_score = models.FloatField(null=True, blank=True,
                                   verbose_name="RIN score",
                                   help_text="RNA integrity number (RNA samples only)")
    received_at = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.sample_id} — {self.name}"


# ── Index ─────────────────────────────────────────────────────────────────────

class IndexKit(models.TextChoices):
    TRUSEQ_HT = "truseq_ht", "TruSeq HT"
    TRUSEQ_UD = "truseq_ud", "TruSeq UD"
    NEXTERA_XT = "nextera_xt", "Nextera XT"
    IDT_XGEN = "idt_xgen", "IDT xGen"
    CUSTOM = "custom", "Custom"


class Index(models.Model):
    """
    Sequencing index (barcode) used to multiplex libraries on a flowcell.
    Dual-indexed: i7 (read 1 side) + i5 (read 2 side).
    """
    name = models.CharField(max_length=100)
    kit = models.CharField(max_length=20, choices=IndexKit.choices)
    i7_sequence = models.CharField(max_length=20, verbose_name="i7 sequence")
    i5_sequence = models.CharField(max_length=20, blank=True,
                                    verbose_name="i5 sequence (dual index)")
    well_position = models.CharField(max_length=10, blank=True,
                                      help_text="Plate position, e.g. A01")

    class Meta:
        ordering = ["kit", "name"]
        verbose_name_plural = "indexes"

    def __str__(self):
        i5 = f"+{self.i5_sequence}" if self.i5_sequence else ""
        return f"{self.name} ({self.i7_sequence}{i5})"


# ── Library ───────────────────────────────────────────────────────────────────

class LibraryPrepKit(models.TextChoices):
    TRUSEQ_NANO = "truseq_nano", "TruSeq DNA Nano"
    TRUSEQ_STRANDED = "truseq_stranded", "TruSeq Stranded mRNA"
    KAPA_HYPERPLUS = "kapa_hyperplus", "KAPA HyperPlus"
    NEXTERA_FLEX = "nextera_flex", "Nextera DNA Flex"
    SWIFT_ACCEL = "swift_accel", "Swift Accel-NGS"
    CUSTOM = "custom", "Custom"


class LibraryStatus(models.TextChoices):
    IN_PREP = "in_prep", "In Prep"
    QC_PASS = "qc_pass", "QC Pass"
    QC_FAIL = "qc_fail", "QC Fail"
    POOLED = "pooled", "Pooled"
    SEQUENCED = "sequenced", "Sequenced"


class Library(models.Model):
    """
    A sequencing library prepared from a Sample with an Index attached.
    Many libraries are pooled together before loading onto a flowcell.
    """
    library_id = models.CharField(max_length=100, unique=True)
    sample = models.ForeignKey(Sample, on_delete=models.PROTECT, related_name="libraries")
    index = models.ForeignKey(Index, on_delete=models.PROTECT, related_name="libraries",
                               null=True, blank=True)
    prep_kit = models.CharField(max_length=30, choices=LibraryPrepKit.choices, blank=True)
    status = models.CharField(max_length=20, choices=LibraryStatus.choices,
                               default=LibraryStatus.IN_PREP)
    concentration_nm = models.FloatField(null=True, blank=True,
                                          verbose_name="Concentration (nM)")
    avg_fragment_size_bp = models.IntegerField(null=True, blank=True,
                                                verbose_name="Avg. fragment size (bp)")
    prepared_by = models.CharField(max_length=100, blank=True)
    prepared_at = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "libraries"

    def __str__(self):
        return f"{self.library_id} ({self.sample.sample_id})"


# ── Pool ──────────────────────────────────────────────────────────────────────

class PoolStatus(models.TextChoices):
    ACTIVE = "active", "Active"
    LOADED = "loaded", "Loaded onto Flowcell"
    COMPLETE = "complete", "Complete"
    FAILED = "failed", "Failed"


class Pool(models.Model):
    """
    A pool of multiple libraries combined at equimolar ratios for a sequencing run.
    One pool maps to one flowcell lane (or the whole flowcell for patterned flow cells).
    """
    pool_id = models.CharField(max_length=100, unique=True)
    libraries = models.ManyToManyField(Library, related_name="pools", blank=True)
    status = models.CharField(max_length=20, choices=PoolStatus.choices,
                               default=PoolStatus.ACTIVE)
    concentration_pm = models.FloatField(null=True, blank=True,
                                          verbose_name="Concentration (pM)",
                                          help_text="Loading concentration for the sequencer")
    loading_volume_ul = models.FloatField(null=True, blank=True,
                                           verbose_name="Loading volume (µL)")
    created_by = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.pool_id

    def library_count(self):
        return self.libraries.count()


# ── Flowcell ──────────────────────────────────────────────────────────────────

class FlowcellType(models.TextChoices):
    SP = "sp", "SP (NovaSeq 6000)"
    S1 = "s1", "S1 (NovaSeq 6000)"
    S2 = "s2", "S2 (NovaSeq 6000)"
    S4 = "s4", "S4 (NovaSeq 6000)"
    NS_X_1_5B = "ns_x_1_5b", "1.5B (NovaSeq X)"
    NS_X_10B = "ns_x_10b", "10B (NovaSeq X)"


class Flowcell(models.Model):
    """Physical flowcell consumed by a sequencing run."""
    flowcell_id = models.CharField(max_length=100, unique=True)
    flowcell_type = models.CharField(max_length=20, choices=FlowcellType.choices)
    lot_number = models.CharField(max_length=100, blank=True)
    expiry_date = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["flowcell_id"]

    def __str__(self):
        return f"{self.flowcell_id} ({self.get_flowcell_type_display()})"


# ── Run ───────────────────────────────────────────────────────────────────────

class Run(models.Model):
    """
    A sequencing run on an instrument.
    Connects Pool → Flowcell → Instrument and produces FastqFiles downstream.
    """
    class RunStatus(models.TextChoices):
        QUEUED = "queued", "Queued"
        RUNNING = "running", "Running"
        COMPLETE = "complete", "Complete"
        FAILED = "failed", "Failed"
        ABORTED = "aborted", "Aborted"

    instrument = models.ForeignKey(Instrument, on_delete=models.CASCADE, related_name="runs")
    pool = models.ForeignKey(Pool, on_delete=models.PROTECT, related_name="runs",
                              null=True, blank=True)
    flowcell = models.ForeignKey(Flowcell, on_delete=models.PROTECT, related_name="runs",
                                  null=True, blank=True)
    run_id = models.CharField(max_length=100, unique=True)
    status = models.CharField(max_length=20, choices=RunStatus.choices,
                               default=RunStatus.QUEUED)
    read_length = models.CharField(max_length=30, blank=True,
                                    help_text="e.g. '2x150bp' or '1x75bp'")
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    operator = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Run {self.run_id} on {self.instrument.name}"


# ── FastqFile ─────────────────────────────────────────────────────────────────

class ReadType(models.TextChoices):
    R1 = "R1", "R1 (forward)"
    R2 = "R2", "R2 (reverse)"
    I1 = "I1", "I1 (index)"


class FastqFile(models.Model):
    """
    FASTQ output file produced after a sequencing run completes demultiplexing.
    Linked to both the Run and the specific Library (sample) it belongs to.
    """
    run = models.ForeignKey(Run, on_delete=models.CASCADE, related_name="fastq_files")
    library = models.ForeignKey(Library, on_delete=models.PROTECT, related_name="fastq_files",
                                 null=True, blank=True)
    file_path = models.CharField(max_length=500,
                                  help_text="Absolute path or S3 URI, e.g. s3://bucket/run/sample_R1.fastq.gz")
    read_type = models.CharField(max_length=5, choices=ReadType.choices)
    file_size_bytes = models.BigIntegerField(null=True, blank=True)
    read_count = models.BigIntegerField(null=True, blank=True)
    md5_checksum = models.CharField(max_length=32, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["run", "library", "read_type"]
        verbose_name = "FASTQ file"

    def __str__(self):
        lib = self.library.library_id if self.library else "unknown"
        return f"{lib} {self.read_type} — {self.file_path.split('/')[-1]}"

    def file_size_mb(self):
        if self.file_size_bytes:
            return round(self.file_size_bytes / 1_048_576, 1)
        return None


# ── Pipeline ──────────────────────────────────────────────────────────────────

class PipelineType(models.TextChoices):
    ALIGNMENT = "alignment", "Alignment (BWA/STAR)"
    VARIANT_CALLING = "variant_calling", "Variant Calling"
    RNA_SEQ = "rna_seq", "RNA-seq (DESeq2/EdgeR)"
    WGS = "wgs", "Whole Genome Sequencing"
    AMPLICON = "amplicon", "Amplicon / Panel"
    QC = "qc", "QC (FastQC/MultiQC)"
    CUSTOM = "custom", "Custom"


class Pipeline(models.Model):
    """
    A bioinformatics pipeline definition — the 'what to run' record.
    A PipelineHandoff links a specific Run to a Pipeline instance.
    """
    name = models.CharField(max_length=100)
    pipeline_type = models.CharField(max_length=20, choices=PipelineType.choices)
    version = models.CharField(max_length=30, blank=True)
    description = models.TextField(blank=True)
    config_path = models.CharField(max_length=500, blank=True,
                                    help_text="Path to pipeline config/params file")

    class Meta:
        ordering = ["name", "version"]

    def __str__(self):
        v = f" v{self.version}" if self.version else ""
        return f"{self.name}{v}"


# ── PipelineHandoff ───────────────────────────────────────────────────────────

class HandoffStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    SUBMITTED = "submitted", "Submitted"
    RUNNING = "running", "Running"
    COMPLETE = "complete", "Complete"
    FAILED = "failed", "Failed"


class PipelineHandoff(models.Model):
    """
    Records the handoff of sequencing output to a bioinformatics pipeline.
    The boundary between wet-lab LIMS and the dry-lab/analysis world.
    """
    run = models.ForeignKey(Run, on_delete=models.CASCADE, related_name="pipeline_handoffs")
    pipeline = models.ForeignKey(Pipeline, on_delete=models.PROTECT,
                                  related_name="handoffs")
    status = models.CharField(max_length=20, choices=HandoffStatus.choices,
                               default=HandoffStatus.PENDING)
    input_path = models.CharField(max_length=500, blank=True,
                                   help_text="Directory or manifest of FASTQ input files")
    output_path = models.CharField(max_length=500, blank=True,
                                    help_text="Directory where pipeline results are written")
    submitted_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    submitted_by = models.CharField(max_length=100, blank=True)
    job_id = models.CharField(max_length=100, blank=True,
                               help_text="HPC/Slurm/Nextflow job ID")
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "pipeline handoff"

    def __str__(self):
        return f"{self.run.run_id} → {self.pipeline}"
