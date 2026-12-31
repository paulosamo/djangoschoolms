from datetime import date, time
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from student.models import (
    AcademicPeriod,
    Announcement,
    Attendance,
    Exam,
    ExamResult,
    Invoice,
    Parent,
    Payment,
    Profile,
    SchoolClass,
    Stream,
    Student,
    Subject,
    Teacher,
    TimetableSlot,
    grade_for_marks,
)

User = get_user_model()


class SchoolFixtureMixin:
    def setUp(self):
        self.period = AcademicPeriod.objects.create(year=2026, term=3, is_current=True)
        self.form2 = SchoolClass.objects.create(name="Form 2", level=2, academic_year=2026)
        self.math = Subject.objects.create(code="MAT", name="Mathematics", is_compulsory=True)
        self.history = Subject.objects.create(code="HIS", name="History", is_compulsory=False)

        self.admin_user = User.objects.create_superuser(
            "admin.mwangaza", "admin@example.com", "TestAdmin!234"
        )
        self.admin_user.profile.role = Profile.Role.ADMIN
        self.admin_user.profile.save()

        self.teacher_user = User.objects.create_user(
            "teacher.achieng", password="TestTeach!234", first_name="Achieng", last_name="Otieno"
        )
        self.teacher_user.profile.role = Profile.Role.TEACHER
        self.teacher_user.profile.save()
        self.teacher = Teacher.objects.create(
            user=self.teacher_user, employee_number="TSC/1", phone="+254700000001"
        )

        self.other_teacher_user = User.objects.create_user(
            "teacher.mwangi", password="TestTeach!234"
        )
        self.other_teacher_user.profile.role = Profile.Role.TEACHER
        self.other_teacher_user.profile.save()
        self.other_teacher = Teacher.objects.create(
            user=self.other_teacher_user, employee_number="TSC/2"
        )

        self.east = Stream.objects.create(
            school_class=self.form2, name="East", class_teacher=self.teacher
        )
        self.west = Stream.objects.create(school_class=self.form2, name="West")
        self.teacher.subjects.add(self.math, self.history)
        self.teacher.streams.add(self.east)
        self.other_teacher.subjects.add(self.math)
        self.other_teacher.streams.add(self.west)

        self.student_user = User.objects.create_user(
            "student.wanjiru",
            password="TestLearn!234",
            first_name="Wanjiru",
            last_name="Kamau",
        )
        self.student_user.profile.role = Profile.Role.STUDENT
        self.student_user.profile.save()
        self.student = Student.objects.create(
            user=self.student_user,
            admission_number="MWA/2026/014",
            stream=self.east,
            date_of_birth=date(2010, 3, 12),
            gender=Student.Gender.FEMALE,
            guardian_name="Mary Kamau",
            guardian_phone="+254712000014",
        )

        self.other_student_user = User.objects.create_user(
            "student.auma", password="TestLearn!234", first_name="Auma", last_name="Onyango"
        )
        self.other_student_user.profile.role = Profile.Role.STUDENT
        self.other_student_user.profile.save()
        self.other_student = Student.objects.create(
            user=self.other_student_user,
            admission_number="MWA/2026/021",
            stream=self.west,
            date_of_birth=date(2010, 5, 18),
            gender=Student.Gender.FEMALE,
            guardian_name="Joseph Onyango",
            guardian_phone="+254712000021",
        )

        self.parent_user = User.objects.create_user(
            "parent.otieno", password="TestHome!234", first_name="James", last_name="Otieno"
        )
        self.parent_user.profile.role = Profile.Role.PARENT
        self.parent_user.profile.save()
        self.parent = Parent.objects.create(user=self.parent_user, phone="+254712000015")
        self.parent.students.add(self.student)

        self.exam = Exam.objects.create(
            name="Term 3 CAT",
            exam_type=Exam.ExamType.CAT,
            academic_year=2026,
            term=3,
        )
        self.result = ExamResult.objects.create(
            exam=self.exam,
            student=self.student,
            subject=self.math,
            marks=Decimal("78.00"),
            recorded_by=self.teacher,
        )
        ExamResult.objects.create(
            exam=self.exam,
            student=self.other_student,
            subject=self.math,
            marks=Decimal("61.00"),
        )
        self.invoice = Invoice.objects.create(
            student=self.student,
            academic_year=2026,
            term=3,
            description="Tuition",
            amount=Decimal("51200.00"),
            due_date=date(2026, 9, 8),
        )
        Payment.objects.create(
            invoice=self.invoice,
            amount=Decimal("30000.00"),
            method=Payment.Method.MPESA,
            reference="QK01432026",
        )
        Invoice.objects.create(
            student=self.other_student,
            academic_year=2026,
            term=3,
            description="Tuition",
            amount=Decimal("51200.00"),
            due_date=date(2026, 9, 8),
        )
        Attendance.objects.create(
            student=self.student,
            date=date(2026, 11, 2),
            status=Attendance.Status.PRESENT,
            recorded_by=self.teacher,
        )
        Attendance.objects.create(
            student=self.other_student,
            date=date(2026, 11, 2),
            status=Attendance.Status.ABSENT,
        )
        TimetableSlot.objects.create(
            stream=self.east,
            subject=self.math,
            teacher=self.other_teacher,
            day_of_week=3,
            period=1,
            start_time=time(8, 0),
            end_time=time(8, 40),
            room="Room 12",
        )
        self.school_notice = Announcement.objects.create(
            title="Fee reminder",
            body="Clear Term 3 balances.",
            audience=Announcement.Audience.ALL,
        )
        self.east_notice = Announcement.objects.create(
            title="East holiday work",
            body="Finish the maths package.",
            audience=Announcement.Audience.CLASS,
            stream=self.east,
        )
        self.west_notice = Announcement.objects.create(
            title="West games",
            body="Hockey practice.",
            audience=Announcement.Audience.CLASS,
            stream=self.west,
        )


