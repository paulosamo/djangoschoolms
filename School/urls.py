from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path

from student import views
from student.forms import LoginForm
from student.views_auth import PortalLoginView

urlpatterns = [
    path("", views.landing, name="landing"),
    path("healthz/", views.healthz, name="healthz"),
    path("admin/", admin.site.urls),
    path(
        "login/",
        PortalLoginView.as_view(
            template_name="registration/login.html",
            authentication_form=LoginForm,
            redirect_authenticated_user=True,
        ),
        name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("accounts/profile/", views.post_login, name="post_login"),
    path(
        "password/change/",
        auth_views.PasswordChangeView.as_view(
            template_name="students/auth/password_change_form.html"
        ),
        name="password_change",
    ),
    path(
        "password/change/done/",
        auth_views.PasswordChangeDoneView.as_view(
            template_name="students/auth/password_change_done.html"
        ),
        name="password_change_done",
    ),
    path(
        "password/reset/",
        auth_views.PasswordResetView.as_view(
            template_name="students/auth/password_reset_form.html",
            email_template_name="students/auth/password_reset_email.html",
            subject_template_name="students/auth/password_reset_subject.txt",
            extra_email_context={"SCHOOL_NAME": "Mwangaza Academy"},
        ),
        name="password_reset",
    ),
    path(
        "password/reset/done/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="students/auth/password_reset_done.html"
        ),
        name="password_reset_done",
    ),
    path(
        "password/reset/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="students/auth/password_reset_confirm.html"
        ),
        name="password_reset_confirm",
    ),
    path(
        "password/reset/complete/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="students/auth/password_reset_complete.html"
        ),
        name="password_reset_complete",
    ),
    path("student/", include("student.urls")),
    path("teacher/", include("student.teacher_urls")),
    path("staff/", include("student.staff_urls")),
    path("parent/", include("student.parent_urls")),
]
