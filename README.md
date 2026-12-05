# =============================================================================
# DV Niketan School — Official Website
# Birendranagar, Surkhet, Nepal
# =============================================================================
#
# A production-ready, dynamic school website built with Django 6, Django REST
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

- **Backend:** Python 3.12, Django 6.1, Django REST Framework
- **Database:** PostgreSQL (via `DATABASE_URL`); SQLite fallback for local development only
- **Authentication:** Clerk (session JWT verified against Clerk JWKS); Django-session dev fallback when Clerk keys are absent
- **Frontend:** Django Templates, HTML5, CSS3, JavaScript, Bootstrap 5.3 (vendored, no CDN dependency)
- **Static/media:** WhiteNoise for static files; external object storage supported for media (`MEDIA_STORAGE_URL`)
- **Deployment:** Gunicorn, Render (config included), Vercel, or another WSGI host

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
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env            # fill values (or leave DATABASE_URL empty for SQLite)
python manage.py migrate
python manage.py seed_placeholders --admin-user admin --admin-password 'YourPassword'
python manage.py runserver
```

Visit:

| URL | Description |
|-----|-------------|
| `http://127.0.0.1:8000/` | Public website |
| `http://127.0.0.1:8000/django-admin/` | Django Admin CMS |
| `http://127.0.0.1:8000/login/` | Sign-in page |

Seeded demo accounts (development convenience only):

| Account | Password | Role |
|---------|----------|------|
| `admin` | value passed to the seed command | Django superuser |
| `student1` / `teacher1` / `staff1` / `principal1` | `Demo#12345` | dashboard demo roles |

> In production with Clerk configured, `/login/` mounts the Clerk sign-in
> component instead. New Clerk users become `pending` until an admin assigns
> a role under **Accounts & Dashboards → User Profiles**.

## 6. Running Tests

```bash
python manage.py test apps
```

47 tests cover models, publishing logic, forms, public pages, search,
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
6. Attach external media storage (e.g. S3/Cloudinary through django-storages)
   and set `MEDIA_STORAGE_URL` so uploads survive redeploys.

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
