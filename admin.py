from django.contrib import admin
from .models import (
    Discipline, Course, Topic, Lesson, Question, QuestionOption,
    Exam, Attempt, AttemptAnswer
)

class QuestionOptionInline(admin.TabularInline):
    model = QuestionOption
    extra = 4

@admin.register(Discipline)
class DisciplineAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_active")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("title", "discipline", "is_active")
    list_filter = ("discipline", "is_active")
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ("title",)

@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ("title", "course", "parent", "order")
    list_filter = ("course__discipline", "course")
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ("title",)

@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ("title", "topic", "status", "reviewed_by", "updated_at")
    list_filter = ("status", "topic__course__discipline")
    search_fields = ("title", "body")
    readonly_fields = ("created_at", "updated_at")

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("id", "topic", "difficulty", "status", "reviewed_by")
    list_filter = ("status", "difficulty", "topic__course__discipline")
    search_fields = ("stem", "explanation", "source_reference")
    inlines = [QuestionOptionInline]

@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = ("title", "duration_minutes", "is_published")
    list_filter = ("is_published",)
    filter_horizontal = ("topics", "questions")

@admin.register(Attempt)
class AttemptAdmin(admin.ModelAdmin):
    list_display = ("user", "exam", "started_at", "submitted_at", "score")
    list_filter = ("exam",)

admin.site.register(AttemptAnswer)
