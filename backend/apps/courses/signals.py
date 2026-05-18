"""
课程模型信号处理
"""

from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import Student, Class


@receiver(post_save, sender=Student)
def update_student_count_on_save(sender, instance, created, **kwargs):
    """
    创建或更新学生时，更新班级学生数量
    """
    if created:
        # 新增学生
        class_obj = instance.class_obj
        class_obj.student_count += 1
        class_obj.save(update_fields=['student_count'])


@receiver(post_delete, sender=Student)
def update_student_count_on_delete(sender, instance, **kwargs):
    """
    删除学生时，更新班级学生数量
    """
    class_obj = instance.class_obj
    if class_obj:
        # 确保计数不为负
        class_obj.student_count = max(0, class_obj.student_count - 1)
        class_obj.save(update_fields=['student_count'])
