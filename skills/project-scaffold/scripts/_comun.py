"""Utilidades compartidas por los scripts de la skill (solo biblioteca estándar)."""

from __future__ import annotations

import re
import unicodedata
from datetime import date
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
NUM = re.compile(r"^(\d{3})-")


def ascii_fold(texto: str) -> str:
    """Translitera a ASCII: 'Ñandú' → 'Nandu'."""
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()


def slugify(texto: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", ascii_fold(texto).lower()).strip("-")


def carpetas_numeradas(docs: Path) -> tuple[Path, Path]:
    """Specs SDD y tareas ODD comparten numeración."""
    return docs / "specs", docs / "odd" / "tasks"


def next_number(docs: Path) -> str:
    numeros = [
        int(m.group(1))
        for c in carpetas_numeradas(docs)
        if c.is_dir()
        for e in c.iterdir()
        if (m := NUM.match(e.name))
    ]
    return f"{max(numeros, default=0) + 1:03d}"


def existente(docs: Path, slug: str) -> str | None:
    """Ruta (relativa a Documentacion) de una spec o tarea con el mismo slug, si la hay."""
    for c in carpetas_numeradas(docs):
        if not c.is_dir():
            continue
        for e in sorted(c.iterdir()):
            nombre = e.stem if e.is_file() else e.name
            if NUM.match(nombre) and nombre[4:] == slug:
                return e.relative_to(docs).as_posix()
    return None


def fill_template(
    texto: str, numero: str, marcador: str, nombre: str, autor: str | None
) -> str:
    """Rellena NNN, el marcador del nombre, la fecha y, si se indica, el autor."""
    texto = (
        texto.replace("NNN", numero)
        .replace(marcador, nombre)
        .replace("<AAAA-MM-DD>", date.today().isoformat())
    )
    return texto.replace("Autor: <nombre>", f"Autor: {autor}") if autor else texto
