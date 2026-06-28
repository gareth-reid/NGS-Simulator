"""
bridge.py — optional Django ORM adapter for the simulator.

This is demo/helper code. The simulator tasks call into this module
to persist state changes back to the LIMS database. You can swap this
out for any other persistence backend without touching the task logic.

Usage in a task:
    from ngs_simulator import bridge
    bridge.set_run_status(run_id, "running")
    bridge.write_fastq_files(run_id, files)
"""

from __future__ import annotations

import logging

log = logging.getLogger(__name__)


def set_run_status(run_id: str, status: str) -> None:
    """Persist a run status change to the LIMS database."""
    try:
        from lims.models import Run
        updated = Run.objects.filter(run_id=run_id).update(status=status)
        if not updated:
            log.warning("bridge.set_run_status: no Run found with run_id=%s", run_id)
    except Exception:
        log.exception("bridge.set_run_status failed for run_id=%s", run_id)


def write_fastq_files(run_id: str, files: list[dict]) -> None:
    """
    Persist demultiplexed FASTQ file records produced by a sequencing run.

    Each dict in `files` should contain:
        library_id, file_path, read_type, file_size_bytes, read_count, md5_checksum
    """
    # TODO: implement when simulate_novaseq_run has real demux output
    pass


def update_sample_concentration(sample_id: str, concentration_ng_ul: float) -> None:
    """Write a measured concentration back to a Sample record."""
    try:
        from lims.models import Sample
        Sample.objects.filter(sample_id=sample_id).update(
            concentration_ng_ul=concentration_ng_ul
        )
    except Exception:
        log.exception("bridge.update_sample_concentration failed for sample_id=%s", sample_id)


def update_library_concentration(library_id: str, concentration_nm: float) -> None:
    """Write a post-normalisation concentration back to a Library record."""
    try:
        from lims.models import Library
        Library.objects.filter(library_id=library_id).update(
            concentration_nm=concentration_nm
        )
    except Exception:
        log.exception("bridge.update_library_concentration failed for library_id=%s", library_id)


def create_pipeline_handoff(run_id: str, pipeline_name: str,
                             input_path: str, output_path: str,
                             submitted_by: str = "simulator") -> None:
    """Create a PipelineHandoff record when a run completes successfully."""
    # TODO: implement when pipeline triggering is wired up
    pass
