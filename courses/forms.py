from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Course, Module, Lesson 
from .models import Assignment
from .models import Quiz, QuizQuestion
from .models import CoursePDF

class UserRegisterForm(UserCreationForm):
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ['email', 'password1', 'password2']


class CourseForm(forms.ModelForm):       
    class Meta:
        model = Course
        fields = ['title', 'description', 'category', 'thumbnail']
        # Faculty field hum views.py se automatically bharenge
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter course title'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Enter details'}),
            'category': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. AI, Web Dev'}),
            # 'image': forms.FileInput(attrs={'class': 'form-control'}),
            'thumbnail': forms.FileInput(attrs={'class': 'form-control'}),
        }
# Ye missing tha - isko add karein
class ModuleForm(forms.ModelForm):
    class Meta:
        model = Module
        fields = ['title', 'description']

# Agar LessonForm bhi missing hai, toh isko bhi add karein
class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ['title', 'content', 'video_file', 'resource_file']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Lesson Title'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Lecture Content / Description'}),
            'video_file': forms.FileInput(attrs={'class': 'form-control'}),
            'resource_file': forms.FileInput(attrs={'class': 'form-control'}),
        }

class AssignmentForm(forms.ModelForm):

    class Meta:
        model = Assignment
        fields = ['course', 'title', 'description', 'total_marks']
        widgets = {
            'course': forms.Select(attrs={'class': 'form-control'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'total_marks': forms.NumberInput(attrs={'class': 'form-control'}),
        }

    # ✅ ADD THIS METHOD
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        # remove ---------
        self.fields['course'].empty_label = None

        # show only active courses
        if user:
            self.fields['course'].queryset = Course.objects.active().filter(
                instructor=user
            )
        else:
            self.fields['course'].queryset = Course.objects.active()

class QuizForm(forms.ModelForm):

    class Meta:
        model = Quiz
        fields = [
            'course',
            'title',
            'total_marks',
            'time_limit',
            'attempt_limit'
        ]

    # ✅ ADD THIS METHOD
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        # remove ---------
        self.fields['course'].empty_label = None

        # show only active courses
        if user:
            self.fields['course'].queryset = Course.objects.active().filter(
                instructor=user
            )
        else:
            self.fields['course'].queryset = Course.objects.active()

class QuizQuestionForm(forms.ModelForm):
    class Meta:
        model = QuizQuestion
        fields = ['question_text', 'question_type', 'marks']

        widgets = {
            'question_text': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Type question here'
            }),
            'question_type': forms.Select(attrs={'class': 'form-control'}),
            'marks': forms.NumberInput(attrs={'class': 'form-control'}),
        }

class CoursePDFForm(forms.ModelForm):

    class Meta:
        model = CoursePDF
        fields = ['course', 'title', 'pdf_file']