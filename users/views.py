from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Avg
from django.utils import timezone
from datetime import timedelta
from django.db import IntegrityError 
from django.contrib.auth import get_user_model
from django.core.paginator import Paginator
from courses.ai_utils import ask_ai
from courses.models import ChatMessage
from django.http import JsonResponse
from .models import CareerQuestion
from .forms import CareerQuestionForm, FacultySettingsForm, StudentSettingsForm
from .models import CodingPlatform
from .forms import CodingPlatformForm
from courses.models import Quiz, QuizAttempt
from .models import ResumeTool
from .models import CoreSubject
from courses.models import CoursePDF
from .models import CoreSubject, CoreSubjectPDF
from .forms import CoreSubjectForm, CoreSubjectPDFForm
from django.views.decorators.cache import never_cache
from .forms import StudentSettingsForm, FacultySettingsForm
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from courses.models import Lesson, LessonProgress
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash

# Models and Forms imports
from .models import Profile
from .forms import RegistrationForm, UserUpdateForm, ProfileUpdateForm
from courses.models import Course, Enrollment, Assignment, Submission, Review

# ==========================================
# 1. SECURITY CHECKS & HELPERS
# ==========================================
def is_admin(user):
    # Agar user authenticated hai
    if user.is_authenticated:
        # Superuser hamesha admin
        if user.is_superuser:
            return True

        # Agar profile exist karta hai aur role Admin hai
        if hasattr(user, 'profile') and user.profile.role == 'Admin':
            return True

    # Baaki cases me False
    return False

# ==========================================
# 2. ENHANCED ADMIN VIEWS (Updated with your New Code)
# ==========================================

# --- Admin Dashboard Overview ---
@never_cache
@user_passes_test(is_admin, login_url='login')
def custom_admin_dashboard(request):

    last_month = timezone.now() - timedelta(days=30)

    context = {
        'total_students': Profile.objects.filter(role='student').count(),

        'total_faculty': Profile.objects.filter(role='faculty').count(),

        # ✅ FIXED
        'total_courses': Course.objects.filter(
            status='approved',
            is_deleted=False
        ).count(),

        # ✅ Pending Courses bhi deleted ignore kare
        'pending_courses_count': Course.objects.filter(
            status='pending',
            is_deleted=False
        ).count(),

        'pending_faculty_count': Profile.objects.filter(
            role='faculty',
            is_approved_faculty=False
        ).count(),

        'pending_user_count': Profile.objects.filter(
            is_approved=False
        ).count(),

        'active_users': User.objects.filter(
            last_login__gte=last_month
        ).count(),

        'recent_users': User.objects.all().order_by('-date_joined')[:5]
    }

    return render(request, 'users/admin_dashboard.html', context)
# --- User Management (Block/Unblock Logic) ---

@user_passes_test(is_admin)
def manage_users(request):

    query = request.GET.get('q')
    role = request.GET.get('role')

    users = User.objects.filter(
        profile__is_deleted=False,
        profile__is_approved=True,
        is_superuser=False
    )

    if query:
        users = users.filter(email__icontains=query)

    if role:
        users = users.filter(profile__role=role)

    paginator = Paginator(users, 5)

    page_number = request.GET.get('page')

    users = paginator.get_page(page_number)

    return render(
        request,
        'users/manage_user.html',
        {'users': users}
    )

@user_passes_test(is_admin)
def deleted_users(request):
    users = Profile.objects.filter(is_deleted=True)
    return render(request, 'users/deleted_users.html', {'users': users})

def restore_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    profile = user.profile

    profile.is_deleted = False
    profile.deleted_at = None
    profile.save()

    return redirect('deleted_users')

@user_passes_test(is_admin)
def clear_deleted_users(request):

    deleted_profiles = Profile.objects.filter(is_deleted=True)

    for profile in deleted_profiles:

        user = profile.user

        profile.delete()   # profile delete
        user.delete()      # django user delete

    messages.success(request, "Deleted users data cleared permanently.")

    return redirect('deleted_users')


