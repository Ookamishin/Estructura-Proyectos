"""Tests de scaffold.py: estructura, metodologías y opciones."""

from __future__ import annotations

from pathlib import Path

import pytest


def test_backend_crea_estructura_documentacion_y_sdd(run, tmp_path: Path):
    r = run(
        "scaffold.py", "--nombre", "mi-api", "--backend", "java", "--metodologia", "sdd"
    )
    assert r.returncode == 0, r.stderr
    docs = tmp_path / "mi-api" / "Documentacion"
    assert (tmp_path / "mi-api" / "src" / "main" / "java").is_dir()
    assert (docs / "backend" / "estructura-java.md").is_file()
    assert (docs / "specs" / "constitucion.md").is_file()
    assert not (docs / "odd").exists()
    assert "[Specs (SDD)]" in (docs / "README.md").read_text(encoding="utf-8")


def test_ambos_separa_backend_y_frontend(run, tmp_path: Path):
    r = run(
        "scaffold.py",
        "--nombre",
        "app",
        "--backend",
        "node",
        "--frontend",
        "react",
        "--metodologia",
        "ninguna",
    )
    assert r.returncode == 0, r.stderr
    root = tmp_path / "app"
    assert (root / "backend").is_dir() and (root / "frontend").is_dir()
    assert not (root / "Documentacion" / "specs").exists()


def test_fullstack_deja_propuesta_en_documentacion(run, tmp_path: Path):
    r = run(
        "scaffold.py",
        "--nombre",
        "web",
        "--fullstack",
        "python-web",
        "--metodologia",
        "odd",
    )
    assert r.returncode == 0, r.stderr
    docs = tmp_path / "web" / "Documentacion"
    assert (docs / "estructura-python-web.md").is_file()
    assert (docs / "backend").is_dir() and (docs / "frontend").is_dir()
    assert (docs / "odd" / "_plantillas" / "tarea.md").is_file()


def test_fullstack_no_se_combina_con_backend(run):
    r = run(
        "scaffold.py", "--nombre", "x", "--fullstack", "java-web", "--backend", "java"
    )
    assert r.returncode != 0


def test_carpeta_no_vacia_sin_force_falla(run, tmp_path: Path):
    (tmp_path / "ocupada").mkdir()
    (tmp_path / "ocupada" / "algo.txt").write_text("x", encoding="utf-8")
    r = run("scaffold.py", "--nombre", "ocupada", "--backend", "java")
    assert r.returncode != 0
    assert "--force" in r.stdout + r.stderr


@pytest.mark.parametrize("stack", ["java", "python", "node", "dotnet"])
def test_cada_backend_tiene_estructura_y_propuesta(run, tmp_path: Path, stack: str):
    r = run(
        "scaffold.py", "--nombre", "p", "--backend", stack, "--metodologia", "ninguna"
    )
    assert r.returncode == 0, r.stderr
    assert (
        tmp_path / "p" / "Documentacion" / "backend" / f"estructura-{stack}.md"
    ).is_file()
