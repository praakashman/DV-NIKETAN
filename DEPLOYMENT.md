# DV-NIKETAN deployment guide

This project uses Python 3.12 and Django 5.2 LTS. Local development uses SQLite;
Vercel production must use Supabase PostgreSQL through `DATABASE_URL`.

## Local setup (macOS)

From the repository root:

```bash
python3.12 --version
python3.12 -m venv .venv312
source .venv312/bin/activate
python --version
python -m ensurepip --upgrade
python -m pip install -r requirements.txt
cp .env.example .env
```

Generate a local secret and enter it into `.env` as `SECRET_KEY`. The command
prints a new value but does not edit or replace any file:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Keep `DEBUG=True` and `DATABASE_URL=` empty in the local `.env` to use
`Database/db.sqlite3`. Then initialize the database and create your own
administrator interactively:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_placeholders
python manage.py runserver
```

`seed_placeholders` creates editable website content; it does not create
accounts or default passwords. An existing local SQLite administrator is not
automatically copied to Supabase.

## Supabase PostgreSQL

1. In the Supabase project dashboard, open **Connect** and copy a PostgreSQL
   connection URI. The Supabase API URL is not a database URL.
2. Use a Supabase transaction-pooler URI for Vercel's serverless runtime when
   appropriate; the transaction pooler normally uses port `6543`. The settings
   remove the pooler's `pgbouncer` query parameter before passing options to
   psycopg and disable prepared statements for transaction-pooler connections.
3. Use a direct connection or session pooler for migrations when available;
   this avoids transaction-pooler limitations during schema changes.
4. Require SSL. Production settings enforce `sslmode=require`; do not add
   credentials to source files or paste them into logs.

Before any production migration, confirm in the Supabase dashboard that the
connection belongs to the intended project. Migrations preserve existing
tables and data; do not reset or drop the database.

For one-off migrations from a trusted local machine, place the Supabase
`DATABASE_URL`, production `SECRET_KEY`, `DEBUG=False`, and
`ALLOWED_HOSTS=localhost` in a temporary, shell-compatible env file that is
git-ignored (for example `.env.migrate`). Load it only in the current terminal:

```bash
set -a
source .env.migrate
set +a
source .venv312/bin/activate
python manage.py check
python manage.py migrate --plan
python manage.py migrate
python manage.py showmigrations
unset DATABASE_URL SECRET_KEY
```

Review the migration plan and verify the database target before running
`migrate`. The application intentionally raises a configuration error rather
than using SQLite if production has no PostgreSQL URL.

## Vercel configuration

There is no `vercel.json` in this repository. Vercel's Django auto-detection
uses `manage.py` and `config.wsgi.application`; no custom routing/build override
is needed for the current layout. `.python-version` pins the deployment target
to Python 3.12. `config.wsgi.application` is the production WSGI entry point.
Vercel detects the Django project, runs `collectstatic`, and serves files under
`STATIC_URL` from its CDN. WhiteNoise's compressed manifest storage remains
enabled for production-compatible local serving and `vercel dev`.

### Required Vercel environment variables

The reported `SECRET_KEY must be configured when DEBUG is False` error means
the deployment does not have a `SECRET_KEY` value available. The application
intentionally refuses to start without it; it must not be added to source code
or replaced with an automatically generated key at runtime.

Generate a strong key locally. This command prints a value; add it directly to
Vercel and do not commit it or paste it into logs:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

In **Vercel → Project → Settings → Environment Variables**, add the following
for both **Production and Preview** (and Development if using `vercel dev`):

| Variable | Value |
| --- | --- |
| `DEBUG` | `False` |
| `SECRET_KEY` | The newly generated private Django secret |
| `DATABASE_URL` | PostgreSQL connection URI copied from the intended Supabase project |
| `SECURE_SSL_REDIRECT` | `True` |

Vercel supplies `VERCEL_URL` and related deployment hostnames automatically;
the settings add these to `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS`. Do not
set those Vercel-owned variables manually. For a custom domain, optionally set
`ALLOWED_HOSTS` to comma-separated hostnames without schemes (for example
`school.example.com,www.school.example.com`) and
`CSRF_TRUSTED_ORIGINS` to comma-separated full origins (for example
`https://school.example.com,https://www.school.example.com`).

