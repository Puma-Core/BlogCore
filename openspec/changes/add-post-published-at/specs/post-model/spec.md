## ADDED Requirements

### Requirement: Publicación registrada en `published_at`

El sistema SHALL persistir en cada `Post` un campo `published_at` de fecha y hora, opcional. Para un post publicado (`draft=false`), `published_at` SHALL ser igual a `created_at`. Para un post en borrador (`draft=true`), `published_at` SHALL quedar vacío (`NULL`).

#### Scenario: Post publicado
- **WHEN** se guarda un post con `draft=false`
- **THEN** `published_at` almacenado es igual a `created_at`

#### Scenario: Post en borrador
- **WHEN** se guarda un post con `draft=true`
- **THEN** `published_at` almacenado es `NULL`

#### Scenario: Borrador que se publica
- **WHEN** un post con `draft=true` se actualiza a `draft=false` y se guarda
- **THEN** `published_at` queda igual a `created_at`

#### Scenario: Post publicado que vuelve a borrador
- **WHEN** un post con `draft=false` se actualiza a `draft=true` y se guarda
- **THEN** `published_at` almacenado queda `NULL`

#### Scenario: Relleno de datos existentes
- **WHEN** se aplica la migración `0006_post_published_at` sobre posts existentes
- **THEN** los posts publicados reciben `published_at = created_at` y los borradores conservan `published_at` en `NULL`
