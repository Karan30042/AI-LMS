from django import forms
from django.contrib.auth.models import User
from .models import Profile
from .models import CareerQuestion
from .models import CodingPlatform
from .models import CoreSubject, CoreSubjectPDF


# 1. User Update Form (No Change)
class UserUpdateForm(forms.ModelForm):
    email = forms.EmailField(widget=forms.EmailInput(attrs={
        'class': 'form-control', 
        'placeholder': 'Email Address'
    }))

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last Name'}),
        }

# 2. Profile Update Form (No Change)
class ProfileUpdateForm(forms.ModelForm):
    remove_picture = forms.BooleanField(required=False, label="Remove Profile Picture")
    class Meta:
        model = Profile
        fields = ['profile_pic', 'bio', 'specialization'] 
        widgets = {
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'specialization': forms.TextInput(attrs={'class': 'form-control'}),
            'profile_pic': forms.FileInput(attrs={'class': 'form-control'}), 
        }

# 3. Registration Form (UPDATED CODE - FIX IS HERE)
class RegistrationForm(forms.ModelForm):
    # Username field ko yahan se hata diya hai
    first_name = forms.CharField(widget=forms.TextInput(attrs={'placeholder': 'First Name', 'class': 'form-control'}))
    last_name = forms.CharField(widget=forms.TextInput(attrs={'placeholder': 'Last Name', 'class': 'form-control'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'placeholder': 'Email', 'class': 'form-control'}))
    
    contact = forms.CharField(required=False, widget=forms.TextInput(attrs={'placeholder': 'Phone Number', 'class': 'form-control'}))
    gender = forms.ChoiceField(
        choices=[('M', 'Male'), ('F', 'Female'), ('O', 'Other')],
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Password', 'class': 'form-control'}))
    confirm_password = forms.CharField(label="Password confirmation", widget=forms.PasswordInput(attrs={'placeholder': 'Re-type Password', 'class': 'form-control'}))

    class Meta:
        model = User
        # Yahan 'username' likhna zaroori nahi hai agar hum view mein handle kar rahe hain
        fields = ['first_name', 'last_name', 'email', 'password'] 

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(username=email).exists(): # Check if email as username exists
            raise forms.ValidationError("A user with this email already exists.")
        return email

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('password')
        p2 = cleaned_data.get('confirm_password')
        if p1 != p2:
            raise forms.ValidationError("Passwords do not match!")
        return cleaned_data
    
    # Extra: Email duplicate check karne ke liye
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("This email is already registered.")
        return email

class CareerQuestionForm(forms.ModelForm):
    class Meta:
        model = CareerQuestion
        fields = ['category','question', 'answer']

class CodingPlatformForm(forms.ModelForm):
    class Meta:
        model = CodingPlatform
        fields = ['name', 'url']

class CoreSubjectForm(forms.ModelForm):

    class Meta:
        model = CoreSubject
        fields = ['name', 'image']


class CoreSubjectPDFForm(forms.ModelForm):

    class Meta:
        model = CoreSubjectPDF
        fields = ['subject', 'title', 'pdf_file']

class StudentSettingsForm(forms.ModelForm):

    class Meta:
        model = Profile
        fields = ['skill_level', 'semester', 'dark_mode']

        widgets = {

            'skill_level': forms.Select(
                attrs={
                    'class': 'form-control'
                }
            ),

            'semester': forms.Select(
                attrs={
                    'class': 'form-control'
                }
            ),

            'dark_mode': forms.CheckboxInput(
                attrs={
                    'class': 'form-check-input'
                }
            )
        }

class FacultySettingsForm(forms.ModelForm):

    class Meta:
        model = Profile
        fields = ['bio', 'dark_mode']

        