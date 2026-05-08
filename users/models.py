from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.exceptions import ObjectDoesNotExist


class Profile(models.Model):

    ROLE_CHOICES = (
        ('student', 'Student'),
        ('faculty', 'Faculty'),
    )

    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]
    dark_mode = models.BooleanField(default=False)

    SKILL_CHOICES = [
        ('Beginner', 'Beginner'),
        ('Intermediate', 'Intermediate'),
        ('Advanced', 'Advanced')
    ]

    skill_level = models.CharField( 
        max_length=50,
        choices=SKILL_CHOICES,
        default='Beginner'
    )

    SEMESTER_CHOICES = [
        ('Semester 1','Semester 1'),
        ('Semester 2','Semester 2'),
        ('Semester 3','Semester 3'),
        ('Semester 4','Semester 4'),
        ('Semester 5','Semester 5'),
        ('Semester 6','Semester 6'),
        ('Semester 7','Semester 7'),
        ('Semester 8','Semester 8'),
    ]

    semester = models.CharField(
        max_length=50,
        choices=SEMESTER_CHOICES,
        default='Semester 1'
    )

    user = models.OneToOneField(User, on_delete=models.CASCADE)

    # role field (FIXED)
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='student'
    )

    # optional: agar faculty approval system hai
    is_approved = models.BooleanField(default=False)
    is_approved_faculty = models.BooleanField(default=False)
    is_blocked = models.BooleanField(default=False)

    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)

    contact = models.CharField(max_length=15, blank=True, null=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, blank=True, null=True)

    bio = models.TextField(blank=True, null=True)
    specialization = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="e.g. AI Instructor"
    )

    # Dashboard banner fields
    semester = models.CharField(max_length=50, blank=True, default='')
    skill_level = models.CharField(max_length=50, blank=True, default='')

    profile_pic = models.ImageField(
        upload_to='profile_pics/',
        default='default.jpg',
        blank=True,
        null=True
    )

    def __str__(self):
        return f'{self.user.username} Profile'

    @property
    def get_initials(self):
        if self.user.first_name and self.user.last_name:
            return f"{self.user.first_name[0]}{self.user.last_name[0]}".upper()
        elif self.user.first_name:
            return self.user.first_name[0].upper()
        else:
            return self.user.username[:2].upper()


# Signals (same as before)
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    try:
        instance.profile.save()
    except ObjectDoesNotExist:
        Profile.objects.create(user=instance)

class CareerQuestion(models.Model):
    CATEGORY_CHOICES = [
        ('HR', 'HR Interview'),
        ('OOPS', 'OOPS'),
        ('PYTHON', 'Python'),
    ]

    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    question = models.TextField()
    answer = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.category} - {self.question[:40]}"

class CodingPlatform(models.Model):
    name = models.CharField(max_length=100)
    url = models.URLField()

    def __str__(self):
        return self.name
    
class ResumeTool(models.Model):

    name = models.CharField(max_length=200)

    url = models.URLField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
    

class CoreSubject(models.Model):

    name = models.CharField(max_length=100)
    image = models.ImageField(upload_to='core_subjects/', blank=True, null=True)
    

    def __str__(self):
        return self.name


class CoreSubjectPDF(models.Model):

    subject = models.ForeignKey(
        CoreSubject,
        on_delete=models.CASCADE,
        related_name="pdfs"
    )

    title = models.CharField(max_length=200)

    pdf_file = models.FileField(upload_to="core_subject_pdfs/")

    def __str__(self):
        return self.title
