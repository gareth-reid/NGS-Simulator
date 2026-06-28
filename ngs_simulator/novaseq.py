"""
NovaSeq sequencer simulator task.

Represents one full sequencing run: clustering → sequencing → demultiplexing.
Instrument: Illumina NovaSeq 6000 / NovaSeq X
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, asdict

from celery import shared_task

from ngs_simulator import bridge

log = logging.getLogger(__name__)


@dataclass
class NovaSeqInput:
    run_id: str
    pool_id: str
    flowcell_id: str
    read_length: str               # e.g. "2x150bp"
    loading_concentration_pm: float
    operator: str = ""


@dataclass
class NovaSeqOutput:
    run_id: str
    status: str                    # "complete" | "failed"
    output_path: str               # S3/NFS path where FASTQs land after demux
    metrics: dict                  # see field list below
    fastq_files: list[dict]        # [{library_id, file_path, read_type, read_count}]
    error_message: str = ""

    # metrics keys:
    #   cluster_density        float  K/mm²
    #   clusters_passing_filter float  %
    #   q30_percent            float  % bases ≥ Q30
    #   yield_gb               float  total sequencing yield
    #   error_rate             float  % PhiX spike-in error rate


@shared_task(bind=True, name="ngs_simulator.novaseq.sequence_run")
def sequence_run(self, run_id: str, pool_id: str, flowcell_id: str,
                 read_length: str = "2x150bp",
                 loading_concentration_pm: float = 250.0,
                 operator: str = "") -> dict:
    """
    Simulate a full NovaSeq sequencing run.

    Real implementation steps:
        1. POST run sheet to NovaSeq Control Software (NCS) or DRAGEN API
        2. Upload SampleSheet.csv (v1 or v2 format)
        3. Poll RTA (Real Time Analysis) completion via instrument API or folder watch
        4. Run BCL Convert / bcl2fastq for demultiplexing
        5. Parse InterOp binaries (ErrorMetricsOut.bin, QMetricsOut.bin) for QC
        6. Collect per-sample FASTQ paths; write FastqFile rows via bridge
        7. Trigger downstream PipelineHandoff via bridge
    """
    log.info("NovaSeq | START run_id=%s pool=%s flowcell=%s", run_id, pool_id, flowcell_id)
    bridge.set_run_status(run_id, "running")

    try:
        # TODO: connect to NCS / DRAGEN API
        # TODO: build and POST SampleSheet from pool_id libraries
        # TODO: poll run status (RTA complete signal)
        # TODO: invoke BCL Convert demultiplexing
        # TODO: parse InterOp metrics
        # TODO: collect per-sample FASTQ paths
        # TODO: call bridge.write_fastq_files(run_id, fastq_list)
        # TODO: call bridge.create_pipeline_handoff(run_id, ...)

        output = NovaSeqOutput(
            run_id=run_id,
            status="complete",
            output_path=f"s3://lims-data/{run_id}/fastq/",
            metrics={
                "cluster_density": None,
                "clusters_passing_filter": None,
                "q30_percent": None,
                "yield_gb": None,
                "error_rate": None,
            },
            fastq_files=[],
        )
        bridge.set_run_status(run_id, "complete")
        log.info("NovaSeq | DONE run_id=%s", run_id)
        return asdict(output)

    except Exception as exc:
        bridge.set_run_status(run_id, "failed")
        log.exception("NovaSeq | FAILED run_id=%s: %s", run_id, exc)
        raise self.retry(exc=exc, countdown=60, max_retries=2)
