from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q, Sum
from django.http import HttpResponse, HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from student.decorators import get_role, role_required
from student.forms import (
    ResultFilterForm,
    SubjectRegistrationForm,
    TeacherAttendanceForm,
    TeacherResultForm,
)
from student.models import (
    Announcement,
    Attendance,
    Exam,
    ExamResult,
    Invoice,
    Payment,
    Profile,
    Stream,
    Student,
    Subject,
    SubjectRegistration,
    Teacher,
    current_period,
)
from student.services import (
    announcements_for_student,
    announcements_for_stream,
    results_for_student,
    results_summary,
    student_dashboard_context,
    today_timetable,
    week_timetable,
)


def landing(request):
    return render(request, "students/landing.html")


def healthz(request):
    return HttpResponse("ok", content_type="text/plain")


@login_required
def post_login(request):
    role = get_role(request.user)
    if role == Profile.Role.ADMIN:
        return redirect("staff_dashboard")
    if role == Profile.Role.TEACHER:
        return redirect("teacher_dashboard")
    if role == Profile.Role.PARENT:
        return redirect("parent_dashboard")
    return redirect("dashboard")


def _student_or_403(request):
    student = getattr(request.user, "student", None)
    if student is None:
        return None
    return student


@role_required(Profile.Role.STUDENT)
def index(request):
    return render(
        request,
        "students/index.html",
        {"student": request.user.student},
    )


@role_required(Profile.Role.STUDENT)
def dashboard(request):
    student = _student_or_403(request)
    if student is None:
        return HttpResponseForbidden("No student record is linked to this account.")
    return render(request, "students/dashboard.html", student_dashboard_context(student))


@role_required(Profile.Role.STUDENT)
def profile(request):
    student = get_object_or_404(
        Student.objects.select_related("user", "stream", "stream__school_class"),
        user=request.user,
    )
    return render(request, "students/profile.html", {"student": student})


@role_required(Profile.Role.STUDENT)
@require_http_methods(["GET", "POST"])
def subjects(request):
    student = request.user.student
    period = current_period()
    registered = SubjectRegistration.objects.filter(
        student=student, academic_year=period.year
    ).select_related("subject")
    registered_ids = set(registered.values_list("subject_id", flat=True))
    compulsory = Subject.objects.filter(is_compulsory=True)
    optional = Subject.objects.filter(is_compulsory=False)

    if request.method == "POST":
        form = SubjectRegistrationForm(request.POST, optional_subjects=optional)
        if form.is_valid():
            chosen = set(form.cleaned_data["subjects"].values_list("id", flat=True))
            for subject in compulsory:
                SubjectRegistration.objects.get_or_create(
                    student=student,
                    subject=subject,
                    academic_year=period.year,
                )
            SubjectRegistration.objects.filter(
                student=student,
                academic_year=period.year,
                subject__is_compulsory=False,
            ).exclude(subject_id__in=chosen).delete()
            for subject in optional.filter(id__in=chosen):
                SubjectRegistration.objects.get_or_create(
                    student=student,
                    subject=subject,
                    academic_year=period.year,
                )
            messages.success(request, "Subject registration updated.")
            return redirect("subjects")
    else:
        form = SubjectRegistrationForm(
            optional_subjects=optional,
            initial={"subjects": optional.filter(id__in=registered_ids)},
        )

    return render(
        request,
        "students/subjects.html",
        {
            "student": student,
            "period": period,
            "registered": registered,
            "compulsory": compulsory,
            "form": form,
        },
    )


@role_required(Profile.Role.STUDENT)
def timetable(request):
    student = request.user.student
    slots = week_timetable(student.stream)
    days = []
    for day, label in ((1, "Monday"), (2, "Tuesday"), (3, "Wednesday"), (4, "Thursday"), (5, "Friday")):
        days.append({"label": label, "slots": [slot for slot in slots if slot.day_of_week == day]})
    return render(
        request,
        "students/timetable.html",
        {"student": student, "days": days, "today_slots": today_timetable(student.stream)},
    )


