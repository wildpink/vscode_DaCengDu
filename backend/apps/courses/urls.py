"""
课程模块 URL 配置
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CourseViewSet, ClassViewSet, CourseObjectiveViewSet,
    AssessmentItemViewSet, StudentViewSet
)

router = DefaultRouter()
router.register(r'courses', CourseViewSet, basename='course')
router.register(r'classes', ClassViewSet, basename='class')
router.register(r'objectives', CourseObjectiveViewSet, basename='objective')
router.register(r'assessment-items', AssessmentItemViewSet, basename='assessment-item')
router.register(r'students', StudentViewSet, basename='student')

urlpatterns = [
    path('', include(router.urls)),
]
