from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect

from student.models import Profile


def get_role(user):
    if not user.is_authenticated:
        return None
    if user.is_superuser:
        return Profile.Role.ADMIN
    profile = getattr(user, "profile", None)
    return profile.role if profile else None


def role_required(*roles):
    def decorator(view):
        @login_required
        @wraps(view)
        def wrapped(request, *args, **kwargs):
            role = get_role(request.user)
            if role not in roles:
                messages.error(request, "You do not have access to that page.")
                return redirect("post_login")
            return view(request, *args, **kwargs)

        return wrapped

    return decorator
