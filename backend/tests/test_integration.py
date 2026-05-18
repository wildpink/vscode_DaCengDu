"""
集成测试 - 端到端业务流程测试
覆盖完整业务流程: 课程创建→目标配置→成绩导入→达成度计算→报表生成
"""
import pytest
import json
import os
import tempfile
import pandas as pd
from io import BytesIO

from apps.courses.models import Course, Class, CourseObjective, AssessmentItem, Student
from apps.scores.models import StudentScore, AchievementResult, ScoreConversionRule, ScoreUploadRecord
from apps.scores.services import ScoreManagementService
from apps.reports.models import ReportRecord, DataSharing
from apps.users.models import User


# ============================================================
# 完整业务流程集成测试
# ============================================================

class TestFullWorkflow:
    """完整业务流程测试"""

    @pytest.fixture(autouse=True)
    def setup_workflow(self, teacher_client, teacher_user, tmp_media_dir):
        self.client = teacher_client
        self.user = teacher_user
        self.tmp_dir = tmp_media_dir

    def test_complete_workflow(self):
        """测试: 创建课程 → 创建目标 → 创建考核项 → 录入成绩 → 计算达成度 → 生成报表"""

        # ---- 步骤1: 创建课程 ----
        resp = self.client.post('/api/courses/courses/', {
            'course_code': 'WF101',
            'course_name': '软件工程',
            'semester': '2024-2025-1',
            'description': '完整流程测试课程'
        })
        assert resp.status_code == 201
        course_id = resp.data['data']['id']

        # ---- 步骤2: 创建班级 ----
        resp = self.client.post('/api/courses/classes/', {
            'class_name': '软工2301班',
            'course': course_id
        })
        assert resp.status_code == 201
        class_id = resp.data['data']['id']

        # ---- 步骤3: 创建课程目标（两个目标，权重30+70=100） ----
        resp = self.client.post('/api/courses/objectives/', {
            'course': course_id,
            'objective_code': 'O1',
            'objective_name': '掌握基本理论',
            'weight': 30
        })
        assert resp.status_code == 201
        obj1_id = resp.data['data']['id']

        resp = self.client.post('/api/courses/objectives/', {
            'course': course_id,
            'objective_code': 'O2',
            'objective_name': '掌握设计方法',
            'weight': 70
        })
        assert resp.status_code == 201
        obj2_id = resp.data['data']['id']

        # ---- 步骤4: 创建考核项 ----
        # O1: 作业(10%) + 测验(20%) = 30%
        resp = self.client.post('/api/courses/assessment-items/', {
            'objective': obj1_id,
            'item_name': '作业',
            'weight': 10,
            'max_score': 100,
            'score_type': 'percentage'
        })
        assert resp.status_code == 201
        item1_id = resp.data['data']['id']

        resp = self.client.post('/api/courses/assessment-items/', {
            'objective': obj1_id,
            'item_name': '测验',
            'weight': 20,
            'max_score': 100,
            'score_type': 'percentage'
        })
        assert resp.status_code == 201
        item2_id = resp.data['data']['id']

        # O2: 实验(30%) + 期末(40%) = 70%
        resp = self.client.post('/api/courses/assessment-items/', {
            'objective': obj2_id,
            'item_name': '实验',
            'weight': 30,
            'max_score': 100,
            'score_type': 'percentage'
        })
        assert resp.status_code == 201
        item3_id = resp.data['data']['id']

        resp = self.client.post('/api/courses/assessment-items/', {
            'objective': obj2_id,
            'item_name': '期末考试',
            'weight': 40,
            'max_score': 100,
            'score_type': 'percentage'
        })
        assert resp.status_code == 201
        item4_id = resp.data['data']['id']

        # ---- 步骤5: 创建学生 ----
        students = []
        for i in range(1, 4):
            resp = self.client.post('/api/courses/students/', {
                'student_no': f'2023{i:03d}',
                'student_name': f'学生{i}',
                'class_obj': class_id
            })
            assert resp.status_code == 201
            students.append(resp.data['data']['id'])

        # ---- 步骤6: 录入成绩 ----
        score_data = [
            # 学生1: 全部90分
            {1: '90', 2: '90', 3: '90', 4: '90'},
            # 学生2: 全部70分
            {1: '70', 2: '70', 3: '70', 4: '70'},
            # 学生3: 全部60分
            {1: '60', 2: '60', 3: '60', 4: '60'},
        ]
        item_map = {1: item1_id, 2: item2_id, 3: item3_id, 4: item4_id}

        for s_idx, student_id in enumerate(students):
            for key, score_val in score_data[s_idx].items():
                raw = float(score_val)
                weight = [10, 20, 30, 40][key - 1]
                actual = round(raw * (weight / 100), 2)
                rate = round(actual / weight, 4)
                resp = self.client.post('/api/scores/scores/', {
                    'student': student_id,
                    'item': item_map[key],
                    'raw_score': score_val,
                    'percentage_score': raw,
                    'actual_score': actual,
                    'score_rate': rate
                })
                assert resp.status_code == 201

        # ---- 步骤7: 计算达成度 ----
        resp = self.client.post('/api/scores/uploads/calculate/', {
            'class_id': class_id
        })
        assert resp.status_code == 200
        assert resp.data['data']['count'] > 0

        # 验证达成度结果已创建
        achievements = AchievementResult.objects.filter(student_id__in=students)
        assert achievements.count() > 0

        # ---- 步骤8: 生成原始成绩报表 ----
        resp = self.client.post('/api/reports/reports/generate/', {
            'class_id': class_id,
            'report_type': 'raw_scores'
        })
        assert resp.status_code == 200
        assert '原始考核成绩表' in resp.data['data']['file_name']

        # ---- 步骤9: 生成达成度报表 ----
        resp = self.client.post('/api/reports/reports/generate/', {
            'class_id': class_id,
            'report_type': 'achievement'
        })
        assert resp.status_code == 200
        assert '达成度' in resp.data['data']['file_name']

        # ---- 步骤10: 生成分析图 ----
        resp = self.client.post('/api/reports/reports/generate/', {
            'class_id': class_id,
            'report_type': 'chart'
        })
        assert resp.status_code == 200

        # ---- 步骤11: 验证班级学生数量 ----
        cls = Class.objects.get(id=class_id)
        cls.student_count = cls.students.count()
        cls.save()
        assert cls.student_count == 3


