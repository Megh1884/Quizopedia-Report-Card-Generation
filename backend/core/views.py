"""
Quizopedia API views.
"""
from django.utils import timezone
from django.db.models import Avg
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User, Quiz, Question, QuizAttempt, Attendance, Review, ReportCard
from .serializers import (
    UserSerializer, UserPublicSerializer, LoginSerializer,
    QuizListSerializer, QuizDetailSerializer, QuizCreateSerializer,
    QuestionSerializer, QuizAttemptSerializer, SubmitQuizSerializer,
    AttendanceSerializer, ReviewSerializer, ReportCardSerializer,
)


def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {'refresh': str(refresh), 'access': str(refresh.access_token), 'user': UserSerializer(user).data}


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    ser = LoginSerializer(data=request.data)
    ser.is_valid(raise_exception=True)
    user = ser.validated_data['user']
    return Response(get_tokens_for_user(user))


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def me(request):
    return Response(UserSerializer(request.user).data)


# ----- Quizzes (students: list + detail for taking; admin: full) -----
class QuizListView(generics.ListAPIView):
    serializer_class = QuizListSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Quiz.objects.filter(is_active=True)
        if self.request.user.role == 'student':
            # Exclude quizzes already attempted
            attempted = QuizAttempt.objects.filter(student=self.request.user).values_list('quiz_id', flat=True)
            qs = qs.exclude(id__in=attempted)
        return qs.order_by('-created_at')


class QuizDetailView(generics.RetrieveAPIView):
    serializer_class = QuizDetailSerializer
    permission_classes = [IsAuthenticated]
    queryset = Quiz.objects.filter(is_active=True)

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        # For student, don't send correct_answer in questions (handled in serializer by using QuestionSerializer without correct_answer)
        return ctx


# ----- Quiz attempt: start + submit -----
class QuizAttemptStartView(generics.CreateAPIView):
    serializer_class = QuizAttemptSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(student=self.request.user, answers_json={})

    def create(self, request, *args, **kwargs):
        quiz_id = request.data.get('quiz')
        if QuizAttempt.objects.filter(student=request.user, quiz_id=quiz_id).exists():
            return Response({'detail': 'You have already attempted this quiz.'}, status=status.HTTP_400_BAD_REQUEST)
        return super().create(request, *args, **kwargs)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def submit_quiz(request, attempt_id):
    try:
        attempt = QuizAttempt.objects.get(id=attempt_id, student=request.user, submitted_at__isnull=True)
    except QuizAttempt.DoesNotExist:
        return Response({'detail': 'Attempt not found or already submitted.'}, status=status.HTTP_404_NOT_FOUND)
    ser = SubmitQuizSerializer(data=request.data)
    ser.is_valid(raise_exception=True)
    answers = ser.validated_data['answers']
    quiz = attempt.quiz
    score = 0
    for q in quiz.questions.all():
        ans = answers.get(str(q.id))
        if ans and ans.upper() == q.correct_answer:
            score += q.marks
    attempt.answers_json = answers
    attempt.score = score
    attempt.max_score = quiz.total_marks
    attempt.submitted_at = timezone.now()
    attempt.save()
    return Response(QuizAttemptSerializer(attempt).data)


# ----- My attempts (student) -----
class MyAttemptsListView(generics.ListAPIView):
    serializer_class = QuizAttemptSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return QuizAttempt.objects.filter(student=self.request.user).select_related('quiz').order_by('-started_at')


# ----- Attendance (student: my attendance) -----
class MyAttendanceListView(generics.ListAPIView):
    serializer_class = AttendanceSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Attendance.objects.filter(student=self.request.user).order_by('-date')


# ----- Reviews (student: my reviews) -----
class MyReviewsListView(generics.ListAPIView):
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Review.objects.filter(student=self.request.user).order_by('-created_at')


# ----- Report card (student: my report cards) -----
class MyReportCardsListView(generics.ListAPIView):
    serializer_class = ReportCardSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ReportCard.objects.filter(student=self.request.user).order_by('-generated_at')


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def generate_my_report_card(request):
    """Generate report card for current student (summary from attempts, attendance, reviews)."""
    student = request.user
    attempts = QuizAttempt.objects.filter(student=student, submitted_at__isnull=False)
    attendances = Attendance.objects.filter(student=student)
    reviews = Review.objects.filter(student=student)
    total_attempts = attempts.count()
    total_marks_earned = sum(a.score for a in attempts)
    total_marks_possible = sum(a.max_score for a in attempts)
    avg_quiz_pct = (float(total_marks_earned) / total_marks_possible * 100) if total_marks_possible else 0
    present_count = attendances.filter(status='present').count()
    late_count = attendances.filter(status='late').count()
    total_att = attendances.count()
    attendance_pct = (float(present_count + late_count * 0.8) / total_att * 100) if total_att else 100
    review_avg = reviews.aggregate(avg=Avg('rating'))['avg'] or 5
    # Simple overall grade
    overall = (avg_quiz_pct * 0.6 + attendance_pct * 0.2 + (review_avg / 5.0 * 100) * 0.2)
    if overall >= 90:
        grade = 'A+'
    elif overall >= 80:
        grade = 'A'
    elif overall >= 70:
        grade = 'B+'
    elif overall >= 60:
        grade = 'B'
    elif overall >= 50:
        grade = 'C'
    else:
        grade = 'F'
    summary = {
        'quiz_average_percent': round(avg_quiz_pct, 2),
        'attendance_percent': round(attendance_pct, 2),
        'review_average': round(float(review_avg), 2),
        'quizzes_attempted': total_attempts,
        'total_attendance_days': total_att,
        'present_days': present_count,
        'late_days': late_count,
    }
    report = ReportCard.objects.create(
        student=student,
        period_start=None,
        period_end=None,
        summary_json=summary,
        overall_grade=grade,
    )
    return Response(ReportCardSerializer(report).data)


# ----- Admin-only: list students, attendance CRUD, reviews CRUD, report cards -----
class AdminStudentListView(generics.ListAPIView):
    serializer_class = UserPublicSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
    queryset = User.objects.filter(role='student').order_by('-date_joined')


class AdminAttendanceListCreateView(generics.ListCreateAPIView):
    serializer_class = AttendanceSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]

    def get_queryset(self):
        qs = Attendance.objects.all().select_related('student').order_by('-date')
        student_id = self.request.query_params.get('student')
        if student_id:
            qs = qs.filter(student_id=student_id)
        return qs


class AdminReviewListCreateView(generics.ListCreateAPIView):
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
    queryset = Review.objects.all().select_related('student', 'reviewer').order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(reviewer=self.request.user)


class AdminReportCardListView(generics.ListAPIView):
    serializer_class = ReportCardSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
    queryset = ReportCard.objects.all().select_related('student').order_by('-generated_at')

    def get_queryset(self):
        qs = super().get_queryset()
        student_id = self.request.query_params.get('student')
        if student_id:
            qs = qs.filter(student_id=student_id)
        return qs


class AdminQuizListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated, IsAdminUser]
    queryset = Quiz.objects.all().order_by('-created_at')

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return QuizCreateSerializer
        return QuizListSerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
