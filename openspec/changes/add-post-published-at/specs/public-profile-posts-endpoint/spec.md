## MODIFIED Requirements

### Requirement: Orden configurable del listado público de posts

El sistema SHALL aceptar el parámetro de consulta opcional `ordering` en `GET /api/authors/<public_username>/posts/` con los valores `created_at`, `-created_at`, `title`, `-title`, `published_at` y `-published_at`, donde el prefijo `-` indica orden descendente. Cuando el parámetro se omite, el listado SHALL ordenarse por `published_at` descendente (publicaciones más recientes primero). Un valor vacío o no permitido MUST responder HTTP 400 sin devolver posts.

#### Scenario: Orden por fecha de publicación
- **WHEN** un consumidor solicita `GET /api/authors/<public_username>/posts/?ordering=published_at` o `-published_at`
- **THEN** el sistema responde HTTP 200 con los posts ordenados por `published_at` ascendente o descendente respectivamente

#### Scenario: Orden por fecha de creación
- **WHEN** un consumidor solicita `GET /api/authors/<public_username>/posts/?ordering=created_at` o `-created_at`
- **THEN** el sistema responde HTTP 200 con los posts ordenados por `created_at` ascendente o descendente respectivamente

#### Scenario: Orden por título
- **WHEN** un consumidor solicita `GET /api/authors/<public_username>/posts/?ordering=title` o `-title`
- **THEN** el sistema responde HTTP 200 con los posts ordenados por `title` ascendente o descendente respectivamente

#### Scenario: Orden por defecto
- **WHEN** un consumidor solicita `GET /api/authors/<public_username>/posts/` sin el parámetro `ordering`
- **THEN** el sistema responde HTTP 200 con los posts ordenados por `published_at` descendente, el publicado más reciente primero

#### Scenario: Valor de orden inválido
- **WHEN** un consumidor solicita `GET /api/authors/<public_username>/posts/` con un `ordering` vacío o no permitido
- **THEN** el sistema responde HTTP 400 con `{"ordering": "Ordering must be one of: created_at, -created_at, title, -title, published_at, -published_at."}` y sin posts en el cuerpo

#### Scenario: El contrato de campos no cambia al ordenar
- **WHEN** un consumidor solicita el listado con cualquier `ordering` válido o sin el parámetro
- **THEN** cada elemento conserva exactamente `unique_name`, `title`, `content_preview`, `created_at` y `author_full_name`