@user_passes_test(is_admin)
def toggle_user_status(request, user_id):
    user_to_change = get_object_or_404(User, id=user_id)
    profile = user_to_change.profile
    
    # Toggle logic: True ko False, False ko True bana dega
    profile.is_blocked = not profile.is_blocked 
    profile.save()
    
    status_text = "Blocked" if profile.is_blocked else "Unblocked"
    messages.success(request, f"User {user_to_change.username} has been {status_text}.")
    return redirect('admin_manage_users')

# --- Course Approval Logic ---
@user_passes_test(is_admin)
def admin_course_list(request):

    status = request.GET.get('status')

    if status:
        courses = Course.objects.filter(status=status, is_deleted=False)
    else:
        courses = Course.objects.filter(is_deleted=False)

    paginator = Paginator(courses, 10)   # 10 courses per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'users/admin_course_list.html', {
        'page_obj': page_obj
    })


@user_passes_test(is_admin)
def approve_course(request, course_id, action):
    course = get_object_or_404(Course, id=course_id)
    if action == 'approve':
        course.status = 'approved'
    else:
        course.status = 'rejected'
    course.save()
    messages.info(request, f"Course {course.title} is now {course.status}.")
    return redirect('admin_course_list')

@user_passes_test(is_admin)
def user_requests(request):

    pending_requests = Profile.objects.filter(is_approved=False)

    # Pagination (5 per page)
    paginator = Paginator(pending_requests, 5)

    page_number = request.GET.get('page')

    page_obj = paginator.get_page(page_number)

    return render(
        request,
        'users/user_requests.html',
        {'page_obj': page_obj}
    )

# --- Faculty Approval ---
@user_passes_test(is_admin)
def faculty_requests(request):
    requests = Profile.objects.filter(role='faculty', is_approved_faculty=False)
    return render(request, 'users/faculty_requests.html', {'requests': requests})

@user_passes_test(is_admin)
def approve_faculty(request, profile_id):
    profile = get_object_or_404(Profile, id=profile_id)
    profile.is_approved_faculty = True
    profile.save()
    messages.success(request, f"Faculty {profile.user.username} approved!")
    return redirect('faculty_requests')

# ==========================================
# 3. AUTHENTICATION VIEWS
# ==========================================

def login_view(request):

    if request.method == 'POST':

        u = request.POST.get('username')
        p = request.POST.get('password')

        user = authenticate(username=u, password=p)

        if user is not None:

            profile = user.profile

            # ❌ Deleted user
            if profile.is_deleted:

                messages.error(
                    request,
                    "This account has been deleted by admin."
                )

                return redirect('login')


            # ❌ Blocked user
            if profile.is_blocked:

                messages.error(
                    request,
                    "Your account has been blocked by admin."
                )

                return redirect('login')


            # ❌ Not approved
            if not profile.is_approved:

                messages.warning(
                    request,
                    "Your account is waiting for admin approval."
                )

                return redirect('login')


            login(request, user)


            # ADMIN
            if user.is_superuser:
                return redirect('custom_admin_dashboard')


            # FACULTY
            if profile.role == 'faculty':
                return redirect('faculty_dashboard')


            # STUDENT
            return redirect('dashboard')


        else:
            messages.error(request, "Invalid Email or Password")

    return render(request, 'users/login.html')

