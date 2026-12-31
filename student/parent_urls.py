from django.urls import path

from student import views

urlpatterns = [
    path("", views.parent_dashboard, name="parent_dashboard"),
    path("child/<int:student_id>/", views.parent_child, name="parent_child"),
    path("child/<int:student_id>/results/", views.parent_results, name="parent_results"),
    path("child/<int:student_id>/fees/", views.parent_fees, name="parent_fees"),
    path(
        "child/<int:student_id>/attendance/",
        views.parent_attendance,
        name="parent_attendance",
    ),
    path(
        "child/<int:student_id>/timetable/",
        views.parent_timetable,
        name="parent_timetable",
    ),
]
