"""
DRF serializers for Quizopedia API.
"""
from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, Quiz, Question, QuizAttempt, Attendance, Review, ReportCard


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 'role', 'college', 'roll_number', 'phone')
        read_only_fields = ('id', 'role')


class UserPublicSerializer(serializers.ModelSerializer):
    """Minimal user info for report cards / employer view."""
    class Meta:
        model = User
        fields = ('id', 'username', 'first_name', 'last_name', 'college', 'roll_number', 'email')


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        user = authenticate(username=data['username'], password=data['password'])
        if not user:
            raise serializers.ValidationError('Invalid credentials')
        data['user'] = user
        return data


class QuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Question
        fields = ('id', 'text', 'option_a', 'option_b', 'option_c', 'option_d', 'marks', 'order')
        # Don't expose correct_answer to student until submission


class QuizListSerializer(serializers.ModelSerializer):
    question_count = serializers.SerializerMethodField()

    class Meta:
        model = Quiz
        fields = ('id', 'title', 'description', 'category', 'duration_minutes', 'total_marks', 'is_active', 'question_count')

    def get_question_count(self, obj):
        return obj.questions.count()


class QuizCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Quiz
        fields = ('title', 'description', 'category', 'duration_minutes', 'is_active')


class QuizDetailSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True, read_only=True)

    class Meta:
        model = Quiz
        fields = ('id', 'title', 'description', 'category', 'duration_minutes', 'total_marks', 'questions')


class QuizAttemptSerializer(serializers.ModelSerializer):
    quiz_title = serializers.CharField(source='quiz.title', read_only=True)
    quiz_category = serializers.CharField(source='quiz.category', read_only=True)

    class Meta:
        model = QuizAttempt
        fields = ('id', 'quiz', 'quiz_title', 'quiz_category', 'score', 'max_score', 'started_at', 'submitted_at', 'answers_json')
        read_only_fields = ('score', 'max_score', 'started_at', 'submitted_at')

    def create(self, validated_data):
        quiz = validated_data['quiz']
        validated_data['max_score'] = quiz.total_marks
        return super().create(validated_data)


class SubmitQuizSerializer(serializers.Serializer):
    answers = serializers.DictField(child=serializers.CharField(max_length=2))

    def validate_answers(self, value):
        allowed = {'A', 'B', 'C', 'D'}
        for k, v in value.items():
            if v not in allowed:
                raise serializers.ValidationError(f'Invalid answer for question {k}')
        return value


class AttendanceSerializer(serializers.ModelSerializer):
    student_name = serializers.SerializerMethodField()

    class Meta:
        model = Attendance
        fields = ('id', 'student', 'student_name', 'date', 'status', 'remarks')

    def get_student_name(self, obj):
        return (obj.student.get_full_name() or obj.student.username) if obj.student_id else '–'


class ReviewSerializer(serializers.ModelSerializer):
    student_name = serializers.SerializerMethodField()

    class Meta:
        model = Review
        fields = ('id', 'student', 'student_name', 'rating', 'comment', 'created_at')
        read_only_fields = ('created_at',)

    def get_student_name(self, obj):
        return (obj.student.get_full_name() or obj.student.username) if obj.student_id else '–'


class ReportCardSerializer(serializers.ModelSerializer):
    student_detail = UserPublicSerializer(source='student', read_only=True)

    class Meta:
        model = ReportCard
        fields = ('id', 'student', 'student_detail', 'generated_at', 'period_start', 'period_end', 'summary_json', 'overall_grade')
