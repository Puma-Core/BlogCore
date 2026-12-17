## MODIFIED Requirements

### Requirement: Consulta pública de posts por perfil
El sistema SHALL exponer un recurso HTTP de solo lectura para listar los posts publicados (`draft=false`) asociados a un `PublicProfile` identificado por su `public_username`. Cada elemento SHALL incluir únicamente `unique_name`, `title`, `content_preview`, `created_at` y `author_full_name`. `content_preview` SHALL contener como máximo los primeros 256 caracteres del contenido y el sistema MUST limitar ese valor durante la consulta de datos, sin cargar el contenido completo para recortarlo durante la serialización. Los borradores SHALL quedar excluidos salvo que el dueño autenticado del perfil solicite `draft=true`, en cuyo caso la colección SHALL contener únicamente los borradores de ese perfil.

#### Scenario: Se listan los posts de un perfil existente
- **WHEN** un consumidor anónimo realiza una petición GET a `/api/authors/<public_username>/posts/` para un perfil existente
- **THEN** el sistema responde HTTP 200 con la colección de posts publicados de ese perfil y cada elemento contiene el contrato público definido

#### Scenario: Se excluyen los borradores del listado público
- **WHEN** un perfil tiene posts publicados y borradores y un consumidor anónimo solicita su colección
- **THEN** la respuesta incluye únicamente los posts publicados y ningún borrador

#### Scenario: El dueño autenticado consulta sus borradores
- **WHEN** el dueño autenticado del perfil solicita `GET /api/authors/<public_username>/posts/?draft=true`
- **THEN** el sistema responde HTTP 200 con la colección de borradores de ese perfil

#### Scenario: El listado limita el contenido en la consulta
- **WHEN** un post tiene contenido de más de 256 caracteres y un consumidor solicita la colección de su autor
- **THEN** la respuesta incluye únicamente los primeros 256 caracteres como `content_preview` y el contenido completo no se carga para construir ese campo

#### Scenario: El perfil consultado no existe
- **WHEN** un consumidor realiza una petición GET a `/api/authors/<public_username>/posts/` con un nombre público inexistente
- **THEN** el sistema responde HTTP 404 y no devuelve posts de otro perfil

#### Scenario: La colección no expone posts de otros autores
- **WHEN** un perfil tiene posts y otros perfiles también tienen posts
- **THEN** la colección del primer perfil contiene únicamente posts cuyo autor sea ese `public_username`

### Requirement: Consulta de un post por identificador legible
El sistema SHALL exponer un recurso HTTP de solo lectura para obtener un post publicado mediante la combinación de `public_username` y `unique_name`. La combinación SHALL identificar como máximo un post; el ID interno del post no SHALL ser un criterio alternativo de búsqueda. La respuesta SHALL incluir `unique_name`, `title`, `content` completo, `created_at`, `updated_at`, `public_username` y `author_full_name`. Los borradores SHALL responder HTTP 404 para consumidores anónimos o que no sean dueños del perfil; el dueño autenticado SHALL poder consultarlos con `draft=true`.

#### Scenario: Se consulta un post existente
- **WHEN** un consumidor anónimo realiza una petición GET a `/api/authors/<public_username>/posts/<unique_name>/` con una combinación de un post publicado
- **THEN** el sistema responde HTTP 200 con el post correspondiente, incluido su `content` completo

#### Scenario: Se consulta un borrador anónimamente
- **WHEN** un consumidor anónimo solicita el `unique_name` de un borrador
- **THEN** el sistema responde HTTP 404

#### Scenario: El dueño autenticado consulta un borrador
- **WHEN** el dueño autenticado del perfil solicita un borrador con `draft=true`
- **THEN** el sistema responde HTTP 200 con el detalle del borrador

#### Scenario: El identificador pertenece a otro autor
- **WHEN** un consumidor solicita un `unique_name` existente bajo el `public_username` de otro perfil
- **THEN** el sistema responde HTTP 404 y no devuelve el post encontrado bajo el autor incorrecto

#### Scenario: El post no existe
- **WHEN** un consumidor solicita un `unique_name` que no corresponde a un post del perfil
- **THEN** el sistema responde HTTP 404 sin usar el ID interno ni otro criterio alternativo
