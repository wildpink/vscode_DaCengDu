"""
成绩管理视图
"""

from rest_framework import viewsets, status, generics
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from django.db import transaction

from .models import (
    StudentScore, AchievementResult, ScoreConversionRule, ScoreUploadRecord
)
from .serializers import (
    StudentScoreSerializer, StudentScoreCreateSerializer,
    AchievementResultSerializer, AchievementResultCreateSerializer,
    ScoreConversionRuleSerializer, ScoreConversionRuleCreateSerializer,
    ScoreUploadRecordSerializer,
    ExcelColumnMappingSerializer, ExcelPreviewSerializer,
    ScoreDataSerializer, ScoreValidationErrorSerializer,
    ScoreUploadResponseSerializer
)
from .services import ScoreManagementService
from apps.utils.response import SuccessResponse, ErrorResponse
from apps.utils.permissions import IsAdminUser
from apps.utils.exceptions import ValidationError


class StudentScoreViewSet(viewsets.ModelViewSet):
    """
    学生成绩管理视图集
    """
    queryset = StudentScore.objects.select_related(
        'student', 'student__class_obj',
        'item', 'item__objective'
    )
    serializer_class = StudentScoreSerializer
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        """
        根据操作选择序列化器
        """
        if self.action in ['create', 'update', 'partial_update']:
            return StudentScoreCreateSerializer
        return StudentScoreSerializer

    def get_queryset(self):
        """
        获取查询集
        """
        queryset = super().get_queryset()

        # 管理员可查看所有成绩
        if self.request.user.is_admin:
            return queryset

        # 教师只能查看自己授课课程的成绩
        return queryset.filter(
            item__objective__course__teacher=self.request.user
        )

    def create(self, request, *args, **kwargs):
        """
        创建学生成绩
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # 检查权限
        student = serializer.validated_data['student']
        item = serializer.validated_data['item']
        if not request.user.is_admin and item.objective.course.teacher_id != request.user.id:
            return ErrorResponse(message='权限不足', code=status.HTTP_403_FORBIDDEN)

        self.perform_create(serializer)
        return SuccessResponse(
            serializer.data,
            message='成绩创建成功',
            code=status.HTTP_201_CREATED
        )

    def update(self, request, *args, **kwargs):
        """
        更新学生成绩
        """
        instance = self.get_object()

        # 权限检查
        if not request.user.is_admin and instance.item.objective.course.teacher_id != request.user.id:
            return ErrorResponse(message='权限不足', code=status.HTTP_403_FORBIDDEN)

        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        return SuccessResponse(serializer.data)

    def destroy(self, request, *args, **kwargs):
        """
        删除学生成绩
        """
        instance = self.get_object()

        # 权限检查
        if not request.user.is_admin and instance.item.objective.course.teacher_id != request.user.id:
            return ErrorResponse(message='权限不足', code=status.HTTP_403_FORBIDDEN)

        self.perform_destroy(instance)
        return SuccessResponse(message='成绩删除成功')

    @action(detail=False, methods=['get'])
    def by_class(self, request):
        """
        按班级获取成绩列表
        """
        class_id = request.query_params.get('class_id')
        if not class_id:
            return ErrorResponse(message='请提供班级 ID', code=status.HTTP_400_BAD_REQUEST)

        queryset = self.get_queryset().filter(student__class_obj_id=class_id)
        serializer = self.get_serializer(queryset, many=True)
        return SuccessResponse(serializer.data)


class AchievementResultViewSet(viewsets.ModelViewSet):
    """
    达成度结果管理视图集
    """
    queryset = AchievementResult.objects.select_related(
        'student', 'student__class_obj',
        'objective', 'objective__course'
    )
    serializer_class = AchievementResultSerializer
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        """
        根据操作选择序列化器
        """
        if self.action in ['create', 'update', 'partial_update']:
            return AchievementResultCreateSerializer
        return AchievementResultSerializer

    def get_queryset(self):
        """
        获取查询集
        """
        queryset = super().get_queryset()

        # 管理员可查看所有达成度结果
        if self.request.user.is_admin:
            return queryset

        # 教师只能查看自己授课课程的达成度结果
        return queryset.filter(
            objective__course__teacher=self.request.user
        )

    @action(detail=False, methods=['get'])
    def by_class(self, request):
        """
        按班级获取达成度结果
        """
        class_id = request.query_params.get('class_id')
        if not class_id:
            return ErrorResponse(message='请提供班级 ID', code=status.HTTP_400_BAD_REQUEST)

        queryset = self.get_queryset().filter(student__class_obj_id=class_id)
        serializer = self.get_serializer(queryset, many=True)
        return SuccessResponse(serializer.data)

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """
        获取达成度统计信息
        """
        from django.db.models import Avg

        class_id = request.query_params.get('class_id')
        if not class_id:
            return ErrorResponse(message='请提供班级 ID', code=status.HTTP_400_BAD_REQUEST)

        # 按课程目标统计平均达成度
        objective_stats = self.get_queryset().filter(
            student__class_obj_id=class_id
        ).values('objective_id', 'objective__objective_name').annotate(
            avg_achievement=Avg('achievement_rate')
        )

        # 课程总达成度平均
        total_avg = self.get_queryset().filter(
            student__class_obj_id=class_id
        ).aggregate(avg_total=Avg('achievement_rate'))['avg_total'] or 0

        return SuccessResponse({
            'objective_stats': list(objective_stats),
            'total_avg': round(total_avg, 4)
        })


class ScoreConversionRuleViewSet(viewsets.ModelViewSet):
    """
    成绩转换规则管理视图集
    """
    queryset = ScoreConversionRule.objects.all()
    serializer_class = ScoreConversionRuleSerializer
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        """
        根据操作选择序列化器
        """
        if self.action == 'create':
            return ScoreConversionRuleCreateSerializer
        return ScoreConversionRuleSerializer

    @action(detail=False, methods=['get'])
    def default_rules(self, request):
        """
        获取默认转换规则
        """
        from .services import ScoreManagementService

        return SuccessResponse(
            ScoreManagementService._get_default_conversion_rules()
        )


class ScoreUploadViewSet(viewsets.ReadOnlyModelViewSet):
    """
    成绩上传记录视图集
    """
    queryset = ScoreUploadRecord.objects.select_related('class_obj', 'uploader')
    serializer_class = ScoreUploadRecordSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """
        获取查询集
        """
        queryset = super().get_queryset()

        # 管理员可查看所有上传记录
        if self.request.user.is_admin:
            return queryset

        # 教师只能查看自己的上传记录
        return queryset.filter(uploader=self.request.user)

    @action(detail=False, methods=['post'])
    def upload(self, request):
        """
        上传 Excel 文件
        """
        parser_classes = [MultiPartParser, FormParser]

        file = request.FILES.get('file')
        class_id = request.data.get('class_id')

        if not file:
            return ErrorResponse(message='请上传文件', code=status.HTTP_400_BAD_REQUEST)
        if not class_id:
            return ErrorResponse(message='请提供班级 ID', code=status.HTTP_400_BAD_REQUEST)

        try:
            record = ScoreManagementService.upload_excel(file, class_id, request.user)
            serializer = self.get_serializer(record)
            return SuccessResponse(
                serializer.data,
                message='文件上传成功',
                code=status.HTTP_201_CREATED
            )
        except ValidationError as e:
            return ErrorResponse(message=str(e), code=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return ErrorResponse(message=f'上传失败: {str(e)}', code=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=True, methods=['get'])
    def preview(self, request, pk=None):
        """
        预览 Excel 文件
        """
        record = self.get_object()

        try:
            preview_data = ScoreManagementService.preview_excel(record.file_path)
            serializer = ExcelPreviewSerializer(preview_data)
            return SuccessResponse(serializer.data)
        except Exception as e:
            return ErrorResponse(message=f'预览失败: {str(e)}', code=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=True, methods=['post'])
    def import_data(self, request, pk=None):
        """
        导入成绩数据
        """
        record = self.get_object()

        # 验证列映射
        column_mapping_serializer = ExcelColumnMappingSerializer(data=request.data.get('column_mapping', {}))
        if not column_mapping_serializer.is_valid():
            return ErrorResponse(
                message='列映射数据无效',
                errors=column_mapping_serializer.errors
            )

        # 验证成绩数据
        score_data = request.data.get('score_data', [])
        if not score_data:
            return ErrorResponse(message='成绩数据不能为空', code=status.HTTP_400_BAD_REQUEST)

        try:
            result = ScoreManagementService.validate_and_import_scores(
                record.id,
                column_mapping_serializer.validated_data,
                score_data
            )
            serializer = ScoreUploadResponseSerializer(result)
            return SuccessResponse(serializer.data)
        except ValidationError as e:
            return ErrorResponse(message=str(e), code=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return ErrorResponse(message=f'导入失败: {str(e)}', code=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['post'])
    def calculate(self, request):
        """
        计算达成度
        """
        class_id = request.data.get('class_id')

        if not class_id:
            return ErrorResponse(message='请提供班级 ID', code=status.HTTP_400_BAD_REQUEST)

        try:
            results = ScoreManagementService.calculate_achievement(class_id)
            return SuccessResponse({
                'results': results,
                'count': len(results)
            })
        except ValidationError as e:
            return ErrorResponse(message=str(e), code=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return ErrorResponse(message=f'计算失败: {str(e)}', code=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['post'])
    def calculate_batch(self, request):
        """
        批量计算达成度
        """
        class_ids = request.data.get('class_ids', [])

        if not class_ids:
            return ErrorResponse(message='请提供班级 ID 列表', code=status.HTTP_400_BAD_REQUEST)

        if not isinstance(class_ids, list):
            return ErrorResponse(message='class_ids 必须是列表', code=status.HTTP_400_BAD_REQUEST)

        try:
            results = ScoreManagementService.calculate_batch(class_ids)
            return SuccessResponse({
                'results': results,
                'count': len(results)
            })
        except Exception as e:
            return ErrorResponse(message=f'批量计算失败: {str(e)}', code=status.HTTP_500_INTERNAL_SERVER_ERROR)
