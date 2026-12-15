# Sky Engineering Portal (Atlas)

A Django web portal for managing engineering teams, built as a five-person group project for the Work-Based Learning module at the University of Westminster (February to April 2026), with mentors and industry partners from Sky.

Users sign in, browse engineering teams and the organisation structure, send messages, generate reports, and schedule meetings.

This repository is my fork of the [team repository](https://github.com/FloatingEmp3/Software-Development-Group-Project-Atlas). I've added this README, setup files, environment-based settings and tests for the parts I built.

## My part

I built:

- **Schedule app** (`schedule/`): the `Meeting` model, a `ModelForm` with Bootstrap widgets, and views for listing upcoming meetings, creating meetings, weekly and monthly views, and deleting meetings.
- **Creator-only delete**: `delete_meeting` looks the meeting up with `get_object_or_404(Meeting, id=..., created_by=request.user)`. Only the person who created a meeting can delete it. Anyone else gets a 404, so the page doesn't reveal that the meeting exists. Deleting needs a POST from a confirmation page.
- **Registration and login** (`sky_portal/views.py`, `templates/login.html`, `templates/register.html`): registration with Django's `UserCreationForm` that signs the new user in automatically, and a login page with an error message for invalid credentials.
- **Login protection**: I enabled Django's built-in `LoginRequiredMiddleware` so every page needs a signed-in user, with the registration page exempted using `@login_not_required`.

The teams, organisation, messaging and reports apps were built by my teammates.

## Tech stack

- Python 3.12+ and Django 6.0
- SQLite through the Django ORM
- Bootstrap 5 (loaded from a CDN)
- ReportLab (PDF reports) and openpyxl (Excel reports)

## Demo video

[Watch the demo video](https://drive.google.com/file/d/1ot_X7i9QYV5XLHU0JDdrhWbsuUvxSeZy/view?usp=drive_link). It walks through all the portal's features.

<!-- Screenshots to add later: save images in docs/screenshots/ and uncomment.
| Login | Schedule | Create meeting |
| --- | --- | --- |
| ![Login page](docs/screenshots/login.png) | ![Schedule page](docs/screenshots/schedule.png) | ![Create meeting form](docs/screenshots/create-meeting.png) |
-->

## Getting started

```bash
git clone https://github.com/nbCode-CS/Software-Development-Group-Project-Atlas.git
cd Software-Development-Group-Project-Atlas

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env             # then set DJANGO_SECRET_KEY in .env
python manage.py migrate
python manage.py loaddata fixtures/demo_data.json   # optional demo data
python manage.py runserver
```

Then open http://127.0.0.1:8000/ and register an account.

### Configuration

Settings are read from environment variables, or from a `.env` file in the project root:

| Variable | Purpose | Default |
| --- | --- | --- |
| `DJANGO_SECRET_KEY` | Django secret key | an insecure key for local use only |
| `DJANGO_DEBUG` | `True` to turn on debug mode | `False` |
| `DJANGO_ALLOWED_HOSTS` | comma-separated host names | `localhost,127.0.0.1` |

### Demo data

`fixtures/demo_data.json` holds the sample teams, departments, messages, meetings and user accounts the team used for the final submission. The demo accounts' passwords aren't published. To sign in as one, set a password first:

```bash
python manage.py changepassword olivia.carter
```

You can also register a new account, or create an admin with `python manage.py createsuperuser`.

## Running the tests

```bash
python manage.py test
```

There are tests for the schedule app (model, form, views and creator-only delete) and for login, logout and registration.

## Known limitations

- The weekly and monthly views list meetings in the next 7 and 30 days. They aren't calendar grids.
- Every signed-in user can see every meeting.
- Meetings can't be edited after they are created.
- Dates use `date.today()` rather than timezone-aware dates.
- The settings are for local development and haven't been hardened for production.