@role_required(Profile.Role.STUDENT)
def results(request):
    student = request.user.student
    form = ResultFilterForm(request.GET or None)
    year = None
    term = None
    if form.is_valid():
        year = form.cleaned_data.get("academic_year") or None
        term_value = form.cleaned_data.get("term")
        term = int(term_value) if term_value else None
    queryset = results_for_student(student, year=year, term=term)
    exams = []
    for exam in Exam.objects.filter(results__student=student).distinct():
        exam_results = queryset.filter(exam=exam)
        if exam_results.exists() or (not year and not term):
            if year and exam.academic_year != year:
                continue
            if term and exam.term != term:
                continue
            exam_results = results_for_student(student, year=year, term=term).filter(exam=exam)
            if exam_results.exists():
                exams.append(
                    {
                        "exam": exam,
                        "results": exam_results,
                        "summary": results_summary(exam_results),
                    }
                )
    return render(
        request,
        "students/results.html",
        {
            "student": student,
            "form": form,
            "exams": exams,
            "summary": results_summary(queryset),
        },
    )


@role_required(Profile.Role.STUDENT)
def report_card(request):
    student = request.user.student
    period = current_period()
    year = int(request.GET.get("year") or period.year)
    term = int(request.GET.get("term") or period.term)
    queryset = results_for_student(student, year=year, term=term)
    return render(
        request,
        "students/report_card.html",
        {
            "student": student,
            "year": year,
            "term": term,
            "results": queryset,
            "summary": results_summary(queryset),
            "attendance_rate": student.attendance_rate(),
        },
    )


@role_required(Profile.Role.STUDENT)
def fees(request):
    student = request.user.student
    invoices = (
        Invoice.objects.filter(student=student)
        .prefetch_related("payments")
        .order_by("-academic_year", "-term")
    )
    payments = Payment.objects.filter(invoice__student=student).select_related("invoice")
    return render(
        request,
        "students/fees.html",
        {
            "student": student,
            "invoices": invoices,
            "payments": payments,
            "balance": student.fee_balance(),
        },
    )


@role_required(Profile.Role.STUDENT)
def announcements(request):
    student = request.user.student
    return render(
        request,
        "students/announcements.html",
        {
            "student": student,
            "announcements": announcements_for_student(student),
        },
    )


@role_required(Profile.Role.STUDENT)
def attendance(request):
    student = request.user.student
    records = student.attendance_records.all()
    return render(
        request,
        "students/attendance.html",
        {
            "student": student,
            "records": records,
            "attendance_rate": student.attendance_rate(),
        },
    )


def _teacher(request):
    return get_object_or_404(Teacher.objects.prefetch_related("streams", "subjects"), user=request.user)


@role_required(Profile.Role.TEACHER, Profile.Role.ADMIN)
def teacher_dashboard(request):
    if get_role(request.user) == Profile.Role.ADMIN and not hasattr(request.user, "teacher"):
        return redirect("staff_dashboard")
    teacher = _teacher(request)
    streams = teacher.streams.select_related("school_class")
    return render(
        request,
        "students/teacher_dashboard.html",
        {
            "teacher": teacher,
            "streams": streams,
            "today_slots": [
                slot
                for stream in streams
                for slot in today_timetable(stream).filter(teacher=teacher)
            ],
            "announcements": Announcement.objects.filter(is_published=True)[:6],
        },
    )


