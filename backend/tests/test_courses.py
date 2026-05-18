"""
课程管理模块单元测试
覆盖: models, views, serializers
"""
import pytest
from rest_framework import status

from apps.courses.models import Course, Class, CourseObjective, AssessmentItem, Student


# ============================================================
# Model 测试
# ============================================================

class TestCourseModel:
    """Course 模型测试"""

    def test_create_course(self, db, admin_user):
        course = Course.objects.create(
            course_code='CS301',
            course_name='操作系统',
            semester='2024-2025-2',
            teacher=admin_user
        )
        assert course.course_code == 'CS301'
        assert course.course_name == '操作系统'
        assert str(course) == '操作系统 (CS301)'

    def test_course_code_unique(self, db, admin_user):
        Course.objects.create(course_code='UNIQ1', course_name='课程A', teacher=admin_user)
        with pytest.raises(Exception):
            Course.objects.create(course_code='UNIQ1', course_name='课程B', teacher=admin_user)

    def test_course_without_teacher(self, db):
        course = Course.objects.create(course_code='NO01', course_name='无教师课程')
        assert course.teacher is None

    def test_course_ordering(self, db, admin_user):
        Course.objects.create(course_code='B01', course_name='B课程', semester='2025-1', teacher=admin_user)
        Course.objects.create(course_code='A01', course_name='A课程', semester='2025-1', teacher=admin_user)
        courses = list(Course.objects.all())
        assert courses[0].course_code == 'A01'

    def test_course_blank_description(self, db, admin_user):
        course = Course.objects.create(course_code='D01', course_name='测试', teacher=admin_user)
        assert course.description in ('', None)


class TestClassModel:
    """Class 模型测试"""

    def test_create_class(self, course_with_teacher):
        cls = Class.objects.create(class_name='测试班', course=course_with_teacher)
        assert cls.class_name == '测试班'
        assert cls.student_count == 0
        assert str(cls) == f'测试班 ({course_with_teacher.course_name})'

    def test_unique_class_per_course(self, course_with_teacher):
        Class.objects.create(class_name='重复班', course=course_with_teacher)
        with pytest.raises(Exception):
            Class.objects.create(class_name='重复班', course=course_with_teacher)

    def test_same_name_different_course(self, db, teacher_user):
        c1 = Course.objects.create(course_code='X01', course_name='X课程', teacher=teacher_user)
        c2 = Course.objects.create(course_code='Y01', course_name='Y课程', teacher=teacher_user)
        Class.objects.create(class_name='同名班', course=c1)
        cls2 = Class.objects.create(class_name='同名班', course=c2)
        assert cls2.id is not None


class TestCourseObjectiveModel:
    """CourseObjective 模型测试"""

    def test_create_objective(self, course_with_teacher):
        obj = CourseObjective.objects.create(
            course=course_with_teacher,
            objective_code='O1',
            objective_name='目标1',
            weight=50.00
        )
        assert obj.weight == 50.00
        assert str(obj) == f'{course_with_teacher.course_code} - 目标1'

    def test_unique_objective_code_per_course(self, course_with_teacher):
        CourseObjective.objects.create(
            course=course_with_teacher, objective_code='O1',
            objective_name='目标1', weight=50
        )
        with pytest.raises(Exception):
            CourseObjective.objects.create(
                course=course_with_teacher, objective_code='O1',
                objective_name='目标1重复', weight=50
            )

    def test_objective_ordering(self, course_with_teacher):
        CourseObjective.objects.create(
            course=course_with_teacher, objective_code='O2',
            objective_name='第二个', weight=30, sort_order=2
        )
        CourseObjective.objects.create(
            course=course_with_teacher, objective_code='O1',
            objective_name='第一个', weight=70, sort_order=1
        )
        objs = list(CourseObjective.objects.all())
        assert objs[0].objective_code == 'O1'


class TestAssessmentItemModel:
    """AssessmentItem 模型测试"""

    def test_create_item(self, objective_data):
        item = AssessmentItem.objects.create(
            objective=objective_data,
            item_name='期末考试',
            weight=40.00,
            max_score=100,
            score_type='percentage'
        )
        assert item.item_name == '期末考试'
        assert item.max_score == 100

    def test_default_score_type(self, objective_data):
        item = AssessmentItem.objects.create(
            objective=objective_data, item_name='默认类型', weight=10
        )
        assert item.score_type == 'percentage'

    def test_five_level_score_type(self, objective_data):
        item = AssessmentItem.objects.create(
            objective=objective_data, item_name='五分制项',
            weight=10, score_type='five_level'
        )
        assert item.score_type == 'five_level'

    def test_grade_score_type(self, objective_data):
        item = AssessmentItem.objects.create(
            objective=objective_data, item_name='等级制项',
            weight=10, score_type='grade'
        )
        assert item.score_type == 'grade'


