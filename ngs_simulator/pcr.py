"""
PCR thermocycler simulator task.

Instruments: Thermo Fisher QuantStudio 7 Pro, Bio-Rad CFX96 Touch
Use cases: library amplification QC, qPCR quantification, endpoint PCR.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field, asdict

from celery import shared_task

from ngs_simulator import bridge

log = logging.getLogger(__name__)


@dataclass
class PCRInput:
    run_id: str
    protocol_name: str         # e.g. "KAPA_LIB_AMPLIFICATION", "QUANT_QPCR_V2"
    cycles: int
    annealing_temp_c: float
    sample_ids: list[str]      # wells to process


@dataclass
class WellResult:
    sample_id: str
    well: str                  # e.g. "A01"
    ct_value: float | None     # None = undetermined / no amplification
    amplitude: float | None    # RFU end-point amplitude
    status: str                # "pass" | "fail" | "undetermined"
    flags: list[str] = field(default_factory=list)
    # flag values: "no_amplification", "high_ct", "low_amplitude", "outlier"


@dataclass
class PCROutput:
    run_id: str
    status: str
    protocol_name: str
    cycles_completed: int
    results: list[dict]        # list[WellResult] serialised
    pass_rate: float | None    # % wells passing QC threshold
    error_message: str = ""


@shared_task(bind=True, name="ngs_simulator.pcr.run_protocol")
def run_protocol(self, run_id: str, protocol_name: str, cycles: int,
                 annealing_temp_c: float, sample_ids: list[str]) -> dict:
    """
    Simulate a PCR run and return per-well Ct values / amplification results.

    Real implementation steps:
        1. Connect to QuantStudio Design & Analysis API or Bio-Rad CFX Maestro SDK
        2. Build plate layout from sample_ids; upload protocol file (.edt / .pcrd)
        3. Start run; poll status until complete
        4. Download results file and parse Ct values, amplification curves
        5. Apply QC thresholds (Ct cutoff, amplitude minimum)
        6. Flag failed wells; update Library.status via bridge if this is a lib QC step
    """
    log.info("PCR | START run_id=%s protocol=%s cycles=%d", run_id, protocol_name, cycles)
    bridge.set_run_status(run_id, "running")

    try:
        # TODO: open instrument connection (QuantStudio SDK / CFX COM API)
        # TODO: upload plate layout and protocol
        # TODO: start run; poll completion status
        # TODO: download and parse results (*.eds / *.pcrd)
        # TODO: apply Ct threshold; classify wells as pass/fail/undetermined
        # TODO: update Library QC status via bridge if relevant

        results = [
            asdict(WellResult(
                sample_id=sid,
                well=None,
                ct_value=None,
                amplitude=None,
                status="pending",
            ))
            for sid in sample_ids
        ]

        output = PCROutput(
            run_id=run_id,
            status="complete",
            protocol_name=protocol_name,
            cycles_completed=cycles,
            results=results,
            pass_rate=None,
        )
        bridge.set_run_status(run_id, "complete")
        log.info("PCR | DONE run_id=%s", run_id)
        return asdict(output)

    except Exception as exc:
        bridge.set_run_status(run_id, "failed")
        log.exception("PCR | FAILED run_id=%s: %s", run_id, exc)
        raise self.retry(exc=exc, countdown=30, max_retries=3)
