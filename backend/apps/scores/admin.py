"""
成绩模块后台管理配置
"""

from django.contrib import admin
from .models import (
    StudentScore, AchievementResult,
    ScoreConversionRule, ScoreUploadRecord
)


@admin.register(StudentScore)
class StudentScoreAdmin(admin.ModelAdmin):
    """
    学生成绩后台管理
    """
    list_display = [
        'student', 'item', 'raw_score', 'percentage_score',
        'actual_score', 'score_rate', 'is_abnormal'
    ]
    list_filter = ['item__objective__course', 'item__score_type', 'is_abnormal']
    search_fields = ['student__student_no', 'student__student_name', 'item__item_name']
    ordering = ['student__student_no', 'item__sort_order']


@admin.register(AchievementResult)
class AchievementResultAdmin(admin.ModelAdmin):
    """
    达成度结果后台管理
    """
    list_display = [
        'student', 'objective', 'actual_score', 'achievement_rate'
    ]
    list_filter = ['objective__course']
    search_fields = ['student__student_no', 'student__student_name', 'objective__objective_name']
    ordering = ['student__student_no', 'objective__sort_order']


@admin.register(ScoreConversionRule)
class ScoreConversionRuleAdmin(admin.ModelAdmin):
    """
    成绩转换规则后台管理
    """
    list_display = ['rule_name', 'rule_type', 'create_time', 'update_time']
    list_filter = ['rule_type']
    search_fields = ['rule_name']
    ordering = ['-create_time']


@admin.register(ScoreUploadRecord)
class ScoreUploadRecordAdmin(admin.ModelAdmin):
    """
    成绩上传记录后台管理
    """
    list_display = [
        'class_obj', 'uploader', 'original_filename',
        'file_size', 'status', 'student_count', 'create_time'
    ]
    list_filter = ['status', 'class_obj']
    search_fields = ['original_filename']
    ordering = ['-create_time']