class TestStudentModel:
    """Student 模型测试"""

    def test_create_student(self, class_data):
        student = Student.objects.create(
            student_no='S001',
            student_name='王五',
            class_obj=class_data,
            gender='男'
        )
        assert student.student_no == 'S001'
        assert str(student) == '王五 (S001)'

    def test_unique_student_no(self, class_data):
        Student.objects.create(student_no='S001', student_name='A', class_obj=class_data)
        with pytest.raises(Exception):
            Student.objects.create(student_no='S001', student_name='B', class_obj=class_data)

    def test_student_ordering(self, class_data):
        Student.objects.create(student_no='S003', student_name='C', class_obj=class_data)
        Student.objects.create(student_no='S001', student_name='A', class_obj=class_data)
        Student.objects.create(student_no='S002', student_name='B', class_obj=class_data)
        students = list(Student.objects.all())
        assert students[0].student_no == 'S001'


# ============================================================
# View 测试 - 课程管理
# ============================================================

class TestCourseViewSet:
    """CourseViewSet 测试"""

    def test_create_course(self, teacher_client, teacher_user):
        response = teacher_client.post('/api/courses/courses/', {
            'course_code': 'CS401',
            'course_name': '计算机网络',
            'semester': '2024-2025-2',
            'description': '计算机网络课程'
        })
        assert response.status_code == 201
        assert response.data['data']['course_code'] == 'CS401'
        assert response.data['data']['teacher'] == teacher_user.id

    def test_list_courses_teacher_own_only(self, teacher_client, course_with_teacher, course_data):
        response = teacher_client.get('/api/courses/courses/')
        assert response.status_code == 200
        course_codes = [c['course_code'] for c in response.data['results']]
        assert 'CS201' in course_codes
        assert 'CS101' not in course_codes

    def test_list_courses_admin_all(self, admin_client, course_with_teacher, course_data):
        response = admin_client.get('/api/courses/courses/')
        assert response.status_code == 200

    def test_retrieve_course_detail(self, teacher_client, course_with_teacher):
        response = teacher_client.get(f'/api/courses/courses/{course_with_teacher.id}/')
        assert response.status_code == 200
        assert 'classes' in response.data
        assert 'objectives' in response.data

    def test_update_course_owner(self, teacher_client, course_with_teacher):
        response = teacher_client.patch(f'/api/courses/courses/{course_with_teacher.id}/', {
            'course_name': '更新课程名'
        })
        assert response.status_code == 200
        course_with_teacher.refresh_from_db()
        assert course_with_teacher.course_name == '更新课程名'

    def test_update_course_non_owner_denied(self, teacher_client2, course_with_teacher):
        response = teacher_client2.patch(f'/api/courses/courses/{course_with_teacher.id}/', {
            'course_name': '非法修改'
        })
        assert response.status_code == 404

    def test_delete_course_with_class_denied(self, teacher_client, course_with_teacher, class_data):
        response = teacher_client.delete(f'/api/courses/courses/{course_with_teacher.id}/')
        assert response.status_code == 400
        assert '班级' in response.data['message']

    def test_delete_course_without_class(self, db, teacher_user, teacher_client):
        course = Course.objects.create(
            course_code='DEL01', course_name='待删除', teacher=teacher_user
        )
        response = teacher_client.delete(f'/api/courses/courses/{course.id}/')
        assert response.status_code == 200
        assert not Course.objects.filter(id=course.id).exists()

    def test_create_course_duplicate_code(self, teacher_client, course_with_teacher):
        response = teacher_client.post('/api/courses/courses/', {
            'course_code': 'CS201',
            'course_name': '重复课程',
            'semester': '2024-2025-1'
        })
        assert response.status_code == 400


class TestClassViewSet:
    """ClassViewSet 测试"""

    def test_create_class(self, teacher_client, course_with_teacher):
        response = teacher_client.post('/api/courses/classes/', {
            'class_name': '新班级',
            'course': course_with_teacher.id
        })
        assert response.status_code == 201

    def test_create_class_non_owner_denied(self, teacher_client2, course_with_teacher):
        response = teacher_client2.post('/api/courses/classes/', {
            'class_name': '非法班级',
            'course': course_with_teacher.id
        })
        assert response.status_code == 403

    def test_retrieve_class_detail(self, teacher_client, class_data):
        response = teacher_client.get(f'/api/courses/classes/{class_data.id}/')
        assert response.status_code == 200

    def test_update_class(self, teacher_client, class_data):
        response = teacher_client.patch(f'/api/courses/classes/{class_data.id}/', {
            'class_name': '更新班级名'
        })
        assert response.status_code == 200

    def test_delete_class_with_students_denied(self, teacher_client, class_data, student_data):
        response = teacher_client.delete(f'/api/courses/classes/{class_data.id}/')
        assert response.status_code == 400
        assert '学生' in response.data['message']

    def test_delete_empty_class(self, db, teacher_client, teacher_user):
        course = Course.objects.create(course_code='DEL02', course_name='删除测试', teacher=teacher_user)
        cls = Class.objects.create(class_name='空班', course=course)
        response = teacher_client.delete(f'/api/courses/classes/{cls.id}/')
        assert response.status_code == 200


