# =============================================================================
# DV Niketan School — Official Website
# Birendranagar, Surkhet, Nepal
# =============================================================================
#
# A production-ready, dynamic school website built with Django 5.2 LTS, Django REST
# Framework, PostgreSQL and Clerk authentication. All public content is managed
# through Django Admin — the school updates the site without touching code.
#
# =============================================================================

## 1. Project Overview

The website serves:

| Area | Details |
|------|---------|
| Public site | Home, About (principal's message, mission, vision, history, achievements), Academics (programs, classes, subjects), Teachers, Staff, Notices, Events, News, Gallery, Downloads, Admission info + online application, Contact |
| Dashboards | Role-based: Student, Teacher, Staff, Principal/Management (single `/dashboard/` entry routes by backend-verified role) |
| CMS | Django Admin at `/django-admin/` — school profile, people, content, admissions, messages |
| API | Read-only public endpoints under `/api/`, protected `/api/me/`, `/api/profile/`, `/api/student/documents/` |
| SEO | Unique titles, meta descriptions, Open Graph, `sitemap.xml`, `robots.txt`, clean URLs |
| Security | Clerk JWT session verification, backend-only roles, CSRF, upload validation, rate limiting, production hardening |

## 2. Technology Stack

- **Backend:** Python 3.12, Django 5.2 LTS, Django REST Framework
- **Database:** PostgreSQL (via `DATABASE_URL`); SQLite fallback for local development only
- **Authentication:** Clerk (session JWT verified against Clerk JWKS); Django-session dev fallback when Clerk keys are absent
- **Frontend:** Django Templates, HTML5, CSS3, JavaScript, Bootstrap 5.3 (vendored, no CDN dependency)
- **Static/media:** WhiteNoise for static files; uploads currently use local filesystem storage and need external storage for persistence on Vercel
- **Deployment:** Gunicorn, Render (config included), Vercel, or another WSGI host

See [DEPLOYMENT.md](./DEPLOYMENT.md) for Python 3.12 setup, Supabase PostgreSQL,
Vercel environment variables, migrations, and the current media-storage limitation.

## 3. Architecture

```
Browser
   ↓
Django Templates (server-rendered)
   ↓
Django Views  ←— Clerk session JWT (authentication)
   ↓
Django ORM   ←— UserProfile roles (authorization)
   ↓
PostgreSQL
```

*Authentication is delegated to Clerk. Authorization lives only in Django:
every request passes through `apps.accounts.middleware.ProfileMiddleware`,
which verifies the Clerk `__session` cookie against Clerk's published JWKS
and resolves `request.profile`. Roles are stored exclusively in the
`UserProfile` database row — a role sent from the browser is never trusted.
First-time Clerk sign-ins receive the `pending` role and gain no access
until an administrator assigns a real role in Django Admin.*

## 4. Project Structure

```
dvniketan/
├── manage.py
├── config/                  # settings, root urls, wsgi, asgi
├── apps/
│   ├── core/                # home, search, sitemaps, validators, seed command
│   ├── school/              # profile, settings, principal, mission/vision,
│   │                        # achievements, infrastructure, socials, contacts,
│   │                        # departments, teachers, staff
│   ├── academics/           # programs, classes, subjects
│   ├── accounts/            # UserProfile, Clerk integration, dashboards, API auth
│   ├── notices/  events/  news/  gallery/  downloads/
│   ├── admissions/          # editable admission content + applications
│   └── contact/             # contact messages with rate limiting
├── templates/               # base + components + per-app pages + errors
├── static/                  # css, js, images, vendored vendor/ assets
├── media/                   # uploaded files (dev only; use object storage in prod)
├── requirements.txt  .env.example  Procfile  render.yaml  build.sh
```

## 5. Local Setup

```bash
python3.12 -m venv .venv312
source .venv312/bin/activate
python --version                # must report Python 3.12.x
python -m ensurepip --upgrade   # bootstraps pip if the venv was created without it
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

cp .env.example .env
# Generate a key, then manually put it in .env (do not overwrite existing keys):
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

`DEBUG=True` and an empty `DATABASE_URL` use local SQLite at
`Database/db.sqlite3`. To add editable placeholder website content, run
`python manage.py seed_placeholders` after creating the administrator.

Visit:

| URL | Description |
|-----|-------------|
| `http://127.0.0.1:8000/` | Public website |
| `http://127.0.0.1:8000/django-admin/` | Django Admin CMS |
| `http://127.0.0.1:8000/login/` | Sign-in page |

`seed_placeholders` creates website content only; it never creates users or
passwords. Create administrator accounts with Django's interactive
`createsuperuser` command, and assign dashboard roles in Django Admin.

> In production with Clerk configured, `/login/` mounts the Clerk sign-in
> component instead. New Clerk users become `pending` until an admin assigns
> a role under **Accounts & Dashboards → User Profiles**.

## 6. Running Tests

```bash
python manage.py test apps
```

54 tests cover models, publishing logic, forms, public pages, search,
pagination, dashboards and permissions, API endpoints (including protected
routes returning 401), upload validation, admission + contact workflows,
admin access control, CSRF and error pages.

## 7. Production Deployment (Render example)

1. Push this repository to GitHub (`.env` is git-ignored — never commit secrets).
2. Create a Render **PostgreSQL** instance; copy its *External Database URL*.
3. Create a Render **Web Service** from the repo:
   - **Build command:** `bash build.sh`
   - **Start command:** `gunicorn config.wsgi:application --bind 0.0.0.0:$PORT`
   - Add environment variables from `.env.example` (`DEBUG=False`, real
     `SECRET_KEY`, `DATABASE_URL`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`,
     Clerk keys, `SECURE_SSL_REDIRECT=True`).
4. Or commit `render.yaml` and use a Render Blueprint for one-click provisioning.
5. Configure Clerk: add the production domain to your Clerk application and
   set `CLERK_DOMAIN` accordingly.
6. The project currently uses local filesystem storage for uploads; those
   files will not persist across Vercel deployments. Implement and configure
   external storage before relying on production uploads. `MEDIA_STORAGE_URL`
   alone does not configure a storage backend.

### Vercel

Vercel detects this Django project from `manage.py` and `WSGI_APPLICATION`;
no `vercel.json` or custom function entrypoint is required. Vercel runs
`collectstatic` during the build and serves collected static files from its
CDN.

Configure these production environment variables in the Vercel project:

- `SECRET_KEY`: a unique, random Django secret.
- `DEBUG`: `False`.
- `DATABASE_URL`: a reachable PostgreSQL connection URL. Do not rely on the
  local SQLite fallback on Vercel; the SQLite database is git-ignored and
  Vercel function filesystems are not persistent.
- `ALLOWED_HOSTS`: comma-separated custom hostnames, if using a custom domain.
  Vercel deployment hostnames are added automatically.
- `CSRF_TRUSTED_ORIGINS`: full HTTPS origins for custom domains, for example
  `https://school.example,https://www.school.example`. Vercel deployment
  origins are added automatically.
- `SECURE_SSL_REDIRECT`: `True`.

Apply database migrations to the configured PostgreSQL database before
serving traffic:

```bash
python manage.py migrate --noinput
```

Set `CLERK_PUBLISHABLE_KEY`, `CLERK_SECRET_KEY`, and `CLERK_DOMAIN` only when
enabling Clerk authentication.

Generic Gunicorn deployment on any host:

```bash
pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate --noinput
gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 3
```

## 8. Security Checklist (implemented)

- [x] `DEBUG` from environment; production defaults to hardened settings
- [x] Secrets only via environment variables (`.env` git-ignored)
- [x] `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS` configurable
- [x] SSL redirect, HSTS, secure cookies, nosniff, X-Frame-Options in production
- [x] Clerk session JWTs verified server-side (RS256 via JWKS)
- [x] Roles resolved only from the database; new sign-ins are `pending`
- [x] Backend role guards on every dashboard route and protected API endpoint
- [x] CSRF protection on all forms (verified by tests)
- [x] Upload validation: extension whitelist + size caps for images and documents
- [x] Contact-form rate limiting per IP; message inbox is admin-only
- [x] Admission applications never exposed publicly (verified by tests)
- [x] Custom 403/404/500 pages; debug pages never shown in production

## 9. Content Editing Guide (for the school office)

Everything shown on the website is editable in Django Admin:

1. **School Content → School Profile** — name, logo, description, contact details, map URL.
2. **School Content → Principal's Message / Mission & Vision / Achievements / Infrastructure** — homepage and About sections.
3. **School Content → Social Links & Contact Information** — footer and contact page.
4. **Academics** — programs, classes, subjects.
5. **People** — teachers and staff (contact fields stay private unless you tick “show publicly”).
6. **Content** — notices, events, news, gallery albums/photos, documents.
7. **Admissions** — admission page text sections, FAQs, and incoming applications (status workflow).
8. **Communication** — contact form inbox.
9. **Accounts & Dashboards → User Profiles** — assign roles to Clerk sign-ins.

Placeholder text (marked “PLACEHOLDER”) should be replaced with official
school information before going live. No official phone numbers, emails,
fees or historical claims have been invented anywhere in this project.

## 10. Roadmap (Version 2+)

The architecture is prepared for: student results, attendance, assignments,
class routine, exam routine, parent portal, notifications (email/SMS/push),
online fee payment, library management, bus tracking and a mobile app
consuming the `/api/` endpoints.
