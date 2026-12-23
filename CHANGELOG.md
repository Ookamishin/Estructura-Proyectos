# Changelog

## [0.8.0] - 2026-12-23
### Changed
- **Incompatible:** Python mínimo 3.11 (antes 3.9, sin soporte desde octubre de 2025; 3.10 terminó en octubre de 2026). La CI vuelve a `ubuntu-latest` y prueba 3.11 y 3.15 en Linux y Windows.

## [0.7.0] - 2026-12-23
### Added
- `install.py --dry-run`: muestra qué instalaría, reemplazaría o eliminaría sin escribir nada; al reinstalar avisa antes de reemplazar la copia existente.
- Tests de coherencia: cada stack tiene estructura y propuesta, cada carpeta de `structures/<stack>.dirs` aparece en `proposals/<stack>.md`, y la versión coincide en `plugin.json`, `gemini-extension.json` y CHANGELOG.

### Changed
- `validar_spec.py` sin `--fase`: los problemas de una spec en `Borrador` se informan como avisos (código 0); con `--fase` no cambia.
- Guía ODD (`references/odd.md`) y plantilla de tarea alineadas: disparadores numerados, línea `Risk:`, secciones Objetivo y Alcance. Metadatos del plugin con SDD/ODD y fullstack.

### Fixed
- `proposals/dotnet-web.md` omitía 8 carpetas que sí crea la estructura (`Views/Shared`, `wwwroot/css|js|images`, `Persistence/Configurations|Migrations`…).

## [0.6.0] - 2026-12-23
### Changed
- **Incompatible:** `scaffold.py` exige `--metodologia sdd|odd|ambas|ninguna`; ya no crea SDD por defecto. `--sin-sdd` (obsoleto) sigue equivaliendo a `ninguna`.
- `nueva_spec.py` y `nueva_tarea.py` fallan si ya existe una spec o tarea con el mismo nombre (en `specs/` u `odd/tasks/`); `--force` crea otra igualmente.
- `slugify`, numeración compartida y llenado de plantillas pasan a `scripts/_comun.py`.

### Fixed
- `{{nombre}}` y `{{Nombre}}` transliteran acentos y `ñ` (`Mi App Ñandú` → `miappnandu` / `MiAppNandu`); un nombre sin letras latinas se rechaza.
- `--nombre` rechaza `<>"|?*`, caracteres de control y nombres reservados de Windows (`CON`, `NUL`, `COM1`…).
- `--force` no duplica entradas del índice que solo difieren en espacios.

## [0.5.1] - 2026-12-23
### Fixed
- `scaffold.py --force` ya no sobrescribe archivos existentes (constitución, guías, plantillas, propuestas) y fusiona `Documentacion/README.md` añadiendo solo las entradas que falten, sin perder la lista de features.
- `scaffold.py` rechaza un `--nombre` con rutas (`/`, `\`, `:`), vacío, `.`/`..` o con punto o espacio final, que podía crear el proyecto fuera de `--ruta` o directamente en ella.

### Added
- Tests con pytest de `scaffold.py`, `nueva_spec.py`, `nueva_tarea.py` y `validar_spec.py`, y CI de GitHub Actions (Linux y Windows, Python 3.9 y 3.12).

## [0.5.0] - 2026-11-12
### Added
- Organic Driven Development (ODD) como alternativa a SDD: guía `references/odd.md`, plantilla `templates/odd/tarea.md` y `nueva_tarea.py` (registros `Documentacion/odd/tasks/NNN-slug.md`).
- `scaffold.py --metodologia sdd|odd|ambas|ninguna`; el usuario elige con qué trabajar.
- Comando de Claude Code `/odd-tarea`; `install.py` lo instala junto a los `/sdd-*`.

### Changed
- La numeración de `nueva_spec.py` y `nueva_tarea.py` es compartida (sin colisiones entre specs y tareas).
- `--sin-sdd` queda como alias obsoleto de `--metodologia ninguna`/`odd`.

## [0.4.0] - 2026-10-28
### Added
- Spec-Driven Development (SDD): guía de buenas prácticas `references/sdd.md` y plantillas `templates/sdd/` (constitución, spec, plan, tareas).
- `scaffold.py` crea `Documentacion/specs/` con la guía, la constitución y las plantillas; `--sin-sdd` lo omite.
- Flujo SDD en `SKILL.md`, `AGENTS.md` y `scaffold-agent`.
- `nueva_spec.py`: crea `Documentacion/specs/NNN-feature/` con numeración automática, plantillas llenas e índice actualizado.
- `validar_spec.py`: valida spec, plan y tareas por fase (`--fase spec|plan|tareas|implementar`).
- Comandos de Claude Code `/sdd-especificar`, `/sdd-aclarar`, `/sdd-planear`, `/sdd-tareas`, `/sdd-implementar`, `/sdd-validar`; `install.py --tool claude` los instala. Requieren adaptación para otras IA (nota en README).

## [0.3.0] - 2026-10-26
### Added
- Compatibilidad con OpenCode, Gemini CLI y Codex CLI: `install.py`, `AGENTS.md`, `GEMINI.md`, `gemini-extension.json`.
- `SKILL.md` independiente de herramientas de Claude.

### Changed
- `scaffold.ps1` reemplazado por `scaffold.py` (Python 3.9+, Windows/Linux/macOS). Los parámetros pasan a `--nombre`, `--backend`, `--frontend`, `--fullstack`, `--ruta`, `--force`.

## [0.2.0] - 2026-10-26
### Added
- Modo `-Fullstack` (`java-web`, `dotnet-web`, `python-web`, `node-web`): un solo proyecto con el mismo lenguaje en frontend y backend.
- Pregunta de tipo fullstack en el flujo de la skill.

## [0.1.0] - 2026-10-26
### Added
- Plugin `estructura-proyectos` con `scaffold-agent` y skill `project-scaffold`.
- Script `scaffold.ps1` para crear proyectos backend, frontend o ambos.
- Estructuras y propuestas `.md` para Angular, Vue, React, Java, Python, Node y .NET.
- Carpeta `Documentacion/backend|frontend` generada en cada proyecto.
