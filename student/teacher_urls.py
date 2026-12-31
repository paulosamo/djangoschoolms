from django.urls import path

from student import views

urlpatterns = [
    path("", views.teacher_dashboard, name="teacher_dashboard"),
    path("results/", views.teacher_results, name="teacher_results"),
    path("attendance/", views.teacher_attendance, name="teacher_attendance"),
]
