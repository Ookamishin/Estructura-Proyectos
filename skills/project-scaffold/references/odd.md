# Organic Driven Development (ODD)

Flujo ligero: el esfuerzo de documentación es proporcional al riesgo. No todo cambio merece spec.

## Estructura en el proyecto
```
Documentacion/odd/
├── README.md             # esta guía
├── _plantillas/tarea.md  # plantilla del registro único
└── tasks/NNN-slug.md     # un archivo por trabajo sustancial (Objetivo / Alcance / Specs / Tasks / Verificación / Log)
```

## Clasificación (test de recuperación)
- **Small**: una sesión nueva recupera intención, estado y siguiente paso con la petición original + `git diff`, y el riesgo es contenido. → Implementa, prueba de regresión si hay oráculo determinista, commit. Sin tarea ni documentación.
- **Sustancial**: falla ese test o cae en un disparador duro. → Crea `tasks/NNN-slug.md`.
- Disparadores duros (siempre sustancial), numerados como lista de riesgo:
  1. contrato público/API
  2. autenticación, permisos o seguridad
  3. datos persistidos o migración de esquema
  4. operación irreversible
  5. release/publicación
- Si dudas, elige sustancial: un registro de más cuesta menos que perder el contexto.
- Contar archivos o líneas nunca clasifica; decide el test. Reclasifica tras explorar: lo descubierto puede volver sustancial lo que era small.

## Trabajo sustancial
1. Crea la tarea con `scripts/nueva_tarea.py --nombre "<tarea>"` (numeración compartida con las specs SDD).
2. Redacta **Objetivo**, **Alcance**, **Specs** (S1…, verificables), **Tasks** (T1…, cada una con su check) y la **Verificación** global.
3. Una unidad = un commit. ~400 líneas de diff por unidad es orientativo, no un tope: no partas artificialmente ni quites tests para entrar.
4. El mensaje de commit cita `S1/T1`, el check ejecutado y una línea de riesgo: `Risk: item N (motivo)` según la lista de disparadores, o `Risk: none`. Tamaño o número de archivos no son riesgo.
5. Con `Risk: item N`, revisa ese commit en el momento; con `Risk: none`, solo si lo piden o toca lógica de negocio sin tests.
6. Anota en **Log** decisiones, fallos, la línea de riesgo y el siguiente paso. Marca `[x]` solo con la salida del check observada y pon `Estado: Cerrada` al terminar.
7. Cierre: informa qué se ejecutó, qué falló y qué queda pendiente; sin salida del check no hay cierre.

## Reglas
- Un requisito vive en un solo sitio: no lo copies a issues, planes ni notas.
- Issues solo para lo diferido; CHANGELOG solo para lo enviado.
- Al retomar, lee primero la tarea y reconcíliala con el código y `git log` antes de seguir.
- Si el trabajo crece hasta necesitar spec formal, escala a SDD (`Documentacion/specs/`) y enlaza la tarea.