After saving or changing variables, redeploy so the deployment build and
runtime receive them. `DEBUG=True` on Vercel and a missing production
`DATABASE_URL` are rejected at startup; production never falls back to SQLite.

Optional application settings:

- Clerk is enabled only when `CLERK_SECRET_KEY` and `CLERK_DOMAIN` are set.
  Configure `CLERK_PUBLISHABLE_KEY` as well for the frontend.
- `RECAPTCHA_DISABLED` is available for the existing admission form behavior.
- `MEDIA_STORAGE_URL` alone does not configure storage and is not sufficient
  for persistent uploads.

Do not commit `.env`, `.env.migrate`, `.env.vercel`, or any file containing
secrets. If a secret has appeared in a screenshot or shared prompt, rotate it
before redeployment.

## Migrations and administrator account

Run migrations only after confirming `DATABASE_URL` points to the intended
Supabase database:

```bash
python manage.py migrate --plan
python manage.py migrate
python manage.py showmigrations
python manage.py createsuperuser
```

The administrator must be created while the production database environment
is active. A user created in local SQLite exists only in that local database.
Use Django's interactive password prompt; do not put passwords in command
arguments, seed scripts, source control, or Vercel build logs.

## Static files and uploads

Static assets are collected into `staticfiles/` and served with WhiteNoise's
manifest storage in production. Do not disable manifest storage to work around
missing assets; ensure each CSS-referenced font/image exists at its expected
path. Verify locally with:

```bash
DEBUG=False SECRET_KEY=local-check-only ALLOWED_HOSTS=localhost \
DATABASE_URL=postgresql://user:password@localhost:5432/check \
python manage.py collectstatic --noinput
```

The command above checks static collection only; it does not connect to the
database. Do not use the example database URL for migrations.

Uploaded media currently uses Django `FileSystemStorage` under `media/`.
Vercel's filesystem is ephemeral, so uploaded images/documents will not be
durable across deployments. Before relying on CMS uploads, configure and test
persistent object storage. Supabase Storage through its S3-compatible API with
`django-storages` is a suitable option; this repository does not currently
configure that backend or supply its credentials. `MEDIA_STORAGE_URL` alone
does not enable persistent storage.

## Checks and deployment

Run the local checks before pushing:

```bash
python --version
python -m pip check
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py showmigrations
python manage.py migrate --plan
python manage.py test apps
python manage.py collectstatic --noinput
```

Commit and push the source changes to the Git branch connected to Vercel:

```bash
git status
git add <reviewed-source-files>
git commit -m "Fix Vercel PostgreSQL configuration"
git push origin <branch>
```

Vercel builds and deploys the pushed commit. Confirm the deployment uses the
Production environment variables, inspect build/runtime logs for configuration
errors, then test `/`, `/django-admin/`, and a static asset URL. If the
production database has not been migrated, run the reviewed migration steps
above before testing database-backed pages.

## Troubleshooting

- **Diagnosing a generic HTTP 500:** Vercel's runtime logs include a sanitized
  Django exception record with the route pattern, exception class, and stack
  frame names/line numbers. It intentionally excludes exception text and the
  raw request path; share that log record when asking for diagnosis.
- **`SECRET_KEY must be configured when DEBUG is False`:** add a newly
  generated `SECRET_KEY` in Vercel Project Settings → Environment Variables
  for the deployment's environment, then redeploy. Do not put the key in
  `vercel.json`, `.env.example`, or committed source.
- **SQLite `unable to open database file` on Vercel:** verify the latest commit
  is deployed and `DATABASE_URL` is set in the active Vercel environment. The
  current settings refuse SQLite on Vercel.
- **Startup says `DATABASE_URL` is required:** add the PostgreSQL connection
  URI, not a Supabase project/API URL.
- **PostgreSQL connection or SSL errors:** re-copy the connection URI from
  Supabase, verify network/pooler choice, and ensure the URL is not truncated.
  Do not share the URI in logs or support messages.
- **Missing manifest static asset:** add/restore the real referenced asset,
  then rerun `collectstatic`; never add placeholder font files.
- **Media disappears after deployment:** configure durable external storage;
  setting `MEDIA_STORAGE_URL` by itself does not change Django's storage
  backend.
- **Admin login says the user does not exist:** create a superuser against the
  database selected by the current environment; local and production users
  are separate.
