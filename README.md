# LowLayer

**A web platform for learning computer systems and low-level programming.**

LowLayer organizes learning materials into categories, courses, and lessons. It is an academic project built with Django and a server-rendered architecture, with lightweight frontend interactions.

## Features

- Public course and category catalogue.
- User registration, login, and logout.
- Authenticated lesson access.
- Teacher role managed by an administrator through Django Groups.
- Teacher dashboard with course and lesson creation, editing, and deletion.
- Course image upload and management.
- Markdown lesson content, including code blocks, tables, and extended Markdown.
- LaTeX math rendering with KaTeX in the lesson interface.
- Responsive interface and selectable DaisyUI themes.

## Technology stack

- Python and Django (MVT / server-side rendering)
- SQLite for local development; MySQL can be configured with environment variables
- HTML, Tailwind CSS, and DaisyUI
- HTMX, Alpine.js, and vanilla JavaScript
- Markdown, Pygments, and KaTeX

## Project structure

```text
accounts/    Authentication and user forms
courses/     Categories, courses, lessons, teacher dashboard
pages/       Home and philosophy pages
config/      Django project configuration
templates/   Shared and application templates
static/      CSS and JavaScript assets
media/       User-uploaded course images (created at runtime; not tracked)
```

## Local setup

1. Install Python 3.10 or newer.
2. Create and activate a virtual environment.
3. Install dependencies:

   ```bash
   python -m venv .venv
   # Windows PowerShell: .venv\Scripts\Activate.ps1
   # macOS/Linux: source .venv/bin/activate
   pip install -r requirements.txt
   ```

4. Copy `.env.example` to `.env` and set a private `DJANGO_SECRET_KEY`. The settings module reads environment variables; if you use a tool such as python-dotenv, load `.env` before starting Django. Otherwise, set the variables in your shell.
5. Apply migrations and create an administrator account:

   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   python manage.py runserver
   ```

6. Open http://127.0.0.1:8000/ and sign in to `/admin/`. Create a group named `Teacher` and add the relevant user to it to grant teacher dashboard access.

## Database configuration

SQLite is the default for a quick local setup. To use MySQL, install a compatible `mysqlclient` package, set `DB_ENGINE=django.db.backends.mysql`, and provide `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, and `DB_PORT` environment variables before running migrations.

## Important security notes

- Never commit `.env`, production credentials, database dumps, or uploaded user media.
- Set `DJANGO_DEBUG=False`, a strong `DJANGO_SECRET_KEY`, and production host values before deployment.
- Lesson Markdown is authored by trusted teachers. If public/untrusted users are ever allowed to author lessons, add a carefully designed HTML/JavaScript sanitization and content-isolation policy before deployment; the current lesson format supports embedded interactive examples.
- This repository is source code for an academic project. It has not been deployed as a public production service.
