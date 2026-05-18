"""
成绩模块 URL 配置
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    StudentScoreViewSet, AchievementResultViewSet,
    ScoreConversionRuleViewSet, ScoreUploadViewSet
)

router = DefaultRouter()
router.register(r'scores', StudentScoreViewSet, basename='score')
router.register(r'achievements', AchievementResultViewSet, basename='achievement')
router.register(r'conversion-rules', ScoreConversionRuleViewSet, basename='conversion-rule')
router.register(r'uploads', ScoreUploadViewSet, basename='upload')

urlpatterns = [
    path('', include(router.urls)),
]
