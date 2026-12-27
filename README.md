# Dagim Mulat — Developer Portfolio

A portfolio website for a Computer Science graduate and Full-Stack Developer.

This repository is a **monorepo** with two independent applications:

| Folder | Application | Stack |
| --- | --- | --- |
| `frontend/` | The public website | React, Vite, TypeScript, Tailwind CSS, React Router, Axios, ESLint |
| `backend/` | The REST API and the content admin | Python, Django, Django REST Framework, PostgreSQL, Django Admin |

The two applications do not share code. React talks to Django only through
REST API calls (JSON over HTTP).

**Status: frontend MVP ready, production configuration prepared.** The database
models, the Django Admin screens, the public API and the portfolio homepage are
built and tested. The repository includes Vercel, Render and Neon deployment
settings. No production service is live yet.

## Folder structure

```text
dagim-portfolio/
├── backend/                 Django project
│   ├── config/              Project settings and root URLs
│   │   ├── settings.py
│   │   ├── urls.py
│   │   ├── asgi.py
│   │   └── wsgi.py
│   ├── core/                Django app: models, admin, REST API
│   │   ├── migrations/
│   │   ├── tests/           Health, models, admin and API tests
│   │   │   ├── test_health.py
│   │   │   ├── test_models.py
│   │   │   ├── test_admin.py
│   │   │   └── test_api.py
│   │   ├── admin.py
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── urls.py
│   │   └── views.py
│   ├── manage.py
│   ├── pytest.ini
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   ├── .env.example
│   └── .gitignore
├── frontend/                React application
│   ├── src/
│   │   ├── api/client.ts    Axios instance and API calls
│   │   ├── pages/HomePage.tsx   Temporary placeholder page
│   │   ├── test/setup.ts    Test setup file
│   │   ├── App.tsx          Route table
│   │   └── main.tsx         Entry point
│   ├── eslint.config.js
│   ├── vite.config.ts       Vite, Tailwind and Vitest configuration
│   ├── tsconfig.json
│   ├── package.json
│   ├── .env.example
│   └── .gitignore
├── legacy-nextjs/           Old site, kept for reference only (ignored by git)
├── .env.example             Pointer to the two application env files
├── .gitignore
└── README.md
```

## Prerequisites

- **Node.js 20 or newer** and npm (checked with Node.js 24 and npm 11)
- **Python 3.12 or newer** (checked with Python 3.14)
- **PostgreSQL 14 or newer**, running locally
- Git

## 1. Backend setup

```bash
cd backend

# Create and activate a virtual environment
python -m venv .venv
source .venv/Scripts/activate        # Windows (Git Bash)
# source .venv/bin/activate          # macOS / Linux

# Install dependencies
pip install -r requirements-dev.txt

# Create your local environment file
cp .env.example .env                 # then edit .env
```

Create the PostgreSQL database and user. For example, with `psql` as the
`postgres` superuser:

```sql
CREATE USER portfolio WITH PASSWORD 'your-password';
CREATE DATABASE portfolio OWNER portfolio;
```

Put the same values into `backend/.env`. Then create the Django tables and an
admin user:

```bash
python manage.py migrate
python manage.py createsuperuser
```

To fill an empty database with the first real content, run
`python manage.py populate_portfolio` (add `--dry-run` to preview). It is safe
to run more than once: records that already exist are kept, and nothing is
deleted. After that, edit all content in the Django Admin.

Start the backend:

```bash
python manage.py runserver 127.0.0.1:8000
```

- API base: <http://127.0.0.1:8000/api/>
- Health check: <http://127.0.0.1:8000/api/health/>
- Django Admin: <http://127.0.0.1:8000/admin/>

## 2. Frontend setup

```bash
cd frontend

npm install
cp .env.example .env                 # adjust if your API runs elsewhere
npm run dev
```

The site opens at <http://127.0.0.1:5173>. It reads skills, projects,
experience and education from the Django API, and the contact form posts to
`/api/contact/`. Start the backend first, or the sections show an error with a
retry button.

## API endpoints

