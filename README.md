# Django School MS

Django School MS is a school management student portal built with Python and Django. Students sign in to view their profile, class timetable, registered subjects, examination results, fee status, and school announcements. Administrators manage those records through the Django admin.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-6.1-092E20?logo=django&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![HTML](https://img.shields.io/badge/HTML-Templates-E34F26?logo=html5&logoColor=white)
![CSS](https://img.shields.io/badge/CSS-Portal%20UI-1572B6?logo=css3&logoColor=white)

## Features

### Roles

- **Student** — signs in to the portal and views records linked to their own profile.
- **Administrator** — uses Django admin to manage users, student profiles, subjects, enrolments, timetable slots, examination results, fee accounts, and announcements.

### Modules

- Student dashboard with admission details, subject count, published results, fee status, and recent notices
- Student profile and personal details
- Class timetable
- Registered subjects
- Examination results
- Fee payment status
- School announcements
- Django admin for academic and finance records

## Screenshots

Captured from a local run after `python manage.py seed_demo`.

| Portal home | Student sign in |
| --- | --- |
| ![Student portal home](docs/screenshots/portal-home.png) | ![Student sign in](docs/screenshots/student-login.png) |

| Dashboard | Profile |
| --- | --- |
| ![Student dashboard](docs/screenshots/dashboard.png) | ![Student profile](docs/screenshots/profile.png) |

| Timetable | Registered subjects |
| --- | --- |
| ![Class timetable](docs/screenshots/timetable.png) | ![Registered subjects](docs/screenshots/subjects.png) |

| Examination results | Fee payment status |
| --- | --- |
| ![Examination results](docs/screenshots/results.png) | ![Fee payment status](docs/screenshots/fees.png) |

| Announcements | Administration |
| --- | --- |
| ![School announcements](docs/screenshots/announcements.png) | ![Django administration](docs/screenshots/admin.png) |

## Tech stack

- Python 3.12
- Django 6.1
- SQLite
- HTML templates and CSS
- `python-dotenv` for local environment variables

## Setup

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

## Demo seed data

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

## Checks

```bash
python manage.py check
python manage.py test
```

## Roadmap

- Teacher and parent roles
- Attendance tracking
- Downloadable report cards
- Online fee payment records
- Email notices for announcements and fee reminders

## Author

**Paul Nyariki (Paul Osamo)**  
Android and web developer, Kenya

- Portfolio: [https://paulosamo.github.io](https://paulosamo.github.io)
- GitHub: [https://github.com/paulosamo](https://github.com/paulosamo)