class TestCourseObjectiveViewSet:
    """CourseObjectiveViewSet 测试"""

    def test_create_objective(self, teacher_client, course_with_teacher):
        response = teacher_client.post('/api/courses/objectives/', {
            'course': course_with_teacher.id,
            'objective_code': 'O3',
            'objective_name': '新目标',
            'weight': 25
        })
        assert response.status_code == 201

    def test_list_objectives_by_course(self, teacher_client, objective_data, course_with_teacher):
        response = teacher_client.get(f'/api/courses/objectives/?course_id={course_with_teacher.id}')
        assert response.status_code == 200

    def test_create_objective_non_owner_denied(self, teacher_client2, course_with_teacher):
        response = teacher_client2.post('/api/courses/objectives/', {
            'course': course_with_teacher.id,
            'objective_code': 'O4',
            'objective_name': '非法目标',
            'weight': 10
        })
        assert response.status_code == 403

    def test_update_objective(self, teacher_client, objective_data):
        response = teacher_client.patch(f'/api/courses/objectives/{objective_data.id}/', {
            'weight': 40
        })
        assert response.status_code == 200

    def test_delete_objective_with_items_denied(self, teacher_client, assessment_item_data, objective_data):
        response = teacher_client.delete(f'/api/courses/objectives/{objective_data.id}/')
        assert response.status_code == 400
        assert '考核项' in response.data['message']

    def test_delete_objective_without_items(self, db, teacher_client, course_with_teacher):
        obj = CourseObjective.objects.create(
            course=course_with_teacher, objective_code='O9',
            objective_name='空目标', weight=10
        )
        response = teacher_client.delete(f'/api/courses/objectives/{obj.id}/')
        assert response.status_code == 200

    def test_validate_weights_valid(self, teacher_client, course_with_teacher):
        response = teacher_client.post('/api/courses/objectives/validate_weights/', {
            'course_id': course_with_teacher.id,
            'objectives': [{'weight': 30}, {'weight': 70}]
        }, format='json')
        assert response.status_code == 200
        assert response.data['data']['valid'] is True

    def test_validate_weights_invalid(self, teacher_client, course_with_teacher):
        response = teacher_client.post('/api/courses/objectives/validate_weights/', {
            'course_id': course_with_teacher.id,
            'objectives': [{'weight': 30}, {'weight': 80}]
        }, format='json')
        assert response.status_code == 400

    def test_validate_weights_nonexistent_course(self, teacher_client):
        response = teacher_client.post('/api/courses/objectives/validate_weights/', {
            'course_id': 99999,
            'objectives': [{'weight': 100}]
        }, format='json')
        assert response.status_code == 404


class TestAssessmentItemViewSet:
    """AssessmentItemViewSet 测试"""

    def test_create_item(self, teacher_client, objective_data):
        response = teacher_client.post('/api/courses/assessment-items/', {
            'objective': objective_data.id,
            'item_name': '新考核项',
            'weight': 5,
            'max_score': 100,
            'score_type': 'percentage'
        })
        assert response.status_code == 201

    def test_list_items_by_objective(self, teacher_client, assessment_item_data, objective_data):
        response = teacher_client.get(f'/api/courses/assessment-items/?objective_id={objective_data.id}')
        assert response.status_code == 200

    def test_update_item(self, teacher_client, assessment_item_data):
        response = teacher_client.patch(f'/api/courses/assessment-items/{assessment_item_data.id}/', {
            'weight': 15
        })
        assert response.status_code == 200

    def test_delete_item(self, teacher_client, assessment_item_data):
        response = teacher_client.delete(f'/api/courses/assessment-items/{assessment_item_data.id}/')
        assert response.status_code == 200
        assert not AssessmentItem.objects.filter(id=assessment_item_data.id).exists()

    def test_create_item_non_owner_denied(self, teacher_client2, objective_data):
        response = teacher_client2.post('/api/courses/assessment-items/', {
            'objective': objective_data.id,
            'item_name': '非法考核项',
            'weight': 5
        })
        assert response.status_code == 403


class TestStudentViewSet:
    """StudentViewSet 测试"""

    def test_create_student(self, teacher_client, class_data):
        response = teacher_client.post('/api/courses/students/', {
            'student_no': '2023099',
            'student_name': '新学生',
            'class_obj': class_data.id
        })
        assert response.status_code == 201

    def test_list_students_by_class(self, teacher_client, student_data, class_data):
        response = teacher_client.get(f'/api/courses/students/?class_id={class_data.id}')
        assert response.status_code == 200

    def test_update_student(self, teacher_client, student_data):
        response = teacher_client.patch(f'/api/courses/students/{student_data.id}/', {
            'student_name': '修改姓名'
        })
        assert response.status_code == 200

    def test_delete_student(self, teacher_client, student_data):
        response = teacher_client.delete(f'/api/courses/students/{student_data.id}/')
        assert response.status_code == 200
        assert not Student.objects.filter(id=student_data.id).exists()

    def test_create_student_non_owner_denied(self, teacher_client2, class_data):
        response = teacher_client2.post('/api/courses/students/', {
            'student_no': '2023098',
            'student_name': '非法学生',
            'class_obj': class_data.id
        })
        assert response.status_code == 403
