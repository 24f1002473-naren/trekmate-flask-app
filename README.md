# TrekMate — Trekking Management Application

A Flask-based web application for managing trekking expeditions, with
separate experiences for trekkers, trek staff, and administrators.

## Roles

- **Trekker (user):** Browse and search treks, view details, book a trek,
  manage bookings, and edit their profile.
- **Trek Staff:** Register (pending admin approval), view assigned treks,
  and update trek status (Open / Ongoing / Completed).
- **Admin:** Create/edit/delete treks, approve or blacklist staff, assign
  staff to treks, and view booking and platform analytics.

## Highlights of this version

- Simple forest-green/amber color theme with a landing-page hero
  section, trek cards with difficulty/status badges, and an analytics
  dashboard (Chart.js) for admins.
- Trek search and filtering (keyword, difficulty, max price) on the
  trekker dashboard, plus name/ID search on the admin's trek, staff,
  and user lists.
- New trek detail page, user profile page, a full staff-management
  screen (approve / blacklist / reinstate), and a matching user-management
  screen so admins can view and blacklist trekker accounts too.
- Staff can update both the trek status and the available slot count,
  and can view the list of trekkers booked onto each of their assigned
  treks.
- Treks support price, description, and slot capacity tracking. Cover
  images are no longer stored as links — each trek card is shaded by
  difficulty level (easy / moderate / hard) using CSS only, so no
  external image URLs are ever needed.
- Fixed a broken admin sidebar link, a duplicate route decorator, and a
  form submission bug where trek creation referenced date fields the
  form never sent.
- Custom 404 / 403 error pages.

## Getting started

```bash
python -m venv venv
source venv/bin/activate      # venv\Scripts\activate on Windows
pip install -r requirements.txt
python app.py
```

The app runs at `http://127.0.0.1:5000`. A SQLite database is created
automatically at `instance/trek.db` on first run, along with a default
admin account: `admin@trekmate.com` / `admin123` (change this password
after your first login). The database starts empty — log in as admin
and use "Create Trek" to add your own treks.

## Project structure

```
app.py                 Application entry point and trekker-facing routes
config.py               App configuration
database/db.py          SQLAlchemy instance
models/                 User, Staff, Trek, Booking models
routes/                 auth, admin, and staff blueprints
templates/               Jinja templates (base, home, auth, admin/, staff/, user/, errors/)
static/css/style.css     Custom design system
```

## Tech stack

Flask, Flask-SQLAlchemy, Flask-Login, Werkzeug, Bootstrap 5,
Bootstrap Icons, and Chart.js (loaded via CDN).