class TestMultiClassWorkflow:
    """多班级合并分析集成测试"""

    @pytest.fixture(autouse=True)
    def setup(self, teacher_client, teacher_user, tmp_media_dir):
        self.client = teacher_client
        self.user = teacher_user
        self.tmp_dir = tmp_media_dir

    def test_multi_class_merge(self, full_setup, class_data2):
        """测试多班级合并报表"""
        class1 = full_setup['class']
        items = full_setup['items']
        students = full_setup['students']

        # 为班级1添加成绩
        StudentScore.objects.create(
            student=students[0], item=items[0],
            raw_score='85', actual_score=8.5, score_rate=0.85
        )

        # 为班级2创建学生和成绩
        s = Student.objects.create(
            student_no='2023010', student_name='新学生', class_obj=class_data2
        )
        StudentScore.objects.create(
            student=s, item=items[0],
            raw_score='75', actual_score=7.5, score_rate=0.75
        )

        # 生成合并报表
        resp = self.client.post('/api/reports/reports/generate_batch/', {
            'class_ids': [class1.id, class_data2.id],
            'report_type': 'merged_achievement'
        }, format='json')
        assert resp.status_code == 200


class TestDataSharingWorkflow:
    """数据共享流程集成测试"""

    def test_share_and_access(self, teacher_client, teacher_client2,
                               class_data, teacher_user, teacher_user2):
        # 教师A共享给教师B
        resp = teacher_client.post('/api/reports/sharings/', {
            'class_obj': class_data.id,
            'shared_to': teacher_user2.id,
            'note': '请查看'
        })
        assert resp.status_code == 201
        sharing_id = resp.data['data']['id']

        # 教师B查看共享数据
        resp = teacher_client2.get('/api/reports/sharings/my_shared/')
        assert resp.status_code == 200

        # 教师B查看共享班级
        resp = teacher_client2.get('/api/reports/sharings/my_shared_classes/')
        assert resp.status_code == 200

        # 教师A撤销共享
        resp = teacher_client.post(f'/api/reports/sharings/{sharing_id}/revoke/')
        assert resp.status_code == 200


