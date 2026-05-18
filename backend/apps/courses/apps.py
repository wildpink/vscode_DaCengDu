"""
课程模块应用配置
"""

from django.apps import AppConfig


class CoursesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.courses'
    verbose_name = '课程管理'

    def ready(self):
        """
        应用启动时注册信号
        """
        from . import signals  # noqa: 注册信号处理
