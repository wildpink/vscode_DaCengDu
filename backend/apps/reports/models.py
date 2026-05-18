"""
报表生成模型
"""

from django.db import models
from apps.courses.models import Class


class ReportRecord(models.Model):
    """
    报表记录模型
    """
    # 报表类型
    REPORT_TYPE_CHOICES = [
        ('raw_scores', '原始考核成绩表'),
        ('achievement', '达成度分析表'),
        ('chart', '达成度分析图'),
        ('merged_achievement', '合并达成度表'),
    ]

    # 所属班级
    class_obj = models.ForeignKey(
        Class,
        on_delete=models.CASCADE,
        related_name='reports',
        null=True,
        blank=True,
        verbose_name='所属班级'
    )

    # 报表类型
    report_type = models.CharField('报表类型', max_length=20, choices=REPORT_TYPE_CHOICES)

    # 文件名
    file_name = models.CharField('文件名', max_length=255)

    # 文件路径
    file_path = models.CharField('文件路径', max_length=500)

    # 文件大小（KB）
    file_size = models.IntegerField('文件大小(KB)', blank=True, null=True)

    # 生成者
    creator = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_reports',
        verbose_name='生成者'
    )

    # 创建时间
    create_time = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'report_record'
        verbose_name = '报表记录'
        verbose_name_plural = '报表记录'
        ordering = ['-create_time']

    def __str__(self):
        return f"{self.file_name} ({self.get_report_type_display()})"


class DataSharing(models.Model):
    """
    数据共享模型
    """
    # 共享状态
    STATUS_CHOICES = [
        ('active', '有效'),
        ('revoked', '已撤销'),
    ]

    # 所属班级
    class_obj = models.ForeignKey(
        Class,
        on_delete=models.CASCADE,
        related_name='sharings',
        verbose_name='所属班级'
    )

    # 共享者（班级所有者）
    shared_by = models.ForeignKey(
        'users.User',
        on_delete=models.PROTECT,
        related_name='shared_classes',
        verbose_name='共享者'
    )

    # 共享给的用户
    shared_to = models.ForeignKey(
        'users.User',
        on_delete=models.PROTECT,
        related_name='received_shares',
        verbose_name='共享给'
    )

    # 共享备注
    note = models.TextField('共享备注', blank=True, null=True)

    # 状态
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='active')

    # 共享时间
    shared_time = models.DateTimeField('共享时间', auto_now_add=True)

    class Meta:
        db_table = 'data_sharing'
        verbose_name = '数据共享'
        verbose_name_plural = '数据共享'
        unique_together = [['class_obj', 'shared_to']]
        ordering = ['-shared_time']

    def __str__(self):
        return f"{self.class_obj.class_name} -> {self.shared_to.real_name}"
