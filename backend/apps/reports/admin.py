"""
报表模块后台管理配置
"""

from django.contrib import admin
from .models import ReportRecord, DataSharing


@admin.register(ReportRecord)
class ReportRecordAdmin(admin.ModelAdmin):
    """
    报表记录后台管理
    """
    list_display = [
        'class_obj', 'report_type', 'file_name', 'file_size',
        'creator', 'create_time'
    ]
    list_filter = ['report_type', 'class_obj']
    search_fields = ['file_name']
    ordering = ['-create_time']


@admin.register(DataSharing)
class DataSharingAdmin(admin.ModelAdmin):
    """
    数据共享后台管理
    """
    list_display = [
        'class_obj', 'shared_by', 'shared_to', 'status', 'shared_time'
    ]
    list_filter = ['status']
    search_fields = ['class_obj__class_name', 'shared_by__real_name', 'shared_to__real_name']
    ordering = ['-shared_time']
