# The Daily Lens — Wagtail CMS News Portal

A beginner-friendly news publication demo built with **Django**, **Wagtail CMS**, **PostgreSQL**, **Tailwind CSS**, and **Lucide** icons.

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

1. **Create and activate a virtual environment** (already created in `.venv`):
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

2. **Install dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```

3. **Create a PostgreSQL database**:
   ```sql
   CREATE DATABASE daily_lens;
   ```

4. **Configure database credentials**:
   Copy `.env.example` to `.env` and set your PostgreSQL password:
   ```env
   DB_NAME=daily_lens
   DB_USER=postgres
   DB_PASSWORD=your_postgres_password
   DB_HOST=localhost
   DB_PORT=5432
   ```

5. **Run migrations and create a Wagtail admin user**:
   ```powershell
   python manage.py migrate
   python manage.py createsuperuser
   ```

6. **Start the development server**:
   ```powershell
   python manage.py runserver
   ```
   - Public site: http://127.0.0.1:8000/
   - Wagtail Admin: http://127.0.0.1:8000/admin/

## Testing Wagtail Features

- **Dynamic Navigation**: Publish or unpublish a `SectionPage` (with "Show in menus" enabled) under `HomePage` and refresh the public site—the top navigation updates automatically.
- **Drafts, Previews & Revisions**: Open any `ArticlePage` in Wagtail Admin, edit the title or StreamField blocks, click **Preview**, or **Save draft** without publishing. Use the **History** (Revisions) menu to compare or restore earlier versions.
- **Scheduled Publishing**: In the `ArticlePage` editor, open the **Publishing** / **Settings** panel and set a future **Go live date/time** (or **Expiry date/time**), then publish.
- **Moderation, Users & Groups**: In Wagtail Admin go to **Settings → Groups** and **Settings → Workflows** to assign editor/moderator roles and test submitting an article for moderation before publishing.
- **Images & Renditions**: Upload photos in **Images** or directly inside an `ArticlePage` cover image / image block / gallery block. Wagtail generates cropped and resized renditions automatically via `{% image ... fill-800x500 %}`.
- **Full-Text Search**: Visit `/search/` or use the header search bar to search across article headlines, introductions, StreamField body text, authors, and categories via PostgreSQL.
