# Create your views here.
import re  # 🔥 Ye line AI ne auto-split ke liye add ki hai
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .forms import UserRegisterForm
from .models import Course
from .forms import CourseForm
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import Course, Module, Lesson, Quiz, Enrollment
from .forms import CourseForm, ModuleForm, LessonForm
from .ai_utils import generate_summary, generate_quiz_from_text
from .forms import AssignmentForm
from django.utils import timezone
from .models import Assignment, Enrollment, Submission
from django.contrib.auth.models import User
from collections import defaultdict
from .forms import QuizForm, QuizQuestionForm, QuizQuestion
from .models import Quiz, QuizChoice, QuizAttempt
from .forms import CoursePDFForm
from .models import CoursePDF, Course
from django.http import JsonResponse
from recommendations.recommendation_engine import get_course_recommendations

from .models import Certificate, LessonProgress, Submission
from .models import LessonProgress
from .models import Submission
from .models import QuizAttempt
from django.conf import settings
from .utils.range_stream import range_stream, HttpResponse
import os

def home(request):
    return render(request, 'app.html')

def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            form.save() # Saves the user to the database
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}! You can now login.')
            return redirect('login')
    else:
        form = UserRegisterForm()
    return render(request, 'users/register.html', {'form': form})

@login_required
def course_detail(request, course_id):

    # -----------------------------
    # 1. COURSE FETCH
    # -----------------------------
    course = get_object_or_404(Course, id=course_id)

    modules = Module.objects.filter(
        course=course
    ).order_by('order').prefetch_related('lessons')

    # -----------------------------
    # 2. FIRST LESSON
    # -----------------------------
    lesson = Lesson.objects.filter(
        module__course=course
    ).order_by('module__order', 'order').first()

    # -----------------------------
    # 3. NEXT LESSON
    # -----------------------------
    next_lesson = None

    if lesson:
        next_lesson = Lesson.objects.filter(
            module__course=course,
            module__order__gte=lesson.module.order
        ).exclude(id=lesson.id).order_by(
            'module__order', 'order'
        ).first()

    # -----------------------------
    # 4. VIDEO PROGRESS
    # -----------------------------
    progress_seconds = 0

    if lesson:
        progress_obj = LessonProgress.objects.filter(
            student=request.user,
            lesson=lesson
        ).first()

        if progress_obj:
            progress_seconds = progress_obj.progress_seconds

    # -----------------------------
    # 5. COURSE PROGRESS %
    # -----------------------------
    total_lessons = Lesson.objects.filter(
        module__course=course
    ).count()

    completed_lessons = LessonProgress.objects.filter(
        student=request.user,
        lesson__module__course=course,
        completed=True
    ).count()

    progress = 0

    if total_lessons > 0:
        progress = int((completed_lessons / total_lessons) * 100)

    # -----------------------------
    # 6. ASSIGNMENT UNLOCK LOGIC
    # -----------------------------
    assignment_unlocked = progress >= 80

    # -----------------------------
    # 7. QUIZ UNLOCK LOGIC
    # -----------------------------
    submission_passed = Submission.objects.filter(
        assignment__course=course,
        student=request.user,
        result="pass"
    ).exists()

    quiz_unlocked = submission_passed

    # -----------------------------
    # 8. QUIZ PASSED CHECK
    # -----------------------------
    quiz_passed = QuizAttempt.objects.filter(
        quiz__course=course,
        student=request.user,
        result="pass"
    ).exists()

    # -----------------------------
    # 9. RECOMMENDED COURSES
    # -----------------------------
    recommended_courses = get_course_recommendations(course.id)

    # -----------------------------
    # 10. COMPLETION CHECKS
    # -----------------------------
    lesson_completed = LessonProgress.objects.filter(
        student=request.user,
        lesson=lesson,
        completed=True
    ).exists() if lesson else False

    assignment_completed = Submission.objects.filter(
        student=request.user,
        assignment__course=course
    ).exists()

    quiz_completed = QuizAttempt.objects.filter(
        student=request.user,
        quiz__course=course
    ).exists()

    # -----------------------------
    # 11. CERTIFICATE GENERATION
    # -----------------------------
    if lesson_completed and submission_passed and quiz_passed:

        Certificate.objects.get_or_create(
            student=request.user,
            course=course,
            defaults={
                "certificate_id": f"CERT-{request.user.id}-{course.id}"
            }
        )

    # -----------------------------
    # 12. CERTIFICATE CHECK
    # -----------------------------
    certificate_exists = Certificate.objects.filter(
        student=request.user,
        course=course
    ).exists()

    # -----------------------------
    # ✅ COMPLETED LESSON IDS (ADD HERE)
    # -----------------------------
    completed_lesson_ids = LessonProgress.objects.filter(
        student=request.user,
        lesson__module__course=course,
        completed=True
    ).values_list('lesson_id', flat=True)

    # -----------------------------
    # 13. CONTEXT
    # -----------------------------
    context = {
        'course': course,
        'modules': modules,
        'recommended_courses': recommended_courses,

        'lesson': lesson,
        'next_lesson': next_lesson,
        'progress_seconds': progress_seconds,

        'progress': progress,
        'assignment_unlocked': assignment_unlocked,
        'quiz_unlocked': quiz_unlocked,

        'lesson_completed': lesson_completed,
        'assignment_completed': assignment_completed,
        'quiz_completed': quiz_completed,

        'quiz_passed': quiz_passed,
        'certificate_exists': certificate_exists,

        # 🔥 ADD THIS LINE
        'completed_lesson_ids': list(completed_lesson_ids),
    }

    return render(
        request,
        'courses/course_detail.html',
        context
    )

