from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from student.models import StudentProfile


User = get_user_model()


class PortalSmokeTests(TestCase):
    def test_home_page_loads(self):
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Student Portal')

    def test_root_redirects_to_portal(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('index'))

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response.url)


class SeedDemoTests(TestCase):
    def test_seed_demo_creates_student_records_and_portal_pages(self):
        call_command('seed_demo')

        student = User.objects.get(username='student')
        self.assertTrue(StudentProfile.objects.filter(user=student).exists())
        self.assertTrue(User.objects.filter(username='admin', is_superuser=True).exists())

        logged_in = self.client.login(username='student', password='StudentDemo123!')
        self.assertTrue(logged_in)

        pages = [
            'dashboard',
            'profile',
            'timetable',
            'subjects',
            'results',
            'fees',
            'announcements',
        ]
        for name in pages:
            response = self.client.get(reverse(name))
            self.assertEqual(response.status_code, 200, name)

        dashboard = self.client.get(reverse('dashboard'))
        self.assertContains(dashboard, 'Amina Wanjiku')
