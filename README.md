# The Daily Lens — Wagtail CMS News Portal

A news publication demo built with **Django**, **Wagtail CMS**, **PostgreSQL**, **Tailwind CSS**, and **Lucide** icons, demonstrating content management, editorial workflows, and full-text search capabilities.

## Project Structure

- `daily_lens/` — Project settings (`settings/base.py`, `settings/dev.py`), URL routing (`urls.py`), base template (`templates/base.html`), and static assets (`static/`).
- `home/` — `HomePage` model and template displaying a featured story, latest articles, and section-wise content.
- `articles/` — News hierarchy (`SectionPage`, `SubSectionPage`, `ArticlePage`), reusable snippets (`Author`, `Category`), and StreamField blocks (`blocks.py`).
- `search/` — Basic full-text article search powered by Wagtail's PostgreSQL database search backend.

## Page Hierarchy

```text
HomePage (/)
└── SectionPage (/technology/, /sports/)
    └── SubSectionPage (/technology/artificial-intelligence/, /sports/cricket/)
        └── ArticlePage (/technology/artificial-intelligence/<slug>/)
```

## Setup Instructions

### 1. Create and activate a virtual environment

**Windows (PowerShell):**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Create a PostgreSQL database

```sql
CREATE DATABASE daily_lens;
```

### 4. Configure environment variables

Copy `.env.example` to `.env` in the project root directory and configure the following environment variables:

```env
DB_NAME=daily_lens
DB_USER=postgres
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432
SECRET_KEY=your_secret_key
```

Replace the placeholder values with your PostgreSQL password and a secure Django secret key.

### 5. Run migrations and create a Wagtail admin user

```bash
python manage.py migrate
python manage.py createsuperuser
```

### 6. Start the development server

```bash
python manage.py runserver
```

- **Public Site:** http://127.0.0.1:8000/
- **Wagtail Admin:** http://127.0.0.1:8000/admin/

## Testing Wagtail Features

### Dynamic Navigation

Publish or unpublish a `SectionPage` (with **Show in menus** enabled) under `HomePage` and refresh the public site. The top navigation updates automatically.

### Drafts, Previews & Revisions

Open any `ArticlePage` in Wagtail Admin, edit the title or StreamField blocks, click **Preview**, or **Save draft** without publishing.

Use the **History** menu to compare or restore earlier versions.

### Scheduled Publishing

In the `ArticlePage` editor, open the publishing settings and set a future **Go live date/time** or **Expiry date/time**.

For scheduled publishing to work, configure the following management command to run periodically:

```bash
python manage.py publish_scheduled
```

### Moderation, Users & Groups

In Wagtail Admin, navigate to **Settings → Groups** and **Settings → Workflows** to configure editor and moderator roles, assign workflows to pages, and test submitting articles for moderation before publishing.

### Images & Renditions

Upload photos in **Images** or directly inside an `ArticlePage` cover image, image block, or gallery block.

Wagtail generates cropped and resized image renditions automatically using template tags such as:

```django
{% image page.cover_image fill-800x500 %}
```

### Full-Text Search

Visit `/search/` or use the header search bar to search across article headlines, introductions, StreamField body text, authors, and categories using Wagtail's PostgreSQL search backend.

---

<h1 align="center">🎉 NOW YOUR WAGTAIL CMS IS READY TO USE!</h1>

<h3 align="center"><i>Well... it's still a demo. Haha! 😄</i></h3>