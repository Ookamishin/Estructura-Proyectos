# 003: tanda C — tests de coherencia, install.py --dry-run y validar_spec en borrador

Estado: Cerrada · Fecha: 2026-12-23 · Autor: Edgar López Martínez

## Objetivo
Detectar automáticamente incoherencias entre estructuras, propuestas y versiones; que `install.py` no borre una instalación sin avisar y permita simular; y que `validar_spec.py` no trate como fallo una spec que aún es borrador cuando no se pide fase.

## Alcance
- Dentro: `tests/`, `proposals/dotnet-web.md` (si el test lo exige), `install.py`, `validar_spec.py`, docs de ambos scripts, CHANGELOG/versión.
- Fuera: nuevas estructuras o stacks.

## Specs
- S1: Cada stack de `scaffold.py` tiene `structures/<stack>.dirs` y `proposals/<stack>.md`, sin huérfanos, y cada nombre de carpeta de los `.dirs` (salvo `{{…}}`) aparece en su propuesta.
- S2: La versión de `plugin.json`, `gemini-extension.json` y la primera entrada de `CHANGELOG.md` coinciden.
- S3: `install.py --dry-run` informa qué instalaría, reemplazaría o eliminaría sin escribir nada; sin `--dry-run`, avisa antes de reemplazar una instalación existente.
- S4: `validar_spec.py` sin `--fase` informa como avisos (no errores, código 0) los problemas de una spec en `Borrador`; con `--fase` el comportamiento no cambia.

## Tasks
- [x] T1 (S1, S2): tests de coherencia + completar `proposals/dotnet-web.md` — Check: `python -m pytest -q` (rojo observado antes en dotnet-web)
- [x] T2 (S3): `install.py --dry-run` y aviso de reemplazo — Check: `python -m pytest -q` (rojo observado antes)
- [x] T3 (S4): avisos para specs en borrador sin `--fase` — Check: `python -m pytest -q` (rojo observado antes)
- [x] T4: CHANGELOG y versión 0.7.0 — Check: `python -m pytest -q`

## Verificación
`python -m pytest -q`

## Log
- 2026-12-23 Creada. Medición previa: 10/11 stacks coherentes; dotnet-web no menciona 8 carpetas (Configurations, Extensions, Home, Migrations, Shared, css, images, js). Siguiente: T1.
- 2026-12-23 T1: tests/test_coherencia.py (stacks ↔ dirs ↔ propuestas, carpetas en propuesta con límite de palabra, versión en 3 sitios). Rojo observado: dotnet-web (8 carpetas). Árbol de proposals/dotnet-web.md completado → `python -m pytest -q` 62 passed. Risk: none. Siguiente: T2.
- 2026-12-23 T2: rojo observado (4 failed). install.py: `--dry-run` (instalar/reemplazar/desinstalar sin escribir) y AVISO antes de reemplazar una instalación existente; README. Tests con --scope project en tmp_path (no tocan ~). `python -m pytest -q` 67 passed. Risk: item 1 (CLI de install.py, compatible). Siguiente: T3.
- 2026-12-23 T3: primer rojo inválido (test esperaba 'no hay requisitos'; la plantilla sí trae requisitos, el error real es 'H2 sin criterio'): test corregido; rojo válido 1 failed. Sin --fase, errores de spec en borrador → avisos '(borrador)'; con --fase sin cambio. `python -m pytest -q` 69 passed. Risk: item 1 (código de salida de validar_spec). Siguiente: T4.
- 2026-12-23 Review T1–T3 (review-agent): sin bugs. Nits aceptados sin cambio: el test de propuestas acepta nombres cortos que aparezcan en cualquier parte del texto (cobertura débil, no falso negativo); `--uninstall` dice 'eliminados' aunque no existieran (previo); un estado mal escrito ('Aprobda') sin --fase cuenta como borrador.
- 2026-12-23 T4: CHANGELOG 0.7.0 y versión en plugin.json/gemini-extension.json (el test de coherencia lo verifica). `python -m pytest -q` 69 passed. Risk: item 5 (release 0.7.0). Siguiente: push y PR en edgarlmtz y ookamishin.
