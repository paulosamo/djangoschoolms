from django.conf import settings

from student.models import Profile


def school(request):
    role = None
    if request.user.is_authenticated:
        profile = getattr(request.user, "profile", None)
        if profile:
            role = profile.role
        elif request.user.is_superuser:
            role = Profile.Role.ADMIN
    return {
        "SCHOOL_NAME": settings.SCHOOL_NAME,
        "SCHOOL_MOTTO": settings.SCHOOL_MOTTO,
        "SCHOOL_LOCATION": settings.SCHOOL_LOCATION,
        "user_role": role,
    }
