from django.db import models
from django.utils import timezone
from django.conf import settings
from django.contrib.auth.models import User 

class CourseManager(models.Manager):

    def active(self):
        return self.filter(is_deleted=False)

    def deleted(self):
        return self.filter(is_deleted=True)

class Course(models.Model):

    STATUS_CHOICES = (
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('archived', 'Archived'),
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    )

    instructor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=100)
    thumbnail = models.ImageField(upload_to='thumbnails/', null=True, blank=True)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    # ✅ ADD THIS LINE
    objects = CourseManager()

    def __str__(self):
        return self.title


class Module(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='modules')
    title = models.CharField(max_length=200)
    order = models.PositiveIntegerField(default=1)
    description = models.TextField(blank=True)

    def __str__(self):
        return f"{self.course.title} - {self.title}"

class Lesson(models.Model):
    video_360 = models.FileField(upload_to='videos/', null=True, blank=True)
    video_720 = models.FileField(upload_to='videos/', null=True, blank=True)
    video_1080 = models.FileField(upload_to='videos/', null=True, blank=True)
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='lessons')
    title = models.CharField(max_length=200)
    content = models.TextField(blank=True, null=True) 
    video_file = models.FileField(upload_to='course_videos/', null=True, blank=True, help_text="Upload Video Lecture")
    resource_file = models.FileField(upload_to='course_resources/', null=True, blank=True, help_text="Upload PDF or Notes")
    ai_summary = models.TextField(blank=True, null=True, help_text="Auto-generated summary")
    order = models.PositiveIntegerField(default=1)

    def __str__(self):
        return self.title
    
    def delete(self, *args, **kwargs):
        if self.video_file:
            self.video_file.delete()
        if self.resource_file:
            self.resource_file.delete()
        super().delete(*args, **kwargs)

class LessonProgress(models.Model):

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE
    )

    # VIDEO PROGRESS (seconds)
    progress_seconds = models.IntegerField(
        default=0
    )

    # VIDEO COMPLETION
    completed = models.BooleanField(
        default=False
    )

    completed_at = models.DateTimeField(
        auto_now=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        unique_together = ['student', 'lesson']

    def __str__(self):
        return f"{self.student.username} - {self.lesson.title}"
    
class Enrollment(models.Model):
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    enrolled_at = models.DateTimeField(auto_now_add=True)
    progress = models.IntegerField(default=0, help_text="Progress in percentage (0-100)")
    status = models.CharField(max_length=20, default='Active', choices=[('Active', 'Active'), ('Completed', 'Completed')])

    def __str__(self):
        return f"{self.student.username} enrolled in {self.course.title}"

class Assignment(models.Model):

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE
    )

    title = models.CharField(max_length=200)

    description = models.TextField()

    total_marks = models.IntegerField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class AssignmentProgress(models.Model):

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    assignment = models.ForeignKey(
        Assignment,
        on_delete=models.CASCADE
    )

    completed = models.BooleanField(default=False)

    completed_at = models.DateTimeField(auto_now=True)

class AssignmentQuestion(models.Model):

    assignment = models.ForeignKey(
        Assignment,
        on_delete=models.CASCADE,
        related_name="questions"
    )

    question_text = models.TextField()

    marks = models.IntegerField()

    def __str__(self):
        return self.question_text

class Quiz(models.Model):

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    title = models.CharField(
        max_length=255,
        default="Untitled Quiz"
    )

    total_marks = models.IntegerField(default=0)

    time_limit = models.IntegerField(
        default=30,
        help_text="Time limit in minutes"
    )

    attempt_limit = models.IntegerField(default=1)

    created_at = models.DateTimeField(auto_now_add=True)
    
class QuizProgress(models.Model):

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    quiz = models.ForeignKey(
        Quiz,
        on_delete=models.CASCADE
    )

    completed = models.BooleanField(default=False)

    completed_at = models.DateTimeField(auto_now=True)
class Certificate(models.Model):

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE
    )

    issued_at = models.DateTimeField(auto_now_add=True)

    certificate_id = models.CharField(
        max_length=100,
        unique=True
    )

    def __str__(self):
        return f"{self.student.username} - {self.course.title}"

class QuizQuestion(models.Model):
    QUESTION_TYPES = (
        ('MCQ', 'Multiple Choice'),
        ('TF', 'True/False'),
    )

    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')
    question_text = models.TextField()
    question_type = models.CharField(max_length=10, choices=QUESTION_TYPES)
    marks = models.IntegerField(default=1)

    def __str__(self):
        return self.question_text

class QuizChoice(models.Model):
    question = models.ForeignKey(QuizQuestion, on_delete=models.CASCADE, related_name='choices')
    text = models.CharField(max_length=255)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return self.text
    
class QuizAttempt(models.Model):

    quiz = models.ForeignKey(
        Quiz,
        on_delete=models.CASCADE
    )

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    score = models.IntegerField(default=0)

    # ✅ PASS / FAIL result
    result = models.CharField(
        max_length=10,
        choices=[
            ("pass", "Pass"),
            ("fail", "Fail")
        ],
        null=True,
        blank=True
    )

    submitted_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.student.username} - {self.quiz.title}"


class Submission(models.Model):
    assignment = models.ForeignKey(
        Assignment,
        on_delete=models.CASCADE,
        related_name="submissions"
    )

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    file = models.FileField(upload_to="submissions/")

    submitted_at = models.DateTimeField(auto_now_add=True)

    marks_obtained = models.IntegerField(
        null=True,
        blank=True
    )

    result = models.CharField(
        max_length=10,
        choices=[
            ("pass", "Pass"),
            ("fail", "Fail")
        ],
        null=True,
        blank=True
    )

    def __str__(self):
        return f"{self.student} - {self.assignment}"

class Review(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='reviews')
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    rating = models.IntegerField(default=5)
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.course.title} - {self.rating} stars"
 
class ChatMessage(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    question = models.TextField()
    answer = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.question[:30]}"
    
class CoursePDF(models.Model):

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="pdfs"
    )

    title = models.CharField(max_length=200)

    pdf_file = models.FileField(
        upload_to="course_pdfs/"
    )

    uploaded_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.course.title} - {self.title}"
    