def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            try:
                # 1. User object banao par save mat karo
                user = form.save(commit=False)
                
                # 2. EMAIL KO USERNAME BANADO
                email = form.cleaned_data.get('email')
                user.username = email 
                
                # 3. Password hash karo
                user.set_password(form.cleaned_data['password'])
                user.save()

                # 4. Profile update (Signal already profile bana chuka hoga)
                user.profile.contact = form.cleaned_data.get('contact')
                user.profile.gender = form.cleaned_data.get('gender')
                user.profile.save()

                messages.success(request, f'Account created for {email}! Please Login.')
                return redirect('login')
            except IntegrityError:
                messages.error(request, "This email is already registered.")
        else:
            # Errors dikhane ke liye
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = RegistrationForm()
    return render(request, 'users/register.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, "Logged out successfully.")
    return redirect('login')

# ==========================================
# 4. DASHBOARD VIEWS (Faculty & Student)
# ==========================================
@login_required(login_url='login')
@never_cache
def faculty_dashboard(request):

    # -------------------------
    # Role Check
    # -------------------------
    if not hasattr(request.user, 'profile') or request.user.profile.role != 'faculty':
        return redirect('dashboard')

    # -------------------------
    # Approval Check
    # -------------------------
    if not request.user.profile.is_approved_faculty:
        return render(request, 'users/pending_approval.html')

    faculty = request.user

    # -------------------------
    # Courses & Students
    # -------------------------
    my_courses = Course.objects.active().filter(instructor=faculty)
    active_courses_count = my_courses.count()

    total_students = Enrollment.objects.filter(
        course__instructor=faculty
    ).values('student').distinct().count()

    # =====================================================
    # ✅ FIXED PENDING ASSIGNMENTS LOGIC (IMPORTANT)
    # =====================================================
    assignments = Assignment.objects.filter(
        course__instructor=faculty,
        course__is_deleted=False
    )

    pending_assignment_count = 0

    for assignment in assignments:

        enrolled_students = Enrollment.objects.filter(
            course=assignment.course
        ).values_list('student', flat=True)

        submitted_students = Submission.objects.filter(
            assignment=assignment
        ).values_list('student', flat=True)

        pending_students = set(enrolled_students) - set(submitted_students)

        pending_assignment_count += len(pending_students)

    # =====================================================
    # ✅ PENDING QUIZ LOGIC (ALREADY CORRECT)
    # =====================================================
    quizzes = Quiz.objects.filter(
        course__instructor=faculty,
        course__is_deleted=False
    )

    pending_quiz_count = 0

    for quiz in quizzes:

        enrolled_students = Enrollment.objects.filter(
            course=quiz.course
        ).values_list('student', flat=True)

        attempted_students = QuizAttempt.objects.filter(
            quiz=quiz
        ).values_list('student', flat=True)

        pending_students = set(enrolled_students) - set(attempted_students)

        pending_quiz_count += len(pending_students)

    # -------------------------
    # Average Rating
    # -------------------------
    avg_rating_data = Review.objects.filter(
        course__instructor=faculty
    ).aggregate(Avg('rating'))

    average_rating = avg_rating_data['rating__avg'] or 0.0

    # -------------------------
    # Final Context
    # -------------------------
    context = {
        'my_courses': my_courses,
        'active_courses_count': active_courses_count,
        'total_students': total_students,

        # ✅ FIXED VALUE
        'assignments_pending': pending_assignment_count,

        'pending_quiz_count': pending_quiz_count,
        'average_rating': round(average_rating, 1),
    }

    return render(
        request,
        'users/faculty_dashboard.html',
        context
    )    
         
@login_required(login_url='login')
@never_cache
def student_dashboard(request):

    user = request.user

    # -------------------------
    # Admin redirect
    # -------------------------
    if user.is_superuser or (hasattr(user, 'profile') and user.profile.role == 'Admin'):
        return redirect('custom_admin_dashboard')

    # -------------------------
    # Faculty redirect
    # -------------------------
    if hasattr(user, 'profile') and user.profile.role == 'faculty':
        return redirect('faculty_dashboard')

    # -------------------------
    # ENROLLMENTS
    # -------------------------
    enrollments = Enrollment.objects.filter(
        student=user,
        course__in=Course.objects.active()
    )

    # -------------------------
    # COURSE PROGRESS CALCULATION
    # -------------------------
    for enrollment in enrollments:

        total_lessons = Lesson.objects.filter(
            module__course=enrollment.course
        ).count()

        completed_lessons = LessonProgress.objects.filter(
            student=user,
            lesson__module__course=enrollment.course,
            completed=True
        ).count()

        if total_lessons > 0:
            enrollment.progress = int((completed_lessons / total_lessons) * 100)
        else:
            enrollment.progress = 0

    # -------------------------
    # ASSIGNMENTS
    # -------------------------
    assignments = Assignment.objects.filter(
        course__in=enrollments.values_list('course', flat=True),
        course__is_deleted=False
    ).distinct().order_by('title')

    # -------------------------
    # SUBMITTED ASSIGNMENTS
    # -------------------------
    submitted_assignments = Submission.objects.filter(
        student=user
    ).values_list('assignment_id', flat=True)

    # -------------------------
    # QUIZ SECTION
    # -------------------------
    enrolled_courses = enrollments.values_list('course', flat=True)

    quizzes = Quiz.objects.filter(
        course__in=enrolled_courses,
        course__is_deleted=False
    )

    quiz_data = []

    for quiz in quizzes:

        attempt = QuizAttempt.objects.filter(
            quiz=quiz,
            student=user
        ).order_by('-id').first()

        quiz_data.append({
            'quiz': quiz,
            'attempt': attempt
        })

    # -------------------------
    # FINAL CONTEXT
    # -------------------------
    context = {
        'enrollments': enrollments,
        'assignments': assignments,
        'submitted_assignments': submitted_assignments,
        'quiz_data': quiz_data
    }

    return render(
        request,
        'users/dashboard.html',
        context
    )

# ==========================================
# 5. ADDITIONAL VIEWS
# ==========================================

def home_view(request):
    return render(request, 'home.html')

def learn_more_view(request):
    top_courses = Course.objects.all()[:3] 
    context = {'courses': top_courses, 'project_name': "AI-Powered LMS"}
    return render(request, 'learn_more.html', context)

@login_required
def course_list(request):
    courses = Course.objects.filter(instructor=request.user)
    return render(request, 'courses/course_list.html', {'courses': courses})

@login_required
def analytics_view(request):
    return render(request, 'users/analytics.html')

@login_required
def assignments_view(request):
    assignments = Assignment.objects.filter(course__instructor=request.user)
    return render(request, 'courses/assignments.html', {'assignments': assignments})

@login_required
def student_list(request):
    students = Enrollment.objects.filter(course__instructor=request.user).select_related('student')
    return render(request, 'users/student_list.html', {'students': students})

@login_required
def profile_settings(request):
    return render(request, 'users/settings.html')

@login_required(login_url='login')
@never_cache
def edit_profile(request):
    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user.profile)

        if u_form.is_valid() and p_form.is_valid():

            if p_form.cleaned_data.get('remove_picture'):
                if request.user.profile.profile_pic and request.user.profile.profile_pic.name != 'default.jpg':
                    request.user.profile.profile_pic.delete(save=False)
                request.user.profile.profile_pic = 'default.jpg'

            u_form.save()
            p_form.save()

            messages.success(request, 'Your profile has been updated!')

            # ✅ YAHI ADD KIYA GAYA HAI
            if request.user.profile.role == 'faculty':
                return redirect('faculty_dashboard')
            else:
                return redirect('dashboard')

    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=request.user.profile)

    return render(request, 'users/edit_profile.html', {
        'u_form': u_form,
        'p_form': p_form
    })

