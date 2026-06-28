from django.db import models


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
    instrument_type = models.CharField(
        max_length=20, choices=InstrumentType.choices
    )
    serial_number = models.CharField(max_length=100, unique=True)
    model = models.CharField(max_length=100, blank=True)
    manufacturer = models.CharField(max_length=100, blank=True)
    location = models.CharField(
        max_length=200,
        blank=True,
        help_text="Physical location, e.g. 'Lab 3, Bay 2'",
    )
    status = models.CharField(
        max_length=20,
        choices=InstrumentStatus.choices,
        default=InstrumentStatus.AVAILABLE,
    )
    last_serviced = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.get_instrument_type_display()})"


class Run(models.Model):
    """
    A single execution/run on an instrument.
    Intentionally lightweight — the key FK relationship to Instrument.
    """

    class RunStatus(models.TextChoices):
        QUEUED = "queued", "Queued"
        RUNNING = "running", "Running"
        COMPLETE = "complete", "Complete"
        FAILED = "failed", "Failed"
        ABORTED = "aborted", "Aborted"

    instrument = models.ForeignKey(
        Instrument, on_delete=models.CASCADE, related_name="runs"
    )
    run_id = models.CharField(max_length=100, unique=True)
    status = models.CharField(
        max_length=20, choices=RunStatus.choices, default=RunStatus.QUEUED
    )
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    operator = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Run {self.run_id} on {self.instrument.name}"
