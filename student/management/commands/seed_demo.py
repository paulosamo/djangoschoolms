from datetime import date, datetime, time, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from student.demo import DEMO_PASSWORDS

from student.models import (
    AcademicPeriod,
    Announcement,
    Attendance,
    Exam,
    ExamResult,
    FeeStructure,
    Invoice,
    Parent,
    Payment,
    Profile,
    SchoolClass,
    Stream,
    Student,
    Subject,
    SubjectRegistration,
    Teacher,
    TimetableSlot,
)

User = get_user_model()


SUBJECTS = [
    ("ENG", "English", True),
    ("KIS", "Kiswahili", True),
    ("MAT", "Mathematics", True),
    ("BIO", "Biology", True),
    ("CHE", "Chemistry", True),
    ("PHY", "Physics", False),
    ("HIS", "History and Government", False),
    ("GEO", "Geography", False),
    ("CRE", "Christian Religious Education", False),
    ("BST", "Business Studies", False),
    ("CMP", "Computer Studies", False),
    ("AGR", "Agriculture", False),
]

TEACHERS = [
    ("TSC/441201", "teacher.achieng", "Achieng", "Otieno", ["ENG", "HIS"], "F"),
    ("TSC/441202", "teacher.mwangi", "Peter", "Mwangi", ["MAT", "PHY"], "M"),
    ("TSC/441203", "teacher.wanjala", "Grace", "Wanjala", ["KIS", "CRE"], "F"),
    ("TSC/441204", "teacher.kiprop", "Daniel", "Kiprop", ["BIO", "AGR"], "M"),
    ("TSC/441205", "teacher.njeri", "Faith", "Njeri", ["CHE", "CMP"], "F"),
    ("TSC/441206", "teacher.hassan", "Omar", "Hassan", ["GEO", "BST"], "M"),
]

STUDENTS = [
    ("MWA/2026/014", "student.wanjiru", "Wanjiru", "Kamau", "F", date(2010, 3, 12), "Form 2", "East", "Mary Kamau", "+254712000014"),
    ("MWA/2026/015", "student.otieno", "Brian", "Otieno", "M", date(2010, 7, 4), "Form 2", "East", "James Otieno", "+254712000015"),
    ("MWA/2026/016", "student.chebet", "Chebet", "Koech", "F", date(2010, 1, 22), "Form 2", "East", "Ruth Koech", "+254712000016"),
    ("MWA/2026/017", "student.mutiso", "Mutiso", "Kioko", "M", date(2010, 11, 9), "Form 2", "East", "Ann Kioko", "+254712000017"),
    ("MWA/2026/021", "student.auma", "Auma", "Onyango", "F", date(2010, 5, 18), "Form 2", "West", "Joseph Onyango", "+254712000021"),
    ("MWA/2026/022", "student.barasa", "Barasa", "Wekesa", "M", date(2010, 8, 30), "Form 2", "West", "Janet Wekesa", "+254712000022"),
    ("MWA/2026/031", "student.halima", "Halima", "Abdi", "F", date(2009, 2, 14), "Form 3", "East", "Fatuma Abdi", "+254712000031"),
    ("MWA/2026/032", "student.kiprotich", "Kiprotich", "Langat", "M", date(2009, 9, 1), "Form 3", "East", "David Langat", "+254712000032"),
    ("MWA/2026/001", "student.njoki", "Njoki", "Wambui", "F", date(2011, 4, 7), "Form 1", "East", "Peter Wambui", "+254712000001"),
    ("MWA/2026/041", "student.achieng", "Achieng", "Atieno", "F", date(2008, 6, 19), "Form 4", "East", "Rose Atieno", "+254712000041"),
]

PERIODS = [
    (1, time(8, 0), time(8, 40)),
    (2, time(8, 40), time(9, 20)),
    (3, time(9, 40), time(10, 20)),
    (4, time(10, 20), time(11, 0)),
    (5, time(11, 20), time(12, 0)),
    (6, time(14, 0), time(14, 40)),
    (7, time(14, 40), time(15, 20)),
]

