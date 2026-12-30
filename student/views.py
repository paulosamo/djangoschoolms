from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .models import Announcement, StudentProfile, TimetableSlot


def index(request):
    return render(request, 'students/index.html')


def _student_profile(user):
    return StudentProfile.objects.filter(user=user).select_related('fee_account').first()


@login_required
def dashboard(request):
    profile = _student_profile(request.user)
    announcements = Announcement.objects.all()[:3]
    context = {
        'profile': profile,
        'announcements': announcements,
        'subject_count': profile.enrollments.count() if profile else 0,
        'result_count': profile.results.count() if profile else 0,
    }
    return render(request, 'students/dashboard.html', context)


@login_required
def profile(request):
    return render(
        request,
        'students/profile.html',
        {'profile': _student_profile(request.user)},
    )


@login_required
def timetable(request):
    profile = _student_profile(request.user)
    slots = []
    if profile:
        slots = TimetableSlot.objects.filter(class_name=profile.class_name).select_related(
            'subject'
        )
    grouped = []
    for value, label in TimetableSlot.Day.choices:
        grouped.append(
            {
                'label': label,
                'slots': [slot for slot in slots if slot.day == value],
            }
        )
    return render(
        request,
        'students/timetable.html',
        {'profile': profile, 'grouped': grouped},
    )


@login_required
def subjects(request):
    profile = _student_profile(request.user)
    enrollments = profile.enrollments.select_related('subject') if profile else []
    return render(
        request,
        'students/subjects.html',
        {'profile': profile, 'enrollments': enrollments},
    )


@login_required
def results(request):
    profile = _student_profile(request.user)
    exam_results = profile.results.select_related('subject') if profile else []
    return render(
        request,
        'students/results.html',
        {'profile': profile, 'exam_results': exam_results},
    )


@login_required
def fees(request):
    profile = _student_profile(request.user)
    fee_account = getattr(profile, 'fee_account', None) if profile else None
    return render(
        request,
        'students/fees.html',
        {'profile': profile, 'fee_account': fee_account},
    )


@login_required
def announcements(request):
    return render(
        request,
        'students/announcements.html',
        {
            'profile': _student_profile(request.user),
            'announcements': Announcement.objects.all(),
        },
    )
