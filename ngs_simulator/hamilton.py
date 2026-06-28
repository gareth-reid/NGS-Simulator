"""
Hamilton liquid handler simulator task.

Instruments: Hamilton STAR Line, Vantage
Use cases: library normalisation, pooling, cherry-picking, reagent distribution.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field, asdict

from celery import shared_task

from ngs_simulator import bridge

log = logging.getLogger(__name__)


@dataclass
class Labware:
    barcode: str
    labware_type: str          # e.g. "96_DeepWell", "NUNC_96_Flat", "Hamilton_tips_50ul"
    deck_position: int         # slot number on the Hamilton deck


@dataclass
class HamiltonInput:
    run_id: str
    protocol_name: str         # method file name, e.g. "LibNorm_KAPA_v3.med"
    source_labware: list[Labware]
    dest_labware: list[Labware]
    transfer_volumes_ul: list[float]
    operator: str = ""
    # Optional: pass per-well target concentrations for normalisation
    target_concentration_nm: float | None = None


@dataclass
class TransferEvent:
    step: int
    source_well: str
    dest_well: str
    volume_ul: float
    status: str                # "ok" | "lld_error" | "tip_error" | "clot_detected"
    lld_height_mm: float | None = None


@dataclass
class HamiltonOutput:
    run_id: str
    status: str
    protocol_name: str
    steps_completed: int
    steps_total: int
    transfer_log: list[dict]   # list[TransferEvent] serialised
    liquid_level_errors: list[str]    # well addresses with LLD failures
    tip_errors: list[str]             # tip pickup failures by channel
    output_labware: list[dict]        # [{barcode, well_volumes: {well: float}}]
    error_message: str = ""


@shared_task(bind=True, name="ngs_simulator.hamilton.run_protocol")
def run_protocol(self, run_id: str, protocol_name: str,
                 source_labware: list[dict], dest_labware: list[dict],
                 transfer_volumes_ul: list[float],
                 operator: str = "",
                 target_concentration_nm: float | None = None) -> dict:
    """
    Simulate a Hamilton STAR liquid handling protocol.

    Real implementation steps:
        1. Connect to Venus / Hamilton Run Controller via TCP socket or COM port
        2. Parse / substitute parameters into method file (.med)
        3. Verify deck layout matches expected labware (barcode scan)
        4. Execute method; stream step completion events (HSL callback / log tail)
        5. Capture per-step LLD readings, tip pickup status
        6. On completion, read output well volumes from deck state
        7. Update Library.concentration_nm via bridge for normalisation protocols
    """
    log.info("Hamilton | START run_id=%s protocol=%s", run_id, protocol_name)
    bridge.set_run_status(run_id, "running")

    try:
        # TODO: open Venus driver / Hamilton Run Controller connection
        # TODO: validate deck configuration (labware types match method expectations)
        # TODO: inject transfer_volumes_ul into method parameter file
        # TODO: start method execution
        # TODO: stream step events; call self.update_state() for Celery progress
        # TODO: collect LLD errors (too low / too high liquid level)
        # TODO: collect tip errors (tip pickup failure by channel)
        # TODO: read final well volumes from deck state readback
        # TODO: if normalisation protocol, call bridge.update_library_concentration()

        output = HamiltonOutput(
            run_id=run_id,
            status="complete",
            protocol_name=protocol_name,
            steps_completed=0,
            steps_total=len(transfer_volumes_ul),
            transfer_log=[],
            liquid_level_errors=[],
            tip_errors=[],
            output_labware=[],
        )
        bridge.set_run_status(run_id, "complete")
        log.info("Hamilton | DONE run_id=%s", run_id)
        return asdict(output)

    except Exception as exc:
        bridge.set_run_status(run_id, "failed")
        log.exception("Hamilton | FAILED run_id=%s: %s", run_id, exc)
        raise self.retry(exc=exc, countdown=30, max_retries=2)
