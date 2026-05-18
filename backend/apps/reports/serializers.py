"""
报表生成序列化器
"""

from rest_framework import serializers
from .models import ReportRecord, DataSharing


class ReportRecordSerializer(serializers.ModelSerializer):
    """
    报表记录序列化器
    """
    class_name = serializers.CharField(source='class_obj.class_name', read_only=True, allow_null=True)
    creator_name = serializers.CharField(source='creator.real_name', read_only=True, allow_null=True)
    report_type_display = serializers.CharField(source='get_report_type_display', read_only=True)

    class Meta:
        model = ReportRecord
        fields = [
            'id', 'class_obj', 'class_name', 'report_type', 'report_type_display',
            'file_name', 'file_path', 'file_size', 'creator', 'creator_name',
            'create_time'
        ]


class DataSharingSerializer(serializers.ModelSerializer):
    """
    数据共享序列化器
    """
    class_name = serializers.CharField(source='class_obj.class_name', read_only=True)
    shared_by_name = serializers.CharField(source='shared_by.real_name', read_only=True)
    shared_to_name = serializers.CharField(source='shared_to.real_name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = DataSharing
        fields = [
            'id', 'class_obj', 'class_name', 'shared_by', 'shared_by_name',
            'shared_to', 'shared_to_name', 'note', 'status', 'status_display',
            'shared_time'
        ]


class DataSharingCreateSerializer(serializers.ModelSerializer):
    """
    数据共享创建序列化器
    """
    class Meta:
        model = DataSharing
        fields = ['id', 'class_obj', 'shared_to', 'note']
        read_only_fields = ['id']


class ReportGenerateRequestSerializer(serializers.Serializer):
    """
    报表生成请求序列化器
    """
    class_id = serializers.IntegerField()
    report_type = serializers.ChoiceField(choices=[
        'raw_scores', 'achievement', 'chart'
    ])


class BatchReportGenerateRequestSerializer(serializers.Serializer):
    """
    批量报表生成请求序列化器
    """
    class_ids = serializers.ListField(child=serializers.IntegerField())
    report_type = serializers.ChoiceField(choices=['merged_achievement'])


class EmailReportRequestSerializer(serializers.Serializer):
    """
    邮件发送请求序列化器
    """
    report_id = serializers.IntegerField()
    to_email = serializers.EmailField()
    subject = serializers.CharField(max_length=200, required=False)
    message = serializers.CharField(required=False)
