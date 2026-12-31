from django import forms
from django.contrib.auth.forms import AuthenticationForm

from student.models import Attendance, Exam, Stream, Subject


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={"autocomplete": "username", "autofocus": True})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"autocomplete": "current-password"})
    )


class SubjectRegistrationForm(forms.Form):
    subjects = forms.ModelMultipleChoiceField(
        queryset=Subject.objects.none(),
        widget=forms.CheckboxSelectMultiple,
        required=False,
    )

    def __init__(self, *args, optional_subjects=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["subjects"].queryset = optional_subjects or Subject.objects.none()


class ResultFilterForm(forms.Form):
    academic_year = forms.IntegerField(required=False)
    term = forms.ChoiceField(
        required=False,
        choices=(("", "All terms"), (1, "Term 1"), (2, "Term 2"), (3, "Term 3")),
    )


class TeacherResultForm(forms.Form):
    stream = forms.ModelChoiceField(queryset=Stream.objects.none())
    exam = forms.ModelChoiceField(queryset=Exam.objects.all())
    subject = forms.ModelChoiceField(queryset=Subject.objects.none())

    def __init__(self, *args, teacher=None, **kwargs):
        super().__init__(*args, **kwargs)
        if teacher is not None:
            self.fields["stream"].queryset = teacher.streams.all()
            self.fields["subject"].queryset = teacher.subjects.all()


class TeacherAttendanceForm(forms.Form):
    stream = forms.ModelChoiceField(queryset=Stream.objects.none())
    date = forms.DateField(
        widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        input_formats=["%Y-%m-%d"],
    )

    def __init__(self, *args, teacher=None, **kwargs):
        super().__init__(*args, **kwargs)
        if teacher is not None:
            self.fields["stream"].queryset = teacher.streams.all()


class AttendanceStatusForm(forms.Form):
    status = forms.ChoiceField(choices=Attendance.Status.choices)
