# Feature Specification: Transferencia Georgia Tech

**Feature Branch**: `003-transferencia-gt`

**Created**: 2026-12-09

**Status**: Implementada en local

**Input**: User description: convertir la guía de la inmersión EDEV-8003P en un sistema de conocimiento que separe hecho, hipótesis y propuesta, y que proponga experimentos para Chile sin publicar a producción.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Leer la semana y el conocimiento nuevo (Priority: P1)

Una persona abre la misma guía, conserva el miércoles 8:30 y llega a fichas con fuente.

**Why this priority**: si se pierde el horario, la página deja de servir a quien está en Atlanta.

**Independent Test**: `test_el_miercoles_sigue` y la presencia de `id="miercoles"`.

**Acceptance Scenarios**:

1. **Given** la guía generada, **When** se busca el miércoles, **Then** sigue el descubrimiento de clientes de las 8:30.
2. **Given** un registro, **When** se mira su tipo, **Then** está en el conjunto cerrado hecho, inferencia, hipótesis, oportunidad, propuesta, pendiente.

### User Story 2 - Filtrar y exportar (Priority: P1)

La persona filtra por capítulo, estado, sector y prioridad, y descarga JSON, CSV o Markdown.

**Why this priority**: el conocimiento tiene que crecer sin reescribir la página a mano.

**Independent Test**: el HTML embebe el mismo JSON que `conocimiento.json` y contiene los tres botones.

**Acceptance Scenarios**:

1. **Given** el filtro Kendeda, **When** se aplica, **Then** solo quedan fichas de esa categoría.
2. **Given** la regla de prioridad, **When** un registro tiene fuente, experimento en 90 días y un activo, **Then** la prioridad es primera.

### User Story 3 - Cifras con fuente (Priority: P2)

Kendeda, Blu, CRS Codex y Agents Learning Loops muestran la fuente y el límite.

**Why this priority**: una cifra sin periodo o un eslogan presentado como resultado rompe la constitución de evidencia.

**Independent Test**: la guía contiene 99,5 %, 12 inodoros, crs-codex y la limitación de tres de cuatro escenarios.

**Acceptance Scenarios**:

1. **Given** el ciclo de materiales, **When** se lee, **Then** el 99,5 % está atribuido a la obra, no al año de uso.
2. **Given** Blu, **When** se lee el marco de pilares, **Then** no se presenta como prueba de longevidad.

### Edge Cases

- Una relación apunta a un id que no existe: la prueba falla.
- No hay autorización de push: el sitio público no cambia. El desarrollo local sí.
- El publicador copia `conocimiento.json` a `public/desafios/conocimiento-inmersion.json` además del HTML autocontenido.

## Requirements

- Conservar la URL de publicación `desafios/inmersion-gatech.html`.
- No asignar un nivel numerado de madurez.
- No importar código de Atlantis, crs-codex ni Blu.
- No inventar entrevistas, preguntas de sala ni contactos personales.

## Success Criteria

- Las pruebas `test_inmersion_conocimiento` y `test_curso_integro` pasan.
- La revisión visual lee el ciclo de energía en ancho de teléfono.