@login_required
def student_settings(request):

    if request.user.profile.role != 'student':
        return redirect('dashboard')

    context = {
        "user": request.user
    }

    return render(
        request,
        "users/student_settings.html",
        context
    )


@login_required
def faculty_settings(request):

    if request.user.profile.role != 'faculty':
        return redirect('faculty_dashboard')

    context = {
        "user": request.user
    }

    return render(
        request,
        "users/faculty_settings.html",
        context
    )

@never_cache
def user_logout(request):
    logout(request)
    request.session.flush()
    return redirect('login')  

def approve_course(request, id):
    course = get_object_or_404(Course, id=id)
    course.status = 'approved'
    course.save()
    return redirect('admin_course_list')

def reject_course(request, id):
    course = get_object_or_404(Course, id=id)
    course.status = 'rejected'
    course.save()
    return redirect('admin_course_list')

User = get_user_model()

def make_faculty(request, user_id):
    user = get_object_or_404(User, id=user_id)
    profile = user.profile
    profile.role = 'faculty'
    profile.is_approved_faculty = True
    profile.save()
    return redirect('admin_manage_users')

def make_student(request, user_id):
    user = get_object_or_404(User, id=user_id)
    user.profile.role = 'student'
    user.profile.save()
    return redirect('admin_manage_users')

