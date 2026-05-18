"""
测试专用 Django 配置
覆盖生产配置中的数据库和缓存，使用 SQLite 内存数据库和本地内存缓存
"""

from course_achievement.settings import *  # noqa: F401,F403

# 测试数据库：SQLite 内存数据库，无需安装 MySQL
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': ':memory:',
    }
}

# 测试缓存：本地内存缓存，无需安装 Redis
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
    }
}

# 禁用密码验证器（加速测试）
AUTH_PASSWORD_VALIDATORS = []

# 媒体文件使用临时目录
import tempfile
MEDIA_ROOT = tempfile.mkdtemp()

# 禁用 CSRF（API 测试不需要）
REST_FRAMEWORK = {
    **REST_FRAMEWORK,  # noqa: F405
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    ),
    'EXCEPTION_HANDLER': 'apps.utils.exceptions.custom_exception_handler',
}

# 简化日志：只输出到控制台
LOGGING = {
    'version': 1,
    'disable_existing_loggers': True,
    'handlers': {
        'console': {
            'level': 'WARNING',
            'class': 'logging.StreamHandler',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'WARNING',
    },
}