class ModelTests(SchoolFixtureMixin, TestCase):
    def test_grade_bands(self):
        self.assertEqual(grade_for_marks(80), "A")
        self.assertEqual(grade_for_marks(75), "A-")
        self.assertEqual(grade_for_marks(49), "C-")
        self.assertEqual(grade_for_marks(12), "E")

    def test_result_saves_grade(self):
        self.assertEqual(self.result.grade, "A-")
        ExamResult.objects.update_or_create(
            exam=self.exam,
            student=self.student,
            subject=self.math,
            defaults={"marks": Decimal("81.00")},
        )
        self.result.refresh_from_db()
        self.assertEqual(self.result.grade, "A")

    def test_invoice_balance_and_student_fee_balance(self):
        self.assertEqual(self.invoice.amount_paid, Decimal("30000.00"))
        self.assertEqual(self.invoice.balance, Decimal("21200.00"))
        self.assertEqual(self.student.fee_balance(), Decimal("21200.00"))

    def test_attendance_rate_counts_present(self):
        Attendance.objects.create(
            student=self.student,
            date=date(2026, 11, 3),
            status=Attendance.Status.LATE,
        )
        self.assertEqual(self.student.attendance_rate(), 100.0)

    def test_class_announcement_visibility(self):
        self.assertTrue(self.school_notice.visible_to_student(self.student))
        self.assertTrue(self.east_notice.visible_to_student(self.student))
        self.assertFalse(self.west_notice.visible_to_student(self.student))


