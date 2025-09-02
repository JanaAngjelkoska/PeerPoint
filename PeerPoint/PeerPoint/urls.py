from PeerPointApp import views
from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from PeerPointApp.views import custom_login_view

urlpatterns = [
    path('', views.quiz_courses_view, name='quiz_courses'),
    path('quiz/<int:course_id>/', views.quiz_view, name='quiz'),
    path('archive/', views.user_archive_view, name='user_archive'),
    path('add-to-archive/<int:question_id>/', views.add_question_to_archive, name='add_to_archive'),

    path('community/', views.community_view, name='community'),
    path('group/<int:group_id>/', views.group_chat_view, name='group_chat'),
    path('join-group/<int:group_id>/', views.join_group, name='join_group'),

    # Side panel features
    path('pomodoro/', views.pomodoro_timer_view, name='pomodoro_timer'),
    path('ai-chat/', views.ai_chat_view, name='ai_chat'),
    path('admin/', admin.site.urls),
    path('accounts/login/', custom_login_view, name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(), name='logout'),
]
