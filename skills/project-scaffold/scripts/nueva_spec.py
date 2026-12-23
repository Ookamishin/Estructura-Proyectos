#!/usr/bin/env python3
"""Crea la carpeta de una feature SDD (Documentacion/specs/NNN-nombre) con spec, plan y tareas.

Multiplataforma (Windows, Linux, macOS); solo usa la biblioteca estándar.
Ejemplo: python3 nueva_spec.py --nombre "login de usuarios" --ruta ~/proyectos/mi-api --autor "Ana"
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

from _comun import SKILL_ROOT, existente, fill_template, next_number, slugify

TEMPLATES = ("spec.md", "plan.md", "tareas.md")
INDEX_HEADING = "## Features (SDD)"


def template_dir(specs: Path) -> Path:
    """Prefiere las plantillas del proyecto (pueden estar personalizadas) sobre las de la skill."""
    propias = specs / "_plantillas"
    if all((propias / t).exists() for t in TEMPLATES):
        return propias
    return SKILL_ROOT / "templates" / "sdd"


def update_index(docs_root: Path, carpeta: str, numero: str, nombre: str) -> None:
    index = docs_root / "README.md"
    lineas = index.read_text(encoding="utf-8").rstrip("\n").splitlines() if index.exists() else []
    if INDEX_HEADING not in lineas:
        lineas += ["", INDEX_HEADING, ""]
    lineas.append(f"- [{numero} {nombre}](specs/{carpeta}/spec.md)")
    index.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--nombre", required=True, help="nombre de la feature (p. ej. \"login de usuarios\")")
    p.add_argument("--ruta", default=".", help="raíz del proyecto (por defecto, el directorio actual)")
    p.add_argument("--autor", help="autor de los documentos")
    p.add_argument("--force", action="store_true", help="crea la feature aunque ya exista otra con el mismo nombre")
    args = p.parse_args()

    docs_root = Path(args.ruta).expanduser().resolve() / "Documentacion"
    specs = docs_root / "specs"
    if not docs_root.is_dir():
        sys.exit(f"Error: no existe '{docs_root}'. Ejecuta primero scaffold.py o indica --ruta.")
    slug = slugify(args.nombre)
    if not slug:
        sys.exit("Error: el nombre debe contener letras o números.")
    previa = existente(docs_root, slug)
    if previa and not args.force:
        sys.exit(f"Error: ya existe '{previa}' con ese nombre. Continúala o usa --force para crear otra.")
    specs.mkdir(exist_ok=True)

    numero = next_number(docs_root)
    carpeta = f"{numero}-{slug}"
    destino = specs / carpeta
    destino.mkdir()
    origen = template_dir(specs)
    for name in TEMPLATES:
        texto = (origen / name).read_text(encoding="utf-8")
        (destino / name).write_text(fill_template(texto, numero, "<nombre de la feature>", args.nombre, args.autor), encoding="utf-8")
    if not (specs / "README.md").exists():
        shutil.copyfile(SKILL_ROOT / "references" / "sdd.md", specs / "README.md")

    update_index(docs_root, carpeta, numero, args.nombre)
    print(f"Feature creada en: {destino}")


if __name__ == "__main__":
    main()