All endpoints return JSON and need no login. Portfolio content is read-only
for the public. Each endpoint accepts only the listed method, so another method
gets `405 Method Not Allowed`.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/api/health/` | Server and database status |
| GET | `/api/skills/` | Active skills |
| GET | `/api/technologies/` | Technologies used by active projects |
| GET | `/api/projects/` | Active projects (short form) |
| GET | `/api/projects/featured/` | Featured active projects |
| GET | `/api/projects/<slug>/` | One active project (full form) |
| GET | `/api/experience/` | Active work experience |
| GET | `/api/education/` | Active education entries |
| POST | `/api/contact/` | Send a contact message |

Ordering comes from each model: `display_order` first, then a date or a name.
Inactive records are never returned. The contact endpoint accepts `name`,
`email`, `subject` (optional) and `message`; it sets `is_read` itself, so a
visitor cannot change it. A valid message returns `201 Created`; invalid data
returns `400 Bad Request` with the field errors.

The contact form is limited to **5 submissions per hour per client IP address**.
The sixth request returns `429 Too Many Requests` with a `Retry-After` header.
The limit is the `contact` scope in `REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]`.
Read endpoints have no limit. The counter lives in the Django cache, which is
per-process in development; a shared cache would be needed for several workers.

## Frontend structure

| Folder | Contents |
| --- | --- |
| `src/api/` | Axios instance, endpoint functions, response types |
| `src/components/` | Small reusable parts: navbar, footer, cards, theme toggle |
| `src/sections/` | The homepage sections in page order |
| `src/pages/` | Page components that put sections together |
| `src/hooks/` | `useApiResource`, the loading and error state for one API call |
| `src/theme/` | Theme context, provider and `useTheme` |
| `src/config/` | Profile text, links and the section list |
| `src/lib/` | Date and text helpers |

The homepage is one page with anchored sections. Skills, projects, experience
and education come from the API, so content is edited in the Django Admin and
never in a component. Fixed personal text (name, summary, links) is in
`src/config/profile.ts`.

The theme is a `dark` class on `<html>`. The choice is saved in
`localStorage`, follows the system setting on the first visit, and is applied
before the first paint to avoid a flash of the wrong theme.

## Commands

| Where | Command | What it does |
| --- | --- | --- |
| `frontend/` | `npm run dev` | Start the Vite dev server |
| `frontend/` | `npm run build` | Type-check and build for production |
| `frontend/` | `npm run preview` | Preview the production build |
| `frontend/` | `npm run lint` | Run ESLint |
| `frontend/` | `npm test` | Run Vitest once |
| `frontend/` | `npm run test:watch` | Run Vitest in watch mode |
| `backend/` | `python manage.py runserver` | Start the Django dev server |
| `backend/` | `python manage.py migrate` | Apply database migrations |
| `backend/` | `python manage.py collectstatic --noinput` | Copy static files to `staticfiles/` for production |
| `backend/` | `python manage.py populate_portfolio` | Insert the first real content (safe to repeat) |
| `backend/` | `python manage.py test` | Run the Django test runner |
| `backend/` | `pytest` | Run the tests with pytest |

## Environment variables

### `backend/.env`

| Variable | Purpose |
| --- | --- |
| `DJANGO_SECRET_KEY` | Django secret key. Local development has a fallback. Production (`DJANGO_DEBUG=False`) must set a new random value of at least 50 characters. The development fallback and placeholders cause a startup error. |
| `DJANGO_DEBUG` | `True` for local development, `False` in production. |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated host names Django accepts. Production must set it to public host names, without `*`. |
| `CORS_ALLOWED_ORIGINS` | Comma-separated origins allowed to call the API from a browser. Production must set it to the frontend origin. |
| `CSRF_TRUSTED_ORIGINS` | Comma-separated HTTPS origins that may send form POSTs, for example the Django Admin origin. Each value must start with `http://` or `https://`. |
| `DJANGO_SECURE_SSL_REDIRECT` | Optional. Default is `True` when `DJANGO_DEBUG=False`, and `False` in local development. Set `False` only when production does not use HTTPS. |
| `POSTGRES_DB` | Database name. |
| `POSTGRES_USER` | Database user. |
| `POSTGRES_PASSWORD` | Database password. Production must set it. |
| `POSTGRES_HOST` | Database host, normally `127.0.0.1` locally. |
| `POSTGRES_PORT` | Database port, normally `5432`. |
| `PGSSLMODE` | Optional PostgreSQL SSL mode. Set `require` when the database is on Neon. |

Session and CSRF cookies are HTTPS-only when `DJANGO_DEBUG=False`.

### `frontend/.env`

| Variable | Purpose |
| --- | --- |
| `VITE_API_BASE_URL` | API root, including `/api`. Local development falls back to `http://127.0.0.1:8000/api` when it is missing. A production build never uses the local fallback: it stops with an error in the browser console if this variable is missing. It does not show a visible error screen yet. |
| `VITE_GITHUB_URL` | Optional. Profile link shown in the footer and contact section. |
| `VITE_LINKEDIN_URL` | Optional. Profile link shown in the footer and contact section. |
| `VITE_CONTACT_EMAIL` | Optional. Adds an email link next to the contact form. |

Only `.env.example` files are committed. Real `.env` files are ignored by git.

## Production deployment (Vercel + Render + Neon)

The repository is ready for this deployment order:

