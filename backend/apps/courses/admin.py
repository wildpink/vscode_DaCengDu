"""
课程模块后台管理配置
"""

from django.contrib import admin
from .models import Course, Class, CourseObjective, AssessmentItem, Student


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    """
    课程后台管理
    """
    list_display = ['course_code', 'course_name', 'semester', 'teacher', 'create_time']
    list_filter = ['semester']
    search_fields = ['course_code', 'course_name']
    ordering = ['-semester', 'course_code']


@admin.register(Class)
class ClassAdmin(admin.ModelAdmin):
    """
    班级后台管理
    """
    list_display = ['class_name', 'course', 'student_count', 'create_time']
    list_filter = ['course']
    search_fields = ['class_name']
    ordering = ['-create_time']


@admin.register(CourseObjective)
class CourseObjectiveAdmin(admin.ModelAdmin):
    """
    课程目标后台管理
    """
    list_display = ['objective_code', 'objective_name', 'course', 'weight', 'sort_order']
    list_filter = ['course']
    search_fields = ['objective_code', 'objective_name']
    ordering = ['sort_order', 'id']


@admin.register(AssessmentItem)
class AssessmentItemAdmin(admin.ModelAdmin):
    """
    考核项后台管理
    """
    list_display = ['item_name', 'objective', 'weight', 'max_score', 'score_type', 'sort_order']
    list_filter = ['objective__course', 'score_type']
    search_fields = ['item_name']
    ordering = ['sort_order', 'id']


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    """
    学生后台管理
    """
    list_display = ['student_no', 'student_name', 'class_obj', 'gender', 'create_time']
    list_filter = ['class_obj', 'gender']
    search_fields = ['student_no', 'student_name']
    ordering = ['student_no']
