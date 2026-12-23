"""Utilidades comunes: ejecutan los scripts de la skill como CLI, igual que un agente."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = (
    Path(__file__).resolve().parent.parent / "skills" / "project-scaffold" / "scripts"
)


def run_script(script: str, *args: str, cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / script), *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        # Los scripts escriben en la codificación de la consola (cp1252 en Windows).
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
    )


@pytest.fixture
def run(tmp_path: Path):
    """run("scaffold.py", "--nombre", "x", ...) dentro de tmp_path."""
    return lambda script, *args: run_script(script, *args, cwd=tmp_path)
