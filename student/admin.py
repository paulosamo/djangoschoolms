from django.contrib import admin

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


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "phone")
    list_filter = ("role",)
    search_fields = ("user__username", "user__first_name", "user__last_name", "phone")


@admin.register(AcademicPeriod)
class AcademicPeriodAdmin(admin.ModelAdmin):
    list_display = ("year", "term", "is_current", "starts_on", "ends_on")
    list_filter = ("year", "term", "is_current")


@admin.register(SchoolClass)
class SchoolClassAdmin(admin.ModelAdmin):
    list_display = ("name", "level", "academic_year")


@admin.register(Stream)
class StreamAdmin(admin.ModelAdmin):
    list_display = ("school_class", "name", "class_teacher")
    list_filter = ("school_class",)


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "is_compulsory")
    list_filter = ("is_compulsory",)
    search_fields = ("code", "name")


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ("employee_number", "user", "phone")
    search_fields = ("employee_number", "user__first_name", "user__last_name")
    filter_horizontal = ("subjects", "streams")


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = (
        "admission_number",
        "user",
        "stream",
        "gender",
        "guardian_name",
        "guardian_phone",
    )
    list_filter = ("stream__school_class", "stream", "gender")
    search_fields = (
        "admission_number",
        "user__first_name",
        "user__last_name",
        "guardian_name",
    )


@admin.register(Parent)
class ParentAdmin(admin.ModelAdmin):
    list_display = ("user", "phone")
    filter_horizontal = ("students",)
    search_fields = ("user__first_name", "user__last_name", "phone")


@admin.register(SubjectRegistration)
class SubjectRegistrationAdmin(admin.ModelAdmin):
    list_display = ("student", "subject", "academic_year", "registered_on")
    list_filter = ("academic_year", "subject")


@admin.register(TimetableSlot)
class TimetableSlotAdmin(admin.ModelAdmin):
    list_display = (
        "stream",
        "day_of_week",
        "period",
        "subject",
        "teacher",
        "start_time",
        "end_time",
        "room",
    )
    list_filter = ("stream", "day_of_week")


@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = ("name", "exam_type", "academic_year", "term", "starts_on")
    list_filter = ("academic_year", "term", "exam_type")


@admin.register(ExamResult)
class ExamResultAdmin(admin.ModelAdmin):
    list_display = ("exam", "student", "subject", "marks", "grade", "recorded_by")
    list_filter = ("exam", "subject", "grade")
    search_fields = ("student__admission_number", "student__user__last_name")


@admin.register(FeeStructure)
class FeeStructureAdmin(admin.ModelAdmin):
    list_display = ("school_class", "academic_year", "term", "name", "amount")
    list_filter = ("academic_year", "term", "school_class")


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = (
        "student",
        "academic_year",
        "term",
        "description",
        "amount",
        "due_date",
        "balance_display",
    )
    list_filter = ("academic_year", "term")
    search_fields = ("student__admission_number", "student__user__last_name")
    inlines = [PaymentInline]

    @admin.display(description="Balance")
    def balance_display(self, obj):
        return obj.balance


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("invoice", "amount", "method", "reference", "paid_on")
    list_filter = ("method", "paid_on")
    search_fields = ("reference", "invoice__student__admission_number")


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ("student", "date", "status", "recorded_by")
    list_filter = ("status", "date", "student__stream")
    search_fields = ("student__admission_number", "student__user__last_name")


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ("title", "audience", "stream", "published_at", "is_published")
    list_filter = ("audience", "is_published")
    search_fields = ("title", "body")
