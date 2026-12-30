from datetime import date, datetime, time
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from student.models import (
    Announcement,
    Enrollment,
    ExamResult,
    FeeAccount,
    StudentProfile,
    Subject,
    TimetableSlot,
)

User = get_user_model()

DEMO_ADMIN_USERNAME = 'admin'
DEMO_ADMIN_PASSWORD = 'SchoolAdmin123!'
DEMO_STUDENT_USERNAME = 'student'
DEMO_STUDENT_PASSWORD = 'StudentDemo123!'


class Command(BaseCommand):
    help = 'Load demo users and sample school records for local exploration.'

    def handle(self, *args, **options):
        admin_user, _created = User.objects.get_or_create(
            username=DEMO_ADMIN_USERNAME,
            defaults={
                'email': 'admin@school.example',
                'is_staff': True,
                'is_superuser': True,
            },
        )
        admin_user.email = 'admin@school.example'
        admin_user.is_staff = True
        admin_user.is_superuser = True
        admin_user.set_password(DEMO_ADMIN_PASSWORD)
        admin_user.save()

        student_user, _created = User.objects.get_or_create(
            username=DEMO_STUDENT_USERNAME,
            defaults={'email': 'amina.student@school.example'},
        )
        student_user.email = 'amina.student@school.example'
        student_user.set_password(DEMO_STUDENT_PASSWORD)
        student_user.save()

        profile, _created = StudentProfile.objects.update_or_create(
            user=student_user,
            defaults={
                'admission_number': 'ADM-2026-014',
                'full_name': 'Amina Wanjiku',
                'class_name': 'Form 3 East',
                'email': 'amina.student@school.example',
                'phone': '+254 700 000 014',
                'guardian_name': 'Grace Wanjiku',
                'date_of_birth': date(2010, 4, 18),
            },
        )

        subjects = {}
        subject_rows = [
            ('MAT', 'Mathematics', 'Mr. Otieno'),
            ('ENG', 'English', 'Ms. Achieng'),
            ('BIO', 'Biology', 'Mrs. Njeri'),
            ('CHE', 'Chemistry', 'Mr. Kamau'),
            ('HIS', 'History', 'Ms. Wambui'),
            ('CRE', 'Computer Studies', 'Mr. Mwangi'),
        ]
        for code, name, teacher in subject_rows:
            subjects[code], _created = Subject.objects.update_or_create(
                code=code,
                defaults={'name': name, 'teacher': teacher},
            )

        Enrollment.objects.filter(student=profile).delete()
        for subject in subjects.values():
            Enrollment.objects.create(student=profile, subject=subject)

        TimetableSlot.objects.filter(class_name=profile.class_name).delete()
        timetable_rows = [
            ('monday', time(8, 0), time(8, 40), 'MAT', 'Lab 2'),
            ('monday', time(8, 40), time(9, 20), 'ENG', 'Room 12'),
            ('monday', time(9, 40), time(10, 20), 'BIO', 'Lab 1'),
            ('tuesday', time(8, 0), time(8, 40), 'CHE', 'Lab 3'),
            ('tuesday', time(8, 40), time(9, 20), 'HIS', 'Room 8'),
            ('tuesday', time(9, 40), time(10, 20), 'CRE', 'ICT Room'),
            ('wednesday', time(8, 0), time(8, 40), 'MAT', 'Lab 2'),
            ('wednesday', time(8, 40), time(9, 20), 'BIO', 'Lab 1'),
            ('wednesday', time(9, 40), time(10, 20), 'ENG', 'Room 12'),
            ('thursday', time(8, 0), time(8, 40), 'CHE', 'Lab 3'),
            ('thursday', time(8, 40), time(9, 20), 'MAT', 'Lab 2'),
            ('thursday', time(9, 40), time(10, 20), 'HIS', 'Room 8'),
            ('friday', time(8, 0), time(8, 40), 'ENG', 'Room 12'),
            ('friday', time(8, 40), time(9, 20), 'CRE', 'ICT Room'),
            ('friday', time(9, 40), time(10, 20), 'BIO', 'Lab 1'),
        ]
        for day, start, end, code, room in timetable_rows:
            TimetableSlot.objects.create(
                class_name=profile.class_name,
                day=day,
                start_time=start,
                end_time=end,
                subject=subjects[code],
                room=room,
            )

        result_rows = [
            ('MAT', Decimal('78.00'), 'B+'),
            ('ENG', Decimal('84.00'), 'A-'),
            ('BIO', Decimal('73.00'), 'B'),
            ('CHE', Decimal('69.00'), 'B-'),
            ('HIS', Decimal('81.00'), 'A-'),
            ('CRE', Decimal('88.00'), 'A'),
        ]
        for code, score, grade in result_rows:
            ExamResult.objects.update_or_create(
                student=profile,
                subject=subjects[code],
                term='Term 2 2026',
                defaults={'score': score, 'grade': grade},
            )

        FeeAccount.objects.update_or_create(
            student=profile,
            defaults={
                'total_billed': Decimal('45000.00'),
                'amount_paid': Decimal('30000.00'),
                'last_payment_date': date(2026, 9, 12),
            },
        )

        announcements = [
            (
                'Term 2 closing assembly',
                'The closing assembly will be held on Friday at 10:00 a.m. in the main hall. Students should arrive in full uniform.',
                datetime(2026, 11, 10, 8, 0),
            ),
            (
                'Science fair registration',
                'Form 3 students may register science fair projects with the Biology department until 20 November.',
                datetime(2026, 11, 6, 9, 30),
            ),
            (
                'Library hours extended',
                'The library will stay open until 6:00 p.m. during the examination period.',
                datetime(2026, 11, 3, 14, 0),
            ),
        ]
        Announcement.objects.all().delete()
        for title, body, published in announcements:
            Announcement.objects.create(
                title=title,
                body=body,
                published_at=timezone.make_aware(published),
                audience='All students',
            )

        self.stdout.write(self.style.SUCCESS('Demo data loaded.'))
        self.stdout.write(f'  Admin login:   {DEMO_ADMIN_USERNAME} / {DEMO_ADMIN_PASSWORD}')
        self.stdout.write(
            f'  Student login: {DEMO_STUDENT_USERNAME} / {DEMO_STUDENT_PASSWORD}'
        )
