"""
ngs_simulator — core simulation engine.

Each module is a self-contained Celery task for one instrument type.
No Django imports here; ORM interaction lives in bridge.py (optional demo layer).

Task names:
    ngs_simulator.novaseq.sequence_run
    ngs_simulator.pcr.run_protocol
    ngs_simulator.hamilton.run_protocol
    ngs_simulator.plate_reader.read_plate
"""
