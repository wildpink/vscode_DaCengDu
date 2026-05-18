"""
课程管理视图
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db import transaction

from .models import Course, Class, CourseObjective, AssessmentItem, Student
from .serializers import (
    CourseSerializer, CourseDetailSerializer, ClassSerializer,
    ClassDetailSerializer, ClassCreateSerializer,
    CourseObjectiveSerializer, CourseObjectiveCreateSerializer,
    AssessmentItemSerializer, AssessmentItemCreateSerializer,
    StudentSerializer, StudentCreateSerializer
)
from apps.utils.response import SuccessResponse, ErrorResponse
from apps.utils.permissions import IsAdminUser
from apps.utils.helpers import validate_weight_sum
from apps.utils.exceptions import ValidationError


class CourseViewSet(viewsets.ModelViewSet):
    """
    课程管理视图集
    """
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        """
        根据操作选择序列化器
        """
        if self.action == 'retrieve':
            return CourseDetailSerializer
        return CourseSerializer

    def get_queryset(self):
        """
        获取查询集
        """
        queryset = super().get_queryset()

        # 管理员可查看所有课程
        if self.request.user.is_admin:
            return queryset

        # 教师只能查看自己授课的课程
        return queryset.filter(teacher=self.request.user)

    def create(self, request, *args, **kwargs):
        """
        创建课程
        """
        data = request.data.copy()
        # 自动设置授课教师为当前用户
        data['teacher'] = request.user.id

        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)

        return SuccessResponse(
            serializer.data,
            message='课程创建成功',
            code=status.HTTP_201_CREATED
        )

    def update(self, request, *args, **kwargs):
        """
        更新课程
        """
        instance = self.get_object()

        # 权限检查
        if not request.user.is_admin and instance.teacher_id != request.user.id:
            return ErrorResponse(message='权限不足', code=status.HTTP_403_FORBIDDEN)

        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        return SuccessResponse(serializer.data)

    def destroy(self, request, *args, **kwargs):
        """
        删除课程
        """
        instance = self.get_object()

        # 权限检查
        if not request.user.is_admin and instance.teacher_id != request.user.id:
            return ErrorResponse(message='权限不足', code=status.HTTP_403_FORBIDDEN)

        # 检查是否有数据
        if instance.classes.exists():
            return ErrorResponse(
                message='课程下有班级，无法删除',
                code=status.HTTP_400_BAD_REQUEST
            )

        self.perform_destroy(instance)
        return SuccessResponse(message='课程删除成功')


class ClassViewSet(viewsets.ModelViewSet):
    """
    班级管理视图集
    """
    queryset = Class.objects.select_related('course', 'course__teacher')
    serializer_class = ClassSerializer
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        """
        根据操作选择序列化器
        """
        if self.action == 'retrieve':
            return ClassDetailSerializer
        elif self.action == 'create':
            return ClassCreateSerializer
        return ClassSerializer

    def get_queryset(self):
        """
        获取查询集
        """
        queryset = super().get_queryset()

        # 管理员可查看所有班级
        if self.request.user.is_admin:
            return queryset

        # 教师只能查看自己授课课程的班级
        return queryset.filter(course__teacher=self.request.user)

    def create(self, request, *args, **kwargs):
        """
        创建班级
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # 检查课程权限
        course = serializer.validated_data['course']
        if not request.user.is_admin and course.teacher_id != request.user.id:
            return ErrorResponse(message='无权在该课程下创建班级', code=status.HTTP_403_FORBIDDEN)

        self.perform_create(serializer)
        return SuccessResponse(
            serializer.data,
            message='班级创建成功',
            code=status.HTTP_201_CREATED
        )

    def update(self, request, *args, **kwargs):
        """
        更新班级
        """
        instance = self.get_object()

        # 权限检查
        if not request.user.is_admin and instance.course.teacher_id != request.user.id:
            return ErrorResponse(message='权限不足', code=status.HTTP_403_FORBIDDEN)

        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        return SuccessResponse(serializer.data)

    def destroy(self, request, *args, **kwargs):
        """
        删除班级
        """
        instance = self.get_object()

        # 权限检查
        if not request.user.is_admin and instance.course.teacher_id != request.user.id:
            return ErrorResponse(message='权限不足', code=status.HTTP_403_FORBIDDEN)

        # 检查是否有数据
        if instance.students.exists():
            return ErrorResponse(
                message='班级下有学生，无法删除',
                code=status.HTTP_400_BAD_REQUEST
            )

        self.perform_destroy(instance)
        return SuccessResponse(message='班级删除成功')


