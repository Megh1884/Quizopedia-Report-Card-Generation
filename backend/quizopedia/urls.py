"""
Quizopedia URL Configuration
"""
from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('core.urls')),
    path('', TemplateView.as_view(template_name='index.html'), name='home'),
    path('login/', TemplateView.as_view(template_name='login.html'), name='login-page'),
    path('student/', TemplateView.as_view(template_name='student/dashboard.html'), name='student-dashboard'),
    path('student/quizzes/', TemplateView.as_view(template_name='student/quizzes.html'), name='student-quizzes'),
    path('student/quiz/', TemplateView.as_view(template_name='student/quiz.html'), name='student-quiz'),
    path('student/attempts/', TemplateView.as_view(template_name='student/attempts.html'), name='student-attempts'),
    path('student/report-cards/', TemplateView.as_view(template_name='student/report-cards.html'), name='student-report-cards'),
    path('app/admin/', TemplateView.as_view(template_name='admin/dashboard.html'), name='admin-dashboard'),
    path('app/admin/students/', TemplateView.as_view(template_name='admin/students.html'), name='admin-students'),
    path('app/admin/quizzes/', TemplateView.as_view(template_name='admin/quizzes.html'), name='admin-quizzes'),
    path('app/admin/attendance/', TemplateView.as_view(template_name='admin/attendance.html'), name='admin-attendance'),
    path('app/admin/reviews/', TemplateView.as_view(template_name='admin/reviews.html'), name='admin-reviews'),
    path('app/admin/report-cards/', TemplateView.as_view(template_name='admin/report-cards.html'), name='admin-report-cards'),
]
