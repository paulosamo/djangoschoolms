<p align="center">
  <img src="docs/banner.svg" alt="School Management System — profile, timetable, results, fees, and school notices. By Paul Osamo." width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Django%20School%20MS-Student%20portal-6d28d9?style=for-the-badge" alt="Django School MS student portal">
  <img src="https://img.shields.io/badge/Stack-Python%20%C2%B7%20Django%20%C2%B7%20SQLite-7c5cff?style=for-the-badge" alt="Python, Django, and SQLite">
  <img src="https://img.shields.io/badge/UI-HTML%20%C2%B7%20CSS-00e5ff?style=for-the-badge" alt="HTML and CSS">
  <img src="https://img.shields.io/badge/By-Paul%20Osamo-ff2d95?style=for-the-badge" alt="By Paul Osamo">
</p>

<p align="center">
  <a href="https://github.com/paulosamo/djangoschoolms"><strong>github.com/paulosamo/djangoschoolms</strong></a>
  ·
  <a href="https://paulosamo.vercel.app">Portfolio</a>
  ·
  <a href="https://github.com/paulosamo">GitHub</a>
</p>

<p align="center">
  School Management System is a Django student portal for a local school desk.<br>
  Students sign in to view their profile, class timetable, registered subjects,<br>
  examination results, fee status, and school announcements.
</p>

<p align="center">
  <em>Administrators manage those records in Django admin. Demo names, scores, and fee figures are sample data.</em>
</p>

<p align="center">
  <img src="docs/screenshots/hero-devices.jpg" alt="Student dashboard on desktop in a browser frame, beside the same dashboard on mobile" width="100%">
</p>

## Screenshots

Captured from a local run after `python manage.py seed_demo`.

| Portal home | Student sign in |
| --- | --- |
| ![Student portal home in a browser frame](docs/screenshots/portal-home-frame.png) | ![Student sign in in a browser frame](docs/screenshots/student-login-frame.png) |

| Dashboard | Profile |
| --- | --- |
| ![Student dashboard in a browser frame](docs/screenshots/dashboard-frame.png) | ![Student profile in a browser frame](docs/screenshots/profile-frame.png) |

| Timetable | Registered subjects |
| --- | --- |
| ![Class timetable in a browser frame](docs/screenshots/timetable-frame.png) | ![Registered subjects in a browser frame](docs/screenshots/subjects-frame.png) |

| Examination results | Fee payment status |
| --- | --- |
| ![Examination results in a browser frame](docs/screenshots/results-frame.png) | ![Fee payment status in a browser frame](docs/screenshots/fees-frame.png) |

| Announcements | Administration |
| --- | --- |
| ![School announcements in a browser frame](docs/screenshots/announcements-frame.png) | ![Django administration in a browser frame](docs/screenshots/admin-frame.png) |

## Features

<table>
  <tr>
    <td align="center" width="33%">
      <strong>🛡️ Administrator</strong><br>
      Django admin for users, student profiles, subjects, enrolments, timetable slots, examination results, fee accounts, and announcements.
    </td>
    <td align="center" width="33%">
      <strong>🎓 Student</strong><br>
      Signed-in portal for the dashboard, profile, timetable, subjects, results, fees, and announcements linked to that student’s own record.
    </td>
    <td align="center" width="33%">
      <strong>📚 Teacher</strong><br>
      Subject and timetable rows already store a teacher name. A dedicated teacher sign-in is on the roadmap.
    </td>
  </tr>
  <tr>
    <td align="center">
      <strong>📋 Dashboard</strong><br>
      Admission number, subject count, published results, fee status, and the latest notices.
    </td>
    <td align="center">
      <strong>🗓️ Class timetable</strong><br>
      Weekday slots with time, subject, teacher, and room for the student’s class.
    </td>
    <td align="center">
      <strong>💳 Fee status</strong><br>
      Total billed, amount paid, balance, status, and last payment date. Records are maintained by administration.
    </td>
  </tr>
</table>

## Tech stack

<p align="center">
  <img src="https://skillicons.dev/icons?i=py,django,sqlite,html,css" alt="Python, Django, SQLite, HTML, and CSS">
</p>

The portal is Python 3.12 and Django 6.1, with SQLite for local data, HTML templates, and CSS. `python-dotenv` loads local environment variables from `.env`.

## Project structure

```text
djangoschoolms/
├── manage.py
├── requirements.txt
├── .env.example
├── School/                 Project settings and URL routing
├── student/                Portal app, models, views, templates, and admin
│   ├── management/commands/seed_demo.py
│   ├── static/student/css/style.css
│   └── templates/
└── docs/
    ├── banner.svg          Profile and README banner
    ├── social-preview.png  Repository social preview
    └── screenshots/        Local captures and browser-frame mockups
```

<details>
<summary><strong>Getting started</strong></summary>

1. Clone the repository and enter the project directory.

```bash
git clone https://github.com/paulosamo/djangoschoolms.git
cd djangoschoolms
```

2. Create a virtual environment and install dependencies.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

3. Copy the example environment file and set a unique secret key.

```bash
cp .env.example .env
```

Edit `.env` and replace `DJANGO_SECRET_KEY` with a long random value. Keep `DJANGO_DEBUG=True` for local development. `DJANGO_ALLOWED_HOSTS` accepts a comma-separated list of hosts.

4. Apply migrations and start the development server.

```bash
python manage.py migrate
python manage.py runserver
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/). The local SQLite database file `db.sqlite3` is created on migrate and is ignored by Git.

### Demo seed data

Load sample users and school records:

```bash
python manage.py seed_demo
```

The command is safe to run more than once. It creates or refreshes:

| Role | Username | Password |
| --- | --- | --- |
| Administrator | `admin` | `SchoolAdmin123!` |
| Student | `student` | `StudentDemo123!` |

These credentials are for local demonstration only. Change them before any shared or production deployment.

Useful URLs after seeding:

- Student portal: [http://127.0.0.1:8000/student/](http://127.0.0.1:8000/student/)
- Student sign in: [http://127.0.0.1:8000/accounts/login/](http://127.0.0.1:8000/accounts/login/)
- Administration: [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)

### Checks

```bash
python manage.py check
python manage.py test
```

</details>

## Roadmap

- [ ] Teacher and parent roles
- [ ] Attendance tracking
- [ ] Downloadable report cards
- [ ] Online fee payment records
- [ ] Email notices for announcements and fee reminders

---

<p align="center">
  Built by <a href="https://paulosamo.vercel.app"><strong>Paul Osamo</strong></a><br>
  Paul Nyariki · Android &amp; web developer · Kenya<br>
  <a href="https://github.com/paulosamo">github.com/paulosamo</a>
</p>
