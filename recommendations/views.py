from django.shortcuts import render
from .recommendation_engine import get_course_recommendations


def course_recommendations(request, course_id):

    recommended_courses = get_course_recommendations(course_id)

    context = {
        "recommended_courses": recommended_courses
    }

    return render(
        request,
        "recommendations/recommendations.html",
        context
    )