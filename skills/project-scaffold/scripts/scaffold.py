#!/usr/bin/env python3
"""Crea un proyecto con estructura estandarizada y carpeta Documentacion.

Multiplataforma (Windows, Linux, macOS); solo usa la biblioteca estándar.
Ejemplo: python3 scaffold.py --nombre mi-api --backend java --frontend angular --metodologia sdd --ruta ~/proyectos
"""
import argparse
import re
import shutil
import sys
from datetime import date
from pathlib import Path

from _comun import SKILL_ROOT, ascii_fold

BACKENDS = ("java", "python", "node", "dotnet")
FRONTENDS = ("angular", "vue", "react")
FULLSTACKS = ("java-web", "dotnet-web", "python-web", "node-web")

DOC_SUBDIRS = {
    "backend": ("arquitectura", "api", "base-de-datos", "decisiones", "guias", "operaciones", "pruebas"),
    "frontend": ("arquitectura", "componentes", "diseno-ui", "decisiones", "guias", "pruebas"),
}

SDD_DIR = SKILL_ROOT / "templates" / "sdd"
SDD_TEMPLATES = ("spec.md", "plan.md", "tareas.md")
ODD_DIR = SKILL_ROOT / "templates" / "odd"
METODOLOGIAS = ("sdd", "odd", "ambas", "ninguna")
# Inválidos en nombres de carpeta en algún sistema soportado (Windows es el más restrictivo).
CARACTERES_PROHIBIDOS = set('/\\:<>"|?*') | {chr(i) for i in range(32)}
RESERVADOS_WINDOWS = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}


def new_dir(path: Path, keep: bool = False) -> None:
    path.mkdir(parents=True, exist_ok=True)
    if keep:
        (path / ".gitkeep").touch()


def copy_new(src: Path, dst: Path) -> None:
    """Copia solo si el destino no existe: con --force no se pisa el trabajo del usuario."""
    if not dst.exists():
        shutil.copyfile(src, dst)


def write_new(dst: Path, texto: str) -> None:
    if not dst.exists():
        dst.write_text(texto, encoding="utf-8")


def write_index(index: Path, cabecera: list[str], entradas: list[str]) -> None:
    """Crea el índice o, si ya existe, añade solo las entradas que falten antes de la primera sección."""
    if not index.exists():
        index.write_text("\n".join(cabecera + entradas) + "\n", encoding="utf-8")
        return
    lineas = index.read_text(encoding="utf-8").splitlines()
    presentes = {ln.strip() for ln in lineas}
    nuevas = [e for e in entradas if e.strip() not in presentes]
    if not nuevas:
        return
    pos = next((i for i, ln in enumerate(lineas) if ln.startswith("## ")), len(lineas))
    while pos > 0 and not lineas[pos - 1].strip():
        pos -= 1
    lineas[pos:pos] = nuevas
    index.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def pascal_case(nombre: str) -> str:
    return "".join(p[:1].upper() + p[1:] for p in re.split(r"[^A-Za-z0-9]+", ascii_fold(nombre)) if p)


def read_dirs(stack: str, slug: str, pascal: str) -> list[str]:
    dirs_file = SKILL_ROOT / "structures" / f"{stack}.dirs"
    if not dirs_file.exists():
        sys.exit(f"Error: no existe la estructura '{stack}'.")
    lines = (ln.strip() for ln in dirs_file.read_text(encoding="utf-8").splitlines())
    return [ln.replace("{{nombre}}", slug).replace("{{Nombre}}", pascal)
            for ln in lines if ln and not ln.startswith("#")]


def build_layer(stack: str, tipo: str, base: Path, docs_root: Path, slug: str, pascal: str) -> None:
    for rel in read_dirs(stack, slug, pascal):
        new_dir(base / rel, keep=True)

    tipos = ("backend", "frontend") if tipo == "fullstack" else (tipo,)
    for t in tipos:
        for sub in DOC_SUBDIRS[t]:
            new_dir(docs_root / t / sub, keep=True)

    prop_dir = docs_root if tipo == "fullstack" else docs_root / tipo
    copy_new(SKILL_ROOT / "proposals" / f"{stack}.md", prop_dir / f"estructura-{stack}.md")


def build_specs(docs_root: Path, nombre: str) -> None:
    """Crea Documentacion/specs con la guía SDD, la constitución y las plantillas."""
    specs = docs_root / "specs"
    plantillas = specs / "_plantillas"
    new_dir(plantillas)
    copy_new(SKILL_ROOT / "references" / "sdd.md", specs / "README.md")
    for name in SDD_TEMPLATES:
        copy_new(SDD_DIR / name, plantillas / name)
    constitucion = (SDD_DIR / "constitucion.md").read_text(encoding="utf-8")
    constitucion = constitucion.replace("{{proyecto}}", nombre).replace("{{fecha}}", date.today().isoformat())
    write_new(specs / "constitucion.md", constitucion)


