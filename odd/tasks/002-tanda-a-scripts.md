# 002: tanda A — metodología obligatoria, duplicados, slug con acentos y módulo común

Estado: Cerrada · Fecha: 2026-12-23 · Autor: Edgar López Martínez

## Objetivo
Coherencia de los scripts de la skill: el usuario elige siempre la metodología, no se crean specs/tareas duplicadas por error, los nombres con acentos producen paquetes legibles y la lógica compartida vive en un solo sitio. Release 0.6.0 (cambio incompatible de la CLI).

## Alcance
- Dentro: `scaffold.py`, `nueva_spec.py`, `nueva_tarea.py`, nuevo `scripts/_comun.py`, tests, docs que mencionan el default de `--metodologia`; nits de la review de 0.5.1 (índice con espacios, nombres reservados de Windows).
- Fuera: tandas B y C del análisis.

## Specs
- S1: `scaffold.py` sin `--metodologia` falla con un error que pide elegirla; `--sin-sdd` solo sigue equivaliendo a `ninguna`.
- S2: `nueva_spec.py`/`nueva_tarea.py` fallan si ya existe una spec o tarea con el mismo slug (en `specs/` u `odd/tasks/`), salvo con `--force`; no crean nada al fallar.
- S3: `{{nombre}}` y `{{Nombre}}` translitera acentos y `ñ` (`Mi App Ñandú` → `miappnandu` / `MiAppNandu`).
- S4: `slugify`, numeración compartida y llenado de plantillas viven en `scripts/_comun.py`; los dos scripts lo usan sin cambiar su comportamiento.
- S5: `write_index` no duplica entradas que solo difieren en espacios; `--nombre` rechaza nombres reservados de Windows (`CON`, `NUL`, `COM1`…) y `<>"|?*`.

## Tasks
- [x] T1 (S4): extraer `_comun.py` — Check: `python -m pytest -q` (sin cambios de comportamiento)
- [x] T2 (S1): `--metodologia` obligatorio + docs — Check: `python -m pytest -q` (rojo observado antes)
- [x] T3 (S2): rechazo de duplicados con `--force` — Check: `python -m pytest -q` (rojo observado antes)
- [x] T4 (S3): transliteración en slug y PascalCase — Check: `python -m pytest -q` (rojo observado antes)
- [x] T5 (S5): nits de la review de 0.5.1 — Check: `python -m pytest -q` (rojo observado antes)
- [x] T6: CHANGELOG y versión 0.6.0 — Check: `python -m pytest -q`

## Verificación
`python -m pytest -q`

## Log
- 2026-12-23 Creada. Usuario aprobó `--metodologia` obligatorio (cambio incompatible → 0.6.0). Siguiente: T1.
- 2026-12-23 T1: `_comun.py` (ascii_fold, slugify, next_number(docs), fill_template); nueva_spec/nueva_tarea lo importan. `python -m pytest -q` 27 passed. Risk: none. Siguiente: T2.
- 2026-12-23 T2: rojo observado (1 failed: sin --metodologia creaba SDD). `--metodologia` sin default; `--sin-sdd` solo → ninguna. Docs (SKILL.md, README, docstring) sin 'por defecto sdd'; ejemplo de SKILL.md:29 con --metodologia y --fullstack. `python -m pytest -q` 29 passed. Risk: item 1 (CLI incompatible). Siguiente: T3.
- 2026-12-23 T3: rojo observado (4 failed: duplicados creados en silencio). `existente()` en _comun.py; nueva_spec/nueva_tarea fallan sin crear nada salvo `--force`. `python -m pytest -q` 33 passed. Risk: item 1 (CLI). Siguiente: T4.
- 2026-12-23 T4: rojo observado (2 failed: 'Ñandú' → 'and'). slug y pascal_case usan ascii_fold; nombre sin letras latinas ('日本') se rechaza (test añadido junto al fix, sin rojo observado). `python -m pytest -q` 36 passed. Risk: none (solo proyectos nuevos). Siguiente: T5.
- 2026-12-23 T5: rojo observado (12 failed). write_index compara entradas sin espacios; nombre_valido rechaza `<>"|?*`, caracteres de control y reservados de Windows (también con extensión, p. ej. `aux.txt`). `python -m pytest -q` 48 passed. Risk: item 1 (validación CLI). Siguiente: review de T2–T5 y T6.
- 2026-12-23 Review T1–T5 (review-agent): sin bugs. Corregido nit: la comprobación de duplicado iba después de `mkdir` y dejaba `specs/` vacía (rojo 1 failed → 49 passed). Aceptados sin cambio: `--sin-sdd` solo equivale a `ninguna` (alias obsoleto, documentado); `ascii_fold` descarta lo que NFKD no descompone (`ß`, `Ø`); reservados de Windows también se rechazan en Linux/macOS (portabilidad).
- 2026-12-23 T6: CHANGELOG 0.6.0 y versión en plugin.json/gemini-extension.json. `python -m pytest -q` 49 passed. Risk: item 5 (release 0.6.0). Siguiente: push y PR (pendiente de confirmación).
