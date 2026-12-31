from django.contrib.auth import views as auth_views

from student.demo import DEMO_ACCOUNTS


class PortalLoginView(auth_views.LoginView):
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["demo_accounts"] = DEMO_ACCOUNTS
        return context
