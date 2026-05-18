"""
课程管理序列化器
"""

from django.db import models
from rest_framework import serializers
from .models import Course, Class, CourseObjective, AssessmentItem, Student


class AssessmentItemSerializer(serializers.ModelSerializer):
    """
    考核项序列化器
    """
    score_type_display = serializers.CharField(source='get_score_type_display', read_only=True)

    class Meta:
        model = AssessmentItem
        fields = [
            'id', 'item_name', 'weight', 'max_score',
            'score_type', 'score_type_display', 'sort_order'
        ]


class AssessmentItemCreateSerializer(serializers.ModelSerializer):
    """
    考核项创建序列化器
    """
    class Meta:
        model = AssessmentItem
        fields = [
            'id', 'item_name', 'weight', 'max_score',
            'score_type', 'sort_order'
        ]
        read_only_fields = ['id']


class CourseObjectiveSerializer(serializers.ModelSerializer):
    """
    课程目标序列化器
    """
    assessment_items = AssessmentItemSerializer(many=True, read_only=True)
    total_item_weight = serializers.SerializerMethodField()

    class Meta:
        model = CourseObjective
        fields = [
            'id', 'objective_code', 'objective_name', 'description',
            'weight', 'sort_order', 'assessment_items', 'total_item_weight'
        ]

    def get_total_item_weight(self, obj):
        """
        获取考核项权重总和
        """
        return obj.assessment_items.aggregate(
            total_weight=models.Sum('weight')
        )['total_weight'] or 0


class CourseObjectiveCreateSerializer(serializers.ModelSerializer):
    """
    课程目标创建序列化器
    """
    assessment_items = AssessmentItemCreateSerializer(many=True, required=False)

    class Meta:
        model = CourseObjective
        fields = [
            'id', 'course', 'objective_code', 'objective_name', 'description',
            'weight', 'sort_order', 'assessment_items'
        ]
        read_only_fields = ['id']

    def create(self, validated_data):
        """
        创建课程目标及关联的考核项
        """
        items_data = validated_data.pop('assessment_items', [])
        objective = CourseObjective.objects.create(**validated_data)

        for item_data in items_data:
            AssessmentItem.objects.create(objective=objective, **item_data)

        return objective


class StudentSerializer(serializers.ModelSerializer):
    """
    学生序列化器
    """
    class_name = serializers.CharField(source='class_obj.class_name', read_only=True)
    course_name = serializers.CharField(source='class_obj.course.course_name', read_only=True)

    class Meta:
        model = Student
        fields = [
            'id', 'student_no', 'student_name', 'class_obj',
            'class_name', 'course_name', 'gender'
        ]


class StudentCreateSerializer(serializers.ModelSerializer):
    """
    学生创建序列化器
    """
    class Meta:
        model = Student
        fields = ['id', 'student_no', 'student_name', 'class_obj', 'gender']
        read_only_fields = ['id']


class ClassSerializer(serializers.ModelSerializer):
    """
    班级序列化器
    """
    course_code = serializers.CharField(source='course.course_code', read_only=True)
    course_name = serializers.CharField(source='course.course_name', read_only=True)
    teacher_name = serializers.CharField(source='course.teacher.real_name', read_only=True, allow_null=True)

    class Meta:
        model = Class
        fields = [
            'id', 'class_name', 'course', 'course_code', 'course_name',
            'teacher_name', 'student_count'
        ]


class ClassDetailSerializer(serializers.ModelSerializer):
    """
    班级详情序列化器
    """
    course_code = serializers.CharField(source='course.course_code', read_only=True)
    course_name = serializers.CharField(source='course.course_name', read_only=True)
    objectives = CourseObjectiveSerializer(many=True, read_only=True, source='course.objectives')
    students = StudentSerializer(many=True, read_only=True)

    class Meta:
        model = Class
        fields = [
            'id', 'class_name', 'course', 'course_code', 'course_name',
            'student_count', 'objectives', 'students'
        ]


class ClassCreateSerializer(serializers.ModelSerializer):
    """
    班级创建序列化器
    """
    class Meta:
        model = Class
        fields = ['id', 'class_name', 'course']
        read_only_fields = ['id']


class CourseSerializer(serializers.ModelSerializer):
    """
    课程序列化器
    """
    teacher_name = serializers.CharField(source='teacher.real_name', read_only=True, allow_null=True)
    class_count = serializers.SerializerMethodField()
    objective_count = serializers.SerializerMethodField()
    total_weight = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = [
            'id', 'course_code', 'course_name', 'semester', 'teacher',
            'teacher_name', 'description', 'class_count', 'objective_count', 'total_weight'
        ]

    def get_class_count(self, obj):
        """
        获取班级数量
        """
        return obj.classes.count()

    def get_objective_count(self, obj):
        """
        获取课程目标数量
        """
        return obj.objectives.count()

    def get_total_weight(self, obj):
        """
        获取课程目标权重总和
        """
        return obj.objectives.aggregate(
            total_weight=models.Sum('weight')
        )['total_weight'] or 0


class CourseDetailSerializer(serializers.ModelSerializer):
    """
    课程详情序列化器
    """
    teacher_name = serializers.CharField(source='teacher.real_name', read_only=True, allow_null=True)
    classes = ClassSerializer(many=True, read_only=True)
    objectives = CourseObjectiveSerializer(many=True, read_only=True)

    class Meta:
        model = Course
        fields = [
            'id', 'course_code', 'course_name', 'semester', 'teacher',
            'teacher_name', 'description', 'classes', 'objectives'
        ]
