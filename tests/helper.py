"""Shared helpers for the devkit test suite."""

import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run_devkit(*args, cwd=None, stdin=None, env=None, timeout=30):
    """Run `python -m devkit ...` and return a CompletedProcess."""
    cmd = [sys.executable, "-m", "devkit", *args]
    merged_env = os.environ.copy()
    if env:
        merged_env.update(env)
    return subprocess.run(
        cmd,
        cwd=cwd or ROOT,
        input=stdin,
        capture_output=True,
        text=True,
        env=merged_env,
        timeout=timeout,
    )
