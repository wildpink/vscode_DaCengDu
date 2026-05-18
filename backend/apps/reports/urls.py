"""
报表模块 URL 配置
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ReportViewSet, DataSharingViewSet

router = DefaultRouter()
router.register(r'reports', ReportViewSet, basename='report')
router.register(r'sharings', DataSharingViewSet, basename='sharing')

urlpatterns = [
    path('', include(router.urls)),
]