1. Create the Neon PostgreSQL database. Copy the host, database name, user and
   password.
2. Create the Render web service from this repository.
   - Root directory: `backend`
   - Build command: `pip install -r requirements.txt && python manage.py collectstatic --noinput`
   - Start command: `python manage.py migrate --noinput && gunicorn config.wsgi:application --bind 0.0.0.0:$PORT`
   - Add the Render environment variables below.
3. Create the Vercel project from this repository.
   - Root directory: `frontend`
   - Framework preset: Vite. Output directory: `dist`.
   - `frontend/vercel.json` rewrites every route to `/index.html`.
   - Add the Vercel environment variables below.
4. Update `CORS_ALLOWED_ORIGINS` on Render with the final Vercel URL, then
   redeploy the Render service.
5. Open `https://<render-service>.onrender.com/api/health/` and check that
   `status` and `database` are both `ok`. Then open
   `https://<render-service>.onrender.com/admin/`.

### Render environment variables

| Variable | Example / value |
| --- | --- |
| `DJANGO_SECRET_KEY` | New random value, at least 50 characters. Never reuse the local value. |
| `DJANGO_DEBUG` | `False` |
| `DJANGO_ALLOWED_HOSTS` | `<render-service>.onrender.com` |
| `CORS_ALLOWED_ORIGINS` | `https://<frontend-project>.vercel.app` |
| `CSRF_TRUSTED_ORIGINS` | `https://<render-service>.onrender.com` |
| `DJANGO_SECURE_SSL_REDIRECT` | `True` (this is also the default when `DJANGO_DEBUG=False`) |
| `POSTGRES_DB` | Database name from Neon |
| `POSTGRES_USER` | Database user from Neon |
| `POSTGRES_PASSWORD` | Database password from Neon |
| `POSTGRES_HOST` | Neon host |
| `POSTGRES_PORT` | `5432` |
| `PGSSLMODE` | `require` |
| `PYTHON_VERSION` | `3.14.10` |

### Vercel environment variables

| Variable | Example / value |
| --- | --- |
| `VITE_API_BASE_URL` | `https://<render-service>.onrender.com/api` |
| `VITE_GITHUB_URL` | Optional. Profile link. |
| `VITE_LINKEDIN_URL` | Optional. Profile link. |
| `VITE_CONTACT_EMAIL` | Optional. Contact email address. |

`VITE_API_BASE_URL` is required on Vercel. The production build does not use
the local `http://127.0.0.1:8000/api` fallback. If the variable is missing, the
site stops with an error in the browser console and shows a blank page. It does
not show a visible error screen yet.

### Neon database variables

Use the Neon connection details in the Render variables above:
`POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`,
`POSTGRES_PORT` and `PGSSLMODE=require`. The project reads separate variables,
not one `DATABASE_URL` value. Use Neon's direct connection host, not the pooled host, for the Render Django
service and for migrations.

### Production media warning

> **Do not upload project images in the Django Admin on Render until permanent
external media storage is configured.** Render Free has an ephemeral disk and
Django does not serve media files when `DEBUG=False`. Uploaded images disappear
on restart or redeploy and their URLs do not load.

### Axios timeout and Render cold starts

Render Free stops an idle service. The first request after a stop can take
more than 15 seconds. `frontend/src/api/client.ts` uses a 60-second timeout for
this reason. It has no automatic retry logic. If a request fails after a cold
start, the user can try again with the retry button.

## Testing

- **Frontend:** Vitest + React Testing Library + jsdom. Test files use the
  `*.test.tsx` suffix. `src/test/setup.ts` adds the jest-dom matchers.
- **Backend:** pytest + pytest-django + DRF `APIClient`. `pytest.ini` sets the
  Django settings module and the test file pattern.

## How the setup works

- **CORS.** The dev server runs on port 5173 and Django on port 8000, so the
  browser sees two different origins. `django-cors-headers` allows the origins
  listed in `CORS_ALLOWED_ORIGINS`. `CorsMiddleware` sits above
  `CommonMiddleware` so responses get the CORS headers.
- **Database.** PostgreSQL is configured through environment variables only.
  No SQLite fallback is used, so local and production behave the same way.
- **Content.** Portfolio content will be stored in PostgreSQL and edited in
  Django Admin. No portfolio text belongs in React components.
- **Media.** Uploads go to `backend/media/` during development and are served
  by Django only when `DEBUG=True`. Production storage is a later decision;
  no paid service is used. Render Free has an ephemeral disk, so uploaded
  images are lost on restart or redeploy. **Do not upload admin images in
  production until permanent external media storage is configured.**
- **Versions.** Versions are pinned in `requirements.txt` and
  `package-lock.json` so installs are repeatable.
