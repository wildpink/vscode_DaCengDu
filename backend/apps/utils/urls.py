"""
工具模块 URL 配置
"""

from django.urls import path
from .views import FrontendLogAPIView, SystemLogAPIView

urlpatterns = [
    path('logs/', FrontendLogAPIView.as_view(), name='frontend-log'),
    path('system-logs/', SystemLogAPIView.as_view(), name='system-logs'),
]
