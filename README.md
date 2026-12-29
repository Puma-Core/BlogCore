# my_blog

Blog project built with **Django 6.1** and managed with **uv**.

## Requirements

- Python >= 3.14
- [uv](https://docs.astral.sh/uv/)
- Docker with Docker Compose (to run the isolated environment)

## Installation

```bash
# Create the virtual environment and install dependencies
uv sync
```

> **Note:** prefer `uv run` over activating the virtual environment manually: it is much faster and requires no activation.

## Getting started

```bash
# Apply migrations
uv run python project/manage.py migrate

# Start the development server
uv run python project/manage.py runserver
```

The server will be available at <http://127.0.0.1:8000/>.

## Sample data

`project/fixtures/local_seed.json` preloads users, profiles, posts, clients and locations
(Argentina, Uruguay, Spain and Bolivia with provinces, cities and neighborhoods written with
the catalog's canonical names, including shared-name cases across countries such as
`La Rioja Province`/`La Rioja` and `Córdoba`). Load it with:

```bash
uv run python project/manage.py loaddata project/fixtures/local_seed.json
```

Loading is idempotent: records use fixed primary keys and can be reloaded.
The catalog is consulted only when creating or renaming countries and provinces in the admin,
so these records need no network. Cities and neighborhoods are stored as entered.

## Docker Compose

The container environment needs no Python, uv or package manager on the host.
The Alpine image includes Git, Python and uv; Django is served through `runserver`.
The entrypoint syncs dependencies, applies migrations and collects static files
before running the container command. Code is mounted from the current directory and
the `.venv` virtual environment lives in an internal Docker volume, so it is not
shared with the host.

The preparation sequence is defined in `docker/start.sh` and runs as `ENTRYPOINT`;
the image `CMD` runs `uv run python project/manage.py runserver 0.0.0.0:${DJANGO_PORT}`.

```bash
# Optional: customize runtime variables
cp .env.example .env

# Build and start the WSGI service
docker compose up --build
```

The admin panel is available at <http://localhost:8000/admin/> and the APIs under
<http://localhost:8000/api/>. To allow an external IP or domain, set `ALLOWED_HOSTS`
with comma-separated values and expose the Docker port according to the host network
policies.

The compose service loads variables from `.env` when the file exists and passes the
following settings into the container:

| Variable | Default value | Description |
| --- | --- | --- |
| `SECRET_KEY` | development key | Django secret key; replace outside development. |
| `DEBUG` | `False` | Enables or disables debug mode. |
| `ENVIRONMENT` | `development` | Environment used by the application. |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1` | Allowed hosts, comma-separated. |
| `API_BASE_URL` | `http://localhost:8000` | Base URL exposed in the OpenAPI schema. |
| `LOCATION_CATALOG_BASE_URL` | no value | Base URL of the geographic catalog (for example `https://countries.dev`) used to validate countries and provinces in the admin. Without a value, the admin reports that the catalog could not be consulted; cities and neighborhoods are stored without consulting the catalog. |
| `DJANGO_PORT` | `8000` | Port Django listens on and that Docker publishes on the host. |
| `DATABASE_ENGINE` | `sqlite` | Django backend. Use `postgresql` to connect an external instance. |
| `DATABASE_NAME` | no value | External PostgreSQL database name. Required with `DATABASE_ENGINE=postgresql`. |
| `DATABASE_USER` | no value | External PostgreSQL user. Required with `DATABASE_ENGINE=postgresql`. |
| `DATABASE_PASSWORD` | no value | External PostgreSQL password. Required with `DATABASE_ENGINE=postgresql`. |
| `DATABASE_HOST` | no value | External PostgreSQL host. Required with `DATABASE_ENGINE=postgresql`. |
| `DATABASE_PORT` | `5432` | External PostgreSQL port. |

SQLite remains the default backend when `DATABASE_ENGINE` is not defined.
To use PostgreSQL, configure every required variable in `.env` and make sure the external
instance is reachable from the host or the Django container. Compose does not create,
store or manage a PostgreSQL server.

If `DATABASE_ENGINE=postgresql` and a required variable is missing, Django fails while
loading settings with a visible error; it never silently switches to SQLite. Startup
retries migrations when the external instance does not accept connections yet.

Database configuration is centralized in `project/app/settings/database.py`.
This change only applies Django migrations to the selected backend; it does not export
or import data between SQLite and PostgreSQL.

To stop the service, run `docker compose down`. To also remove the internal virtual
environment, run `docker compose down --volumes`.

Common development commands:

```bash
# Follow server logs
docker compose logs --follow app

# Run Django commands in the running container
docker compose exec app uv run python project/manage.py createsuperuser
docker compose exec app uv run python project/manage.py makemigrations

# Rebuild after changing pyproject.toml or uv.lock
docker compose up --build
```

## Project structure

```
my_blog/
├── project/              # Django project
│   ├── manage.py
│   └── app/              # Project configuration (inner package)
│       ├── settings.py
│       ├── urls.py
│       ├── asgi.py
│       └── wsgi.py
├── pyproject.toml         # Dependencies and metadata (uv)
├── uv.lock
└── main.py                # Alternative entry point (demo)
```

## Configuration

The main options live in `project/app/settings.py`:

| Key             | Default value          | Description                                                     |
|-----------------|------------------------|-----------------------------------------------------------------|
| `SECRET_KEY`    | `django-insecure-...`  | Secret key. **Must be changed in production.**                  |
| `DEBUG`         | `True`                 | Debug mode. **Must be `False` in production.**                  |
| `ALLOWED_HOSTS` | `[]`                   | Allowed hosts. Add deployment domains in production.            |
| `DATABASES`     | SQLite (`db.sqlite3`)  | Default database.                                               |

## Post media

The post editor stores Markdown in `Post.content` and can upload images to
`/api/attachments/upload/` to embed them as URLs in that Markdown. The endpoint
requires an authenticated session, accepts only `image/jpeg` (`.jpg` and `.jpeg`)
and `image/webp`, and limits each file to 5 MiB by default.

In development, files are stored locally under `project/media/` and served
from `/media/`. The following settings accept environment variables:

| Variable | Default value | Description |
| --- | --- | --- |
| `MEDIA_URL` | `/media/` | Public URL used when generating attachment references. |
| `MEDIA_ROOT` | `project/media/` | Local directory for the development backend. |
| `MEDIA_STORAGE_BACKEND` | `django.core.files.storage.FileSystemStorage` | Django backend that persists attachments. |
| `POST_ATTACHMENT_MAX_SIZE` | `5242880` | Maximum upload size in bytes. |

For an S3-compatible service, set
`MEDIA_STORAGE_BACKEND=storages.backends.s3boto3.S3Boto3Storage` and the following
standard `django-storages` variables.
Explicit credentials are optional: when omitted, `boto3` uses its ambient
credential chain (for example, an instance role or standard AWS variables).

| Variable | Default value | Description |
| --- | --- | --- |
| `AWS_STORAGE_BUCKET_NAME` | no value | Required bucket for the S3 backend. |
| `AWS_ACCESS_KEY_ID` | no value | Optional access credential; use a secrets manager. |
| `AWS_SECRET_ACCESS_KEY` | no value | Optional secret credential; never commit it to the repository. |
| `AWS_S3_REGION_NAME` | no value | Region used by the S3 client. |
| `AWS_S3_ENDPOINT_URL` | no value | Endpoint for an S3-compatible provider. |
| `AWS_S3_ADDRESSING_STYLE` | no value | Use `path` to force the R2-compatible endpoint format. |

Other S3 settings use `django-storages` defaults.

The bucket is validated at application startup when the S3 backend is selected;
an incomplete configuration never silently falls back to the local directory. The
application uses Django's `Storage` abstraction, so `Attachment.file` and other
`FileField` instances keep the same local or remote interface.

Attachments belong to the uploader and have no database relationship with a post.
An image can remain unreferenced if a draft is abandoned; it stays as the author's
attachment and its cleanup is a future operational policy, not an automatic process.

## Useful scripts

```bash
# Create a superuser for the admin
uv run python project/manage.py createsuperuser

# Run project checks
uv run python project/manage.py check
```

## Rename history

The Django project package changed name over time. This explains why the structure may
not match what `django-admin startproject` would generate:

| Stage            | Original location             | Current location   |
|------------------|-------------------------------|--------------------|
| Initial          | `the_blog/the_blog/`          | —                  |
| Rename #1        | `project/the_blog/`           | —                  |
| Rename #2        | `project/project/`            | —                  |
| Current          | `project/app/`                | `project/app/`     |

The reason for the change was to simplify and unify the names in the structure. After
the last rename, internal module references point to `app.*`
(`DJANGO_SETTINGS_MODULE = 'app.settings'`, `ROOT_URLCONF = 'app.urls'`,
`WSGI_APPLICATION = 'app.wsgi.application'`).

> **Important:** if the inner package is renamed again, update
> `DJANGO_SETTINGS_MODULE` in `manage.py`, `asgi.py` and `wsgi.py`, plus
> `ROOT_URLCONF` and `WSGI_APPLICATION` in `settings.py`.

## Current state

- Newly initialized Django project (base configuration only).
- Django admin available at `/admin/`.
- No custom applications yet.