@role_required(Profile.Role.TEACHER, Profile.Role.ADMIN)
@require_http_methods(["GET", "POST"])
def teacher_results(request):
    teacher = _teacher(request)
    form = TeacherResultForm(request.POST or request.GET or None, teacher=teacher)
    students = []
    selected = None
    if form.is_valid():
        stream = form.cleaned_data["stream"]
        exam = form.cleaned_data["exam"]
        subject = form.cleaned_data["subject"]
        if not teacher.teaches_stream(stream) or subject not in teacher.subjects.all():
            return HttpResponseForbidden("You can only enter results for your classes and subjects.")
        selected = {"stream": stream, "exam": exam, "subject": subject}
        students = list(stream.students.select_related("user"))
        existing = {
            result.student_id: result
            for result in ExamResult.objects.filter(
                exam=exam, subject=subject, student__in=students
            )
        }
        if request.method == "POST" and "save_marks" in request.POST:
            saved = 0
            for student in students:
                raw = request.POST.get(f"marks_{student.id}", "").strip()
                if raw == "":
                    continue
                try:
                    marks = Decimal(raw)
                except InvalidOperation:
                    messages.error(request, f"Invalid marks for {student.full_name}.")
                    continue
                if marks < 0 or marks > 100:
                    messages.error(request, f"Marks for {student.full_name} must be between 0 and 100.")
                    continue
                ExamResult.objects.update_or_create(
                    exam=exam,
                    student=student,
                    subject=subject,
                    defaults={
                        "marks": marks,
                        "recorded_by": teacher,
                        "remarks": request.POST.get(f"remarks_{student.id}", "")[:120],
                    },
                )
                saved += 1
            messages.success(request, f"Saved {saved} result(s).")
            return redirect(
                f"{request.path}?stream={stream.id}&exam={exam.id}&subject={subject.id}"
            )
        for student in students:
            student.existing_result = existing.get(student.id)
    return render(
        request,
        "students/teacher_results.html",
        {"teacher": teacher, "form": form, "students": students, "selected": selected},
    )


@role_required(Profile.Role.TEACHER, Profile.Role.ADMIN)
@require_http_methods(["GET", "POST"])
def teacher_attendance(request):
    teacher = _teacher(request)
    initial = {"date": timezone.localdate()}
    form = TeacherAttendanceForm(
        request.POST or request.GET or None, teacher=teacher, initial=initial
    )
    students = []
    selected = None
    if form.is_valid():
        stream = form.cleaned_data["stream"]
        date = form.cleaned_data["date"]
        if not teacher.teaches_stream(stream):
            return HttpResponseForbidden("You can only take attendance for your classes.")
        selected = {"stream": stream, "date": date}
        students = list(stream.students.select_related("user"))
        existing = {
            record.student_id: record
            for record in Attendance.objects.filter(student__in=students, date=date)
        }
        if request.method == "POST" and "save_attendance" in request.POST:
            for student in students:
                status = request.POST.get(f"status_{student.id}", Attendance.Status.PRESENT)
                if status not in Attendance.Status.values:
                    continue
                Attendance.objects.update_or_create(
                    student=student,
                    date=date,
                    defaults={"status": status, "recorded_by": teacher},
                )
            messages.success(request, "Attendance saved.")
            return redirect(f"{request.path}?stream={stream.id}&date={date.isoformat()}")
        for student in students:
            student.existing_attendance = existing.get(student.id)
    return render(
        request,
        "students/teacher_attendance.html",
        {
            "teacher": teacher,
            "form": form,
            "students": students,
            "selected": selected,
            "status_choices": Attendance.Status.choices,
        },
    )


@role_required(Profile.Role.ADMIN)
def staff_dashboard(request):
    period = current_period()
    invoices = Invoice.objects.all()
    billed = invoices.aggregate(total=Sum("amount"))["total"] or Decimal("0.00")
    paid = Payment.objects.aggregate(total=Sum("amount"))["total"] or Decimal("0.00")
    today = timezone.localdate()
    attendance_today = Attendance.objects.filter(date=today)
    return render(
        request,
        "students/staff_dashboard.html",
        {
            "period": period,
            "student_count": Student.objects.count(),
            "teacher_count": Teacher.objects.count(),
            "stream_count": Stream.objects.count(),
            "outstanding": billed - paid,
            "billed": billed,
            "paid": paid,
            "present_today": attendance_today.filter(
                status__in=(Attendance.Status.PRESENT, Attendance.Status.LATE)
            ).count(),
            "absent_today": attendance_today.filter(status=Attendance.Status.ABSENT).count(),
            "announcements": Announcement.objects.filter(is_published=True)[:6],
            "recent_payments": Payment.objects.select_related(
                "invoice", "invoice__student", "invoice__student__user"
            )[:8],
            "streams": Stream.objects.select_related("school_class", "class_teacher")
            .annotate(student_count=Count("students")),
        },
    )