# day, period, subject code, teacher username, room
FORM2_EAST_GRID = [
    (1, 1, "MAT", "teacher.mwangi", "Room 12"),
    (1, 2, "ENG", "teacher.achieng", "Room 12"),
    (1, 3, "BIO", "teacher.kiprop", "Lab 1"),
    (1, 4, "KIS", "teacher.wanjala", "Room 12"),
    (1, 5, "CHE", "teacher.njeri", "Lab 2"),
    (1, 6, "HIS", "teacher.achieng", "Room 12"),
    (1, 7, "CMP", "teacher.njeri", "ICT Lab"),
    (2, 1, "ENG", "teacher.achieng", "Room 12"),
    (2, 2, "MAT", "teacher.mwangi", "Room 12"),
    (2, 3, "PHY", "teacher.mwangi", "Lab 3"),
    (2, 4, "GEO", "teacher.hassan", "Room 12"),
    (2, 5, "KIS", "teacher.wanjala", "Room 12"),
    (2, 6, "BST", "teacher.hassan", "Room 12"),
    (2, 7, "CRE", "teacher.wanjala", "Room 12"),
    (3, 1, "KIS", "teacher.wanjala", "Room 12"),
    (3, 2, "CHE", "teacher.njeri", "Lab 2"),
    (3, 3, "MAT", "teacher.mwangi", "Room 12"),
    (3, 4, "ENG", "teacher.achieng", "Room 12"),
    (3, 5, "BIO", "teacher.kiprop", "Lab 1"),
    (3, 6, "AGR", "teacher.kiprop", "Farm plot"),
    (3, 7, "HIS", "teacher.achieng", "Room 12"),
    (4, 1, "BIO", "teacher.kiprop", "Lab 1"),
    (4, 2, "MAT", "teacher.mwangi", "Room 12"),
    (4, 3, "ENG", "teacher.achieng", "Room 12"),
    (4, 4, "CHE", "teacher.njeri", "Lab 2"),
    (4, 5, "GEO", "teacher.hassan", "Room 12"),
    (4, 6, "CMP", "teacher.njeri", "ICT Lab"),
    (4, 7, "KIS", "teacher.wanjala", "Room 12"),
    (5, 1, "MAT", "teacher.mwangi", "Room 12"),
    (5, 2, "PHY", "teacher.mwangi", "Lab 3"),
    (5, 3, "KIS", "teacher.wanjala", "Room 12"),
    (5, 4, "ENG", "teacher.achieng", "Room 12"),
    (5, 5, "BST", "teacher.hassan", "Room 12"),
    (5, 6, "CRE", "teacher.wanjala", "Room 12"),
    (5, 7, "AGR", "teacher.kiprop", "Farm plot"),
]


