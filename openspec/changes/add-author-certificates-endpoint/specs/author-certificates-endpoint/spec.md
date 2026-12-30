## Purpose

Ofrecer a consumidores externos un listado público de solo lectura de los certificados de un autor identificado por su `public_username`.

## ADDED Requirements

### Requirement: Listado público de certificados por perfil

El sistema SHALL exponer un recurso HTTP de solo lectura para listar los certificados públicos asociados a un `PublicProfile` identificado por su `public_username` en `GET /api/authors/<public_username>/certificates/`. Cada elemento SHALL incluir únicamente `title`, `institution`, `is_self_reported`, `link`, `description`, `study_level` e `institution_image`. El campo `institution_image` SHALL contener la URL de la imagen del instituto asociado al certificado cuando esté disponible. El listado SHALL excluir los certificados sin título y los certificados de otros perfiles, SHALL ordenarse por `pk` y SHALL usar la paginación por número de página por defecto.

#### Scenario: Se listan los certificados públicos de un perfil existente
- **WHEN** un consumidor anónimo realiza una petición GET a `/api/authors/<public_username>/certificates/` para un perfil existente
- **THEN** el sistema responde HTTP 200 con los certificados con título no vacío de ese perfil, cada uno con los siete campos públicos definidos, incluida la URL de la imagen del instituto asociado cuando esté disponible

#### Scenario: Se excluyen certificados sin título y de otros autores
- **WHEN** un perfil tiene certificados con y sin título y otro perfil también tiene certificados
- **THEN** la respuesta contiene únicamente los certificados con título del perfil consultado

#### Scenario: El listado se ordena por pk
- **WHEN** un perfil tiene varios certificados públicos
- **THEN** la respuesta los devuelve en orden de `pk` ascendente

#### Scenario: El perfil consultado no existe
- **WHEN** un consumidor realiza una petición GET a `/api/authors/<public_username>/certificates/` con un nombre público inexistente
- **THEN** el sistema responde HTTP 404 y no devuelve certificados de otro perfil

#### Scenario: No se permite modificar desde el recurso público
- **WHEN** un consumidor intenta crear, actualizar o eliminar certificados mediante la ruta pública
- **THEN** el sistema rechaza la operación con HTTP 405 y no modifica los datos

#### Scenario: No existe ruta de detalle por certificado
- **WHEN** un consumidor solicita `/api/authors/<public_username>/certificates/<identificador>/`
- **THEN** el sistema responde HTTP 404 porque solo existe la ruta de listado
