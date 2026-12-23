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
        "scaffold.py", "--nombre", "x", "--fullstack", "java-web", "--backend", "java",
        "--metodologia", "sdd",
    )
    assert r.returncode != 0
    assert "--fullstack no se combina" in r.stderr


def test_carpeta_no_vacia_sin_force_falla(run, tmp_path: Path):
    (tmp_path / "ocupada").mkdir()
    (tmp_path / "ocupada" / "algo.txt").write_text("x", encoding="utf-8")
    r = run("scaffold.py", "--nombre", "ocupada", "--backend", "java", "--metodologia", "sdd")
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


# --- S1: --force no destruye el trabajo del usuario --------------------------


@pytest.fixture
def proyecto_sdd(run, tmp_path: Path) -> Path:
    r = run("scaffold.py", "--nombre", "p", "--backend", "java", "--metodologia", "sdd")
    assert r.returncode == 0, r.stderr
    return tmp_path / "p"


def test_force_conserva_archivos_editados(run, proyecto_sdd: Path):
    docs = proyecto_sdd / "Documentacion"
    editados = [
        docs / "specs" / "constitucion.md",
        docs / "specs" / "README.md",
        docs / "specs" / "_plantillas" / "spec.md",
        docs / "backend" / "estructura-java.md",
    ]
    for f in editados:
        f.write_text("EDITADO POR EL USUARIO\n", encoding="utf-8")

    r = run("scaffold.py", "--nombre", "p", "--backend", "java", "--metodologia", "ambas", "--force")
    assert r.returncode == 0, r.stderr
    for f in editados:
        assert f.read_text(encoding="utf-8") == "EDITADO POR EL USUARIO\n", f
    assert (docs / "odd" / "README.md").is_file()


def test_force_fusiona_indice_sin_perder_features(run, proyecto_sdd: Path):
    run("nueva_spec.py", "--nombre", "login", "--ruta", str(proyecto_sdd))
    indice = proyecto_sdd / "Documentacion" / "README.md"
    indice.write_text(indice.read_text(encoding="utf-8") + "\nNota del usuario.\n", encoding="utf-8")

    r = run("scaffold.py", "--nombre", "p", "--backend", "java", "--metodologia", "ambas", "--force")
    assert r.returncode == 0, r.stderr
    texto = indice.read_text(encoding="utf-8")
    assert "- [001 login](specs/001-login/spec.md)" in texto
    assert "Nota del usuario." in texto
    assert "[Tareas (ODD)](odd/README.md)" in texto
    assert texto.count("[Specs (SDD)]") == 1
    # La entrada nueva queda en el bloque inicial, antes de las secciones.
    assert texto.index("[Tareas (ODD)]") < texto.index("## Features (SDD)")


# --- S2: --nombre no puede escapar de --ruta ---------------------------------


@pytest.mark.parametrize("nombre", ["../fuera", "..\\fuera", "a/b", "a\\b", "C:fuera", "..", ".", "...", "app.", "app ", "  "])
def test_nombre_con_ruta_se_rechaza(run, tmp_path: Path, nombre: str):
    destino = tmp_path / "dentro"
    destino.mkdir()
    r = run("scaffold.py", "--nombre", nombre, "--frontend", "react", "--ruta", str(destino), "--force")
    assert r.returncode != 0
    assert "--nombre" in r.stderr
    assert list(destino.iterdir()) == []
    assert sorted(p.name for p in tmp_path.iterdir()) == ["dentro"]


def test_nombre_con_espacios_y_acentos_se_acepta(run, tmp_path: Path):
    r = run("scaffold.py", "--nombre", "Mi App Ñandú", "--frontend", "vue", "--metodologia", "ninguna")
    assert r.returncode == 0, r.stderr
    assert (tmp_path / "Mi App Ñandú" / "Documentacion").is_dir()


# --- 0.6.0 S1: la metodología la elige siempre el usuario ---------------------


def test_sin_metodologia_falla_sin_crear_nada(run, tmp_path: Path):
    r = run("scaffold.py", "--nombre", "p", "--backend", "java")
    assert r.returncode != 0
    assert "--metodologia" in r.stderr
    assert not (tmp_path / "p").exists()


def test_sin_sdd_obsoleto_sigue_equivaliendo_a_ninguna(run, tmp_path: Path):
    r = run("scaffold.py", "--nombre", "p", "--backend", "java", "--sin-sdd")
    assert r.returncode == 0, r.stderr
    docs = tmp_path / "p" / "Documentacion"
    assert not (docs / "specs").exists() and not (docs / "odd").exists()


# --- 0.6.0 S3: nombres con acentos y ñ se transliteran -----------------------


def test_paquete_java_translitera_acentos(run, tmp_path: Path):
    r = run("scaffold.py", "--nombre", "Mi App Ñandú", "--backend", "java", "--metodologia", "ninguna")
    assert r.returncode == 0, r.stderr
    assert (tmp_path / "Mi App Ñandú" / "src" / "main" / "java" / "com" / "empresa" / "miappnandu").is_dir()


def test_proyecto_dotnet_translitera_acentos(run, tmp_path: Path):
    r = run("scaffold.py", "--nombre", "gestión-año", "--fullstack", "dotnet-web", "--metodologia", "ninguna")
    assert r.returncode == 0, r.stderr
    assert (tmp_path / "gestión-año" / "src" / "GestionAno.Web").is_dir()


def test_nombre_sin_letras_latinas_se_rechaza(run, tmp_path: Path):
    r = run("scaffold.py", "--nombre", "日本", "--backend", "java", "--metodologia", "ninguna")
    assert r.returncode != 0
    assert "--nombre" in r.stderr
    assert list(tmp_path.iterdir()) == []


# --- 0.6.0 S5: nits de la review de 0.5.1 -------------------------------------


@pytest.mark.parametrize("nombre", ["CON", "nul", "Com1", "LPT9", "aux.txt", "a<b", "a>b", 'a"b', "a|b", "a?b", "a*b"])
def test_nombre_reservado_o_invalido_en_windows_se_rechaza(run, tmp_path: Path, nombre: str):
    r = run("scaffold.py", "--nombre", nombre, "--backend", "java", "--metodologia", "ninguna")
    assert r.returncode != 0
    assert "--nombre" in r.stderr
    assert list(tmp_path.iterdir()) == []


def test_force_no_duplica_entradas_del_indice_con_espacios(run, tmp_path: Path):
    run("scaffold.py", "--nombre", "p", "--backend", "java", "--metodologia", "sdd")
    indice = tmp_path / "p" / "Documentacion" / "README.md"
    texto = indice.read_text(encoding="utf-8").replace(
        "- [Backend (java)](backend/estructura-java.md)", "- [Backend (java)](backend/estructura-java.md)   "
    )
    indice.write_text(texto, encoding="utf-8")
    r = run("scaffold.py", "--nombre", "p", "--backend", "java", "--metodologia", "sdd", "--force")
    assert r.returncode == 0, r.stderr
    assert indice.read_text(encoding="utf-8").count("[Backend (java)]") == 1
