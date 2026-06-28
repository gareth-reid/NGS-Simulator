"""
Plate reader simulator task.

Instruments: Molecular Devices SpectraMax M5, BioTek Synergy (Gen5)
Use cases: DNA/RNA quantification (PicoGreen, OD260), protein assays (BCA, Bradford),
           cell viability (MTT), absorbance QC.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field, asdict

from celery import shared_task

from ngs_simulator import bridge

log = logging.getLogger(__name__)


@dataclass
class PlateReaderInput:
    run_id: str
    plate_barcode: str
    assay_type: str            # "PicoGreen" | "OD260_280" | "BCA" | "Bradford" | "MTT"
    wavelengths_nm: list[int]  # e.g. [260, 280] for OD; [485, 535] for fluorescence
    plate_format: int = 96     # 96 or 384
    # Optional: provide a standard curve if not baked into the assay protocol
    standard_curve: list[dict] | None = None  # [{concentration, raw_value}]


@dataclass
class WellReading:
    well: str                  # e.g. "A01"
    sample_id: str | None      # None for standards / blanks
    raw_values: dict           # {wavelength: absorbance/rfu}
    concentration_ng_ul: float | None
    status: str                # "pass" | "fail" | "saturated" | "blank" | "standard"
    flags: list[str] = field(default_factory=list)
    # flag values: "below_lod", "above_uod", "saturated", "cv_fail", "outlier"


@dataclass
class PlateReaderOutput:
    run_id: str
    status: str
    plate_barcode: str
    assay_type: str
    readings: list[dict]       # list[WellReading] serialised
    plate_map: dict            # {well: concentration_ng_ul} quick lookup
    r_squared: float | None    # standard curve R²
    pass_rate: float | None    # % sample wells passing QC
    error_message: str = ""


@shared_task(bind=True, name="ngs_simulator.plate_reader.read_plate")
def read_plate(self, run_id: str, plate_barcode: str, assay_type: str,
               wavelengths_nm: list[int], plate_format: int = 96,
               standard_curve: list[dict] | None = None) -> dict:
    """
    Simulate a plate reader measurement run and return per-well concentrations.

    Real implementation steps:
        1. Connect to SpectraMax SoftMax Pro SDK (COM / REST) or BioTek Gen5 API
        2. Load assay protocol file (.spr / .prt) for assay_type
        3. Set wavelengths and integration time
        4. Trigger plate read (single wavelength, dual, or fluorescence scan)
        5. Parse raw absorbance / RFU values per well
        6. Fit standard curve (4PL or linear regression); compute R²
        7. Convert raw → concentration for each sample well
        8. Flag wells: below LoD, above UoD, CV fail (if duplicates), saturated
        9. Update Sample.concentration_ng_ul via bridge for quantification assays
    """
    log.info("PlateReader | START run_id=%s plate=%s assay=%s",
             run_id, plate_barcode, assay_type)
    bridge.set_run_status(run_id, "running")

    try:
        # TODO: connect to SpectraMax SoftMax Pro SDK / BioTek Gen5 COM API
        # TODO: load assay protocol for assay_type
        # TODO: trigger plate read for each wavelength in wavelengths_nm
        # TODO: parse raw absorbance / RFU matrix (96 or 384 wells)
        # TODO: fit standard curve; validate R² ≥ 0.99
        # TODO: compute concentration per sample well
        # TODO: apply QC flags (below_lod, above_uod, saturated, cv_fail)
        # TODO: call bridge.update_sample_concentration() for QC-pass wells

        output = PlateReaderOutput(
            run_id=run_id,
            status="complete",
            plate_barcode=plate_barcode,
            assay_type=assay_type,
            readings=[],
            plate_map={},
            r_squared=None,
            pass_rate=None,
        )
        bridge.set_run_status(run_id, "complete")
        log.info("PlateReader | DONE run_id=%s", run_id)
        return asdict(output)

    except Exception as exc:
        bridge.set_run_status(run_id, "failed")
        log.exception("PlateReader | FAILED run_id=%s: %s", run_id, exc)
        raise self.retry(exc=exc, countdown=30, max_retries=3)
