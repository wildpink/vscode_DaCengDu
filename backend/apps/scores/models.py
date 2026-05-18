"""
成绩管理模型
"""

from django.db import models
from apps.courses.models import Student, AssessmentItem, CourseObjective, Class


class StudentScore(models.Model):
    """
    学生成绩模型
    """
    # 所属学生
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='scores',
        verbose_name='所属学生'
    )

    # 所属考核项
    item = models.ForeignKey(
        AssessmentItem,
        on_delete=models.CASCADE,
        related_name='student_scores',
        verbose_name='所属考核项'
    )

    # 原始成绩（可能是字符串，如"优"、"5"等）
    raw_score = models.CharField('原始成绩', max_length=50, blank=True, null=True)

    # 百分制成绩（用于计算）
    percentage_score = models.DecimalField(
        '百分制成绩',
        max_digits=5,
        decimal_places=2,
        blank=True,
        null=True
    )

    # 实际分值
    actual_score = models.DecimalField(
        '实际分值',
        max_digits=5,
        decimal_places=2,
        blank=True,
        null=True
    )

    # 得分率
    score_rate = models.DecimalField(
        '得分率',
        max_digits=5,
        decimal_places=4,
        blank=True,
        null=True
    )

    # 是否异常
    is_abnormal = models.BooleanField('是否异常', default=False)

    # 异常原因
    abnormal_reason = models.TextField('异常原因', blank=True, null=True)

    # 创建时间
    create_time = models.DateTimeField('创建时间', auto_now_add=True)

    # 更新时间
    update_time = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'student_score'
        verbose_name = '学生成绩'
        verbose_name_plural = '学生成绩'
        unique_together = [['student', 'item']]
        ordering = ['student__student_no', 'item__sort_order']

    def __str__(self):
        return f"{self.student.student_name} - {self.item.item_name}: {self.raw_score}"


class AchievementResult(models.Model):
    """
    达成度结果模型
    """
    # 所属学生
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='achievement_results',
        verbose_name='所属学生'
    )

    # 所属课程目标
    objective = models.ForeignKey(
        CourseObjective,
        on_delete=models.CASCADE,
        related_name='achievement_results',
        verbose_name='所属课程目标'
    )

    # 实际分值
    actual_score = models.DecimalField(
        '实际分值',
        max_digits=5,
        decimal_places=2,
        blank=True,
        null=True
    )

    # 达成度
    achievement_rate = models.DecimalField(
        '达成度',
        max_digits=5,
        decimal_places=4,
        blank=True,
        null=True
    )

    # 创建时间
    create_time = models.DateTimeField('创建时间', auto_now_add=True)

    # 更新时间
    update_time = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'achievement_result'
        verbose_name = '达成度结果'
        verbose_name_plural = '达成度结果'
        unique_together = [['student', 'objective']]
        ordering = ['student__student_no', 'objective__sort_order']

    def __str__(self):
        return f"{self.student.student_name} - {self.objective.objective_name}: {self.achievement_rate}"


class ScoreConversionRule(models.Model):
    """
    成绩转换规则模型
    """
    # 规则名称
    rule_name = models.CharField('规则名称', max_length=50)

    # 规则类型
    rule_type = models.CharField('规则类型', max_length=20)  # five_level 或 grade

    # 转换规则（JSON 格式）
    conversion_json = models.TextField('转换规则JSON')

    # 创建时间
    create_time = models.DateTimeField('创建时间', auto_now_add=True)

    # 更新时间
    update_time = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'score_conversion_rule'
        verbose_name = '成绩转换规则'
        verbose_name_plural = '成绩转换规则'
        unique_together = [['rule_name', 'rule_type']]

    def __str__(self):
        return f"{self.rule_name} ({self.rule_type})"


class ScoreUploadRecord(models.Model):
    """
    成绩上传记录模型
    """
    # 上传状态
    STATUS_CHOICES = [
        ('pending', '待处理'),
        ('processing', '处理中'),
        ('completed', '完成'),
        ('failed', '失败'),
    ]

    # 所属班级
    class_obj = models.ForeignKey(
        Class,
        on_delete=models.CASCADE,
        related_name='upload_records',
        verbose_name='所属班级'
    )

    # 上传者
    uploader = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='upload_records',
        verbose_name='上传者'
    )

    # 原始文件名
    original_filename = models.CharField('原始文件名', max_length=255)

    # 存储文件路径
    file_path = models.CharField('存储文件路径', max_length=500)

    # 文件大小（KB）
    file_size = models.IntegerField('文件大小(KB)', blank=True, null=True)

    # 状态
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='pending')

    # 错误信息
    error_message = models.TextField('错误信息', blank=True, null=True)

    # 学生数量
    student_count = models.IntegerField('学生数量', default=0)

    # 创建时间
    create_time = models.DateTimeField('创建时间', auto_now_add=True)

    # 更新时间
    update_time = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'score_upload_record'
        verbose_name = '成绩上传记录'
        verbose_name_plural = '成绩上传记录'
        ordering = ['-create_time']

    def __str__(self):
        return f"{self.class_obj.class_name} - {self.original_filename}"
