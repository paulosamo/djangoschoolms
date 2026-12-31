from django.urls import path

from student import views

urlpatterns = [
    path("index/", views.index, name="index"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("profile/", views.profile, name="profile"),
    path("subjects/", views.subjects, name="subjects"),
    path("timetable/", views.timetable, name="timetable"),
    path("results/", views.results, name="results"),
    path("results/report-card/", views.report_card, name="report_card"),
    path("fees/", views.fees, name="fees"),
    path("announcements/", views.announcements, name="announcements"),
    path("announcements/<int:pk>/", views.announcement_detail, name="announcement_detail"),
    path("attendance/", views.attendance, name="attendance"),
]
