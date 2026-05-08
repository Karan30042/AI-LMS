from django.urls import path
from . import views
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

class UserRegisterForm(UserCreationForm):
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

urlpatterns = [
    # path('<int:course_id>/', views.course_detail, name='course_detail'),
    # path('<int:pk>/', views.course_detail, name='course_detail'),
    path('my-courses/', views.faculty_courses, name='my_courses'),
    path('create/', views.create_course, name='create_course'),
    path('builder/<int:course_id>/', views.course_builder, name='course_builder'),
    path('', views.course_list, name='course_list'), 
    path('my-courses/', views.course_list, name='course_list'), # Ye pehle se ho sakta hai
    # path('assignments/', views.assignments_view, name='assignments'),
    path('quizzes/', views.quiz_list, name='quiz_list'),

     # Ye 3 naye URLs hone chahiye:
    path('course-builder/<int:course_id>/', views.course_builder, name='course_builder'),
    path('add-lesson/<int:module_id>/', views.add_lesson, name='add_lesson'),
    path('add-module/<int:course_id>/', views.add_module, name='add_module'),
    path('lesson/delete/<int:lesson_id>/', views.delete_lesson, name='delete_lesson'),
    path('all/', views.all_courses, name='all_courses'),
    path('enroll/<int:course_id>/', views.enroll_course, name='enroll_course'),

    path('assignments/create/', views.create_assignment, name='create_assignment'),
    path('assignments/', views.faculty_assignments, name='faculty_assignments'),
    path('assignments/delete/<int:assignment_id>/', views.delete_assignment, name='delete_assignment'),

    path('student-assignments/', views.student_assignments, name='student_assignments'),
    path('submit/<int:assignment_id>/', views.submit_assignment, name='submit_assignment'),
    path('unsubmit/<int:assignment_id>/', views.unsubmit_assignment, name='unsubmit_assignment'),
    path('assignment/<int:assignment_id>/submissions/', views.assignment_submissions, name='assignment_submissions'),
    path('assignment/<int:assignment_id>/edit/', views.edit_assignment, name='edit_assignment'),
    path('faculty/students/', views.faculty_students_list, name='faculty_students_list'),
    path('faculty/pending-assignments/', views.faculty_pending_assignments, name='faculty_pending_assignments'),

    path('quiz/create/', views.create_quiz, name='create_quiz'),
    path('quiz/<int:quiz_id>/add-question/', views.add_quiz_question, name='add_quiz_question'),
    path('quiz/<int:quiz_id>/attempt/', views.attempt_quiz, name='attempt_quiz'),
    path('quiz/<int:quiz_id>/delete/', views.delete_quiz, name='delete_quiz'),
    path('quiz/<int:quiz_id>/edit/', views.edit_quiz, name='edit_quiz'),
    path('quiz/<int:quiz_id>/result/', views.quiz_result_view, name='quiz_result'),
    path('quiz/<int:quiz_id>/detail/', views.quiz_detail, name='quiz_detail'),
    path('faculty/students/', views.faculty_students_list, name='faculty_students_list'),
    path('faculty/pending-quizzes/', views.faculty_pending_quizzes, name='faculty_pending_quizzes'),
    path('quiz/<int:quiz_id>/submissions/', views.quiz_submissions, name='quiz_submissions'),
    path('quiz/attempt/<int:attempt_id>/view/', views.view_quiz_attempt, name='view_quiz_attempt'),
    path('course/delete/<int:course_id>/', views.delete_course, name='delete_course'),
    path("admin-panel/pdfs/", views.admin_pdf_list, name="admin_pdf_list"),
    path("admin-panel/pdfs/add/", views.add_pdf, name="add_pdf"),
    path('lesson/<int:lesson_id>/', views.lesson_detail, name='lesson_detail'), 
    path('save-progress/<int:lesson_id>/', views.save_video_progress, name='save_video_progress'),
    path('complete-lesson/<int:lesson_id>/', views.complete_lesson, name='complete_lesson'),
    path('certificate/<int:course_id>/', views.download_certificate, name='download_certificate'),
    path('course/<int:course_id>/', views.course_detail, name='course_detail'),
    path('course/<int:course_id>/assignments/', views.course_assignments, name='course_assignments'),
    path('course/<int:course_id>/quizzes/', views.course_quizzes, name='course_quizzes'),
    path("assignment-submissions/<int:assignment_id>/", views.assignment_submissions, name="assignment_submissions"),
    path("grade-submission/<int:submission_id>/", views.grade_submission,name="grade_submission"),
    path("quiz-grade/<int:attempt_id>/", views.grade_quiz_attempt, name="grade_quiz_attempt"),
    path('stream/<path:path>/', views.stream_video, name='stream_video'),
]
