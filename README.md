<p align="center">
  <img src="docs/banner.svg" alt="School Management System — profile, timetable, results, fees, and school notices. By Paul Osamo." width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Django%20School%20MS-Mwangaza%20Academy-6d28d9?style=for-the-badge" alt="Django School MS Mwangaza Academy">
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
  School Management System is a Django portal for Mwangaza Academy.<br>
  Administrators, teachers, students, and parents sign in to manage classes,<br>
  timetables, results, fees, attendance, and school announcements.
</p>

<p align="center">
  <em>Demo names, scores, and fee figures are sample data for trying every role.</em>
</p>

<p align="center">
  <img src="docs/screenshots/hero-devices.jpg" alt="Student dashboard on desktop in a browser frame, beside the same dashboard on mobile" width="100%">
</p>

## Screenshots

Captured from a local run after `python manage.py seed_demo`.

| Portal home | Sign in |
| --- | --- |
| ![Mwangaza Academy home in a browser frame](docs/screenshots/portal-home-frame.png) | ![Portal sign in with demo accounts in a browser frame](docs/screenshots/student-login-frame.png) |

| Student dashboard | Profile |
| --- | --- |
| ![Student dashboard in a browser frame](docs/screenshots/dashboard-frame.png) | ![Student profile in a browser frame](docs/screenshots/profile-frame.png) |

| Timetable | Registered subjects |
| --- | --- |
| ![Class timetable in a browser frame](docs/screenshots/timetable-frame.png) | ![Registered subjects in a browser frame](docs/screenshots/subjects-frame.png) |

| Examination results | Fee statement |
| --- | --- |
| ![Examination results in a browser frame](docs/screenshots/results-frame.png) | ![Fee statement in a browser frame](docs/screenshots/fees-frame.png) |

| Attendance | Announcements |
| --- | --- |
| ![Student attendance in a browser frame](docs/screenshots/attendance-frame.png) | ![School announcements in a browser frame](docs/screenshots/announcements-frame.png) |

| Teacher results | Parent dashboard |
| --- | --- |
| ![Teacher results entry in a browser frame](docs/screenshots/teacher-results-frame.png) | ![Parent dashboard in a browser frame](docs/screenshots/parent-dashboard-frame.png) |

| Staff dashboard | Administration |
| --- | --- |
| ![Staff dashboard in a browser frame](docs/screenshots/staff-dashboard-frame.png) | ![Django administration in a browser frame](docs/screenshots/admin-frame.png) |

## Features

<table>
  <tr>
    <td align="center" width="25%">
      <strong>🛡️ Administrator</strong><br>
      Staff dashboard and Django admin for classes, streams, students, teachers, parents, subjects, timetable, exams, fees, attendance, and announcements.
    </td>
    <td align="center" width="25%">
      <strong>📚 Teacher</strong><br>
      Sign in to see assigned classes, enter examination results, and record daily attendance for those classes.
    </td>
    <td align="center" width="25%">
      <strong>🎓 Student</strong><br>
      Own dashboard, profile, subjects, timetable, results, printable report card, fees, attendance, and announcements.
    </td>
    <td align="center" width="25%">
      <strong>👪 Parent</strong><br>
      Follow each linked child's overview, results, fees, attendance, and timetable.
    </td>
  </tr>
  <tr>
    <td align="center">
      <strong>📋 Dashboard</strong><br>
      Today's timetable, latest results, fee balance, attendance, and the newest notices for the signed-in student.
    </td>
    <td align="center">
      <strong>🗓️ Class timetable</strong><br>
      Weekday slots with time, subject, teacher, and room for the student's stream.
    </td>
    <td align="center">
      <strong>💳 Fees</strong><br>
      Term invoices, M-Pesa and bank payments, and the outstanding balance. Administration records the payments.
    </td>
    <td align="center">
      <strong>📝 Results</strong><br>
      Term filters, KCSE-style grades, averages, and a printable report card.
    </td>
  </tr>
</table>

## Tech stack

<p align="center">
  <img src="https://skillicons.dev/icons?i=py,django,sqlite,html,css" alt="Python, Django, SQLite, HTML, and CSS">
</p>

The portal is Python 3.12 and Django 6.1, with SQLite for local data, HTML templates, and CSS. `python-dotenv` loads local environment variables from `.env`. A `DATABASE_URL` can point production at PostgreSQL.

## Project structure

```text
djangoschoolms/
├── manage.py
├── requirements.txt
├── .env.example
├── School/                 Project settings and URL routing
├── student/                Portal app, models, views, templates, and admin
│   ├── management/commands/seed_demo.py
│   ├── static/student/css/app.css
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

Edit `.env` and replace `DJANGO_SECRET_KEY` with a long random value. Keep `DJANGO_DEBUG=True` for local development. `DJANGO_ALLOWED_HOSTS` accepts a comma-separated list of hosts. Leave `DATABASE_URL` empty to use SQLite locally.

4. Apply migrations, load the demo school, and start the development server.

```bash
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/). The local SQLite database file `db.sqlite3` is created on migrate and is ignored by Git.

### Demo seed data

Load sample users and school records:

```bash
python manage.py seed_demo
```

The command is safe to run more than once. It creates or refreshes these public demo logins:

| Role | Username | Password |
| --- | --- | --- |
| Administrator | `admin.mwangaza` | `MwangazaAdmin!26` |
| Teacher | `teacher.achieng` | `MwangazaTeach!26` |
| Student | `student.wanjiru` | `MwangazaLearn!26` |
| Parent | `parent.otieno` | `MwangazaHome!26` |

These credentials are for demonstration only. The login page lists the same usernames.

Useful URLs after seeding:

- Home: [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
- Sign in: [http://127.0.0.1:8000/login/](http://127.0.0.1:8000/login/)
- Student dashboard: [http://127.0.0.1:8000/student/dashboard/](http://127.0.0.1:8000/student/dashboard/)
- Teacher portal: [http://127.0.0.1:8000/teacher/](http://127.0.0.1:8000/teacher/)
- Parent portal: [http://127.0.0.1:8000/parent/](http://127.0.0.1:8000/parent/)
- Staff dashboard: [http://127.0.0.1:8000/staff/](http://127.0.0.1:8000/staff/)
- Administration: [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)

### Checks

```bash
python manage.py check
python manage.py test
```

</details>

## Roadmap

- [x] Teacher and parent roles
- [x] Attendance tracking
- [x] Downloadable report cards
- [x] Online fee payment records
- [ ] Email notices for announcements and fee reminders

---

<p align="center">
  Built by <a href="https://paulosamo.vercel.app"><strong>Paul Osamo</strong></a><br>
  Paul Nyariki · Android &amp; web developer · Kenya<br>
  <a href="https://github.com/paulosamo">github.com/paulosamo</a>
</p>
