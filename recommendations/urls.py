from django.urls import path
from . import views

urlpatterns = [
    path("course/<int:course_id>/", views.course_recommendations, name="course_recommendations"),

]