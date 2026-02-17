"""
Admin panel for Quizopedia.
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Quiz, Question, QuizAttempt, Attendance, Review, ReportCard


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'college', 'roll_number', 'is_staff')
    list_filter = ('role', 'is_staff')
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Quizopedia', {'fields': ('role', 'college', 'roll_number', 'phone', 'profile_picture')}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Quizopedia', {'fields': ('role', 'college', 'roll_number', 'phone')}),
    )


class QuestionInline(admin.TabularInline):
    model = Question
    extra = 0
    ordering = ['order']


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'duration_minutes', 'total_marks', 'is_active', 'created_at')
    list_filter = ('category', 'is_active')
    search_fields = ('title', 'description')
    inlines = [QuestionInline]
    raw_id_fields = ('created_by',)


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('quiz', 'text_short', 'correct_answer', 'marks', 'order')
    list_filter = ('quiz',)
    search_fields = ('text',)

    def text_short(self, obj):
        return obj.text[:60] + '...' if len(obj.text) > 60 else obj.text
    text_short.short_description = 'Question'


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ('student', 'quiz', 'score', 'max_score', 'started_at', 'submitted_at')
    list_filter = ('quiz',)
    search_fields = ('student__username', 'student__email')
    raw_id_fields = ('student', 'quiz')


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('student', 'date', 'status', 'remarks')
    list_filter = ('status', 'date')
    search_fields = ('student__username',)
    raw_id_fields = ('student',)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('student', 'reviewer', 'rating', 'created_at')
    list_filter = ('rating',)
    search_fields = ('student__username', 'comment')
    raw_id_fields = ('student', 'reviewer')


@admin.register(ReportCard)
class ReportCardAdmin(admin.ModelAdmin):
    list_display = ('student', 'overall_grade', 'generated_at', 'period_start', 'period_end')
    list_filter = ('overall_grade',)
    search_fields = ('student__username',)
    raw_id_fields = ('student',)
