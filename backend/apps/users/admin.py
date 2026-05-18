"""
用户模块后台管理配置
"""

from django.contrib import admin
from .models import User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    """
    用户后台管理
    """
    list_display = [
        'username', 'real_name', 'email', 'phone',
        'role', 'status', 'is_active', 'last_login', 'create_time'
    ]
    list_filter = ['role', 'status', 'is_active']
    search_fields = ['username', 'real_name', 'email', 'phone']
    ordering = ['-create_time']
    readonly_fields = ['last_login', 'create_time', 'update_time']

    fieldsets = (
        ('基本信息', {
            'fields': ('username', 'real_name', 'email', 'phone')
        }),
        ('角色和权限', {
            'fields': ('role', 'status', 'is_staff', 'is_superuser', 'is_active')
        }),
        ('时间信息', {
            'fields': ('last_login', 'create_time', 'update_time')
        }),
    )
