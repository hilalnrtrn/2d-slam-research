# Getting started / İlk çalıştırma

Use Python 3.13 from the repository root. Windows Python 3.13.3 was available locally. Do not overwrite an existing environment; choose a different directory if needed.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -c constraints-reference.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -B demo.py
```

Linux/macOS equivalent (not locally tested):

```bash
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt -c constraints-reference.txt
.venv/bin/python -m pip check
.venv/bin/python -B demo.py
```

The default is headless and uses Matplotlib Agg; no display is needed. Files: demo_output/trajectory.png and demo_output/demo.json. Re-running overwrites these demonstration outputs only. Seed 101, particle seed 201, 50 particles, 116 steps at 0.1 s. The PF seed offset here is independent of the later gate-training protocol. Motion relative std 0.08, proposal std 0.02, range std 0.05 m, bearing std 0.03 rad, ESS threshold 0.5. No accepted results are changed and no complete suite is started.

For a desktop window: `python -B demo.py --show`. GUI rendering depends on an installed interactive backend. Use `--output PATH` for an alternate output directory and `--seed INTEGER` for a different demonstration. A changed seed is not a new accepted study.

Quick checks:

```text
python -B .github/scripts/check_repository.py
python -B -m experiments.stage_6_validation
python -B -m experiments.stage_11_validation
python -B -m experiments.stage_12_validation
```

Troubleshooting: run commands from the repository root for imports; use the environment's Python explicitly for missing packages; omit --show on servers; choose a writable --output directory if saving fails. main.py is the historical scaffold, not the recommended demo. No GitHub URL is assumed because origin was absent in the supplied folder.

[Full experimental reproduction](REPRODUCIBILITY.md) requires original per-run histories for checkpoint resume. [Results](RESULTS.md) can be inspected without running experiments. [Validation evidence](PUBLICATION_VALIDATION.md).