@login_required
def lesson_detail(request, lesson_id):

    lesson = get_object_or_404(Lesson, id=lesson_id)

    module = lesson.module
    course = module.course

    # -----------------------------
    # NEXT LESSON LOGIC (FULL COURSE)
    # -----------------------------
    next_lesson = Lesson.objects.filter(
        module__course=course,
        module__order__gte=module.order
    ).exclude(id=lesson.id).order_by(
        'module__order', 'order'
    ).first()

    # -----------------------------
    # VIDEO PROGRESS
    # -----------------------------
    progress_seconds = 0

    progress = LessonProgress.objects.filter(
        student=request.user,
        lesson=lesson
    ).first()

    if progress:
        progress_seconds = progress.progress_seconds

    context = {
        "lesson": lesson,
        "course": course,
        "next_lesson": next_lesson,
        "progress_seconds": progress_seconds
    }

    return render(
        request,
        "courses/lesson_detail.html",
        context
    )
# 1. HELPER FUNCTION (Ise View ke Upar rakhein)
# ==========================================
def is_faculty_check(user):
    # Pehle check karein user login hai ya nahi
    if not user.is_authenticated:
        return False
    # Phir check karein ki user ke paas Profile hai ya nahi
    if hasattr(user, 'profile'):
        return user.profile.is_faculty
    return False

# 2. FACULTY VIEW
@login_required
def create_course(request):
    if request.method == 'POST':
        form = CourseForm(request.POST, request.FILES)
        if form.is_valid():
            course = form.save(commit=False)
            course.instructor = request.user  # Automatically assign logged-in faculty
            course.faculty = request.user  # Logged in user ko faculty set kar diya
            course.save()
            messages.success(request, f"Course '{course.title}' created successfully!")
            return redirect('course_builder', course_id=course.id)
    else:
        form = CourseForm()

    return render(request, 'courses/create_course.html', {'form': form})

def course_list(request):
    courses = Course.objects.filter(status='published') 
    return render(request, 'courses/course_list.html', {'courses': courses})

def assignments_view(request):
    # Abhi ke liye sirf ek simple page return karega 
    return render(request, 'courses/assignments.html')

