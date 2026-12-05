# DV-NIKETAN deployment guide

This project uses Python 3.12 and Django 5.1.5. Local development uses SQLite;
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
to Python 3.12. WhiteNoise uses Django's compressed manifest storage when
`DEBUG=False`, and Vercel's Django build collects static files.

In **Vercel → Project → Settings → Environment Variables**, set the following
for Production and Preview:

| Variable | Value |
| --- | --- |
| `DEBUG` | `False` |
| `SECRET_KEY` | A newly generated, private Django secret |
| `DATABASE_URL` | PostgreSQL URI copied from the intended Supabase project |
| `ALLOWED_HOSTS` | Optional comma-separated custom hostnames without schemes; Vercel runtime hostnames are added automatically |
| `CSRF_TRUSTED_ORIGINS` | Optional comma-separated full origins, e.g. `https://school.example.com`, for custom domains |

Set custom domains in both `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` as
appropriate. Vercel supplies deployment hostname variables such as
`VERCEL_URL`; do not set them manually. `DEBUG=True` on Vercel and a missing
`DATABASE_URL` are rejected at startup.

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
durable across deployments. Configure and test a real external object-storage
backend (for example an S3-compatible service) before relying on production
uploads. No storage credentials or backend are supplied by this repository.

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
