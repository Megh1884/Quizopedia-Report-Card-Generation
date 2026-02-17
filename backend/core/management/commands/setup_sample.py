"""
Create sample superuser, student, quiz with questions, and optional attendance/review.
Run: python manage.py setup_sample
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from core.models import Quiz, Question, Attendance, Review

User = get_user_model()


class Command(BaseCommand):
    help = 'Create sample admin, student, quiz with questions, attendance, and review'

    def handle(self, *args, **options):
        if User.objects.filter(username='admin').exists():
            u = User.objects.get(username='admin')
            if u.role != 'admin':
                u.role = 'admin'
                u.save()
            self.stdout.write('Admin user already exists. Skipping.')
        else:
            u = User.objects.create_superuser('admin', 'admin@quizopedia.local', 'admin123',
                                              first_name='Admin', last_name='User')
            u.role = 'admin'
            u.save()
            self.stdout.write(self.style.SUCCESS('Created superuser: admin / admin123'))

        if User.objects.filter(username='student1').exists():
            u = User.objects.get(username='student1')
            if getattr(u, 'role', None) != 'student':
                u.role = 'student'
                u.save()
            self.stdout.write('Student user already exists. Skipping.')
        else:
            User.objects.create_user('student1', 'student1@quizopedia.local', 'student123',
                                     first_name='John', last_name='Student', role='student',
                                     college='Sample College', roll_number='SC001')
            self.stdout.write(self.style.SUCCESS('Created student: student1 / student123'))

        if Quiz.objects.filter(title='Sample Aptitude Quiz').exists():
            self.stdout.write('Sample quiz already exists. Skipping.')
        else:
            admin_user = User.objects.get(username='admin')
            quiz = Quiz.objects.create(
                title='Sample Aptitude Quiz',
                description='A short sample quiz for testing.',
                category='aptitude',
                duration_minutes=10,
                is_active=True,
                created_by=admin_user,
            )
            Question.objects.create(quiz=quiz, text='What is 2 + 2?', option_a='3', option_b='4', option_c='5', option_d='6', correct_answer='B', marks=1, order=1)
            Question.objects.create(quiz=quiz, text='What is 10 - 3?', option_a='5', option_b='6', option_c='7', option_d='8', correct_answer='C', marks=1, order=2)
            Question.objects.create(quiz=quiz, text='What is 3 × 4?', option_a='10', option_b='12', option_c='14', option_d='16', correct_answer='B', marks=1, order=3)
            quiz.save()  # refresh total_marks
            self.stdout.write(self.style.SUCCESS('Created sample quiz with 3 questions'))

        student = User.objects.filter(username='student1').first()
        if student and not Attendance.objects.filter(student=student).exists():
            from datetime import date, timedelta
            for i in range(5):
                d = date.today() - timedelta(days=i)
                Attendance.objects.get_or_create(student=student, date=d, defaults={'status': 'present'})
            self.stdout.write(self.style.SUCCESS('Created sample attendance records'))

        if student and not Review.objects.filter(student=student).exists():
            admin_user = User.objects.get(username='admin')
            Review.objects.create(student=student, reviewer=admin_user, rating=5, comment='Good performance.')
            self.stdout.write(self.style.SUCCESS('Created sample review'))

        self.stdout.write(self.style.SUCCESS('Setup complete. Login: admin/admin123 or student1/student123'))
