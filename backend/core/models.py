"""
Quizopedia - Core models for quizzes, students, report cards, attendance.
"""
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone


class User(AbstractUser):
    """Extended user: student or staff."""
    ROLE_CHOICES = [
        ('student', 'Student'),
        ('admin', 'Admin'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    college = models.CharField(max_length=200, blank=True)
    roll_number = models.CharField(max_length=50, blank=True, unique=True, null=True)
    phone = models.CharField(max_length=20, blank=True)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)

    class Meta:
        ordering = ['-date_joined']

    def __str__(self):
        return self.get_full_name() or self.username


class Quiz(models.Model):
    """Quiz / assessment (aptitude, reasoning, literacy, personality)."""
    CATEGORY_CHOICES = [
        ('aptitude', 'Aptitude'),
        ('reasoning', 'Reasoning'),
        ('literacy', 'Literacy'),
        ('personality', 'Personality & Behavior'),
    ]
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES)
    duration_minutes = models.PositiveIntegerField(default=30)
    total_marks = models.PositiveIntegerField(default=0)  # computed from questions
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_quizzes')

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Quizzes'

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.total_marks = sum(q.marks for q in self.questions.all())
        super().save(update_fields=['total_marks'])


class Question(models.Model):
    """Single question in a quiz."""
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField()
    option_a = models.CharField(max_length=500)
    option_b = models.CharField(max_length=500)
    option_c = models.CharField(max_length=500, blank=True)
    option_d = models.CharField(max_length=500, blank=True)
    correct_answer = models.CharField(max_length=2, choices=[
        ('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D'),
    ])
    marks = models.PositiveIntegerField(default=1)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.text[:50] + '...' if len(self.text) > 50 else self.text


class QuizAttempt(models.Model):
    """Student's attempt at a quiz."""
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='quiz_attempts')
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='attempts')
    score = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    max_score = models.PositiveIntegerField(default=0)
    started_at = models.DateTimeField(auto_now_add=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    answers_json = models.JSONField(default=dict)  # { question_id: 'A'|'B'|'C'|'D' }

    class Meta:
        ordering = ['-started_at']
        unique_together = [['student', 'quiz']]  # one attempt per quiz per student (can relax if needed)

    def __str__(self):
        return f"{self.student.username} - {self.quiz.title} ({self.score}/{self.max_score})"


class Attendance(models.Model):
    """Attendance record for a student (punctuality/behavior)."""
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='attendances')
    date = models.DateField()
    status = models.CharField(max_length=20, choices=[
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('late', 'Late'),
        ('leave', 'Leave'),
    ], default='present')
    remarks = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ['-date']
        unique_together = [['student', 'date']]

    def __str__(self):
        return f"{self.student.username} - {self.date} - {self.status}"


class Review(models.Model):
    """Review/feedback about a student (from faculty)."""
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    reviewer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='given_reviews')
    rating = models.PositiveSmallIntegerField(default=5)  # 1-5
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Review for {self.student.username} - {self.rating}/5"


class ReportCard(models.Model):
    """Generated report card for a student (aggregate of quizzes, attendance, reviews)."""
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='report_cards')
    generated_at = models.DateTimeField(auto_now_add=True)
    period_start = models.DateField(null=True, blank=True)
    period_end = models.DateField(null=True, blank=True)
    summary_json = models.JSONField(default=dict)  # grades, attendance %, review avg, etc.
    overall_grade = models.CharField(max_length=10, blank=True)  # A+, A, B+, etc.

    class Meta:
        ordering = ['-generated_at']

    def __str__(self):
        return f"Report Card - {self.student.username} - {self.generated_at.date()}"
