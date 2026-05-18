"""
课程管理模型
"""

from django.db import models
from apps.users.models import User


class Course(models.Model):
    """
    课程模型
    """
    # 课程代码（唯一标识）
    course_code = models.CharField('课程代码', max_length=50, unique=True, db_index=True)

    # 课程名称
    course_name = models.CharField('课程名称', max_length=100)

    # 学期（如：2024-2025-1）
    semester = models.CharField('学期', max_length=20, blank=True, null=True)

    # 授课教师
    teacher = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='teaching_courses',
        verbose_name='授课教师'
    )

    # 课程描述
    description = models.TextField('课程描述', blank=True, null=True)

    # 创建时间
    create_time = models.DateTimeField('创建时间', auto_now_add=True)

    # 更新时间
    update_time = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'course'
        verbose_name = '课程'
        verbose_name_plural = '课程'
        ordering = ['-semester', 'course_code']
        unique_together = [['course_code', 'semester']]

    def __str__(self):
        return f"{self.course_name} ({self.course_code})"


class Class(models.Model):
    """
    班级模型
    """
    # 班级名称
    class_name = models.CharField('班级名称', max_length=50, db_index=True)

    # 所属课程
    course = models.ForeignKey(
        Course,
        on_delete=models.PROTECT,
        related_name='classes',
        verbose_name='所属课程'
    )

    # 学生人数
    student_count = models.IntegerField('学生人数', default=0)

    # 创建时间
    create_time = models.DateTimeField('创建时间', auto_now_add=True)

    # 更新时间
    update_time = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'class'
        verbose_name = '班级'
        verbose_name_plural = '班级'
        ordering = ['-create_time']
        unique_together = [['course', 'class_name']]

    def __str__(self):
        return f"{self.class_name} ({self.course.course_name})"


class CourseObjective(models.Model):
    """
    课程目标模型
    """
    # 所属课程
    course = models.ForeignKey(
        Course,
        on_delete=models.PROTECT,
        related_name='objectives',
        verbose_name='所属课程'
    )

    # 目标编号
    objective_code = models.CharField('目标编号', max_length=50)

    # 目标名称
    objective_name = models.CharField('目标名称', max_length=100)

    # 目标描述
    description = models.TextField('目标描述', blank=True, null=True)

    # 权重百分比
    weight = models.DecimalField(
        '权重百分比',
        max_digits=5,
        decimal_places=2
    )

    # 排序
    sort_order = models.IntegerField('排序', default=0)

    # 创建时间
    create_time = models.DateTimeField('创建时间', auto_now_add=True)

    # 更新时间
    update_time = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'course_objective'
        verbose_name = '课程目标'
        verbose_name_plural = '课程目标'
        ordering = ['sort_order', 'id']
        unique_together = [['course', 'objective_code']]

    def __str__(self):
        return f"{self.course.course_code} - {self.objective_name}"


class AssessmentItem(models.Model):
    """
    考核项模型
    """
    # 成绩类型选择
    SCORE_TYPE_CHOICES = [
        ('percentage', '百分制'),
        ('five_level', '五分制'),
        ('grade', '等级制'),
    ]

    # 所属课程目标
    objective = models.ForeignKey(
        CourseObjective,
        on_delete=models.PROTECT,
        related_name='assessment_items',
        verbose_name='所属课程目标'
    )

    # 考核项名称
    item_name = models.CharField('考核项名称', max_length=100)

    # 权重百分比（占所属课程目标的百分比）
    weight = models.DecimalField(
        '权重百分比',
        max_digits=5,
        decimal_places=2
    )

    # 满分值
    max_score = models.DecimalField(
        '满分值',
        max_digits=5,
        decimal_places=2,
        default=100
    )

    # 成绩类型
    score_type = models.CharField(
        '成绩类型',
        max_length=20,
        choices=SCORE_TYPE_CHOICES,
        default='percentage'
    )

    # 排序
    sort_order = models.IntegerField('排序', default=0)

    # 创建时间
    create_time = models.DateTimeField('创建时间', auto_now_add=True)

    # 更新时间
    update_time = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'assessment_item'
        verbose_name = '考核项'
        verbose_name_plural = '考核项'
        ordering = ['sort_order', 'id']

    def __str__(self):
        return f"{self.objective.course.course_code} - {self.item_name}"


class Student(models.Model):
    """
    学生模型
    """
    # 性别选择
    GENDER_CHOICES = [
        ('男', '男'),
        ('女', '女'),
        ('', '未知'),
    ]

    # 学号（唯一标识）
    student_no = models.CharField('学号', max_length=50, unique=True, db_index=True)

    # 姓名
    student_name = models.CharField('姓名', max_length=50)

    # 所属班级
    class_obj = models.ForeignKey(
        Class,
        on_delete=models.PROTECT,
        related_name='students',
        verbose_name='所属班级'
    )

    # 性别
    gender = models.CharField('性别', max_length=10, choices=GENDER_CHOICES, blank=True, null=True)

    # 创建时间
    create_time = models.DateTimeField('创建时间', auto_now_add=True)

    # 更新时间
    update_time = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'student'
        verbose_name = '学生'
        verbose_name_plural = '学生'
        ordering = ['student_no']

    def __str__(self):
        return f"{self.student_name} ({self.student_no})"
