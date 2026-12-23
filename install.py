#!/usr/bin/env python3
"""Instala la skill project-scaffold en Claude Code, OpenCode, Gemini CLI y/o Codex CLI.

En Claude Code instala además los comandos /sdd-* y /odd-* (formato exclusivo de Claude Code).
Reinstalar reemplaza la copia instalada (se pierden los cambios hechos en ella); usa --dry-run
para ver antes qué se instalaría, reemplazaría o eliminaría.

Multiplataforma (Windows, Linux, macOS). Ejemplos:
  python3 install.py                       # todas las herramientas, ámbito usuario
  python3 install.py --tool claude opencode --scope project
  python3 install.py --dry-run             # solo muestra lo que haría
  python3 install.py --uninstall
"""

import argparse
import shutil
from pathlib import Path

SKILL_NAME = "project-scaffold"
SOURCE = Path(__file__).resolve().parent / "skills" / SKILL_NAME
COMMANDS = Path(__file__).resolve().parent / "commands"

# (ámbito usuario relativo a ~, ámbito proyecto relativo al directorio actual)
TARGETS = {
    "claude": (".claude/skills", ".claude/skills"),
    "opencode": (".config/opencode/skills", ".opencode/skills"),
    "gemini": (".gemini/skills", ".gemini/skills"),
    "codex": (".codex/skills", ".codex/skills"),
}


def destination(tool: str, scope: str) -> Path:
    user_rel, project_rel = TARGETS[tool]
    base = Path.home() / user_rel if scope == "user" else Path.cwd() / project_rel
    return base / SKILL_NAME


def commands_dir(scope: str) -> Path:
    """Carpeta de comandos de Claude Code; otras herramientas usan otro formato (ver README)."""
    return (Path.home() if scope == "user" else Path.cwd()) / ".claude" / "commands"


def sync_commands(scope: str, uninstall: bool, dry_run: bool) -> None:
    dest = commands_dir(scope)
    if dry_run:
        accion = "se eliminarían de" if uninstall else "se instalarían en"
        print(f"[claude] comandos /sdd-* y /odd-* {accion}: {dest}")
        return
    for cmd in sorted([*COMMANDS.glob("sdd-*.md"), *COMMANDS.glob("odd-*.md")]):
        target = dest / cmd.name
        if uninstall:
            target.unlink(missing_ok=True)
        else:
            dest.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(cmd, target)
    print(
        f"[claude] comandos /sdd-* y /odd-* {'eliminados de' if uninstall else 'instalados en'}: {dest}"
    )


def install(tool: str, dest: Path, dry_run: bool) -> None:
    if dest.exists():
        verbo = "reemplazaría" if dry_run else "reemplaza"
        print(
            f"[{tool}] AVISO: se {verbo} la instalación existente en {dest} (se pierden sus cambios locales)."
        )
    if dry_run:
        print(f"[{tool}] se instalaría en: {dest}")
        return
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(SOURCE, dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    print(f"[{tool}] instalada en: {dest}")


def uninstall(tool: str, dest: Path, dry_run: bool) -> None:
    if not dest.exists():
        return
    if dry_run:
        print(f"[{tool}] se eliminaría: {dest}")
        return
    shutil.rmtree(dest)
    print(f"[{tool}] eliminada: {dest}")


def main() -> None:
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("--tool", nargs="+", choices=[*TARGETS, "all"], default=["all"])
    p.add_argument(
        "--scope",
        choices=("user", "project"),
        default="user",
        help="user: ~/ (global); project: directorio actual",
    )
    p.add_argument("--uninstall", action="store_true")
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="muestra lo que haría sin escribir ni borrar nada",
    )
    args = p.parse_args()

    if args.dry_run:
        print("Simulación (--dry-run): no se escribe ni se borra nada.")
    tools = list(TARGETS) if "all" in args.tool else args.tool
    if "claude" in tools:
        sync_commands(args.scope, args.uninstall, args.dry_run)
    for tool in tools:
        dest = destination(tool, args.scope)
        (uninstall if args.uninstall else install)(tool, dest, args.dry_run)


if __name__ == "__main__":
    main()