@login_required
@login_required
def quiz_list(request):

    # -------------------------
    # FACULTY VIEW (NO CHANGE)
    # -------------------------
    if hasattr(request.user, 'profile') and request.user.profile.role == 'faculty':

        my_courses = Course.objects.active().filter(
            instructor=request.user
        )

        quizzes = Quiz.objects.filter(
            course__in=my_courses,
            course__is_deleted=False
        ).order_by('-id')

        return render(request, 'courses/quiz_list.html', {
            'quizzes': quizzes,
            'is_faculty': True
        })


    # -------------------------
    # STUDENT VIEW (FINAL 🔥)
    # -------------------------
    user = request.user

    enrollments = Enrollment.objects.filter(
        student=user,
        course__is_deleted=False
    )

    allowed_quizzes = []

    for enrollment in enrollments:

        course = enrollment.course

        # 🔹 Total assignments
        assignments = Assignment.objects.filter(course=course)
        total_assignments = assignments.count()

        # 🔹 Passed assignments (FACULTY DECISION)
        passed_assignments = Submission.objects.filter(
            student=user,
            assignment__course=course,
            result__iexact='PASS'   # ✅ FINAL (case-insensitive safe)
        ).count()

        # ✅ CONDITION: ALL assignments PASS
        if total_assignments > 0 and passed_assignments == total_assignments:

            course_quizzes = Quiz.objects.filter(
                course=course,
                course__is_deleted=False
            )

            allowed_quizzes.extend(course_quizzes)


    # -------------------------
    # ATTEMPT DATA (same logic)
    # -------------------------
    quiz_data = []

    for quiz in allowed_quizzes:

        attempt = QuizAttempt.objects.filter(
            quiz=quiz,
            student=user
        ).order_by('-id').first()

        quiz_data.append({
            'quiz': quiz,
            'attempt': attempt
        })


    return render(request, 'courses/student_quiz_list.html', {
        'quiz_data': quiz_data,
        'is_faculty': False
    })

# 1. MY COURSES (List View)
@login_required
def faculty_courses(request):
    courses = Course.objects.active().filter(
        instructor=request.user
    )

    return render(request, 'courses/course_list.html', {
        'courses': courses
    })

@login_required
def delete_course(request, course_id):

    course = get_object_or_404(
        Course,
        id=course_id,
        instructor=request.user
    )

    course.is_deleted = True
    course.deleted_at = timezone.now()
    course.save()

    messages.success(request, "Course deleted successfully")

    return redirect('faculty_dashboard')

