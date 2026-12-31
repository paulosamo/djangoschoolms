from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Sum
from django.utils import timezone


TERM_CHOICES = (
    (1, "Term 1"),
    (2, "Term 2"),
    (3, "Term 3"),
)

DAY_CHOICES = (
    (1, "Monday"),
    (2, "Tuesday"),
    (3, "Wednesday"),
    (4, "Thursday"),
    (5, "Friday"),
)

GRADE_BANDS = (
    (80, "A"),
    (75, "A-"),
    (70, "B+"),
    (65, "B"),
    (60, "B-"),
    (55, "C+"),
    (50, "C"),
    (45, "C-"),
    (40, "D+"),
    (35, "D"),
    (30, "D-"),
    (0, "E"),
)


def grade_for_marks(marks) -> str:
    value = Decimal(marks)
    for minimum, grade in GRADE_BANDS:
        if value >= minimum:
            return grade
    return "E"


def current_period():
    period = AcademicPeriod.objects.filter(is_current=True).first()
    if period:
        return period
    return AcademicPeriod(
        year=settings.CURRENT_ACADEMIC_YEAR,
        term=settings.CURRENT_TERM,
        is_current=True,
    )


class Profile(models.Model):
    class Role(models.TextChoices):
        ADMIN = "admin", "Administrator"
        TEACHER = "teacher", "Teacher"
        STUDENT = "student", "Student"
        PARENT = "parent", "Parent"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.STUDENT)
    phone = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f"{self.user.get_username()} ({self.get_role_display()})"


class AcademicPeriod(models.Model):
    year = models.PositiveIntegerField()
    term = models.PositiveSmallIntegerField(choices=TERM_CHOICES)
    is_current = models.BooleanField(default=False)
    starts_on = models.DateField(null=True, blank=True)
    ends_on = models.DateField(null=True, blank=True)

    class Meta:
        unique_together = ("year", "term")
        ordering = ("-year", "-term")

    def __str__(self):
        return f"{self.year} Term {self.term}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.is_current:
            AcademicPeriod.objects.exclude(pk=self.pk).update(is_current=False)


class SchoolClass(models.Model):
    name = models.CharField(max_length=40, unique=True)
    level = models.PositiveSmallIntegerField(help_text="Form number, for example 2 for Form 2")
    academic_year = models.PositiveIntegerField(default=2026)

    class Meta:
        ordering = ("level", "name")
        verbose_name_plural = "school classes"

    def __str__(self):
        return self.name


class Stream(models.Model):
    school_class = models.ForeignKey(
        SchoolClass, on_delete=models.CASCADE, related_name="streams"
    )
    name = models.CharField(max_length=40)
    class_teacher = models.ForeignKey(
        "Teacher",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="class_streams",
    )

    class Meta:
        unique_together = ("school_class", "name")
        ordering = ("school_class__level", "name")

    def __str__(self):
        return f"{self.school_class.name} {self.name}"


class Subject(models.Model):
    name = models.CharField(max_length=80)
    code = models.CharField(max_length=12, unique=True)
    is_compulsory = models.BooleanField(default=False)

    class Meta:
        ordering = ("name",)

    def __str__(self):
        return f"{self.code} · {self.name}"


class Teacher(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="teacher",
    )
    employee_number = models.CharField(max_length=20, unique=True)
    phone = models.CharField(max_length=20, blank=True)
    subjects = models.ManyToManyField(Subject, blank=True, related_name="teachers")
    streams = models.ManyToManyField(Stream, blank=True, related_name="teachers")

    class Meta:
        ordering = ("user__last_name", "user__first_name")

    def __str__(self):
        return self.user.get_full_name() or self.user.get_username()

    def teaches_stream(self, stream) -> bool:
        return self.streams.filter(pk=stream.pk).exists()