class TestScoreConversionWorkflow:
    """成绩转换流程集成测试"""

    def test_five_level_conversion(self, db, teacher_client, teacher_user, tmp_media_dir):
        """测试五分制成绩转换完整流程"""
        # 创建课程和配置
        resp = teacher_client.post('/api/courses/courses/', {
            'course_code': 'FL101',
            'course_name': '五分制课程',
            'semester': '2024-2025-1'
        })
        course_id = resp.data['data']['id']

        resp = teacher_client.post('/api/courses/classes/', {
            'class_name': '五分制班',
            'course': course_id
        })
        class_id = resp.data['data']['id']

        resp = teacher_client.post('/api/courses/objectives/', {
            'course': course_id,
            'objective_code': 'O1',
            'objective_name': '五分制目标',
            'weight': 100
        })
        obj_id = resp.data['data']['id']

        resp = teacher_client.post('/api/courses/assessment-items/', {
            'objective': obj_id,
            'item_name': '五分制考核',
            'weight': 100,
            'score_type': 'five_level'
        })
        item_id = resp.data['data']['id']

        resp = teacher_client.post('/api/courses/students/', {
            'student_no': '2024001',
            'student_name': '五分制学生',
            'class_obj': class_id
        })
        student_id = resp.data['data']['id']

        # 手动录入五分制成绩（模拟转换后数据）
        resp = teacher_client.post('/api/scores/scores/', {
            'student': student_id,
            'item': item_id,
            'raw_score': '5',
            'percentage_score': 100,
            'actual_score': 100,
            'score_rate': 1.0
        })
        assert resp.status_code == 201

    def test_grade_conversion(self, db, teacher_client, teacher_user):
        """测试等级制成绩转换"""
        from apps.utils.helpers import convert_score_to_percentage

        assert convert_score_to_percentage('优', 'grade') == 95
        assert convert_score_to_percentage('良', 'grade') == 85
        assert convert_score_to_percentage('中', 'grade') == 75
        assert convert_score_to_percentage('合格', 'grade') == 60
        assert convert_score_to_percentage('不合格', 'grade') == 40

    def test_custom_conversion_rule(self, db, teacher_client):
        """测试自定义转换规则"""
        # 创建自定义规则
        resp = teacher_client.post('/api/scores/conversion-rules/', {
            'rule_name': '自定义五分制',
            'rule_type': 'five_level',
            'conversion_json': json.dumps({
                '5': 100, '4': 90, '3': 80, '2': 70, '1': 50
            })
        })
        assert resp.status_code == 201

        # 验证默认规则已更新
        resp = teacher_client.get('/api/scores/conversion-rules/default_rules/')
        assert resp.status_code == 200
        assert resp.data['data']['five_level']['4'] == 90


class TestPermissionIntegration:
    """权限集成测试"""

    def test_teacher_cannot_access_other_teacher_data(
        self, teacher_client, teacher_client2, teacher_user, teacher_user2, db
    ):
        """教师A不能访问教师B的课程"""
        # 教师A创建课程
        resp = teacher_client.post('/api/courses/courses/', {
            'course_code': 'PERM01',
            'course_name': 'A的课程'
        })
        course_id = resp.data['data']['id']

        # 教师B不应看到该课程
        resp = teacher_client2.get('/api/courses/courses/')
        codes = [c['course_code'] for c in resp.data['results']]
        assert 'PERM01' not in codes

    def test_admin_access_all(self, admin_client, teacher_user):
        """管理员可以访问所有数据"""
        # 教师创建课程
        Course.objects.create(
            course_code='ADM01', course_name='教师课程', teacher=teacher_user
        )
        # 管理员能看到
        resp = admin_client.get('/api/courses/courses/')
        assert resp.status_code == 200

    def test_unauthenticated_denied(self, api_client):
        """未认证用户访问被拒"""
        resp = api_client.get('/api/courses/courses/')
        assert resp.status_code == 401

        resp = api_client.get('/api/scores/scores/')
        assert resp.status_code == 401

        resp = api_client.get('/api/reports/reports/')
        assert resp.status_code == 401