class CourseObjectiveViewSet(viewsets.ModelViewSet):
    """
    课程目标管理视图集
    """
    queryset = CourseObjective.objects.select_related('course').prefetch_related('assessment_items')
    serializer_class = CourseObjectiveSerializer
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        """
        根据操作选择序列化器
        """
        if self.action == 'create':
            return CourseObjectiveCreateSerializer
        return CourseObjectiveSerializer

    def get_queryset(self):
        """
        获取查询集
        """
        queryset = super().get_queryset()
        course_id = self.request.query_params.get('course_id')

        if course_id:
            queryset = queryset.filter(course_id=course_id)

        # 管理员可查看所有课程目标
        if self.request.user.is_admin:
            return queryset

        # 教师只能查看自己授课课程的目标
        return queryset.filter(course__teacher=self.request.user)

    def create(self, request, *args, **kwargs):
        """
        创建课程目标
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # 检查课程权限
        course = serializer.validated_data['course']
        if not request.user.is_admin and course.teacher_id != request.user.id:
            return ErrorResponse(message='无权在该课程下创建目标', code=status.HTTP_403_FORBIDDEN)

        self.perform_create(serializer)

        # 更新班级学生数量（如果有学生）
        return SuccessResponse(
            serializer.data,
            message='课程目标创建成功',
            code=status.HTTP_201_CREATED
        )

    def update(self, request, *args, **kwargs):
        """
        更新课程目标
        """
        instance = self.get_object()

        # 权限检查
        if not request.user.is_admin and instance.course.teacher_id != request.user.id:
            return ErrorResponse(message='权限不足', code=status.HTTP_403_FORBIDDEN)

        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        return SuccessResponse(serializer.data)

    def destroy(self, request, *args, **kwargs):
        """
        删除课程目标
        """
        instance = self.get_object()

        # 权限检查
        if not request.user.is_admin and instance.course.teacher_id != request.user.id:
            return ErrorResponse(message='权限不足', code=status.HTTP_403_FORBIDDEN)

        # 检查是否有数据
        if instance.assessment_items.exists():
            return ErrorResponse(
                message='目标下有考核项，无法删除',
                code=status.HTTP_400_BAD_REQUEST
            )

        self.perform_destroy(instance)
        return SuccessResponse(message='课程目标删除成功')

    @action(detail=False, methods=['post'])
    def validate_weights(self, request):
        """
        验证课程目标权重总和
        """
        course_id = request.data.get('course_id')
        objectives = request.data.get('objectives', [])

        try:
            course = Course.objects.get(id=course_id)
        except Course.DoesNotExist:
            return ErrorResponse(message='课程不存在', code=status.HTTP_404_NOT_FOUND)

        # 权限检查
        if not request.user.is_admin and course.teacher_id != request.user.id:
            return ErrorResponse(message='权限不足', code=status.HTTP_403_FORBIDDEN)

        # 验证权重
        weights = [obj.get('weight', 0) for obj in objectives]
        is_valid = validate_weight_sum(weights, 100)

        if is_valid:
            return SuccessResponse({'valid': True, 'total': sum(weights)})
        else:
            return ErrorResponse(
                message=f'课程目标权重总和为 {sum(weights)}，应为 100',
                code=status.HTTP_400_BAD_REQUEST
            )


class AssessmentItemViewSet(viewsets.ModelViewSet):
    """
    考核项管理视图集
    """
    queryset = AssessmentItem.objects.select_related('objective', 'objective__course')
    serializer_class = AssessmentItemSerializer
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        """
        根据操作选择序列化器
        """
        if self.action == 'create':
            return AssessmentItemCreateSerializer
        return AssessmentItemSerializer

    def get_queryset(self):
        """
        获取查询集
        """
        queryset = super().get_queryset()
        objective_id = self.request.query_params.get('objective_id')

        if objective_id:
            queryset = queryset.filter(objective_id=objective_id)

        # 管理员可查看所有考核项
        if self.request.user.is_admin:
            return queryset

        # 教师只能查看自己授课课程的考核项
        return queryset.filter(objective__course__teacher=self.request.user)

    def create(self, request, *args, **kwargs):
        """
        创建考核项
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # 获取课程目标并检查权限
        objective_id = request.data.get('objective')
        objective = CourseObjective.objects.get(id=objective_id)

        if not request.user.is_admin and objective.course.teacher_id != request.user.id:
            return ErrorResponse(message='权限不足', code=status.HTTP_403_FORBIDDEN)

        # 创建考核项
        item = AssessmentItem.objects.create(
            objective=objective,
            **serializer.validated_data
        )

        return SuccessResponse(
            AssessmentItemSerializer(item).data,
            message='考核项创建成功',
            code=status.HTTP_201_CREATED
        )

    def update(self, request, *args, **kwargs):
        """
        更新考核项
        """
        instance = self.get_object()

        # 权限检查
        if not request.user.is_admin and instance.objective.course.teacher_id != request.user.id:
            return ErrorResponse(message='权限不足', code=status.HTTP_403_FORBIDDEN)

        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        return SuccessResponse(serializer.data)

    def destroy(self, request, *args, **kwargs):
        """
        删除考核项
        """
        instance = self.get_object()

        # 权限检查
        if not request.user.is_admin and instance.objective.course.teacher_id != request.user.id:
            return ErrorResponse(message='权限不足', code=status.HTTP_403_FORBIDDEN)

        self.perform_destroy(instance)
        return SuccessResponse(message='考核项删除成功')


