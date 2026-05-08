from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [     
    path('', views.home_view, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    
    # Maine isse views.logout_view par set kiya hai taaki "Logged out successfully" message dikhe
    path('logout/', views.user_logout, name='logout'),

    # --- ERROR FIX ---
    # Purana 'views.dashboard' hata diya, ab ye sahi function use karega
    path('dashboard/', views.student_dashboard, name='dashboard'),

    path('learn-more/', views.learn_more_view, name='learn_more'),
    
    path('dashboard/faculty/', views.faculty_dashboard, name='faculty_dashboard'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('analytics/', views.analytics_view, name='analytics'),
    path('students/', views.student_list, name='student_list'),
    # path('settings/', views.profile_settings, name='settings'),
    # student settings
    path('settings/student/', views.student_settings, name='student_settings'),

    # faculty settings
    path('settings/faculty/', views.faculty_settings, name='faculty_settings'),
    # custom admin panel 
    path('admin-panel/', views.custom_admin_dashboard, name='custom_admin_dashboard'),
    path('admin-panel/users/', views.manage_users, name='admin_manage_users'),
    path('admin-panel/users/toggle/<int:user_id>/', views.toggle_user_status, name='toggle_user_status'),
    path('admin-panel/courses/', views.admin_course_list, name='admin_course_list'),
    path('admin-panel/courses/approve/<int:course_id>/<str:action>/', views.approve_course, name='approve_course'),
    path('admin-panel/faculty-requests/', views.faculty_requests, name='faculty_requests'),
    path('admin-panel/faculty-approve/<int:profile_id>/', views.approve_faculty, name='approve_faculty'),
    path('admin-panel/analytics/', views.analytics_view, name='analytics_view'),

    path('approve-course/<int:id>/', views.approve_course, name='approve_course'),
    path('reject-course/<int:id>/', views.reject_course, name='reject_course'),

    path('make-faculty/<int:user_id>/', views.make_faculty, name='make_faculty'),
    path('make-student/<int:user_id>/', views.make_student, name='make_student'),
    path('user/<int:user_id>/', views.user_detail, name='user_detail'),
    path('admin-panel/courses/delete/<int:course_id>/', views.delete_course, name='delete_course'),
    path('admin-panel/deleted-courses/', views.deleted_courses, name='deleted_courses'),
    path('admin-panel/courses/restore/<int:course_id>/', views.restore_course, name='restore_course'),
    path('admin-panel/delete-user/<int:user_id>/', views.delete_user, name='delete_user'),
    path('admin-panel/deleted-users/', views.deleted_users, name='deleted_users'),
    path('admin-panel/restore-user/<int:user_id>/', views.restore_user, name='restore_user'),
    path('ai-tutor/', views.ai_tutor_view, name='ai_tutor'),
    path('clear-chat/', views.clear_chat, name='clear_chat'),
    path('career-hub/', views.career_hub, name='career_hub'),
    path('career-hub/coding-practice/', views.coding_platforms_page, name='coding_platforms_page'),
    path('career-hub/resume-builder/', views.resume_builder_page, name='resume_builder_page'),
    path('career-hub/core-subjects/', views.core_subjects_page, name='core_subjects_page'),

    path('admin-panel/career/', views.career_question_list, name='career_question_list'),
    path('admin-panel/career/add/', views.add_career_question, name='add_career_question'),
    path('admin-panel/career/edit/<int:id>/', views.edit_career_question, name='edit_career_question'),
    path('admin-panel/career/delete/<int:id>/', views.delete_career_question, name='delete_career_question'),
    
    path('admin-panel/platforms/', views.coding_platform_list, name='coding_platform_list'),
    path('admin-panel/platforms/add/', views.add_coding_platform, name='add_platform'),
    path('admin-panel/platforms/edit/<int:id>/', views.edit_platform, name='edit_platform'),
    path('admin-panel/platforms/delete/<int:id>/', views.delete_platform, name='delete_platform'),

    path('admin-panel/core-subjects/',views.core_subject_list,name="core_subject_list"),
    path('admin-panel/core-subjects/add/',views.add_core_subject,name="add_core_subject"),
    path('admin-panel/core-subjects/pdf/add/', views.add_core_subject_pdf, name="add_core_subject_pdf"),
    
    path('admin-panel/core-subjects/edit/<int:id>/', views.edit_core_subject, name='edit_core_subject'),
    path('admin-panel/core-subjects/delete/<int:id>/', views.delete_core_subject, name='delete_core_subject'),
    path('admin-panel/core-subjects/pdf/edit/<int:id>/', views.edit_core_subject_pdf, name='edit_core_subject_pdf'),
    path('admin-panel/core-subjects/pdf/delete/<int:id>/', views.delete_core_subject_pdf, name='delete_core_subject_pdf'),
    path('career-hub/pdf/<int:pdf_id>/', views.student_pdf_view, name='student_pdf_view'),
    path('career-hub/core-subjects/', views.core_subjects_page, name='core_subjects'),
    path('admin-panel/user-requests/', views.user_requests, name='user_requests'),
    path('admin-panel/user-approve/<int:profile_id>/<str:role>/', views.approve_user, name='approve_user'),
    path('admin-panel/clear-deleted-users/', views.clear_deleted_users, name='clear_deleted_users'),
    path('admin-panel/clear-deleted-courses/', views.clear_deleted_courses, name='clear_deleted_courses'),
    path('delete-pending-user/<int:profile_id>/', views.delete_pending_user, name='delete_pending_user'),
    path('faculty/profile/edit/', views.faculty_edit_profile, name='faculty_edit_profile'),
    path('admin-panel/change-password/', views.admin_change_password, name='admin_change_password'),
]

