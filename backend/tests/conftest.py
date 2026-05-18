"""
测试配置和公共 fixtures
"""
import os
import sys
import tempfile
import pytest
from pathlib import Path

# 将项目根目录加入 Python 路径
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'course_achievement.test_settings')

import django
django.setup()

from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()


@pytest.fixture
def api_client():
    """未认证的 API 客户端"""
    return APIClient()


@pytest.fixture
def admin_user(db):
    """创建管理员用户"""
    user = User.objects.create_user(
        username='admin',
        password='admin123456',
        real_name='管理员',
        role='admin',
        is_staff=True,
        is_superuser=True
    )
    return user


@pytest.fixture
def teacher_user(db):
    """创建教师用户"""
    user = User.objects.create_user(
        username='teacher1',
        password='teacher123456',
        real_name='张老师',
        role='teacher'
    )
    return user


@pytest.fixture
def teacher_user2(db):
    """创建第二个教师用户"""
    user = User.objects.create_user(
        username='teacher2',
        password='teacher123456',
        real_name='李老师',
        role='teacher'
    )
    return user


@pytest.fixture
def admin_client(api_client, admin_user):
    """已认证的管理员客户端"""
    refresh = RefreshToken.for_user(admin_user)
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {str(refresh.access_token)}')
    return api_client


@pytest.fixture
def teacher_client(api_client, teacher_user):
    """已认证的教师客户端"""
    refresh = RefreshToken.for_user(teacher_user)
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {str(refresh.access_token)}')
    return api_client


@pytest.fixture
def teacher_client2(teacher_user2):
    """已认证的第二个教师客户端"""
    client = APIClient()
    refresh = RefreshToken.for_user(teacher_user2)
    client.credentials(HTTP_AUTHORIZATION=f'Bearer {str(refresh.access_token)}')
    return client


@pytest.fixture
def course_data(admin_user):
    """课程基础数据"""
    from apps.courses.models import Course
    course = Course.objects.create(
        course_code='CS101',
        course_name='软件工程',
        semester='2024-2025-1',
        teacher=admin_user,
        description='软件工程导论课程'
    )
    return course


@pytest.fixture
def course_with_teacher(teacher_user):
    """教师拥有的课程"""
    from apps.courses.models import Course
    course = Course.objects.create(
        course_code='CS201',
        course_name='数据结构',
        semester='2024-2025-1',
        teacher=teacher_user,
        description='数据结构与算法'
    )
    return course


@pytest.fixture
def class_data(course_with_teacher):
    """班级数据"""
    from apps.courses.models import Class
    cls = Class.objects.create(
        class_name='计算机2301班',
        course=course_with_teacher
    )
    return cls


@pytest.fixture
def class_data2(course_with_teacher):
    """第二个班级数据"""
    from apps.courses.models import Class
    cls = Class.objects.create(
        class_name='计算机2302班',
        course=course_with_teacher
    )
    return cls


@pytest.fixture
def objective_data(course_with_teacher):
    """课程目标数据"""
    from apps.courses.models import CourseObjective
    obj = CourseObjective.objects.create(
        course=course_with_teacher,
        objective_code='O1',
        objective_name='掌握软件工程基本理论',
        weight=30.00
    )
    return obj


@pytest.fixture
def objective_data2(course_with_teacher):
    """第二个课程目标"""
    from apps.courses.models import CourseObjective
    obj = CourseObjective.objects.create(
        course=course_with_teacher,
        objective_code='O2',
        objective_name='掌握软件设计方法',
        weight=70.00
    )
    return obj


@pytest.fixture
def assessment_item_data(objective_data):
    """考核项数据"""
    from apps.courses.models import AssessmentItem
    item = AssessmentItem.objects.create(
        objective=objective_data,
        item_name='作业',
        weight=10.00,
        max_score=100,
        score_type='percentage'
    )
    return item


@pytest.fixture
def assessment_item_data2(objective_data):
    """第二个考核项"""
    from apps.courses.models import AssessmentItem
    item = AssessmentItem.objects.create(
        objective=objective_data,
        item_name='测验',
        weight=20.00,
        max_score=100,
        score_type='percentage'
    )
    return item


@pytest.fixture
def student_data(class_data):
    """学生数据"""
    from apps.courses.models import Student
    student = Student.objects.create(
        student_no='2023001',
        student_name='张三',
        class_obj=class_data,
        gender='男'
    )
    return student


@pytest.fixture
def student_data2(class_data):
    """第二个学生"""
    from apps.courses.models import Student
    student = Student.objects.create(
        student_no='2023002',
        student_name='李四',
        class_obj=class_data,
        gender='女'
    )
    return student


@pytest.fixture
def full_setup(course_with_teacher, class_data, objective_data, objective_data2,
               assessment_item_data, assessment_item_data2, student_data, student_data2):
    """完整的数据搭建 fixture"""
    return {
        'course': course_with_teacher,
        'class': class_data,
        'objectives': [objective_data, objective_data2],
        'items': [assessment_item_data, assessment_item_data2],
        'students': [student_data, student_data2]
    }


@pytest.fixture
def tmp_media_dir(settings):
    """临时媒体目录"""
    with tempfile.TemporaryDirectory() as tmpdir:
        settings.MEDIA_ROOT = tmpdir
        yield tmpdir
