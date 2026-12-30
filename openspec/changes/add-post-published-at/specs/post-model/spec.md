## ADDED Requirements

### Requirement: Publicación registrada en `published_at`

El sistema SHALL persistir en cada `Post` un campo `published_at` de fecha y hora, opcional. Un post creado como publicado (`draft=false`) SHALL quedar con `published_at` igual a `created_at`. Un borrador que se publica después (`draft=true` → `draft=false`) SHALL registrar como `published_at` el momento del cambio, igual a `updated_at`, no su `created_at`. Un post en borrador (`draft=true`) SHALL quedar con `published_at` vacío (`NULL`).

#### Scenario: Post creado como publicado
- **WHEN** se guarda un post nuevo con `draft=false`
- **THEN** `published_at` almacenado es igual a `created_at`

#### Scenario: Post en borrador
- **WHEN** se guarda un post con `draft=true`
- **THEN** `published_at` almacenado es `NULL`

#### Scenario: Borrador que se publica
- **WHEN** un post con `draft=true` se actualiza a `draft=false` y se guarda
- **THEN** `published_at` queda igual a `updated_at` del cambio, posterior a `created_at`

#### Scenario: Post publicado que vuelve a borrador
- **WHEN** un post con `draft=false` se actualiza a `draft=true` y se guarda
- **THEN** `published_at` almacenado queda `NULL`

#### Scenario: Relleno de datos existentes
- **WHEN** se aplica la migración `0006_post_published_at` sobre posts existentes
- **THEN** los posts publicados reciben `published_at = created_at` y los borradores conservan `published_at` en `NULL`
