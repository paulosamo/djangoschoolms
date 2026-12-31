from django.urls import path

from student import views

urlpatterns = [
    path("", views.staff_dashboard, name="staff_dashboard"),
]
