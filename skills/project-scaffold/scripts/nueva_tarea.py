#!/usr/bin/env python3
"""Crea una tarea ODD (Documentacion/odd/tasks/NNN-slug.md) a partir de la plantilla.

La numeración es compartida con las specs SDD (Documentacion/specs/NNN-*), sin colisiones.
Ejemplo: python3 nueva_tarea.py --nombre "migrar sesiones" --ruta ~/proyectos/mi-api --autor "Ana"
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from _comun import SKILL_ROOT, existente, fill_template, next_number, slugify


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--nombre", required=True, help="nombre de la tarea")
    p.add_argument("--ruta", default=".", help="raíz del proyecto (por defecto, el directorio actual)")
    p.add_argument("--autor", help="autor del registro")
    p.add_argument("--force", action="store_true", help="crea la tarea aunque ya exista otra con el mismo nombre")
    args = p.parse_args()

    docs = Path(args.ruta).expanduser().resolve() / "Documentacion"
    if not docs.is_dir():
        sys.exit(f"Error: no existe '{docs}'. Ejecuta primero scaffold.py o indica --ruta.")
    slug = slugify(args.nombre)
    if not slug:
        sys.exit("Error: el nombre debe contener letras o números.")
    tasks = docs / "odd" / "tasks"
    tasks.mkdir(parents=True, exist_ok=True)

    previa = existente(docs, slug)
    if previa and not args.force:
        sys.exit(f"Error: ya existe '{previa}' con ese nombre. Continúala o usa --force para crear otra.")
    numero = next_number(docs)
    propia = docs / "odd" / "_plantillas" / "tarea.md"
    plantilla = propia if propia.exists() else SKILL_ROOT / "templates" / "odd" / "tarea.md"
    texto = fill_template(plantilla.read_text(encoding="utf-8"), numero, "<nombre de la tarea>", args.nombre, args.autor)
    destino = tasks / f"{numero}-{slug}.md"
    destino.write_text(texto, encoding="utf-8")
    print(f"Tarea creada en: {destino}")


if __name__ == "__main__":
    main()
