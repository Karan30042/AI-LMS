from django.contrib import admin
from .models import Profile
from .models import CareerQuestion

class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'is_blocked')
    list_editable = ('role', 'is_blocked')

admin.site.register(Profile, ProfileAdmin)
admin.site.register(CareerQuestion)

