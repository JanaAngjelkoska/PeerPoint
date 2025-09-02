from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q
from django.contrib.auth import authenticate, login
from django import forms
from .models import Course, Quiz, AIQuestion, Group, ChatMessage, UserQuestionArchive, QuizAttempt
import json


class CustomLoginForm(forms.Form):
    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)


def custom_login_view(request):
    if request.method == 'POST':
        form = CustomLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('community')
            else:
                messages.error(request, 'Invalid username or password.')
    else:
        form = CustomLoginForm()
    return render(request, 'registration/login.html', {'form': form})


def quiz_courses_view(request):
    search_query = request.GET.get('search', '')
    difficulty_filter = request.GET.get('difficulty', '')

    courses = Course.objects.all()

    if search_query:
        courses = courses.filter(
            Q(name__icontains=search_query) | Q(description__icontains=search_query)
        )

    if difficulty_filter:
        courses = courses.filter(difficulty=difficulty_filter)

    courses = courses.order_by('-created_at')

    context = {
        'courses': courses,
        'search_query': search_query,
        'difficulty_filter': difficulty_filter,
        'difficulty_choices': Course.DIFFICULTY_CHOICES,
    }
    return render(request, 'study_app/quiz_courses.html', context)


def quiz_view(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    quiz = course.quizzes.first()  # Get the first quiz for this course

    if not quiz:
        messages.error(request, 'No quiz available for this course.')
        return redirect('quiz_courses')

    questions = quiz.questions.all()

    if request.method == 'POST':
        # Handle quiz submission
        score = 0
        total_questions = questions.count()
        user_answers = {}

        for question in questions:
            answer_key = f'question_{question.id}'
            user_answer = request.POST.get(answer_key, '')
            user_answers[question.id] = user_answer

            if user_answer.lower() == question.correct_answer.lower():
                score += 1

        # Save quiz attempt
        QuizAttempt.objects.create(
            user=request.user,
            quiz=quiz,
            score=score
        )

        # Calculate thresholds for template
        threshold_80 = int(total_questions * 0.8)
        threshold_60 = int(total_questions * 0.6)

        return render(request, 'study_app/quiz_results.html', {
            'course': course,
            'quiz': quiz,
            'questions': questions,
            'score': score,
            'total_questions': total_questions,
            'user_answers': user_answers,
            'threshold_80': threshold_80,
            'threshold_60': threshold_60,
        })

    context = {
        'course': course,
        'quiz': quiz,
        'questions': questions,
    }
    return render(request, 'study_app/quiz.html', context)


def add_question_to_archive(request, question_id):
    question = get_object_or_404(AIQuestion, id=question_id)

    archive_item, created = UserQuestionArchive.objects.get_or_create(
        user=request.user,
        question=question
    )

    if created:
        messages.success(request, 'Question added to your archive!')
    else:
        messages.info(request, 'Question is already in your archive.')

    return JsonResponse({'success': True, 'created': created})


@login_required
def community_view(request):
    groups = request.user.study_groups.all()
    context = {
        'groups': groups,
    }
    return render(request, 'study_app/community.html', context)


def group_chat_view(request, group_id):
    group = get_object_or_404(Group, id=group_id)

    # Check if user is a member of the group
    if not group.members.filter(id=request.user.id).exists():
        messages.error(request, 'You are not a member of this group.')
        return redirect('community')

    messages_list = group.messages.all().order_by('timestamp')
    archived_questions = request.user.archived_questions.all()

    if request.method == 'POST':
        content = request.POST.get('message', '')
        shared_question_id = request.POST.get('shared_question', '')

        if content or shared_question_id:
            shared_question = None
            if shared_question_id:
                shared_question = get_object_or_404(AIQuestion, id=shared_question_id)

            ChatMessage.objects.create(
                group=group,
                sender=request.user,
                content=content,
                shared_question=shared_question
            )
            return redirect('group_chat', group_id=group_id)

    context = {
        'group': group,
        'messages': messages_list,
        'archived_questions': archived_questions,
    }
    return render(request, 'study_app/group_chat.html', context)


def user_archive_view(request):
    archived_questions = request.user.archived_questions.all().order_by('-archived_at')
    context = {
        'archived_questions': archived_questions,
    }
    return render(request, 'study_app/user_archive.html', context)


def pomodoro_timer_view(request):
    return JsonResponse({
        'timer_started': True,
        'duration': 25 * 60,  # 25 minutes in seconds
        'message': 'Pomodoro timer started!'
    })


def ai_chat_view(request):
    if request.method == 'POST':
        user_message = request.POST.get('message', '')
        # Mock AI response
        ai_response = f"Thanks for your message: '{user_message}'. This is a mock AI response. How can I help you with your studies today?"
        return JsonResponse({
            'response': ai_response,
            'success': True
        })

    return JsonResponse({'error': 'Invalid request method'})


def join_group(request, group_id):
    group = get_object_or_404(Group, id=group_id)
    group.members.add(request.user)
    messages.success(request, f'You have joined the group "{group.name}"!')
    return redirect('community')