def user_detail(request, user_id):
    user = get_object_or_404(User, id=user_id)
    return render(request, 'users/user_detail.html', {'user_obj': user})

def delete_course(request, course_id):
    course = get_object_or_404(Course, id=course_id)

    course.is_deleted = True
    course.deleted_at = timezone.now()
    course.save()

    messages.warning(request, f"{course.title} deleted successfully.")
    return redirect('admin_course_list')

@user_passes_test(is_admin)
def deleted_courses(request):
    courses = Course.objects.filter(is_deleted=True).order_by('-deleted_at')

    paginator = Paginator(courses, 10)  # 10 per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'users/deleted_courses.html', {
        'page_obj': page_obj
    })

@user_passes_test(is_admin)
def restore_course(request, course_id):
    course = get_object_or_404(Course, id=course_id)

    course.is_deleted = False
    course.deleted_at = None
    course.save()

    messages.success(request, f"{course.title} restored successfully.")
    return redirect('deleted_courses')

@user_passes_test(is_admin)
def clear_deleted_courses(request):

    deleted_courses = Course.objects.filter(is_deleted=True)

    for course in deleted_courses:
        course.delete()   # permanently delete

    messages.success(
        request,
        "Deleted courses cleared permanently."
    )

    return redirect('deleted_courses')

def delete_user(request, user_id):

    user = get_object_or_404(User, id=user_id)

    # Admin delete protection
    if user.is_superuser:
        messages.error(request, "Admin user cannot be deleted.")
        return redirect('admin_manage_users')

    profile = user.profile

    profile.is_deleted = True
    profile.deleted_at = timezone.now()
    profile.save()

    return redirect('admin_manage_users')

@login_required
def ai_tutor_view(request):

    if request.method == "POST":
        question = request.POST.get("question")

        # Agar question empty hai
        if not question:
            chats = ChatMessage.objects.filter(
                user=request.user
            ).order_by("created_at")

            return render(
                request,
                "users/ai_tutor.html",
                {"chats": chats}
            )

        # AI answer generate
        answer = ask_ai(question)

        # Save chat
        ChatMessage.objects.create(
            user=request.user,
            question=question,
            answer=answer
        )

        # AJAX response
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':

            return JsonResponse({
                "answer": answer,
                "status": "success"
            })

    # Chat history
    chats = ChatMessage.objects.filter(
        user=request.user
    ).order_by("created_at")

    return render(
        request,
        "users/ai_tutor.html",
        {"chats": chats}
    )

def clear_chat(request):
    ChatMessage.objects.filter(user=request.user).delete()
    return redirect('ai_tutor')

@login_required
def career_hub(request):

    platforms = CodingPlatform.objects.all()
    subjects = CoreSubject.objects.all()

    hr_questions = CareerQuestion.objects.filter(category='HR')
    oops_questions = CareerQuestion.objects.filter(category='OOPS')
    python_questions = CareerQuestion.objects.filter(category='PYTHON')

    context = {
        'platforms': platforms,
        'subjects': subjects,
        'hr_questions': hr_questions,
        'oops_questions': oops_questions,
        'python_questions': python_questions,
    }

    return render(request, 'users/career_hub.html', context)

@user_passes_test(is_admin)
def career_question_list(request):
    questions = CareerQuestion.objects.all().order_by('-id')
    return render(request, 'users/admin_career_list.html', {'questions': questions})


@user_passes_test(is_admin)
def add_career_question(request):
    form = CareerQuestionForm(request.POST or None)
    
    if form.is_valid():
        form.save()
        return redirect('career_question_list')

    return render(request, 'users/add_career_question.html', {'form': form})