class Student(models.Model):
    class Gender(models.TextChoices):
        FEMALE = "F", "Female"
        MALE = "M", "Male"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="student",
    )
    admission_number = models.CharField(max_length=20, unique=True)
    stream = models.ForeignKey(
        Stream, on_delete=models.PROTECT, related_name="students"
    )
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=1, choices=Gender.choices)
    guardian_name = models.CharField(max_length=120)
    guardian_phone = models.CharField(max_length=20)
    address = models.CharField(max_length=200, blank=True)
    admitted_on = models.DateField(default=timezone.localdate)

    class Meta:
        ordering = ("admission_number",)

    def __str__(self):
        return f"{self.admission_number} · {self.full_name}"

    @property
    def full_name(self):
        return self.user.get_full_name() or self.user.get_username()

    def fee_balance(self, year=None, term=None):
        invoices = self.invoices.all()
        if year is not None:
            invoices = invoices.filter(academic_year=year)
        if term is not None:
            invoices = invoices.filter(term=term)
        billed = invoices.aggregate(total=Sum("amount"))["total"] or Decimal("0.00")
        paid = (
            Payment.objects.filter(invoice__in=invoices).aggregate(total=Sum("amount"))[
                "total"
            ]
            or Decimal("0.00")
        )
        return billed - paid

    def attendance_rate(self):
        records = self.attendance_records.all()
        total = records.count()
        if not total:
            return None
        present = records.filter(
            status__in=(Attendance.Status.PRESENT, Attendance.Status.LATE)
        ).count()
        return round((present / total) * 100, 1)


class Parent(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="parent_profile",
    )
    phone = models.CharField(max_length=20, blank=True)
    students = models.ManyToManyField(Student, related_name="parents", blank=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.get_username()


class SubjectRegistration(models.Model):
    student = models.ForeignKey(
        Student, on_delete=models.CASCADE, related_name="registrations"
    )
    subject = models.ForeignKey(
        Subject, on_delete=models.CASCADE, related_name="registrations"
    )
    academic_year = models.PositiveIntegerField()
    registered_on = models.DateField(default=timezone.localdate)

    class Meta:
        unique_together = ("student", "subject", "academic_year")
        ordering = ("subject__name",)

    def __str__(self):
        return f"{self.student.admission_number} · {self.subject.code} · {self.academic_year}"


class TimetableSlot(models.Model):
    stream = models.ForeignKey(
        Stream, on_delete=models.CASCADE, related_name="timetable_slots"
    )
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    teacher = models.ForeignKey(
        Teacher, on_delete=models.SET_NULL, null=True, blank=True
    )
    day_of_week = models.PositiveSmallIntegerField(choices=DAY_CHOICES)
    period = models.PositiveSmallIntegerField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    room = models.CharField(max_length=40, blank=True)

    class Meta:
        unique_together = ("stream", "day_of_week", "period")
        ordering = ("day_of_week", "period")

    def __str__(self):
        return f"{self.stream} · {self.get_day_of_week_display()} P{self.period}"

    def clean(self):
        if self.end_time <= self.start_time:
            raise ValidationError("End time must be after start time.")


class Exam(models.Model):
    class ExamType(models.TextChoices):
        CAT = "cat", "CAT"
        MIDTERM = "midterm", "Midterm"
        ENDTERM = "endterm", "End of term"

    name = models.CharField(max_length=80)
    exam_type = models.CharField(max_length=20, choices=ExamType.choices)
    academic_year = models.PositiveIntegerField()
    term = models.PositiveSmallIntegerField(choices=TERM_CHOICES)
    starts_on = models.DateField(null=True, blank=True)

    class Meta:
        unique_together = ("name", "academic_year", "term")
        ordering = ("-academic_year", "-term", "name")

    def __str__(self):
        return f"{self.name} ({self.academic_year} Term {self.term})"


class ExamResult(models.Model):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name="results")
    student = models.ForeignKey(
        Student, on_delete=models.CASCADE, related_name="results"
    )
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    marks = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    grade = models.CharField(max_length=2, blank=True)
    remarks = models.CharField(max_length=120, blank=True)
    recorded_by = models.ForeignKey(
        Teacher, on_delete=models.SET_NULL, null=True, blank=True
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("exam", "student", "subject")
        ordering = ("subject__name",)

    def __str__(self):
        return f"{self.student.admission_number} · {self.subject.code} · {self.marks}"

    def save(self, *args, **kwargs):
        self.grade = grade_for_marks(self.marks)
        update_fields = kwargs.get("update_fields")
        if update_fields is not None:
            kwargs["update_fields"] = set(update_fields) | {"grade"}
        super().save(*args, **kwargs)


class FeeStructure(models.Model):
    school_class = models.ForeignKey(
        SchoolClass, on_delete=models.CASCADE, related_name="fee_structures"
    )
    academic_year = models.PositiveIntegerField()
    term = models.PositiveSmallIntegerField(choices=TERM_CHOICES)
    name = models.CharField(max_length=80, default="Tuition and boarding")
    amount = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        unique_together = ("school_class", "academic_year", "term", "name")
        ordering = ("-academic_year", "-term", "school_class__level")

    def __str__(self):
        return f"{self.school_class} · {self.academic_year} Term {self.term} · {self.name}"


class Invoice(models.Model):
    student = models.ForeignKey(
        Student, on_delete=models.CASCADE, related_name="invoices"
    )
    academic_year = models.PositiveIntegerField()
    term = models.PositiveSmallIntegerField(choices=TERM_CHOICES)
    description = models.CharField(max_length=120)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    due_date = models.DateField()
    issued_on = models.DateField(default=timezone.localdate)

    class Meta:
        unique_together = ("student", "academic_year", "term", "description")
        ordering = ("-academic_year", "-term", "due_date")

    def __str__(self):
        return f"{self.student.admission_number} · {self.description}"

    @property
    def amount_paid(self):
        return self.payments.aggregate(total=Sum("amount"))["total"] or Decimal("0.00")

    @property
    def balance(self):
        return self.amount - self.amount_paid


class Payment(models.Model):
    class Method(models.TextChoices):
        MPESA = "mpesa", "M-Pesa"
        CASH = "cash", "Cash"
        BANK = "bank", "Bank"

    invoice = models.ForeignKey(
        Invoice, on_delete=models.CASCADE, related_name="payments"
    )
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    method = models.CharField(max_length=12, choices=Method.choices)
    reference = models.CharField(max_length=40, blank=True)
    paid_on = models.DateField(default=timezone.localdate)
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )

    class Meta:
        ordering = ("-paid_on", "-id")

    def __str__(self):
        return f"{self.invoice} · {self.amount}"

    def clean(self):
        if not self.invoice_id:
            return
        existing = self.invoice.amount_paid
        if self.pk:
            previous = Payment.objects.filter(pk=self.pk).first()
            if previous:
                existing -= previous.amount
        if self.amount > (self.invoice.amount - existing):
            raise ValidationError("Payment exceeds the outstanding invoice balance.")


