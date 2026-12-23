"""Tests de install.py, siempre con --scope project dentro de tmp_path (nunca toca ~)."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from conftest import SCRIPTS

INSTALL = SCRIPTS.parent.parent.parent / "install.py"


def instalar(tmp_path: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(INSTALL), "--scope", "project", *args],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
    )


def archivos(base: Path) -> list[str]:
    return sorted(p.relative_to(base).as_posix() for p in base.rglob("*"))


def test_instala_skill_y_comandos(tmp_path: Path):
    r = instalar(tmp_path, "--tool", "claude")
    assert r.returncode == 0, r.stderr
    assert (
        tmp_path / ".claude" / "skills" / "project-scaffold" / "scripts" / "_comun.py"
    ).is_file()
    assert (tmp_path / ".claude" / "commands" / "odd-tarea.md").is_file()


def test_dry_run_no_escribe_nada(tmp_path: Path):
    r = instalar(tmp_path, "--dry-run")
    assert r.returncode == 0, r.stderr
    assert archivos(tmp_path) == []
    assert "simulación" in r.stdout.lower()
    assert ".opencode" in r.stdout and ".claude" in r.stdout


def test_reinstalar_avisa_que_reemplaza(tmp_path: Path):
    instalar(tmp_path, "--tool", "claude")
    editado = tmp_path / ".claude" / "skills" / "project-scaffold" / "SKILL.md"
    editado.write_text("personalizado", encoding="utf-8")
    r = instalar(tmp_path, "--tool", "claude")
    assert r.returncode == 0, r.stderr
    assert "reemplaza" in r.stdout.lower()
    assert editado.read_text(encoding="utf-8") != "personalizado"


def test_reinstalar_en_dry_run_conserva_la_instalacion(tmp_path: Path):
    instalar(tmp_path, "--tool", "claude")
    editado = tmp_path / ".claude" / "skills" / "project-scaffold" / "SKILL.md"
    editado.write_text("personalizado", encoding="utf-8")
    antes = archivos(tmp_path)
    r = instalar(tmp_path, "--tool", "claude", "--dry-run")
    assert r.returncode == 0, r.stderr
    assert "reemplaza" in r.stdout.lower()
    assert archivos(tmp_path) == antes
    assert editado.read_text(encoding="utf-8") == "personalizado"


def test_desinstalar_en_dry_run_no_borra(tmp_path: Path):
    instalar(tmp_path, "--tool", "claude")
    antes = archivos(tmp_path)
    r = instalar(tmp_path, "--tool", "claude", "--uninstall", "--dry-run")
    assert r.returncode == 0, r.stderr
    assert archivos(tmp_path) == antes
    assert "eliminar" in r.stdout.lower()
