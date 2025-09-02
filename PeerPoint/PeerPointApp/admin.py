from django.contrib import admin
from .models import (
    StudyTechnique, Course, Quiz, AIQuestion, UserQuestionArchive,
    QuizAttempt, Group, ChatMessage, UserProfile
)


@admin.register(StudyTechnique)
class StudyTechniqueAdmin(admin.ModelAdmin):
    list_display = ['name', 'description']
    search_fields = ['name']


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['name', 'difficulty', 'created_at']
    list_filter = ['difficulty', 'created_at']
    search_fields = ['name', 'description']
    ordering = ['-created_at']


class AIQuestionInline(admin.TabularInline):
    model = AIQuestion
    extra = 1
    fields = ['text', 'question_type', 'correct_answer']


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ['title', 'course', 'created_at', 'question_count']
    list_filter = ['course', 'created_at']
    search_fields = ['title', 'course__name']
    inlines = [AIQuestionInline]

    def question_count(self, obj):
        return obj.questions.count()

    question_count.short_description = 'Questions'


@admin.register(AIQuestion)
class AIQuestionAdmin(admin.ModelAdmin):
    list_display = ['text_preview', 'question_type', 'quiz', 'correct_answer']
    list_filter = ['question_type', 'quiz__course']
    search_fields = ['text', 'correct_answer']

    def text_preview(self, obj):
        return obj.text[:50] + "..." if len(obj.text) > 50 else obj.text

    text_preview.short_description = 'Question Text'


@admin.register(UserQuestionArchive)
class UserQuestionArchiveAdmin(admin.ModelAdmin):
    list_display = ['user', 'question_preview', 'archived_at']
    list_filter = ['archived_at', 'question__question_type']
    search_fields = ['user__username', 'question__text']

    def question_preview(self, obj):
        return obj.question.text[:50] + "..." if len(obj.question.text) > 50 else obj.question.text

    question_preview.short_description = 'Question'


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ['user', 'quiz', 'score', 'completed_at']
    list_filter = ['completed_at', 'quiz__course']
    search_fields = ['user__username', 'quiz__title']
    readonly_fields = ['completed_at']


class ChatMessageInline(admin.TabularInline):
    model = ChatMessage
    extra = 0
    readonly_fields = ['timestamp']
    fields = ['sender', 'content', 'shared_question', 'timestamp']


@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_by', 'member_count', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'description']
    filter_horizontal = ['members']
    inlines = [ChatMessageInline]

    def member_count(self, obj):
        return obj.members.count()

    member_count.short_description = 'Members'


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ['sender', 'group', 'content_preview', 'shared_question', 'timestamp']
    list_filter = ['timestamp', 'group']
    search_fields = ['sender__username', 'content']
    readonly_fields = ['timestamp']

    def content_preview(self, obj):
        return obj.content[:30] + "..." if len(obj.content) > 30 else obj.content

    content_preview.short_description = 'Content'


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'preferred_technique']
    list_filter = ['preferred_technique']
    search_fields = ['user__username']