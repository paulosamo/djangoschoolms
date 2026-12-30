from django.conf import settings
from django.db import models


class StudentProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='student_profile',
    )
    admission_number = models.CharField(max_length=32, unique=True)
    full_name = models.CharField(max_length=120)
    class_name = models.CharField(max_length=64)
    email = models.EmailField()
    phone = models.CharField(max_length=32, blank=True)
    guardian_name = models.CharField(max_length=120, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ['admission_number']

    def __str__(self):
        return f'{self.full_name} ({self.admission_number})'


class Subject(models.Model):
    code = models.CharField(max_length=16, unique=True)
    name = models.CharField(max_length=80)
    teacher = models.CharField(max_length=80)

    class Meta:
        ordering = ['code']

    def __str__(self):
        return f'{self.code} {self.name}'


class Enrollment(models.Model):
    student = models.ForeignKey(
        StudentProfile,
        on_delete=models.CASCADE,
        related_name='enrollments',
    )
    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name='enrollments',
    )

    class Meta:
        unique_together = ('student', 'subject')
        ordering = ['subject__code']

    def __str__(self):
        return f'{self.student.admission_number} · {self.subject.code}'


class TimetableSlot(models.Model):
    class Day(models.TextChoices):
        MONDAY = 'monday', 'Monday'
        TUESDAY = 'tuesday', 'Tuesday'
        WEDNESDAY = 'wednesday', 'Wednesday'
        THURSDAY = 'thursday', 'Thursday'
        FRIDAY = 'friday', 'Friday'

    class_name = models.CharField(max_length=64)
    day = models.CharField(max_length=16, choices=Day.choices)
    start_time = models.TimeField()
    end_time = models.TimeField()
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    room = models.CharField(max_length=32)

    class Meta:
        ordering = ['day', 'start_time']

    def __str__(self):
        return f'{self.class_name} {self.get_day_display()} {self.start_time}'


class ExamResult(models.Model):
    student = models.ForeignKey(
        StudentProfile,
        on_delete=models.CASCADE,
        related_name='results',
    )
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    term = models.CharField(max_length=32)
    score = models.DecimalField(max_digits=5, decimal_places=2)
    grade = models.CharField(max_length=4)

    class Meta:
        unique_together = ('student', 'subject', 'term')
        ordering = ['term', 'subject__code']

    def __str__(self):
        return f'{self.student.admission_number} {self.subject.code} {self.term}'


class FeeAccount(models.Model):
    student = models.OneToOneField(
        StudentProfile,
        on_delete=models.CASCADE,
        related_name='fee_account',
    )
    total_billed = models.DecimalField(max_digits=10, decimal_places=2)
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2)
    last_payment_date = models.DateField(null=True, blank=True)

    @property
    def balance(self):
        return self.total_billed - self.amount_paid

    @property
    def status(self):
        if self.balance <= 0:
            return 'Cleared'
        if self.amount_paid > 0:
            return 'Partial'
        return 'Outstanding'

    def __str__(self):
        return f'{self.student.admission_number} fees'


class Announcement(models.Model):
    title = models.CharField(max_length=160)
    body = models.TextField()
    published_at = models.DateTimeField()
    audience = models.CharField(max_length=64, default='All students')

    class Meta:
        ordering = ['-published_at']

    def __str__(self):
        return self.title
