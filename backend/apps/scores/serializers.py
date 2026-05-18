"""
成绩管理序列化器
"""

from rest_framework import serializers
from .models import (
    StudentScore, AchievementResult, ScoreConversionRule, ScoreUploadRecord
)


class StudentScoreSerializer(serializers.ModelSerializer):
    """
    学生成绩序列化器
    """
    student_name = serializers.CharField(source='student.student_name', read_only=True)
    student_no = serializers.CharField(source='student.student_no', read_only=True)
    item_name = serializers.CharField(source='item.item_name', read_only=True)
    class_name = serializers.CharField(source='student.class_obj.class_name', read_only=True)

    class Meta:
        model = StudentScore
        fields = [
            'id', 'student', 'student_name', 'student_no', 'item', 'item_name',
            'class_name', 'raw_score', 'percentage_score', 'actual_score',
            'score_rate', 'is_abnormal', 'abnormal_reason'
        ]


class StudentScoreCreateSerializer(serializers.ModelSerializer):
    """
    学生成绩创建序列化器
    """
    class Meta:
        model = StudentScore
        fields = [
            'student', 'item', 'raw_score', 'percentage_score',
            'actual_score', 'score_rate'
        ]


class AchievementResultSerializer(serializers.ModelSerializer):
    """
    达成度结果序列化器
    """
    student_name = serializers.CharField(source='student.student_name', read_only=True)
    student_no = serializers.CharField(source='student.student_no', read_only=True)
    objective_name = serializers.CharField(source='objective.objective_name', read_only=True)
    objective_code = serializers.CharField(source='objective.objective_code', read_only=True)
    class_name = serializers.CharField(source='student.class_obj.class_name', read_only=True)

    class Meta:
        model = AchievementResult
        fields = [
            'id', 'student', 'student_name', 'student_no',
            'objective', 'objective_name', 'objective_code',
            'class_name', 'actual_score', 'achievement_rate'
        ]


class AchievementResultCreateSerializer(serializers.ModelSerializer):
    """
    达成度结果创建序列化器
    """
    class Meta:
        model = AchievementResult
        fields = ['student', 'objective', 'actual_score', 'achievement_rate']


class ScoreConversionRuleSerializer(serializers.ModelSerializer):
    """
    成绩转换规则序列化器
    """
    conversion_data = serializers.SerializerMethodField()

    class Meta:
        model = ScoreConversionRule
        fields = [
            'id', 'rule_name', 'rule_type', 'conversion_json',
            'conversion_data', 'create_time', 'update_time'
        ]

    def get_conversion_data(self, obj):
        """
        解析转换规则 JSON
        """
        import json
        try:
            return json.loads(obj.conversion_json)
        except:
            return {}


class ScoreConversionRuleCreateSerializer(serializers.ModelSerializer):
    """
    成绩转换规则创建序列化器
    """
    class Meta:
        model = ScoreConversionRule
        fields = ['rule_name', 'rule_type', 'conversion_json']


class ScoreUploadRecordSerializer(serializers.ModelSerializer):
    """
    成绩上传记录序列化器
    """
    uploader_name = serializers.CharField(source='uploader.real_name', read_only=True, allow_null=True)
    class_name = serializers.CharField(source='class_obj.class_name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = ScoreUploadRecord
        fields = [
            'id', 'class_obj', 'class_name', 'uploader', 'uploader_name',
            'original_filename', 'file_path', 'file_size', 'status',
            'status_display', 'error_message', 'student_count',
            'create_time', 'update_time'
        ]


class ExcelColumnMappingSerializer(serializers.Serializer):
    """
    Excel 列映射序列化器
    """
    # 学号列索引
    student_no_column = serializers.IntegerField(required=True)
    # 姓名列索引
    student_name_column = serializers.IntegerField(required=True)
    # 班级列索引（可选）
    class_name_column = serializers.IntegerField(required=False, allow_null=True)
    # 考核项映射 {item_id: column_index}
    item_mappings = serializers.DictField(child=serializers.IntegerField())


class ExcelPreviewSerializer(serializers.Serializer):
    """
    Excel 预览序列化器
    """
    # 表头
    headers = serializers.ListField(child=serializers.CharField())
    # 数据行（前10行）
    rows = serializers.ListField(child=serializers.ListField())
    # 总行数
    total_rows = serializers.IntegerField()


class ScoreDataSerializer(serializers.Serializer):
    """
    成绩数据序列化器
    """
    student_no = serializers.CharField()
    student_name = serializers.CharField()
    scores = serializers.DictField(child=serializers.CharField())


class ScoreValidationErrorSerializer(serializers.Serializer):
    """
    成绩校验错误序列化器
    """
    row = serializers.IntegerField()
    student_no = serializers.CharField()
    errors = serializers.ListField(child=serializers.CharField())


class ScoreUploadResponseSerializer(serializers.Serializer):
    """
    成绩上传响应序列化器
    """
    upload_id = serializers.IntegerField()
    total_rows = serializers.IntegerField()
    success_count = serializers.IntegerField()
    error_count = serializers.IntegerField()
    errors = serializers.ListField(child=serializers.DictField())