@user_passes_test(is_admin)
def edit_career_question(request, id):
    question = get_object_or_404(CareerQuestion, id=id)
    form = CareerQuestionForm(request.POST or None, instance=question)

    if form.is_valid():
        form.save()
        return redirect('career_question_list')

    return render(request, 'users/add_career_question.html', {'form': form})

@user_passes_test(is_admin)
def delete_career_question(request, id):
    question = get_object_or_404(CareerQuestion, id=id)
    question.delete()
    return redirect('career_question_list')


@user_passes_test(is_admin)
def coding_platform_list(request):

    platforms = CodingPlatform.objects.all()

    subjects = CoreSubject.objects.all()  

    return render(request,
        "users/admin_platform_list.html",
        {
            "platforms": platforms,
            "subjects": subjects
        }
    )


@user_passes_test(is_admin)
def add_coding_platform(request):
    form = CodingPlatformForm(request.POST or None)

    if form.is_valid():
        form.save()
        return redirect('coding_platform_list')

    return render(request, 'users/add_platform.html', {'form': form})

@user_passes_test(is_admin)
def delete_platform(request, id):
    platform = get_object_or_404(CodingPlatform, id=id)
    platform.delete()
    return redirect('coding_platform_list')

@user_passes_test(is_admin)
def edit_platform(request, id):
    platform = get_object_or_404(CodingPlatform, id=id)
    form = CodingPlatformForm(request.POST or None, instance=platform)

    if form.is_valid():
        form.save()
        return redirect('coding_platform_list')

    return render(request, 'users/add_platform.html', {'form': form})

@login_required
def coding_platforms_page(request):
    platforms = CodingPlatform.objects.all()

    return render(request, 'users/coding_platforms.html', {
        'platforms': platforms
    })

@login_required
def resume_builder_page(request):

    platforms = CodingPlatform.objects.all()   # same model use kar rahe for now

    context = {
        "platforms": platforms
    }

    return render(
        request,
        "users/resume_builder.html",
        context
    )


@login_required
def resume_builder_page(request):

    tools = ResumeTool.objects.all()

    return render(
        request,
        "users/resume_builder.html",
        {"tools": tools}
    )


@login_required
def core_subjects_page(request):

    subjects = CoreSubject.objects.all()

    return render(
        request,
        "users/core_subjects.html",
        {"subjects": subjects}
    )

def core_subject_list(request):

    subjects = CoreSubject.objects.all()

    return render(request,
        "users/admin_core_subject_list.html",
        {"subjects": subjects}
    )

def add_core_subject(request):
    if request.method == "POST":
        form = CoreSubjectForm(request.POST, request.FILES)   # ✅ YEH ADD KARNA HAI
        if form.is_valid():
            form.save()
            return redirect("coding_platform_list")
    else:
        form = CoreSubjectForm()

    return render(request, "users/add_core_subject.html", {"form": form})

def add_core_subject_pdf(request):
    if request.method == "POST":
        form = CoreSubjectPDFForm(request.POST, request.FILES)   # ✅ YEH ADD KARNA HAI
        if form.is_valid():
            form.save()
            return redirect("coding_platform_list")
    else:
        form = CoreSubjectPDFForm()

    return render(request, "users/add_core_subject_pdf.html", {"form": form})

def edit_core_subject(request, id):
    subject = get_object_or_404(CoreSubject, id=id)
    form = CoreSubjectForm(request.POST or None, request.FILES or None, instance=subject)

    if form.is_valid():
        form.save()
        return redirect('coding_platform_list')

    return render(request, "users/add_core_subject.html", {"form": form})

def delete_core_subject(request, id):
    subject = get_object_or_404(CoreSubject, id=id)
    subject.delete()
    return redirect('coding_platform_list')

def edit_core_subject_pdf(request, id):
    pdf = get_object_or_404(CoreSubjectPDF, id=id)
    form = CoreSubjectPDFForm(
        request.POST or None,         
        request.FILES or None,                              
        instance=pdf                
    )

    if form.is_valid():   
        form.save()
        return redirect('coding_platform_list')

    return render(
        request,
        "users/add_core_subject_pdf.html",
        {"form": form}
    )

