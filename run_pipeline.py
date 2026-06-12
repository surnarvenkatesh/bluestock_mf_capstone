#!/usr/bin/env python3
"""Master runner for the Bluestock MF Capstone pipeline.

Runs the ETL, metrics computation, and recommender scripts in sequence.
Exits on the first failure and prints status messages for each stage.
"""
import subprocess
import sys
import os

SCRIPTS = [
    'scripts/etl_pipeline.py',
    'scripts/compute_metrics.py',
    'scripts/recommender.py',
]


def run_script(path: str) -> None:
    """Run a Python script and exit on non-zero return code.

    Parameters:
        path: Relative path to the script to execute.
    """
    print(f"Starting: {path}")
    if not os.path.exists(path):
        print(f"Skipping missing script: {path}")
        return
    result = subprocess.run([sys.executable, path])
    if result.returncode != 0:
        print(f"ERROR: Script failed: {path} (code {result.returncode})")
        sys.exit(result.returncode)
    print(f"Completed: {path}\n")


def main() -> None:
    for s in SCRIPTS:
        run_script(s)
    print("Pipeline Execution Successful")


if __name__ == '__main__':
    main()
