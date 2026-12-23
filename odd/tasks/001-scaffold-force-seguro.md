# 001: scaffold --force seguro, validación de nombre y tests/CI

Estado: Cerrada · Fecha: 2026-12-23 · Autor: Edgar López Martínez

## Objetivo
`scaffold.py --force` (recomendado para añadir metodología a un proyecto existente) no debe destruir trabajo del usuario; `--nombre` no debe escapar de `--ruta`; los scripts quedan cubiertos por tests y CI.

## Alcance
- Dentro: `scaffold.py`, `tests/`, `.github/workflows/`.
- Fuera: duplicados de `nueva_spec.py`, slug con acentos, default de `--metodologia` (puntos 4–6 del análisis).

## Specs
- S1: Con `--force`, ningún archivo existente se sobrescribe (constitución, guías, plantillas, propuestas); el índice `Documentacion/README.md` conserva su contenido y solo gana las entradas que falten.
- S2: `--nombre` con separadores de ruta (`/`, `\`, `:`), vacío, con punto o espacio final (incluye `.`, `..`, `...`) se rechaza con error y sin crear nada.
- S3: Hay tests automáticos de los scripts y un workflow de CI que los corre en Linux y Windows (Python 3.9 y 3.12).

## Tasks
- [x] T1 (S3): tests base de `scaffold.py`, `nueva_spec.py`, `nueva_tarea.py`, `validar_spec.py` + workflow CI — Check: `python -m pytest -q`
- [x] T2 (S1): `--force` no sobrescribe y fusiona el índice — Check: `python -m pytest -q tests/test_scaffold.py` (rojo observado antes)
- [x] T3 (S2): validación de `--nombre` — Check: `python -m pytest -q tests/test_scaffold.py` (rojo observado antes)

## Verificación
`python -m pytest -q`

## Log
- 2026-12-23 Creada. Repositorio canónico: origin (edgarlmtz), replicado en ookamishin; main integró origin/main (merge sin cambio de contenido). Siguiente paso: T1.
- 2026-12-23 T1: 13 tests (scaffold, nueva_spec, nueva_tarea, validar_spec) + CI ubuntu/windows × 3.9/3.12. `python -m pytest -q` → 13 passed (local 3.12; 3.9 solo en CI). Risk: none. Siguiente: T2.
- 2026-12-23 T2: rojo observado (2 failed: constitución/guías/plantillas pisadas, índice reescrito sin `## Features (SDD)`). `copy_new`/`write_new`/`write_index` en scaffold.py → `python -m pytest -q` 15 passed. Risk: item 1 (comportamiento de la CLI `--force`). Siguiente: T3.
- 2026-12-23 T3: rojo observado (7 failed: `../fuera` creaba fuera de --ruta). `nombre_valido` en scaffold.py rechaza `/`, `\`, `:`, vacío, `.` y `..` → `python -m pytest -q` 24 passed. Risk: item 1 (validación nueva de la CLI). Siguiente: review de T2/T3.
- 2026-12-23 Review T2/T3 (review-agent): T2 sin bugs (nits: comparación exacta de entradas del índice, índice vacío sin cabecera, normaliza CRLF). T3 bug: en Windows `--nombre ...`/`app.`/`app ` se recortan y `...` resolvía a la propia --ruta. Fix: rechazar punto/espacio final; rojo 3 failed → `python -m pytest -q` 27 passed. Diferido (nit): nombres reservados de Windows (`CON`, `NUL`) y `<>"|?*` fallan con error del SO sin crear nada fuera. Risk: item 1.
- 2026-12-23 Cierre: CHANGELOG 0.5.1 y versión en plugin.json/gemini-extension.json. `python -m pytest -q` 27 passed. Siguiente: PR en edgarlmtz y ookamishin.