def build_odd(docs_root: Path) -> None:
    """Crea Documentacion/odd con la guía ODD, la plantilla de tarea y tasks/."""
    odd = docs_root / "odd"
    new_dir(odd / "_plantillas")
    new_dir(odd / "tasks", keep=True)
    copy_new(SKILL_ROOT / "references" / "odd.md", odd / "README.md")
    copy_new(ODD_DIR / "tarea.md", odd / "_plantillas" / "tarea.md")


def nombre_valido(nombre: str) -> bool:
    """Un solo componente de ruta: evita que --nombre escape de --ruta (p. ej. '../x').

    Sin punto ni espacio final: Windows los recorta, y '...' se resolvería a la propia --ruta.
    Sin caracteres prohibidos ni nombres reservados de Windows (CON, NUL, COM1, 'aux.txt'…).
    """
    return (bool(nombre.strip()) and nombre == nombre.rstrip(". ")
            and not CARACTERES_PROHIBIDOS & set(nombre)
            and nombre.split(".")[0].strip().upper() not in RESERVADOS_WINDOWS)


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--nombre", required=True, help="nombre del proyecto")
    p.add_argument("--backend", choices=BACKENDS)
    p.add_argument("--frontend", choices=FRONTENDS)
    p.add_argument("--fullstack", choices=FULLSTACKS, help="un solo proyecto; no se combina con --backend/--frontend")
    p.add_argument("--ruta", default=".", help="directorio destino (por defecto, el actual)")
    p.add_argument("--force", action="store_true", help="permite usar una carpeta destino no vacía (no sobrescribe archivos existentes)")
    p.add_argument("--metodologia", choices=METODOLOGIAS,
                   help="obligatorio: sdd (specs), odd (tareas ligeras), ambas o ninguna; la elige el usuario")
    p.add_argument("--sin-sdd", action="store_true", help="obsoleto: quita SDD (equivale a --metodologia odd/ninguna)")
    args = p.parse_args()
    if not nombre_valido(args.nombre):
        p.error('--nombre debe ser un nombre de carpeta: sin rutas ni caracteres /\\:<>"|?*, sin punto o '
                'espacio final y no reservado en Windows (CON, NUL, COM1...). Usa --ruta para el destino.')
    if not re.search(r"[A-Za-z0-9]", ascii_fold(args.nombre)):
        p.error("--nombre debe contener letras o números latinos (se usan para paquetes y namespaces).")
    if not (args.backend or args.frontend or args.fullstack):
        p.error("indica --backend, --frontend o --fullstack.")
    if args.fullstack and (args.backend or args.frontend):
        p.error("--fullstack no se combina con --backend ni --frontend.")
    if args.sin_sdd:
        metodologia = args.metodologia or "sdd"
        args.metodologia = {"sdd": "ninguna", "ambas": "odd"}.get(metodologia, metodologia)
    elif args.metodologia is None:
        p.error("indica --metodologia sdd|odd|ambas|ninguna (la elige el usuario; no hay valor por defecto).")
    return args


def main() -> None:
    args = parse_args()
    root = Path(args.ruta).expanduser().resolve() / args.nombre
    if root.exists() and any(root.iterdir()) and not args.force:
        sys.exit(f"Error: la carpeta '{root}' ya existe y no está vacía. Usa --force para continuar.")

    slug = re.sub(r"[^a-z0-9]", "", ascii_fold(args.nombre).lower())
    pascal = pascal_case(args.nombre)
    docs_root = root / "Documentacion"
    new_dir(docs_root)

    both = bool(args.backend and args.frontend)
    cabecera = [f"# Documentacion de {args.nombre}", "", f"Creado: {date.today().isoformat()}", ""]
    index: list[str] = []

    if args.backend:
        build_layer(args.backend, "backend", root / "backend" if both else root, docs_root, slug, pascal)
        index.append(f"- [Backend ({args.backend})](backend/estructura-{args.backend}.md)")
    if args.frontend:
        build_layer(args.frontend, "frontend", root / "frontend" if both else root, docs_root, slug, pascal)
        index.append(f"- [Frontend ({args.frontend})](frontend/estructura-{args.frontend}.md)")
    if args.fullstack:
        build_layer(args.fullstack, "fullstack", root, docs_root, slug, pascal)
        index.append(f"- [Fullstack ({args.fullstack})](estructura-{args.fullstack}.md)")
        index.append("- Documentación de backend: `backend/`; de frontend: `frontend/`")
    if args.metodologia in ("sdd", "ambas"):
        build_specs(docs_root, args.nombre)
        index.append("- [Specs (SDD)](specs/README.md): [constitución](specs/constitucion.md), plantillas en `specs/_plantillas/`")
    if args.metodologia in ("odd", "ambas"):
        build_odd(docs_root)
        index.append("- [Tareas (ODD)](odd/README.md): registros en `odd/tasks/`, plantilla en `odd/_plantillas/`")

    write_index(docs_root / "README.md", cabecera, index)
    print(f"Proyecto creado en: {root}")


if __name__ == "__main__":
    main()
