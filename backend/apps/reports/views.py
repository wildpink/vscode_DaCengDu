"""
报表生成视图
"""

import os
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.http import FileResponse
from django.conf import settings

from .models import ReportRecord, DataSharing
from .serializers import (
    ReportRecordSerializer, DataSharingSerializer, DataSharingCreateSerializer,
    ReportGenerateRequestSerializer, BatchReportGenerateRequestSerializer,
    EmailReportRequestSerializer
)
from .services import ReportGenerationService
from apps.utils.response import SuccessResponse, ErrorResponse
from apps.utils.permissions import IsAdminUser
from apps.utils.exceptions import ValidationError


class ReportViewSet(viewsets.ReadOnlyModelViewSet):
    """
    报表管理视图集
    """
    queryset = ReportRecord.objects.select_related('class_obj', 'creator')
    serializer_class = ReportRecordSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """
        获取查询集
        """
        queryset = super().get_queryset()

        # 管理员可查看所有报表
        if self.request.user.is_admin:
            return queryset

        # 教师只能查看自己生成的报表
        return queryset.filter(creator=self.request.user)

    @action(detail=True, methods=['get'])
    def download(self, request, pk=None):
        """
        下载报表文件
        """
        record = self.get_object()

        # 权限检查
        if not request.user.is_admin and record.creator_id != request.user.id:
            return ErrorResponse(message='权限不足', code=status.HTTP_403_FORBIDDEN)

        # 检查文件是否存在
        if not os.path.exists(record.file_path):
            return ErrorResponse(message='文件不存在', code=status.HTTP_404_NOT_FOUND)

        # 返回文件
        try:
            file_handle = open(record.file_path, 'rb')
            response = FileResponse(
                file_handle,
                content_type='application/octet-stream'
            )
            response['Content-Disposition'] = f'attachment; filename="{record.file_name}"'
            return response
        except Exception as e:
            return ErrorResponse(message=f'下载失败: {str(e)}', code=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['post'])
    def generate(self, request):
        """
        生成报表
        """
        serializer = ReportGenerateRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return ErrorResponse(message='请求参数无效', errors=serializer.errors)

        class_id = serializer.validated_data['class_id']
        report_type = serializer.validated_data['report_type']

        try:
            if report_type == 'raw_scores':
                record = ReportGenerationService.generate_raw_scores_report(
                    class_id, request.user
                )
            elif report_type == 'achievement':
                record = ReportGenerationService.generate_achievement_report(
                    class_id, request.user
                )
            elif report_type == 'chart':
                record = ReportGenerationService.generate_achievement_chart(
                    class_id, request.user
                )
            else:
                return ErrorResponse(message='不支持的报表类型', code=status.HTTP_400_BAD_REQUEST)

            response_serializer = ReportRecordSerializer(record)
            return SuccessResponse(
                response_serializer.data,
                message='报表生成成功'
            )
        except ValidationError as e:
            return ErrorResponse(message=str(e), code=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return ErrorResponse(message=f'报表生成失败: {str(e)}', code=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['post'])
    def generate_batch(self, request):
        """
        批量生成报表
        """
        serializer = BatchReportGenerateRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return ErrorResponse(message='请求参数无效', errors=serializer.errors)

        class_ids = serializer.validated_data['class_ids']

        try:
            record = ReportGenerationService.generate_merged_achievement_report(
                class_ids, request.user
            )
            response_serializer = ReportRecordSerializer(record)
            return SuccessResponse(
                response_serializer.data,
                message='合并报表生成成功'
            )
        except ValidationError as e:
            return ErrorResponse(message=str(e), code=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return ErrorResponse(message=f'报表生成失败: {str(e)}', code=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=True, methods=['delete'])
    def delete_file(self, request, pk=None):
        """
        删除报表文件
        """
        record = self.get_object()

        # 权限检查
        if not request.user.is_admin and record.creator_id != request.user.id:
            return ErrorResponse(message='权限不足', code=status.HTTP_403_FORBIDDEN)

        # 删除文件
        if os.path.exists(record.file_path):
            os.remove(record.file_path)

        # 删除记录
        record.delete()

        return SuccessResponse(message='报表删除成功')

    @action(detail=False, methods=['post'])
    def send_email(self, request):
        """
        发送邮件（占位符，实际需要配置邮件服务器）
        """
        serializer = EmailReportRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return ErrorResponse(message='请求参数无效', errors=serializer.errors)

        # 这里需要实现实际的邮件发送逻辑
        # 目前返回成功提示
        return SuccessResponse(
            message='邮件发送功能需要配置邮件服务器',
            data={'note': '请在 settings.py 中配置 EMAIL_BACKEND 等邮件相关设置'}
        )


class DataSharingViewSet(viewsets.ModelViewSet):
    """
    数据共享管理视图集
    """
    queryset = DataSharing.objects.select_related('class_obj', 'shared_by', 'shared_to')
    serializer_class = DataSharingSerializer
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        """
        根据操作选择序列化器
        """
        if self.action == 'create':
            return DataSharingCreateSerializer
        return DataSharingSerializer

    def get_queryset(self):
        """
        获取查询集
        """
        queryset = super().get_queryset()

        # 管理员可查看所有共享记录
        if self.request.user.is_admin:
            return queryset

        # 教师只能查看自己发起的或接收到的共享
        return queryset.filter(
            shared_by=self.request.user
        ) | queryset.filter(
            shared_to=self.request.user,
            status='active'
        )

    def create(self, request, *args, **kwargs):
        """
        创建数据共享
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # 检查权限（必须是班级所有者）
        class_obj = serializer.validated_data['class_obj']
        if not request.user.is_admin and class_obj.course.teacher_id != request.user.id:
            return ErrorResponse(message='只有班级所有者可以共享数据', code=status.HTTP_403_FORBIDDEN)

        # 检查是否已经共享
        if DataSharing.objects.filter(
            class_obj=class_obj,
            shared_to=serializer.validated_data['shared_to'],
            status='active'
        ).exists():
            return ErrorResponse(message='该班级已共享给该用户', code=status.HTTP_400_BAD_REQUEST)

        # 设置共享者
        serializer.validated_data['shared_by'] = request.user

        self.perform_create(serializer)
        return SuccessResponse(
            serializer.data,
            message='数据共享成功',
            code=status.HTTP_201_CREATED
        )

    @action(detail=True, methods=['post'])
    def revoke(self, request, pk=None):
        """
        撤销数据共享
        """
        sharing = self.get_object()

        # 权限检查
        if not request.user.is_admin and sharing.shared_by_id != request.user.id:
            return ErrorResponse(message='权限不足', code=status.HTTP_403_FORBIDDEN)

        # 撤销共享
        sharing.status = 'revoked'
        sharing.save()

        return SuccessResponse(message='数据共享已撤销')

    @action(detail=False, methods=['get'])
    def my_shared(self, request):
        """
        获取我接收到的共享数据
        """
        sharings = self.get_queryset().filter(
            shared_to=request.user,
            status='active'
        )
        serializer = self.get_serializer(sharings, many=True)
        return SuccessResponse(serializer.data)

    @action(detail=False, methods=['get'])
    def my_shared_classes(self, request):
        """
        获取我接收到的共享班级列表
        """
        # 获取有效的共享
        sharings = DataSharing.objects.filter(
            shared_to=request.user,
            status='active'
        ).select_related('class_obj', 'class_obj__course')

        # 提取班级信息
        classes = []
        for sharing in sharings:
            class_data = {
                'id': sharing.class_obj.id,
                'class_name': sharing.class_obj.class_name,
                'course_id': sharing.class_obj.course_id,
                'course_code': sharing.class_obj.course.course_code,
                'course_name': sharing.class_obj.course.course_name,
                'shared_by': sharing.shared_by.real_name,
                'shared_time': sharing.shared_time,
                'note': sharing.note
            }
            classes.append(class_data)

        return SuccessResponse(classes)
