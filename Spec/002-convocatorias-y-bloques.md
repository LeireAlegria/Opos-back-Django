# OposNavarra · Especificación de convocatorias y bloques

## Objetivo

Crear los modelos, relaciones y migraciones del temario en Django y PostgreSQL. El flujo de importación y generación se define en [SPEC-automatizacion-pdf-BON.md](SPEC-automatizacion-pdf-BON.md).

## Modelo de datos

**Categoría → Oposición → Convocatoria → Bloque → Tema → Pregunta**

Cada convocatoria pertenece a una oposición. Cada bloque pertenece a una convocatoria y cada tema pertenece a un bloque. Una nueva convocatoria puede tener un temario distinto sin modificar las anteriores. Las preguntas se vinculan al tema mediante la relación `Question.topic` existente.

### Convocatoria

| Campo | Tipo en Django | Regla |
|---|---|---|
| `id` | Clave primaria automática | Identificador interno. |
| `opposition` | ForeignKey a `Opposition` | Obligatorio. Identifica la ficha del catálogo, por ejemplo Celador. |
| `title` | CharField | Obligatorio. Título visible de la convocatoria. |
| `published_at` | DateField | Obligatorio. Fecha de publicación en el BON. |
| `bon_reference` | CharField | Opcional. Referencia de la disposición concreta. El número del boletín por sí solo puede corresponder a varias disposiciones. |
| `bon_url` | URLField | Opcional. Enlace oficial a la disposición. |
| `source_pdf` | FileField | El PDF original es obligatorio al importar desde el BON. |
| `status` | CharField con opciones | `draft`, `published` o `archived`. Una importación empieza como `draft`. |
| `created_at` | DateTimeField | Fecha de creación asignada por Django. |

El año visible se obtiene de `published_at`.

### Bloque

| Campo | Tipo en Django | Regla |
|---|---|---|
| `id` | Clave primaria automática | Identificador interno. |
| `convocatoria` | ForeignKey a `Convocatoria` | Obligatorio. |
| `title` | CharField | Obligatorio. Nombre de la sección del temario. |
| `position` | PositiveIntegerField | Obligatorio. Orden a partir de 1 dentro de la convocatoria. |

La base de datos valida `position >= 1` y que la pareja `(convocatoria, position)` sea única. Los bloques se muestran en orden ascendente de posición.

### Integración con el catálogo existente

`Topic` se vinculará a `Bloque` y tendrá un orden dentro de él. La oposición de un tema se obtendrá a través de su bloque y convocatoria. La migración debe conservar los IDs de temas y preguntas existentes y resolver su asignación antes de exigir el bloque. Si faltan datos históricos, se deberá acordar cómo representarlos antes de ejecutar la migración. La API deberá poder distinguir temas de convocatorias distintas aunque compartan el mismo slug.

## Convocatoria visible por defecto

Al abrir una oposición, Django seleccionará su convocatoria activa más reciente. En este modelo, una convocatoria activa tiene estado `published`. La selección se ordena por `published_at` de más reciente a más antigua. Si dos convocatorias activas tienen la misma fecha, se elige la de mayor ID para que el resultado sea estable.

La ficha muestra los bloques y temas de la convocatoria seleccionada. Si una oposición carece de convocatorias activas, se muestra la ficha con un aviso de que todavía no hay una convocatoria activa.

## Criterios de aceptación

- Una oposición admite dos convocatorias con temarios independientes. Ambas pueden tener un bloque en posición 1.
- Si una oposición tiene dos convocatorias activas y un borrador posterior, la vista por defecto muestra la activa con la fecha de publicación más reciente. Al archivarla, pasa a mostrar la siguiente activa. Si se archiva la última activa, la ficha muestra el aviso correspondiente.
- Dos bloques de la misma convocatoria en la misma posición se rechazan.
- Los temas y preguntas previos conservan sus relaciones tras la migración.

Queda por decidir la asignación de los temas existentes cuando falten datos históricos.
