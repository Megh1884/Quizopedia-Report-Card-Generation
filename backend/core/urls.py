"""
Quizopedia API URL routes.
"""
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

urlpatterns = [
    path('auth/login/', views.login),
    path('auth/token/refresh/', TokenRefreshView.as_view()),
    path('auth/me/', views.me),
    path('quizzes/', views.QuizListView.as_view()),
    path('quizzes/<int:pk>/', views.QuizDetailView.as_view()),
    path('attempts/', views.QuizAttemptStartView.as_view()),
    path('attempts/my/', views.MyAttemptsListView.as_view()),
    path('attempts/<int:attempt_id>/submit/', views.submit_quiz),
    path('attendance/my/', views.MyAttendanceListView.as_view()),
    path('reviews/my/', views.MyReviewsListView.as_view()),
    path('report-cards/my/', views.MyReportCardsListView.as_view()),
    path('report-cards/generate/', views.generate_my_report_card),
    # Admin
    path('admin/students/', views.AdminStudentListView.as_view()),
    path('admin/attendance/', views.AdminAttendanceListCreateView.as_view()),
    path('admin/reviews/', views.AdminReviewListCreateView.as_view()),
    path('admin/report-cards/', views.AdminReportCardListView.as_view()),
    path('admin/quizzes/', views.AdminQuizListCreateView.as_view()),
]