class Attendance(models.Model):
    class Status(models.TextChoices):
        PRESENT = "present", "Present"
        ABSENT = "absent", "Absent"
        LATE = "late", "Late"
        EXCUSED = "excused", "Excused"

    student = models.ForeignKey(
        Student, on_delete=models.CASCADE, related_name="attendance_records"
    )
    date = models.DateField()
    status = models.CharField(max_length=12, choices=Status.choices)
    recorded_by = models.ForeignKey(
        Teacher, on_delete=models.SET_NULL, null=True, blank=True
    )
    notes = models.CharField(max_length=120, blank=True)

    class Meta:
        unique_together = ("student", "date")
        ordering = ("-date",)
        verbose_name_plural = "attendance"

    def __str__(self):
        return f"{self.student.admission_number} · {self.date} · {self.status}"


class Announcement(models.Model):
    class Audience(models.TextChoices):
        ALL = "all", "Whole school"
        CLASS = "class", "One class"

    title = models.CharField(max_length=160)
    body = models.TextField()
    audience = models.CharField(
        max_length=12, choices=Audience.choices, default=Audience.ALL
    )
    stream = models.ForeignKey(
        Stream,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="announcements",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    published_at = models.DateTimeField(default=timezone.now)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ("-published_at",)

    def __str__(self):
        return self.title

    def clean(self):
        if self.audience == self.Audience.CLASS and not self.stream_id:
            raise ValidationError("Choose a class stream for a class announcement.")
        if self.audience == self.Audience.ALL:
            self.stream = None

    def visible_to_student(self, student: Student) -> bool:
        if not self.is_published:
            return False
        if self.audience == self.Audience.ALL:
            return True
        return self.stream_id == student.stream_id
