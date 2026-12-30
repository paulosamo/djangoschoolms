from django.contrib import admin

from .models import (
    Announcement,
    Enrollment,
    ExamResult,
    FeeAccount,
    StudentProfile,
    Subject,
    TimetableSlot,
)


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ('admission_number', 'full_name', 'class_name', 'email')
    search_fields = ('admission_number', 'full_name', 'email')


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'teacher')
    search_fields = ('code', 'name', 'teacher')


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'subject')
    list_filter = ('subject',)


@admin.register(TimetableSlot)
class TimetableSlotAdmin(admin.ModelAdmin):
    list_display = ('class_name', 'day', 'start_time', 'end_time', 'subject', 'room')
    list_filter = ('class_name', 'day')


@admin.register(ExamResult)
class ExamResultAdmin(admin.ModelAdmin):
    list_display = ('student', 'subject', 'term', 'score', 'grade')
    list_filter = ('term', 'subject')


@admin.register(FeeAccount)
class FeeAccountAdmin(admin.ModelAdmin):
    list_display = ('student', 'total_billed', 'amount_paid', 'last_payment_date')


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ('title', 'audience', 'published_at')
    search_fields = ('title', 'body')