class StudentViewSet(viewsets.ModelViewSet):
    """
    学生管理视图集
    """
    queryset = Student.objects.select_related('class_obj', 'class_obj__course')
    serializer_class = StudentSerializer
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        """
        根据操作选择序列化器
        """
        if self.action == 'create':
            return StudentCreateSerializer
        return StudentSerializer

    def get_queryset(self):
        """
        获取查询集
        """
        queryset = super().get_queryset()
        class_id = self.request.query_params.get('class_id')

        if class_id:
            queryset = queryset.filter(class_obj_id=class_id)

        # 管理员可查看所有学生
        if self.request.user.is_admin:
            return queryset

        # 教师只能查看自己授课课程的学生
        return queryset.filter(class_obj__course__teacher=self.request.user)

    def create(self, request, *args, **kwargs):
        """
        创建学生
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # 检查班级权限
        class_obj = serializer.validated_data['class_obj']
        if not request.user.is_admin and class_obj.course.teacher_id != request.user.id:
            return ErrorResponse(message='无权在该班级下创建学生', code=status.HTTP_403_FORBIDDEN)

        self.perform_create(serializer)

        return SuccessResponse(
            serializer.data,
            message='学生创建成功',
            code=status.HTTP_201_CREATED
        )

    def update(self, request, *args, **kwargs):
        """
        更新学生
        """
        instance = self.get_object()

        # 权限检查
        if not request.user.is_admin and instance.class_obj.course.teacher_id != request.user.id:
            return ErrorResponse(message='权限不足', code=status.HTTP_403_FORBIDDEN)

        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        return SuccessResponse(serializer.data)

    def destroy(self, request, *args, **kwargs):
        """
        删除学生
        """
        instance = self.get_object()

        # 权限检查
        if not request.user.is_admin and instance.class_obj.course.teacher_id != request.user.id:
            return ErrorResponse(message='权限不足', code=status.HTTP_403_FORBIDDEN)

        self.perform_destroy(instance)

        return SuccessResponse(message='学生删除成功')