class TestAchievementCalculationIntegration:
    """达成度计算集成测试"""

    def test_calculation_formula_verification(self, full_setup):
        """验证达成度计算公式（需求 2.5）"""
        items = full_setup['items']
        objectives = full_setup['objectives']
        students = full_setup['students']
        class_obj = full_setup['class']

        # 学生1: 作业=90, 测验=80
        # 作业实际分值 = 90 * (10/100) = 9
        # 测验实际分值 = 80 * (20/100) = 16
        # O1实际分值 = 9 + 16 = 25
        # O1达成度 = 25 / 30 = 0.8333
        StudentScore.objects.create(
            student=students[0], item=items[0],
            raw_score='90', percentage_score=90, actual_score=9.0, score_rate=0.9
        )
        StudentScore.objects.create(
            student=students[0], item=items[1],
            raw_score='80', percentage_score=80, actual_score=16.0, score_rate=0.8
        )

        results = ScoreManagementService.calculate_achievement(class_obj.id)
        o1_result = [r for r in results if r['objective'] == objectives[0].id]
        assert len(o1_result) == 1
        assert abs(o1_result[0]['actual_score'] - 25.0) < 0.01

    def test_weight_validation_in_workflow(self, teacher_client, teacher_user):
        """测试权重校验流程"""
        resp = teacher_client.post('/api/courses/courses/', {
            'course_code': 'WV01',
            'course_name': '权重校验课程'
        })
        course_id = resp.data['data']['id']

        # 创建两个目标，总权重200%（无效）
        teacher_client.post('/api/courses/objectives/', {
            'course': course_id,
            'objective_code': 'O1',
            'objective_name': '目标1',
            'weight': 100
        })
        teacher_client.post('/api/courses/objectives/', {
            'course': course_id,
            'objective_code': 'O2',
            'objective_name': '目标2',
            'weight': 100
        })

        # 验证权重无效
        resp = teacher_client.post('/api/courses/objectives/validate_weights/', {
            'course_id': course_id,
            'objectives': [{'weight': 100}, {'weight': 100}]
        }, format='json')
        assert resp.status_code == 400

    def test_course_total_achievement(self, full_setup):
        """测试课程总达成度计算（需求 2.5.4）"""
        items = full_setup['items']
        students = full_setup['students']
        class_obj = full_setup['class']

        # 所有考核项成绩=80
        for item in items:
            StudentScore.objects.create(
                student=students[0], item=item,
                raw_score='80', percentage_score=80,
                actual_score=round(80 * (float(item.weight) / 100), 2),
                score_rate=round(80 / 100, 4)
            )

        results = ScoreManagementService.calculate_achievement(class_obj.id)
        assert len(results) > 0

        # 课程总达成度 = 所有实际分值之和 / 100
        total_actual = sum(r['actual_score'] for r in results if r['student'] == students[0].id)
        total_achievement = total_actual / 100
        # 权重分别为10和20(共30)的项目成绩=80: actual=8+16=24, 24/100=0.24
        assert abs(total_achievement - 0.24) < 0.01


class TestEdgeCases:
    """边界条件测试"""

    def test_empty_class_calculation(self, class_data):
        """空班级计算达成度"""
        from apps.scores.services import ScoreManagementService
        results = ScoreManagementService.calculate_achievement(class_data.id)
        assert results == []

    def test_student_without_scores(self, full_setup):
        """学生没有成绩时的计算"""
        results = ScoreManagementService.calculate_achievement(full_setup['class'].id)
        # 有学生但没有成绩
        assert isinstance(results, list)

    def test_course_code_empty(self, teacher_client):
        """课程代码为空"""
        resp = teacher_client.post('/api/courses/courses/', {
            'course_code': '',
            'course_name': '空代码课程'
        })
        assert resp.status_code == 400

    def test_score_boundary_100(self, teacher_client, student_data, assessment_item_data):
        """成绩边界值100"""
        resp = teacher_client.post('/api/scores/scores/', {
            'student': student_data.id,
            'item': assessment_item_data.id,
            'raw_score': '100',
            'percentage_score': 100,
            'actual_score': 10.0,
            'score_rate': 1.0
        })
        assert resp.status_code == 201

    def test_score_boundary_0(self, teacher_client, student_data):
        """成绩边界值0"""
        from apps.courses.models import AssessmentItem, CourseObjective
        obj = CourseObjective.objects.create(
            course=student_data.class_obj.course,
            objective_code='O_B0', objective_name='边界0测试', weight=10
        )
        item = AssessmentItem.objects.create(
            objective=obj, item_name='边界项', weight=10, score_type='percentage'
        )
        resp = teacher_client.post('/api/scores/scores/', {
            'student': student_data.id,
            'item': item.id,
            'raw_score': '0',
            'percentage_score': 0,
            'actual_score': 0,
            'score_rate': 0
        })
        assert resp.status_code == 201

    def test_weight_sum_exactly_100(self, teacher_client, course_with_teacher):
        """权重之和恰好等于100"""
        resp = teacher_client.post('/api/courses/objectives/validate_weights/', {
            'course_id': course_with_teacher.id,
            'objectives': [
                {'weight': 33.33},
                {'weight': 33.33},
                {'weight': 33.34}
            ]
        }, format='json')
        assert resp.status_code == 200