class Command(BaseCommand):
    help = "Load realistic Kenyan-school demo data for Mwangaza Academy."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Delete existing school records before seeding.",
        )
        parser.add_argument(
            "--if-empty",
            action="store_true",
            help="Seed only when the database has no users yet.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options["if_empty"] and User.objects.exists():
            self.stdout.write("Demo data already present. Skipping seed.")
            return
        self.passwords = DEMO_PASSWORDS
        self.reset_passwords = options["reset"]
        if options["reset"]:
            self._reset()

        self._admin()
        self._periods()
        classes = self._classes()
        subjects = self._subjects()
        teachers = self._teachers(subjects)
        streams = self._streams(classes, teachers)
        students = self._students(streams)
        self._parents(students)
        self._registrations(students, subjects)
        self._timetable(streams, subjects, teachers)
        self._exams_and_results(students, subjects, teachers)
        self._fees(classes, students)
        self._attendance(students, teachers)
        self._announcements(streams)

        self.stdout.write(self.style.SUCCESS("Demo data is ready for Mwangaza Academy."))

    def _reset(self):
        Payment.objects.all().delete()
        Invoice.objects.all().delete()
        FeeStructure.objects.all().delete()
        ExamResult.objects.all().delete()
        Exam.objects.all().delete()
        Attendance.objects.all().delete()
        TimetableSlot.objects.all().delete()
        SubjectRegistration.objects.all().delete()
        Announcement.objects.all().delete()
        Parent.objects.all().delete()
        Student.objects.all().delete()
        Teacher.objects.all().delete()
        Stream.objects.all().delete()
        SchoolClass.objects.all().delete()
        Subject.objects.all().delete()
        AcademicPeriod.objects.all().delete()
        User.objects.filter(username__in=[
            "admin.mwangaza",
            "teacher.achieng",
            "teacher.mwangi",
            "teacher.wanjala",
            "teacher.kiprop",
            "teacher.njeri",
            "teacher.hassan",
            "student.wanjiru",
            "student.otieno",
            "student.chebet",
            "student.mutiso",
            "student.auma",
            "student.barasa",
            "student.halima",
            "student.kiprotich",
            "student.njoki",
            "student.achieng",
            "parent.otieno",
        ]).delete()
        User.objects.filter(is_superuser=False).delete()

    def _user(self, username, first, last, password, role, email, staff=False, superuser=False):
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                "first_name": first,
                "last_name": last,
                "email": email,
                "is_staff": staff or superuser,
                "is_superuser": superuser,
            },
        )
        user.first_name = first
        user.last_name = last
        user.email = email
        user.is_staff = staff or superuser
        user.is_superuser = superuser
        if created or self.reset_passwords:
            user.set_password(password)
        user.save()
        Profile.objects.update_or_create(
            user=user,
            defaults={"role": role, "phone": ""},
        )
        return user

    def _admin(self):
        self._user(
            "admin.mwangaza",
            "Paul",
            "Osamo",
            self.passwords["admin"],
            Profile.Role.ADMIN,
            "bursar@mwangaza.sc.ke",
            staff=True,
            superuser=True,
        )

    def _periods(self):
        AcademicPeriod.objects.update_or_create(
            year=2026, term=1, defaults={"is_current": False, "starts_on": date(2026, 1, 6), "ends_on": date(2026, 4, 2)}
        )
        AcademicPeriod.objects.update_or_create(
            year=2026, term=2, defaults={"is_current": False, "starts_on": date(2026, 4, 27), "ends_on": date(2026, 8, 7)}
        )
        AcademicPeriod.objects.update_or_create(
            year=2026, term=3, defaults={"is_current": True, "starts_on": date(2026, 8, 24), "ends_on": date(2026, 11, 20)}
        )

    def _classes(self):
        classes = {}
        for level in range(1, 5):
            school_class, _ = SchoolClass.objects.update_or_create(
                name=f"Form {level}",
                defaults={"level": level, "academic_year": 2026},
            )
            classes[school_class.name] = school_class
        return classes

    def _subjects(self):
        subjects = {}
        for code, name, compulsory in SUBJECTS:
            subject, _ = Subject.objects.update_or_create(
                code=code,
                defaults={"name": name, "is_compulsory": compulsory},
            )
            subjects[code] = subject
        return subjects

    def _teachers(self, subjects):
        teachers = {}
        for employee, username, first, last, codes, _gender in TEACHERS:
            user = self._user(
                username,
                first,
                last,
                self.passwords["teacher"],
                Profile.Role.TEACHER,
                f"{username}@mwangaza.sc.ke",
                staff=True,
            )
            teacher, _ = Teacher.objects.update_or_create(
                user=user,
                defaults={"employee_number": employee, "phone": "+254700441200"},
            )
            teacher.subjects.set([subjects[code] for code in codes])
            teachers[username] = teacher
        return teachers

    def _streams(self, classes, teachers):
        specs = [
            ("Form 1", "East", "teacher.wanjala"),
            ("Form 2", "East", "teacher.achieng"),
            ("Form 2", "West", "teacher.mwangi"),
            ("Form 3", "East", "teacher.kiprop"),
            ("Form 4", "East", "teacher.njeri"),
        ]
        streams = {}
        for class_name, stream_name, teacher_username in specs:
            stream, _ = Stream.objects.update_or_create(
                school_class=classes[class_name],
                name=stream_name,
                defaults={"class_teacher": teachers[teacher_username]},
            )
            streams[(class_name, stream_name)] = stream
        for teacher in teachers.values():
            teacher.streams.set(list(streams.values()))
        return streams

    def _students(self, streams):
        students = []
        for admission, username, first, last, gender, dob, class_name, stream_name, guardian, phone in STUDENTS:
            user = self._user(
                username,
                first,
                last,
                self.passwords["student"],
                Profile.Role.STUDENT,
                f"{username}@mwangaza.sc.ke",
            )
            student, _ = Student.objects.update_or_create(
                user=user,
                defaults={
                    "admission_number": admission,
                    "stream": streams[(class_name, stream_name)],
                    "date_of_birth": dob,
                    "gender": gender,
                    "guardian_name": guardian,
                    "guardian_phone": phone,
                    "address": "Nairobi, Kenya",
                    "admitted_on": date(2024, 1, 8) if class_name != "Form 1" else date(2026, 1, 6),
                },
            )
            students.append(student)
        return students

    def _parents(self, students):
        user = self._user(
            "parent.otieno",
            "James",
            "Otieno",
            self.passwords["parent"],
            Profile.Role.PARENT,
            "james.otieno@example.com",
        )
        parent, _ = Parent.objects.update_or_create(
            user=user, defaults={"phone": "+254712000015"}
        )
        brian = next(s for s in students if s.user.username == "student.otieno")
        wanjiru = next(s for s in students if s.user.username == "student.wanjiru")
        parent.students.set([brian, wanjiru])

    def _registrations(self, students, subjects):
        optional_sets = {
            "student.wanjiru": ["PHY", "HIS", "CMP"],
            "student.otieno": ["PHY", "GEO", "BST"],
            "student.chebet": ["HIS", "CRE", "AGR"],
            "student.mutiso": ["PHY", "GEO", "CMP"],
            "student.auma": ["HIS", "BST", "CRE"],
            "student.barasa": ["PHY", "AGR", "GEO"],
            "student.halima": ["PHY", "HIS", "CMP"],
            "student.kiprotich": ["GEO", "BST", "AGR"],
            "student.njoki": ["HIS", "CRE", "AGR"],
            "student.achieng": ["PHY", "CMP", "BST"],
        }
        compulsory = [s for s in subjects.values() if s.is_compulsory]
        for student in students:
            chosen = compulsory + [subjects[code] for code in optional_sets[student.user.username]]
            for subject in chosen:
                SubjectRegistration.objects.get_or_create(
                    student=student,
                    subject=subject,
                    academic_year=2026,
                )

    def _timetable(self, streams, subjects, teachers):
        east = streams[("Form 2", "East")]
        period_map = {period: (start, end) for period, start, end in PERIODS}
        for day, period, code, username, room in FORM2_EAST_GRID:
            start, end = period_map[period]
            TimetableSlot.objects.update_or_create(
                stream=east,
                day_of_week=day,
                period=period,
                defaults={
                    "subject": subjects[code],
                    "teacher": teachers[username],
                    "start_time": start,
                    "end_time": end,
                    "room": room,
                },
            )
        # A shorter grid for the other streams so every class has a timetable.
        other_subjects = ["MAT", "ENG", "KIS", "BIO", "CHE"]
        other_teachers = [
            "teacher.mwangi",
            "teacher.achieng",
            "teacher.wanjala",
            "teacher.kiprop",
            "teacher.njeri",
        ]
        for key, stream in streams.items():
            if key == ("Form 2", "East"):
                continue
            for day in range(1, 6):
                for index, period in enumerate(range(1, 6)):
                    start, end = period_map[period]
                    TimetableSlot.objects.update_or_create(
                        stream=stream,
                        day_of_week=day,
                        period=period,
                        defaults={
                            "subject": subjects[other_subjects[index]],
                            "teacher": teachers[other_teachers[index]],
                            "start_time": start,
                            "end_time": end,
                            "room": f"{stream.school_class.name[-1]}{stream.name[0]}",
                        },
                    )

    def _exams_and_results(self, students, subjects, teachers):
        exams = []
        specs = [
            ("Term 1 CAT", Exam.ExamType.CAT, 1, date(2026, 2, 16)),
            ("Term 1 End Term", Exam.ExamType.ENDTERM, 1, date(2026, 3, 23)),
            ("Term 2 Midterm", Exam.ExamType.MIDTERM, 2, date(2026, 6, 15)),
            ("Term 2 End Term", Exam.ExamType.ENDTERM, 2, date(2026, 7, 27)),
            ("Term 3 CAT", Exam.ExamType.CAT, 3, date(2026, 9, 21)),
            ("Term 3 End Term", Exam.ExamType.ENDTERM, 3, date(2026, 11, 9)),
        ]
        for name, exam_type, term, starts in specs:
            exam, _ = Exam.objects.update_or_create(
                name=name,
                academic_year=2026,
                term=term,
                defaults={"exam_type": exam_type, "starts_on": starts},
            )
            exams.append(exam)

        base_marks = {
            "student.wanjiru": 78,
            "student.otieno": 64,
            "student.chebet": 71,
            "student.mutiso": 58,
            "student.auma": 69,
            "student.barasa": 55,
            "student.halima": 82,
            "student.kiprotich": 61,
            "student.njoki": 66,
            "student.achieng": 74,
        }
        teacher_for = {}
        for teacher in teachers.values():
            for subject in teacher.subjects.all():
                teacher_for[subject.code] = teacher

        for student in students:
            registrations = SubjectRegistration.objects.filter(
                student=student, academic_year=2026
            ).select_related("subject")
            for exam in exams:
                for offset, registration in enumerate(registrations):
                    marks = (
                        base_marks[student.user.username]
                        + ((offset * 3 + exam.term + exam.id) % 11)
                        - 4
                        + (2 if exam.exam_type == Exam.ExamType.ENDTERM else 0)
                    )
                    marks = max(32, min(96, marks))
                    ExamResult.objects.update_or_create(
                        exam=exam,
                        student=student,
                        subject=registration.subject,
                        defaults={
                            "marks": Decimal(marks),
                            "recorded_by": teacher_for.get(registration.subject.code),
                            "remarks": "Consistent effort" if marks >= 60 else "Needs more practice",
                        },
                    )

    def _fees(self, classes, students):
        amounts = {
            "Form 1": Decimal("48500.00"),
            "Form 2": Decimal("51200.00"),
            "Form 3": Decimal("53800.00"),
            "Form 4": Decimal("56400.00"),
        }
        due = {1: date(2026, 1, 20), 2: date(2026, 5, 12), 3: date(2026, 9, 8)}
        for class_name, school_class in classes.items():
            for term in (1, 2, 3):
                FeeStructure.objects.update_or_create(
                    school_class=school_class,
                    academic_year=2026,
                    term=term,
                    name="Tuition, activity and lunch",
                    defaults={"amount": amounts[class_name]},
                )
        paid_fraction = {
            "student.wanjiru": {1: Decimal("1.00"), 2: Decimal("1.00"), 3: Decimal("0.60")},
            "student.otieno": {1: Decimal("1.00"), 2: Decimal("0.75"), 3: Decimal("0.40")},
        }
        for student in students:
            amount = amounts[student.stream.school_class.name]
            fractions = paid_fraction.get(
                student.user.username,
                {1: Decimal("1.00"), 2: Decimal("1.00"), 3: Decimal("0.50")},
            )
            for term in (1, 2, 3):
                invoice, _ = Invoice.objects.update_or_create(
                    student=student,
                    academic_year=2026,
                    term=term,
                    description="Tuition, activity and lunch",
                    defaults={"amount": amount, "due_date": due[term], "issued_on": due[term] - timedelta(days=14)},
                )
                invoice.payments.all().delete()
                paid = (amount * fractions[term]).quantize(Decimal("0.01"))
                if paid > 0:
                    Payment.objects.create(
                        invoice=invoice,
                        amount=paid,
                        method=Payment.Method.MPESA if term != 2 else Payment.Method.BANK,
                        reference=f"QK{student.admission_number[-3:]}{term}2026",
                        paid_on=due[term] + timedelta(days=3),
                    )

    def _attendance(self, students, teachers):
        teacher = teachers["teacher.achieng"]
        start = date(2026, 11, 2)
        school_days = []
        day = start
        while len(school_days) < 15:
            if day.weekday() < 5:
                school_days.append(day)
            day += timedelta(days=1)
        for student in students:
            for index, day in enumerate(school_days):
                status = Attendance.Status.PRESENT
                if student.user.username == "student.mutiso" and index in {3, 8}:
                    status = Attendance.Status.ABSENT
                elif student.user.username == "student.wanjiru" and index == 6:
                    status = Attendance.Status.LATE
                elif index == 11 and student.stream.name == "West":
                    status = Attendance.Status.EXCUSED
                Attendance.objects.update_or_create(
                    student=student,
                    date=day,
                    defaults={"status": status, "recorded_by": teacher},
                )
            today = timezone.localdate()
            if today.weekday() < 5:
                Attendance.objects.update_or_create(
                    student=student,
                    date=today,
                    defaults={
                        "status": Attendance.Status.PRESENT,
                        "recorded_by": teacher,
                    },
                )

    def _announcements(self, streams):
        admin = User.objects.filter(username="admin.mwangaza").first()
        items = [
            (
                "Term 3 closing and prize giving",
                "Prize giving is on Friday 20 November in the main hall. Parents are invited from 9:00 a.m.",
                Announcement.Audience.ALL,
                None,
                datetime(2026, 11, 2, 8, 0),
            ),
            (
                "Holiday assignment: Form 2 East",
                "Complete the mathematics holiday package and the English novel response before opening day.",
                Announcement.Audience.CLASS,
                streams[("Form 2", "East")],
                datetime(2026, 11, 18, 14, 30),
            ),
            (
                "Fee balance reminder",
                "Term 3 balances should be cleared at the accounts office or by M-Pesa Paybill 522100.",
                Announcement.Audience.ALL,
                None,
                datetime(2026, 12, 4, 9, 15),
            ),
            (
                "Form 2 West games practice",
                "Hockey and football practice continues on Tuesday and Thursday from 4:00 p.m.",
                Announcement.Audience.CLASS,
                streams[("Form 2", "West")],
                datetime(2026, 12, 8, 11, 0),
            ),
        ]
        for title, body, audience, stream, published in items:
            Announcement.objects.update_or_create(
                title=title,
                defaults={
                    "body": body,
                    "audience": audience,
                    "stream": stream,
                    "created_by": admin,
                    "published_at": timezone.make_aware(published),
                    "is_published": True,
                },
            )
