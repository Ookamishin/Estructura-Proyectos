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


# --- 0.6.0 S2: no crear duplicados por error ----------------------------------


def test_nueva_spec_repetida_falla_sin_crear_nada(run, proyecto: Path):
    run("nueva_spec.py", "--nombre", "login", "--ruta", str(proyecto))
    r = run("nueva_spec.py", "--nombre", "Login", "--ruta", str(proyecto))
    assert r.returncode != 0
    assert "001-login" in r.stderr and "--force" in r.stderr
    specs = proyecto / "Documentacion" / "specs"
    assert sorted(d.name for d in specs.glob("[0-9][0-9][0-9]-*")) == ["001-login"]


def test_nueva_tarea_con_nombre_de_spec_existente_falla(run, proyecto: Path):
    run("nueva_spec.py", "--nombre", "migrar sesiones", "--ruta", str(proyecto))
    r = run("nueva_tarea.py", "--nombre", "migrar sesiones", "--ruta", str(proyecto))
    assert r.returncode != 0
    assert "001-migrar-sesiones" in r.stderr
    assert list((proyecto / "Documentacion" / "odd" / "tasks").glob("*.md")) == []


@pytest.mark.parametrize("script", ["nueva_spec.py", "nueva_tarea.py"])
def test_force_permite_repetir_nombre(run, proyecto: Path, script: str):
    assert run(script, "--nombre", "x", "--ruta", str(proyecto)).returncode == 0
    r = run(script, "--nombre", "x", "--ruta", str(proyecto), "--force")
    assert r.returncode == 0, r.stderr
    assert "002-x" in r.stdout


def test_duplicado_no_crea_carpetas_vacias(run, tmp_path: Path):
    """Proyecto solo ODD: una spec con el nombre de una tarea falla sin crear specs/."""
    run("scaffold.py", "--nombre", "q", "--backend", "node", "--metodologia", "odd")
    proyecto = tmp_path / "q"
    run("nueva_tarea.py", "--nombre", "x", "--ruta", str(proyecto))
    r = run("nueva_spec.py", "--nombre", "x", "--ruta", str(proyecto))
    assert r.returncode != 0
    assert not (proyecto / "Documentacion" / "specs").exists()


# --- 0.7.0 S4: specs en borrador sin --fase dan avisos, no errores ------------


def test_validar_sin_fase_borrador_solo_avisa(run, proyecto: Path):
    run("nueva_spec.py", "--nombre", "login", "--ruta", str(proyecto))
    r = run("validar_spec.py", str(proyecto))
    assert r.returncode == 0, r.stdout
    assert "[ERROR]" not in r.stdout
    assert "[AVISO] (borrador) spec.md: H2 sin criterio" in r.stdout
    assert "Resultado: 0 errores" in r.stdout


def test_validar_con_fase_spec_borrador_sigue_fallando(run, proyecto: Path):
    run("nueva_spec.py", "--nombre", "login", "--ruta", str(proyecto))
    r = run("validar_spec.py", str(proyecto), "--fase", "spec")
    assert r.returncode == 1
    assert "[ERROR] spec.md: H2 sin criterio" in r.stdout
