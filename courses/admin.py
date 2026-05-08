from django.contrib import admin
from .models import Course, Module, Lesson, Quiz, QuizQuestion, QuizChoice, QuizAttempt, Assignment, Enrollment

# Isse aap Module ke andar hi Lessons add kar payenge (Optional but helpful)
class LessonInline(admin.StackedInline):
    model = Lesson
    extra = 1

class ModuleAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'order')
    inlines = [LessonInline] # Module wale page par hi Lesson add karne ka option dega

class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'instructor', 'category', 'status', 'created_at')
    list_filter = ('status', 'category', 'instructor')
    search_fields = ('title', 'description')

class LessonAdmin(admin.ModelAdmin):
    list_display = ('title', 'module', 'order')
    list_filter = ('module__course__title',) # Course ke naam se filter kar sakenge

# Models ko register karna zaroori hai
admin.site.register(Course, CourseAdmin)
admin.site.register(Module, ModuleAdmin)
admin.site.register(Lesson, LessonAdmin)
admin.site.register(Quiz)
admin.site.register(QuizQuestion)
admin.site.register(QuizChoice)
admin.site.register(QuizAttempt)
admin.site.register(Assignment)
admin.site.register(Enrollment)