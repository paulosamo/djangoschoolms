from decimal import Decimal

from django.db.models import Avg, Q
from django.utils import timezone

from student.models import (
    Announcement,
    ExamResult,
    Student,
    TimetableSlot,
    current_period,
    grade_for_marks,
)


def announcements_for_student(student: Student):
    return Announcement.objects.filter(is_published=True).filter(
        Q(audience=Announcement.Audience.ALL) | Q(stream=student.stream)
    )


def announcements_for_stream(stream):
    return Announcement.objects.filter(is_published=True).filter(
        Q(audience=Announcement.Audience.ALL) | Q(stream=stream)
    )


def today_timetable(stream):
    weekday = timezone.localdate().isoweekday()
    if weekday > 5:
        return TimetableSlot.objects.none()
    return (
        TimetableSlot.objects.filter(stream=stream, day_of_week=weekday)
        .select_related("subject", "teacher", "teacher__user")
        .order_by("period")
    )


def week_timetable(stream):
    return (
        TimetableSlot.objects.filter(stream=stream)
        .select_related("subject", "teacher", "teacher__user")
        .order_by("day_of_week", "period")
    )


def results_for_student(student, year=None, term=None):
    results = ExamResult.objects.filter(student=student).select_related(
        "exam", "subject"
    )
    if year:
        results = results.filter(exam__academic_year=year)
    if term:
        results = results.filter(exam__term=term)
    return results


def results_summary(results):
    average = results.aggregate(avg=Avg("marks"))["avg"]
    if average is None:
        return {"average": None, "mean_grade": None, "count": 0}
    average = Decimal(average).quantize(Decimal("0.01"))
    return {
        "average": average,
        "mean_grade": grade_for_marks(average),
        "count": results.count(),
    }


def student_dashboard_context(student):
    period = current_period()
    latest_exam = (
        student.results.select_related("exam")
        .order_by("-exam__academic_year", "-exam__term", "-exam__id")
        .first()
    )
    latest_results = []
    if latest_exam:
        latest_results = results_for_student(student).filter(exam=latest_exam.exam)
    return {
        "student": student,
        "period": period,
        "today_slots": today_timetable(student.stream),
        "latest_exam": latest_exam.exam if latest_exam else None,
        "latest_results": latest_results,
        "latest_summary": results_summary(latest_results) if latest_exam else None,
        "fee_balance": student.fee_balance(),
        "announcements": announcements_for_student(student)[:5],
        "attendance_rate": student.attendance_rate(),
    }