class AccessControlTests(SchoolFixtureMixin, TestCase):
    def test_anonymous_redirected_from_dashboard(self):
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)

    def test_student_cannot_open_staff_or_teacher_pages(self):
        self.client.login(username="student.wanjiru", password="TestLearn!234")
        self.assertEqual(self.client.get(reverse("staff_dashboard")).status_code, 302)
        self.assertEqual(self.client.get(reverse("teacher_results")).status_code, 302)

    def test_student_sees_only_own_results_and_fees(self):
        self.client.login(username="student.wanjiru", password="TestLearn!234")
        results = self.client.get(reverse("results"))
        self.assertContains(results, "78")
        self.assertNotContains(results, "61.00")
        fees = self.client.get(reverse("fees"))
        self.assertContains(fees, "21,200.00")
        self.assertNotContains(fees, "MWA/2026/021")

    def test_student_cannot_open_other_class_announcement(self):
        self.client.login(username="student.wanjiru", password="TestLearn!234")
        response = self.client.get(reverse("announcement_detail", args=[self.west_notice.pk]))
        self.assertEqual(response.status_code, 403)
        allowed = self.client.get(reverse("announcement_detail", args=[self.east_notice.pk]))
        self.assertEqual(allowed.status_code, 200)

    def test_teacher_cannot_enter_results_for_another_stream(self):
        self.client.login(username="teacher.achieng", password="TestTeach!234")
        response = self.client.get(
            reverse("teacher_results"),
            {"stream": self.west.id, "exam": self.exam.id, "subject": self.math.id},
        )
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Auma Onyango")

    def test_teacher_can_save_results_for_own_class(self):
        self.client.login(username="teacher.achieng", password="TestTeach!234")
        response = self.client.post(
            reverse("teacher_results"),
            {
                "stream": self.east.id,
                "exam": self.exam.id,
                "subject": self.math.id,
                "save_marks": "1",
                f"marks_{self.student.id}": "81",
                f"remarks_{self.student.id}": "Excellent",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.result.refresh_from_db()
        self.assertEqual(self.result.marks, Decimal("81.00"))
        self.assertEqual(self.result.grade, "A")

    def test_parent_cannot_open_unrelated_child(self):
        self.client.login(username="parent.otieno", password="TestHome!234")
        response = self.client.get(reverse("parent_child", args=[self.other_student.id]))
        self.assertEqual(response.status_code, 404)
        own = self.client.get(reverse("parent_child", args=[self.student.id]))
        self.assertEqual(own.status_code, 200)

    def test_admin_can_open_staff_dashboard(self):
        self.client.login(username="admin.mwangaza", password="TestAdmin!234")
        response = self.client.get(reverse("staff_dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Staff dashboard")


class ViewTests(SchoolFixtureMixin, TestCase):
    def test_landing_page(self):
        response = self.client.get(reverse("landing"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Mwangaza Academy")

    def test_login_logout_and_password_pages(self):
        login_page = self.client.get(reverse("login"))
        self.assertEqual(login_page.status_code, 200)
        self.assertContains(login_page, "Demo data")
        self.assertContains(login_page, "admin.mwangaza")
        self.assertContains(login_page, "teacher.achieng")
        self.assertContains(login_page, "student.wanjiru")
        self.assertContains(login_page, "parent.otieno")
        signed_in = self.client.post(
            reverse("login"),
            {"username": "student.wanjiru", "password": "TestLearn!234"},
        )
        self.assertEqual(signed_in.status_code, 302)
        change = self.client.get(reverse("password_change"))
        self.assertEqual(change.status_code, 200)
        reset = self.client.get(reverse("password_reset"))
        self.assertEqual(reset.status_code, 200)
        logged_out = self.client.post(reverse("logout"))
        self.assertEqual(logged_out.status_code, 302)

    def test_student_pages_render(self):
        self.client.login(username="student.wanjiru", password="TestLearn!234")
        pages = [
            "index",
            "dashboard",
            "profile",
            "subjects",
            "timetable",
            "results",
            "report_card",
            "fees",
            "announcements",
            "attendance",
        ]
        for name in pages:
            response = self.client.get(reverse(name))
            self.assertEqual(response.status_code, 200, name)

    def test_results_term_filter(self):
        Exam.objects.create(
            name="Term 1 CAT",
            exam_type=Exam.ExamType.CAT,
            academic_year=2026,
            term=1,
        )
        self.client.login(username="student.wanjiru", password="TestLearn!234")
        response = self.client.get(reverse("results"), {"academic_year": 2026, "term": 3})
        self.assertContains(response, "Term 3 CAT")
        self.assertNotContains(response, "Term 1 CAT")

    def test_student_can_register_optional_subject(self):
        self.client.login(username="student.wanjiru", password="TestLearn!234")
        response = self.client.post(reverse("subjects"), {"subjects": [self.history.id]})
        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            self.student.registrations.filter(subject=self.history, academic_year=2026).exists()
        )
        self.assertTrue(
            self.student.registrations.filter(subject=self.math, academic_year=2026).exists()
        )

    def test_teacher_pages_render(self):
        self.client.login(username="teacher.achieng", password="TestTeach!234")
        for name in ("teacher_dashboard", "teacher_results", "teacher_attendance"):
            response = self.client.get(reverse(name))
            self.assertEqual(response.status_code, 200, name)

    def test_role_redirect_after_login(self):
        self.client.login(username="teacher.achieng", password="TestTeach!234")
        response = self.client.get(reverse("post_login"))
        self.assertRedirects(response, reverse("teacher_dashboard"))