def delete_core_subject_pdf(request, id):
    pdf = get_object_or_404(CoreSubjectPDF, id=id) 
    pdf.delete()
    return redirect('coding_platform_list')

def student_pdf_view(request, pdf_id):
    pdf = get_object_or_404(CoreSubjectPDF, id=pdf_id)
    return render(request, "users/student_pdf_view.html", {"pdf": pdf})

@login_required
def student_settings(request):

    profile = request.user.profile   

    if request.method == "POST":

        form = StudentSettingsForm(
            request.POST,
            instance=profile
        )

        password_form = PasswordChangeForm(
            request.user,
            request.POST
        )

        # SETTINGS SAVE
        if form.is_valid():
            form.save()

        # PASSWORD CHANGE ONLY IF FILLED
        if request.POST.get("old_password"):

            if password_form.is_valid():

                user = password_form.save()

                update_session_auth_hash(
                    request,
                    user
                )

        messages.success(request, "Settings updated")     

        return redirect('student_settings')

    else:

        form = StudentSettingsForm(instance=profile)

        password_form = PasswordChangeForm(request.user)

    return render(
        request,
        "users/student_settings.html",
        {
            "form": form,
            "password_form": password_form
        }
    )

@login_required
def faculty_settings(request):

    profile = request.user.profile

    if request.method == "POST":

        form = FacultySettingsForm(
            request.POST,
            instance=profile
        )

        password_form = PasswordChangeForm(
            request.user,
            request.POST
        )

        # --- Save Bio / Dark Mode ---
        if form.is_valid():
            form.save()

        # --- Change Password ONLY if filled ---
        if request.POST.get("old_password"):

            if password_form.is_valid():

                user = password_form.save()

                update_session_auth_hash(
                    request,
                    user
                )

        messages.success(request, "Settings updated successfully")

        return redirect('faculty_settings')

    else:

        form = FacultySettingsForm(instance=profile)

        password_form = PasswordChangeForm(request.user)

    return render(
        request,
        "users/faculty_settings.html",
        {
            "form": form,
            "password_form": password_form
        }
    )

@user_passes_test(is_admin)
def approve_user(request, profile_id, role):

    profile = get_object_or_404(Profile, id=profile_id)   

    profile.is_approved = True
    profile.role = role

    if role == "faculty":
        profile.is_approved_faculty = True              

    profile.save()           

    messages.success(request, "User approved successfully")

    return redirect('user_requests')   

@user_passes_test(is_admin)     
def delete_pending_user(request, profile_id):

    profile = get_object_or_404(Profile, id=profile_id)

    user = profile.user           

    # Profile delete
    profile.delete()      

    # Django user delete
    user.delete()

    messages.warning(request, "Pending user request deleted.")    
     
    return redirect('user_requests')  

@login_required
def faculty_edit_profile(request):

    # 🔐 Safety check
    if request.user.profile.role != 'faculty':
        return redirect('dashboard')

    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user.profile)

        if u_form.is_valid() and p_form.is_valid():

            if p_form.cleaned_data.get('remove_picture'):
                if request.user.profile.profile_pic and request.user.profile.profile_pic.name != 'default.jpg':
                    request.user.profile.profile_pic.delete(save=False)
                request.user.profile.profile_pic = 'default.jpg'

            u_form.save()
            p_form.save()

            messages.success(request, 'Faculty profile updated successfully!')
            return redirect('faculty_dashboard')

    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=request.user.profile)

    return render(request, 'users/faculty_edit_profile.html', {
        'u_form': u_form,
        'p_form': p_form
    })

@user_passes_test(is_admin)
def admin_change_password(request):

    if request.method == "POST":
        form = PasswordChangeForm(request.user, request.POST)

        if form.is_valid():
            user = form.save()

            # 🔥 important (logout na ho)
            update_session_auth_hash(request, user)

            messages.success(request, "Password changed successfully!")
            return redirect('admin_change_password')

    else:
        form = PasswordChangeForm(request.user)

    return render(request, 'users/admin_change_password.html', {
        'form': form
    })

 










































