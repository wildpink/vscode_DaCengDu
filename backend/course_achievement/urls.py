"""
课程目标达成度计算系统 - 主路由配置
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView

urlpatterns = [
    # 管理后台
    path('admin/', admin.site.urls),

    # API 文档
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-docs'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc-docs'),

    # 用户认证 API
    path('api/auth/', include('apps.users.urls')),

    # 课程管理 API
    path('api/courses/', include('apps.courses.urls')),

    # 成绩管理 API
    path('api/scores/', include('apps.scores.urls')),

    # 报表生成 API
    path('api/reports/', include('apps.reports.urls')),

    # 日志接口
    path('api/utils/', include('apps.utils.urls')),
]

# 开发环境下提供媒体文件服务
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