# 3. COURSE BUILDER (The Main Dashboard for a Course)
@login_required
def course_builder(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    modules = Module.objects.filter(course=course)
    module_form = ModuleForm()
    lesson_form = LessonForm()

    context = {
        'course': course,
        'modules': modules,
        'module_form': module_form,
        'lesson_form': lesson_form,
    }

    return render(request, 'courses/course_builder.html', context)

@login_required
def add_module(request, course_id):
    course = get_object_or_404(Course, id=course_id)

    if request.method == 'POST':
        form = ModuleForm(request.POST)
        if form.is_valid():
            module = form.save(commit=False)
            module.course = course
            module.save()

    return redirect('course_builder', course_id=course.id)


# 4. ADD LESSON & AI GENERATION
@login_required
def add_lesson(request, module_id):
    module = get_object_or_404(Module, id=module_id)
    
    if request.method == 'POST':
        form = LessonForm(request.POST, request.FILES) 
        if form.is_valid():
            lesson = form.save(commit=False)
            lesson.module = module
            lesson.save()
            return redirect('course_builder', course_id=module.course.id)
    else:
        form = LessonForm()

    return render(request, 'courses/add_lesson.html', {'form': form, 'module': module})

# 2. DELETE LESSON
def delete_lesson(request, lesson_id):
    lesson = get_object_or_404(Lesson, id=lesson_id)
    course_id = lesson.module.course.id 
    
    lesson.delete() 
    
    return redirect('course_builder', course_id=course_id)

@login_required
def all_courses(request):

    courses = Course.objects.active().filter(
        status='approved'
    )

    # student ke enrolled courses
    enrolled_courses = Enrollment.objects.filter(
        student=request.user
    ).values_list('course_id', flat=True)

    context = {
        'courses': courses,
        'enrolled_courses': enrolled_courses
    }

    return render(
        request,
        'courses/all_courses.html',
        context
    )

@login_required
def enroll_course(request, course_id):
    course = get_object_or_404(Course, id=course_id)

    Enrollment.objects.get_or_create(
        student=request.user,
        course=course
    )

    messages.success(request, "Enrolled successfully!")
    return redirect('dashboard')

@login_required
def create_assignment(request):

    if request.user.profile.role != 'faculty':
        return redirect('dashboard')

    if request.method == "POST":

        form = AssignmentForm(request.POST)

        form.fields['course'].empty_label = None
        form.fields['course'].queryset = Course.objects.active().filter(
            instructor=request.user
        )

        if form.is_valid():
            assignment = form.save()
            messages.success(request, "Assignment created successfully!")
            return redirect('faculty_assignments')

    else:

        form = AssignmentForm()

        form.fields['course'].empty_label = None
        form.fields['course'].queryset = Course.objects.active().filter(
            instructor=request.user
        )

    return render(request, 'courses/create_assignment.html', {'form': form})
@login_required
def faculty_assignments(request):

    assignments = Assignment.objects.filter(
        course__in=Course.objects.filter(instructor=request.user),
        course__is_deleted=False
    ).order_by('-id')

    return render(
        request,
        'courses/faculty_assignments.html',
        {
            'assignments': assignments
        }
    )
@login_required
def delete_assignment(request, assignment_id):
    assignment = get_object_or_404(
        Assignment,
        id=assignment_id,
        course__instructor=request.user
    )
    assignment.delete()
    messages.warning(request, "Assignment deleted.")
    return redirect('faculty_assignments')

@login_required
@login_required
def student_assignments(request):

    user = request.user

    enrollments = Enrollment.objects.filter(student=user)

    allowed_assignments = []

    for enrollment in enrollments:

        course = enrollment.course

        # 🔹 Total lessons
        total_lessons = Lesson.objects.filter(
            module__course=course
        ).count()

        # 🔹 Completed lessons
        completed_lessons = LessonProgress.objects.filter(
            student=user,
            lesson__module__course=course,
            completed=True
        ).count()

        # 🔹 Progress calculate
        progress = 0
        if total_lessons > 0:
            progress = (completed_lessons / total_lessons) * 100

        # ✅ MAIN CONDITION
        if progress >= 80:
            course_assignments = Assignment.objects.filter(
                course=course,
                course__is_deleted=False
            )
            allowed_assignments.extend(course_assignments)

    return render(
        request,
        'courses/student_assignments.html',
        {
            'assignments': allowed_assignments
        }
    )

@login_required
def submit_assignment(request, assignment_id):

    assignment = get_object_or_404(
        Assignment,
        id=assignment_id,
        course__is_deleted=False
    )

    # check enrollment
    enrolled = Enrollment.objects.filter(
        student=request.user,
        course=assignment.course
    ).exists()

    if not enrolled:
        messages.error(request, "You are not enrolled in this course.")
        return redirect('student_assignments')


    submission = Submission.objects.filter(
        assignment=assignment,
        student=request.user
    ).first()


    if request.method == "POST":

        file = request.FILES.get('file')

        if file:

            if submission:

                submission.file = file
                submission.is_submitted = True
                submission.save()

            else:

                Submission.objects.create(
                    assignment=assignment,
                    student=request.user,
                    file=file
                )

            messages.success(request, "Assignment submitted successfully!")

            return redirect('student_assignments')


    return render(
        request,
        'courses/submit_assignment.html',
        {
            'assignment': assignment,
            'submission': submission
        }
    )
@login_required
def unsubmit_assignment(request, assignment_id):
    assignment = get_object_or_404(Assignment, id=assignment_id)

    submission = Submission.objects.filter(
        assignment=assignment,
        student=request.user
    ).first()

    if submission:
        submission.delete()
        messages.warning(request, "Assignment unsubmitted successfully.")

    return redirect('submit_assignment', assignment_id=assignment.id)

@login_required
def assignment_submissions(request, assignment_id):
    assignment = get_object_or_404(Assignment, id=assignment_id)

    if assignment.course.instructor != request.user:
        return redirect('faculty_dashboard')

    submissions = Submission.objects.filter(
        assignment=assignment
    ).select_related('student')

    return render(request, 'courses/assignment_submissions.html', {
        'assignment': assignment,
        'submissions': submissions
    })

@login_required
def edit_assignment(request, assignment_id):
    assignment = get_object_or_404(Assignment, id=assignment_id)

    if assignment.course.instructor != request.user:
        return redirect('faculty_dashboard')

    if request.method == "POST":
        assignment.title = request.POST.get('title')
        assignment.description = request.POST.get('description')
        assignment.due_date = request.POST.get('due_date')
        assignment.save()

        return redirect('faculty_assignments')

    return render(request, 'courses/edit_assignment.html', {
        'assignment': assignment
    })

@login_required
def faculty_students_list(request):

    students = Enrollment.objects.filter(
        course__in=Course.objects.active(),
        course__instructor=request.user
    ).select_related(
        'student',
        'course'
    ).order_by(
        'student__username'
    )

    return render(
        request,
        'courses/faculty_students_list.html',
        {
            'students': students
        }
    )

def faculty_pending_assignments(request):
    assignments = Assignment.objects.filter(
        course__instructor=request.user
    )

    pending_data = []

    for assignment in assignments:
        enrolled_students = Enrollment.objects.filter(
            course=assignment.course
        ).values_list('student', flat=True)

        submitted_students = Submission.objects.filter(
            assignment=assignment
        ).values_list('student', flat=True)

        pending_students = set(enrolled_students) - set(submitted_students)

        for student_id in pending_students:
            student_obj = User.objects.get(id=student_id)

            pending_data.append({
                'assignment': assignment,
                'student': student_obj
            })

    context = {
        'pending_data': pending_data
    }

    return render(
        request,
        'courses/faculty_pending_assignments.html',
        context
    )

@login_required
def create_quiz(request):

    if request.user.profile.role != 'faculty':
        return redirect('dashboard')

    if request.method == "POST":

        form = QuizForm(request.POST)

        form.fields['course'].empty_label = None
        form.fields['course'].queryset = Course.objects.active().filter(
            instructor=request.user
        )

        if form.is_valid():
            quiz = form.save()
            return redirect('add_quiz_question', quiz_id=quiz.id)

    else:

        form = QuizForm()

        form.fields['course'].empty_label = None
        form.fields['course'].queryset = Course.objects.active().filter(
            instructor=request.user
        )

    return render(request, 'courses/create_quiz.html', {'form': form})

@login_required
def add_quiz_question(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id)

    if request.method == "POST":
        form = QuizQuestionForm(request.POST)

        if form.is_valid():
            question = form.save(commit=False)
            question.quiz = quiz
            question.save()

            # Clear old choices if any
            question.choices.all().delete()

            # MCQ logic
            if question.question_type == 'MCQ':
                for i in range(1, 5):
                    text = request.POST.get(f'option{i}')
                    is_correct = request.POST.get('correct_option') == str(i)

                    if text:
                        QuizChoice.objects.create(
                            question=question,
                            text=text,
                            is_correct=is_correct
                        )

            # True/False logic
            elif question.question_type == 'TF':
                correct = request.POST.get('correct_tf')

                QuizChoice.objects.create(
                    question=question,
                    text="True",
                    is_correct=(correct == "True")
                )

                QuizChoice.objects.create(
                    question=question,
                    text="False",
                    is_correct=(correct == "False")
                )

            return redirect('add_quiz_question', quiz_id=quiz.id)

    else:
        form = QuizQuestionForm()

    questions = quiz.questions.all()

    return render(request, 'courses/add_quiz_question.html', {
        'form': form,
        'quiz': quiz,
        'questions': questions
    })

# 🔥 FINAL UPDATED ATTEMPT QUIZ VIEW
@login_required
def attempt_quiz(request, quiz_id):

    quiz = get_object_or_404(Quiz, id=quiz_id)

    # -------------------------------
    # LAST ATTEMPT CHECK
    # -------------------------------
    last_attempt = QuizAttempt.objects.filter(
        quiz=quiz,
        student=request.user
    ).order_by('-id').first()

    # Agar student already PASS kar chuka hai to retry allow nahi
    if last_attempt and last_attempt.result == "pass":
        messages.error(request, "You already passed this quiz.")
        return redirect('quiz_list')


    if request.method == "POST":

        total_score = 0

        for question in quiz.questions.all():

            selected_choice_id = request.POST.get(str(question.id))

            if selected_choice_id:
                try:
                    choice = QuizChoice.objects.get(id=selected_choice_id)

                    if choice.is_correct:
                        total_score += question.marks

                except QuizChoice.DoesNotExist:
                    pass


        # -------------------------------
        # PASS / FAIL RESULT CALCULATION
        # -------------------------------
        passing_marks = quiz.total_marks * 0.5

        if total_score >= passing_marks:
            result = "pass"
        else:
            result = "fail"


        # -------------------------------
        # SAVE QUIZ ATTEMPT
        # -------------------------------
        attempt = QuizAttempt.objects.create(
            quiz=quiz,
            student=request.user,
            score=total_score,
            result=result
        )


        # -------------------------------
        # CERTIFICATE GENERATION (ONLY PASS)
        # -------------------------------
        if result == "pass":

            course = quiz.course

            lesson_completed = LessonProgress.objects.filter(
                student=request.user,
                lesson__module__course=course
            ).exists()

            assignment_completed = Submission.objects.filter(
                student=request.user,
                assignment__course=course,
                result="pass"
            ).exists()

            if lesson_completed and assignment_completed:

                Certificate.objects.get_or_create(
                    student=request.user,
                    course=course,
                    certificate_id=f"CERT-{request.user.id}-{course.id}"
                )


        # -------------------------------
        # RESULT PAGE DATA
        # -------------------------------
        percentage = 0

        if quiz.total_marks > 0:
            percentage = int((total_score / quiz.total_marks) * 100)


        messages.success(request, "Quiz submitted successfully!")

        return render(
            request,
            "courses/quiz_result.html",
            {
                "quiz": quiz,
                "score": total_score,
                "total_marks": quiz.total_marks,
                "percentage": percentage,
                "result": result
            }
        )


    return render(
        request,
        "courses/attempt_quiz.html",
        {
            "quiz": quiz
        }
    )
def delete_quiz(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id)

    # Sirf instructor delete kare
    if quiz.course and quiz.course.instructor != request.user:
        return redirect('dashboard')

    quiz.delete()
    return redirect('faculty_dashboard')

@login_required
def edit_quiz(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id)

    if quiz.course and quiz.course.instructor != request.user:
        return redirect('dashboard')

    if request.method == "POST":
        form = QuizForm(request.POST, instance=quiz)
        if form.is_valid():
            form.save()
            return redirect('edit_quiz', quiz_id=quiz.id)
    else:
        form = QuizForm(instance=quiz)

    questions = quiz.questions.prefetch_related('choices').all()

    return render(request, 'courses/edit_quiz.html', {
        'form': form,
        'quiz': quiz,
        'questions': questions
    })
@login_required
def add_quiz_choices(request, question_id):
    question = get_object_or_404(QuizQuestion, id=question_id)

    if request.method == "POST":

        # Clear old choices (safety)
        question.choices.all().delete()

        if question.question_type == 'MCQ':
            for i in range(1, 5):
                text = request.POST.get(f'option{i}')
                is_correct = request.POST.get('correct_option') == str(i)

                if text:
                    QuizChoice.objects.create(
                        question=question,
                        text=text,
                        is_correct=is_correct
                    )

        elif question.question_type == 'TF':
            correct = request.POST.get('correct_tf')

            QuizChoice.objects.create(
                question=question,
                text="True",
                is_correct=(correct == "True")
            )

            QuizChoice.objects.create(
                question=question,
                text="False",
                is_correct=(correct == "False")
            )

        return redirect('add_quiz_question', quiz_id=question.quiz.id)

    return render(request, 'courses/add_quiz_choices.html', {
        'question': question
    })

def quiz_result_view(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id)

    attempt = QuizAttempt.objects.filter(
        quiz=quiz,
        student=request.user
    ).order_by('-id').first()

    if not attempt:
        return redirect('quiz_list')

    percentage = 0
    if quiz.total_marks > 0:
        percentage = int((attempt.score / quiz.total_marks) * 100)

    return render(request, 'courses/quiz_result.html', {
        'quiz': quiz,
        'score': attempt.score,
        'total_marks': quiz.total_marks,
        'percentage': percentage
    })

def quiz_detail(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id)

    attempt = QuizAttempt.objects.filter(
        quiz=quiz,
        student=request.user
    ).order_by('-id').first()

    return render(request, 'courses/quiz_detail.html', {
        'quiz': quiz,
        'attempt': attempt
    })

@login_required
def faculty_pending_quizzes(request):

    quizzes = Quiz.objects.filter(
        course__instructor=request.user,
        course__is_deleted=False   # ✅ FIX ADDED
    )

    pending_data = []

    for quiz in quizzes:

        enrolled_students = Enrollment.objects.filter(
            course=quiz.course,
            course__is_deleted=False
        ).values_list('student', flat=True)


        attempted_students = QuizAttempt.objects.filter(
            quiz=quiz
        ).values_list('student', flat=True)


        pending_students = set(enrolled_students) - set(attempted_students)


        for student_id in pending_students:

            student_obj = User.objects.get(id=student_id)

            pending_data.append({
                'quiz': quiz,
                'student': student_obj
            })


    return render(
        request,
        'courses/faculty_pending_quizzes.html',
        {'pending_data': pending_data}
    )

@login_required
def quiz_submissions(request, quiz_id):

    quiz = get_object_or_404(Quiz, id=quiz_id)

    # Sirf instructor access kare
    if quiz.course.instructor != request.user:
        return redirect('faculty_dashboard')

    attempts = QuizAttempt.objects.filter(
        quiz=quiz
    ).select_related('student').order_by('-submitted_at')

    context = {
        'quiz': quiz,
        'attempts': attempts
    }

    return render(
        request,
        'courses/quiz_submissions.html',
        context
    )

@login_required
def view_quiz_attempt(request, attempt_id):

    attempt = get_object_or_404(QuizAttempt, id=attempt_id)

    # Only instructor allowed
    if attempt.quiz.course.instructor != request.user:
        return redirect('faculty_dashboard')

    quiz = attempt.quiz

    percentage = 0
    if quiz.total_marks > 0:
        percentage = int((attempt.score / quiz.total_marks) * 100)

    return render(request, 'courses/quiz_result.html', {
        'quiz': quiz,
        'score': attempt.score,
        'total_marks': quiz.total_marks,
        'percentage': percentage,
        'student': attempt.student
    })

@login_required
def add_pdf(request):

    form = CoursePDFForm(
        request.POST or None,
        request.FILES or None
    )

    if form.is_valid():
        form.save()
        return redirect("admin_pdf_list")

    return render(
        request,
        "courses/add_pdf.html",
        {"form": form}
    )

@login_required
def admin_pdf_list(request):

    pdfs = CoursePDF.objects.all().order_by('-id')

    return render(
        request,
        "courses/admin_pdf_list.html",
        {"pdfs": pdfs}
    )


@login_required
def download_certificate(request, course_id):

    certificate = get_object_or_404(
        Certificate,
        student=request.user,
        course_id=course_id
    )

    return render(
        request,
        "courses/certificate.html",
        {"certificate": certificate}
    )

@login_required
def save_video_progress(request, lesson_id):

    lesson = get_object_or_404(Lesson, id=lesson_id)

    seconds = int(request.POST.get("seconds", 0))

    progress, created = LessonProgress.objects.get_or_create(
        student=request.user,
        lesson=lesson
    )

    progress.progress_seconds = seconds
    progress.save()

    return JsonResponse({"status": "saved"})

@login_required
def complete_lesson(request, lesson_id):

    lesson = get_object_or_404(Lesson, id=lesson_id)

    progress, created = LessonProgress.objects.get_or_create(
        student=request.user,
        lesson=lesson
    )

    progress.completed = True
    progress.save()

    return JsonResponse({"status": "completed"})

@login_required
def course_assignments(request, course_id):

    course = get_object_or_404(Course, id=course_id)

    assignments = Assignment.objects.filter(
        course=course
    )

    return render(
        request,
        'courses/student_assignments.html',
        {
            'assignments': assignments,
            'course': course
        }
    )

@login_required
def course_quizzes(request, course_id):

    course = get_object_or_404(Course, id=course_id, is_deleted=False)

    quizzes = Quiz.objects.filter(
        course=course
    ).order_by('-id')

    quiz_data = []

    for quiz in quizzes:

        attempt = QuizAttempt.objects.filter(
            quiz=quiz,
            student=request.user
        ).order_by('-id').first()

        quiz_data.append({
            'quiz': quiz,
            'attempt': attempt
        })

    return render(
        request,
        'courses/student_quiz_list.html',
        {
            'quiz_data': quiz_data,
            'course': course
        }
    )

@login_required
def grade_assignment(request, submission_id):

    submission = get_object_or_404(
        Submission,
        id=submission_id
    )

    assignment = submission.assignment

    if request.method == "POST":

        marks = request.POST.get("marks")

        submission.marks_obtained = marks

        if int(marks) >= assignment.total_marks * 0.4:
            submission.result = "pass"
        else:
            submission.result = "fail"

        submission.save()

        messages.success(request, "Assignment graded successfully")

        return redirect(
            "assignment_submissions",
            assignment.id
        )

    return render(
        request,
        "courses/grade_assignment.html",
        {
            "submission": submission,
            "assignment": assignment
        }
    )

@login_required
def grade_submission(request, submission_id):

    submission = get_object_or_404(
        Submission,
        id=submission_id
    )

    if request.method == "POST":

        marks = request.POST.get("marks")
        result = request.POST.get("result")

        submission.marks_obtained = marks
        submission.result = result
        submission.save()

        messages.success(request,"Marks saved successfully")

        return redirect(
            "assignment_submissions",
            submission.assignment.id
        )
     
@login_required
def grade_quiz_attempt(request, attempt_id):

    attempt = get_object_or_404(QuizAttempt, id=attempt_id)

    quiz = attempt.quiz

    # sirf instructor hi grade kar sakta
    if quiz.course.instructor != request.user:
        return redirect("faculty_dashboard")

    if request.method == "POST":

        marks = request.POST.get("marks")
        result = request.POST.get("result")

        attempt.score = marks
        attempt.result = result
        attempt.save()

        messages.success(request, "Quiz graded successfully")

        return redirect("quiz_submissions", quiz.id)

    return render(
        request,
        "courses/grade_quiz_attempt.html",
        {
            "attempt": attempt
        }
    )

def stream_video(request, path):
    file_path = os.path.join(settings.MEDIA_ROOT, path)

    if not os.path.exists(file_path):
        return HttpResponse(status=404)

    return range_stream(request, file_path)

