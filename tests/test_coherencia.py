"""Coherencia del repositorio: estructuras ↔ propuestas ↔ stacks, y versiones."""

from __future__ import annotations

import json
import re
import sys

import pytest

from conftest import SCRIPTS

ROOT = SCRIPTS.parent.parent.parent
SKILL = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS))
import scaffold  # noqa: E402

STACKS = (*scaffold.BACKENDS, *scaffold.FRONTENDS, *scaffold.FULLSTACKS)


def test_cada_stack_tiene_estructura_y_propuesta_sin_huerfanos():
    dirs = {p.stem for p in (SKILL / "structures").glob("*.dirs")}
    propuestas = {p.stem for p in (SKILL / "proposals").glob("*.md")}
    assert dirs == set(STACKS)
    assert propuestas == set(STACKS)


@pytest.mark.parametrize("stack", STACKS)
def test_carpetas_de_la_estructura_aparecen_en_la_propuesta(stack: str):
    lineas = (
        ln.strip()
        for ln in (SKILL / "structures" / f"{stack}.dirs")
        .read_text(encoding="utf-8")
        .splitlines()
    )
    carpetas = {
        seg
        for ln in lineas
        if ln and not ln.startswith("#")
        for seg in ln.split("/")
        if "{{" not in seg
    }
    propuesta = (SKILL / "proposals" / f"{stack}.md").read_text(encoding="utf-8")
    faltan = sorted(
        c
        for c in carpetas
        if not re.search(rf"(?<![\w-]){re.escape(c)}(?![\w-])", propuesta, re.I)
    )
    assert not faltan, f"proposals/{stack}.md no menciona: {faltan}"


def test_version_coincide_en_manifiestos_y_changelog():
    plugin = json.loads(
        (ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
    )["version"]
    gemini = json.loads((ROOT / "gemini-extension.json").read_text(encoding="utf-8"))[
        "version"
    ]
    m = re.search(
        r"^## \[(\d+\.\d+\.\d+)\]",
        (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"),
        re.M,
    )
    assert m, "CHANGELOG.md sin entradas '## [x.y.z]'"
    assert plugin == gemini == m.group(1)
