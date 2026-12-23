"""Tests de nueva_spec.py, nueva_tarea.py y validar_spec.py."""

from __future__ import annotations

from pathlib import Path

import pytest


@pytest.fixture
def proyecto(run, tmp_path: Path) -> Path:
    r = run(
        "scaffold.py", "--nombre", "p", "--backend", "python", "--metodologia", "ambas"
    )
    assert r.returncode == 0, r.stderr
    return tmp_path / "p"


def test_nueva_spec_crea_feature_y_actualiza_indice(run, proyecto: Path):
    r = run(
        "nueva_spec.py",
        "--nombre",
        "Login de usuarios",
        "--ruta",
        str(proyecto),
        "--autor",
        "Ana",
    )
    assert r.returncode == 0, r.stderr
    feature = proyecto / "Documentacion" / "specs" / "001-login-de-usuarios"
    assert {f.name for f in feature.iterdir()} == {"spec.md", "plan.md", "tareas.md"}
    assert "Autor: Ana" in (feature / "spec.md").read_text(encoding="utf-8")
    indice = (proyecto / "Documentacion" / "README.md").read_text(encoding="utf-8")
    assert "- [001 Login de usuarios](specs/001-login-de-usuarios/spec.md)" in indice


def test_numeracion_compartida_entre_specs_y_tareas(run, proyecto: Path):
    run("nueva_spec.py", "--nombre", "uno", "--ruta", str(proyecto))
    r = run("nueva_tarea.py", "--nombre", "dos", "--ruta", str(proyecto))
    assert r.returncode == 0, r.stderr
    run("nueva_spec.py", "--nombre", "tres", "--ruta", str(proyecto))
    docs = proyecto / "Documentacion"
    assert (docs / "odd" / "tasks" / "002-dos.md").is_file()
    assert (docs / "specs" / "003-tres").is_dir()


def test_scripts_fallan_sin_documentacion(run, tmp_path: Path):
    for script in ("nueva_spec.py", "nueva_tarea.py"):
        r = run(script, "--nombre", "x", "--ruta", str(tmp_path))
        assert r.returncode != 0
        assert not (tmp_path / "Documentacion").exists()


def test_validar_spec_plantilla_sin_completar_falla(run, proyecto: Path):
    run("nueva_spec.py", "--nombre", "login", "--ruta", str(proyecto))
    r = run("validar_spec.py", str(proyecto), "--fase", "plan")
    assert r.returncode == 1
    assert "debe estar 'Aprobada'" in r.stdout