@role_required(Profile.Role.PARENT)
def parent_dashboard(request):
    parent = request.user.parent_profile
    children = parent.students.select_related("user", "stream", "stream__school_class")
    cards = []
    for child in children:
        cards.append(
            {
                "student": child,
                "balance": child.fee_balance(),
                "attendance_rate": child.attendance_rate(),
                "announcements": announcements_for_student(child)[:3],
            }
        )
    return render(
        request,
        "students/parent_dashboard.html",
        {"parent": parent, "cards": cards},
    )


def _parent_child(request, student_id):
    parent = request.user.parent_profile
    return get_object_or_404(parent.students.select_related("user", "stream"), pk=student_id)


@role_required(Profile.Role.PARENT)
def parent_child(request, student_id):
    student = _parent_child(request, student_id)
    context = student_dashboard_context(student)
    context["parent_view"] = True
    return render(request, "students/dashboard.html", context)


@role_required(Profile.Role.PARENT)
def parent_results(request, student_id):
    student = _parent_child(request, student_id)
    form = ResultFilterForm(request.GET or None)
    year = term = None
    if form.is_valid():
        year = form.cleaned_data.get("academic_year") or None
        term_value = form.cleaned_data.get("term")
        term = int(term_value) if term_value else None
    queryset = results_for_student(student, year=year, term=term)
    exams = []
    for exam in Exam.objects.filter(results__student=student).distinct():
        if year and exam.academic_year != year:
            continue
        if term and exam.term != term:
            continue
        exam_results = queryset.filter(exam=exam)
        if exam_results.exists():
            exams.append(
                {"exam": exam, "results": exam_results, "summary": results_summary(exam_results)}
            )
    return render(
        request,
        "students/results.html",
        {
            "student": student,
            "form": form,
            "exams": exams,
            "summary": results_summary(queryset),
            "parent_view": True,
        },
    )


@role_required(Profile.Role.PARENT)
def parent_fees(request, student_id):
    student = _parent_child(request, student_id)
    invoices = Invoice.objects.filter(student=student).prefetch_related("payments")
    payments = Payment.objects.filter(invoice__student=student).select_related("invoice")
    return render(
        request,
        "students/fees.html",
        {
            "student": student,
            "invoices": invoices,
            "payments": payments,
            "balance": student.fee_balance(),
            "parent_view": True,
        },
    )


@role_required(Profile.Role.PARENT)
def parent_attendance(request, student_id):
    student = _parent_child(request, student_id)
    return render(
        request,
        "students/attendance.html",
        {
            "student": student,
            "records": student.attendance_records.all(),
            "attendance_rate": student.attendance_rate(),
            "parent_view": True,
        },
    )


@role_required(Profile.Role.PARENT)
def parent_timetable(request, student_id):
    student = _parent_child(request, student_id)
    slots = week_timetable(student.stream)
    days = []
    for day, label in ((1, "Monday"), (2, "Tuesday"), (3, "Wednesday"), (4, "Thursday"), (5, "Friday")):
        days.append({"label": label, "slots": [slot for slot in slots if slot.day_of_week == day]})
    return render(
        request,
        "students/timetable.html",
        {
            "student": student,
            "days": days,
            "today_slots": today_timetable(student.stream),
            "parent_view": True,
        },
    )


@login_required
def announcement_detail(request, pk):
    announcement = get_object_or_404(Announcement, pk=pk, is_published=True)
    role = get_role(request.user)
    if role == Profile.Role.STUDENT:
        if not announcement.visible_to_student(request.user.student):
            return HttpResponseForbidden("This announcement is not for your class.")
    elif role == Profile.Role.PARENT:
        children = request.user.parent_profile.students.all()
        if announcement.audience == Announcement.Audience.CLASS and not children.filter(
            stream=announcement.stream
        ).exists():
            return HttpResponseForbidden("This announcement is not for your children.")
    return render(
        request,
        "students/announcement_detail.html",
        {"announcement": announcement},
    )
