"""
成绩管理模块单元测试
覆盖: models, views, serializers, services
"""
import pytest
import json
import tempfile
import os
from unittest.mock import patch, MagicMock
from decimal import Decimal

from apps.scores.models import StudentScore, AchievementResult, ScoreConversionRule, ScoreUploadRecord
from apps.scores.services import ScoreManagementService
from apps.utils.exceptions import ValidationError


# ============================================================
# Model 测试
# ============================================================

class TestStudentScoreModel:
    """StudentScore 模型测试"""

    def test_create_score(self, student_data, assessment_item_data):
        score = StudentScore.objects.create(
            student=student_data,
            item=assessment_item_data,
            raw_score='90',
            percentage_score=90.00,
            actual_score=9.00,
            score_rate=0.9000
        )
        assert score.raw_score == '90'
        assert float(score.actual_score) == 9.00
        assert str(score) == '张三 - 作业: 90'

    def test_unique_student_item(self, student_data, assessment_item_data):
        StudentScore.objects.create(
            student=student_data, item=assessment_item_data,
            raw_score='80', actual_score=8.0
        )
        with pytest.raises(Exception):
            StudentScore.objects.create(
                student=student_data, item=assessment_item_data,
                raw_score='85', actual_score=8.5
            )

    def test_abnormal_flag(self, student_data, assessment_item_data):
        score = StudentScore.objects.create(
            student=student_data, item=assessment_item_data,
            raw_score='150',
            is_abnormal=True,
            abnormal_reason='成绩超出满分'
        )
        assert score.is_abnormal is True
        assert score.abnormal_reason == '成绩超出满分'

    def test_default_not_abnormal(self, student_data, assessment_item_data):
        score = StudentScore.objects.create(
            student=student_data, item=assessment_item_data, raw_score='80'
        )
        assert score.is_abnormal is False


class TestAchievementResultModel:
    """AchievementResult 模型测试"""

    def test_create_result(self, student_data, objective_data):
        result = AchievementResult.objects.create(
            student=student_data,
            objective=objective_data,
            actual_score=25.50,
            achievement_rate=0.8500
        )
        assert float(result.actual_score) == 25.50
        assert float(result.achievement_rate) == 0.8500

    def test_unique_student_objective(self, student_data, objective_data):
        AchievementResult.objects.create(
            student=student_data, objective=objective_data,
            actual_score=20, achievement_rate=0.6667
        )
        with pytest.raises(Exception):
            AchievementResult.objects.create(
                student=student_data, objective=objective_data,
                actual_score=25, achievement_rate=0.8333
            )


class TestScoreConversionRuleModel:
    """ScoreConversionRule 模型测试"""

    def test_create_rule(self, db):
        rule = ScoreConversionRule.objects.create(
            rule_name='自定义五分制',
            rule_type='five_level',
            conversion_json=json.dumps({'5': 100, '4': 80, '3': 70, '2': 60, '1': 40})
        )
        assert rule.rule_type == 'five_level'
        data = json.loads(rule.conversion_json)
        assert data['4'] == 80

    def test_unique_name_type(self, db):
        ScoreConversionRule.objects.create(
            rule_name='规则1', rule_type='five_level',
            conversion_json='{}'
        )
        with pytest.raises(Exception):
            ScoreConversionRule.objects.create(
                rule_name='规则1', rule_type='five_level',
                conversion_json='{}'
            )


class TestScoreUploadRecordModel:
    """ScoreUploadRecord 模型测试"""

    def test_create_record(self, class_data, teacher_user):
        record = ScoreUploadRecord.objects.create(
            class_obj=class_data,
            uploader=teacher_user,
            original_filename='test.xlsx',
            file_path='/tmp/test.xlsx',
            file_size=1024,
            status='completed'
        )
        assert record.original_filename == 'test.xlsx'
        assert str(record) == '计算机2301班 - test.xlsx'

    def test_default_status(self, class_data, teacher_user):
        record = ScoreUploadRecord.objects.create(
            class_obj=class_data,
            uploader=teacher_user,
            original_filename='test2.xlsx',
            file_path='/tmp/test2.xlsx'
        )
        assert record.status == 'pending'


# ============================================================
# Service 测试
# ============================================================

class TestScoreManagementService:
    """ScoreManagementService 测试"""

    def test_preview_excel(self, tmp_media_dir):
        import pandas as pd
        path = os.path.join(tmp_media_dir, 'preview_test.xlsx')
        df = pd.DataFrame({
            '学号': ['001', '002', '003'],
            '姓名': ['A', 'B', 'C'],
            '成绩': [90, 80, 70]
        })
        df.to_excel(path, index=False)

        result = ScoreManagementService.preview_excel(path)
        assert result['headers'] == ['学号', '姓名', '成绩']
        assert result['total_rows'] == 3
        assert len(result['rows']) == 3

    def test_preview_excel_more_than_10_rows(self, tmp_media_dir):
        import pandas as pd
        path = os.path.join(tmp_media_dir, 'preview_large.xlsx')
        df = pd.DataFrame({
            '学号': [str(i) for i in range(20)],
            '姓名': [f'学生{i}' for i in range(20)]
        })
        df.to_excel(path, index=False)

        result = ScoreManagementService.preview_excel(path)
        assert result['total_rows'] == 20
        assert len(result['rows']) == 10

    def test_calculate_achievement(self, full_setup):
        items = full_setup['items']
        students = full_setup['students']
        class_obj = full_setup['class']

        # 为学生1创建成绩: 作业=90, 测验=80
        StudentScore.objects.create(
            student=students[0], item=items[0],
            raw_score='90', percentage_score=90, actual_score=9.0, score_rate=0.9
        )
        StudentScore.objects.create(
            student=students[0], item=items[1],
            raw_score='80', percentage_score=80, actual_score=16.0, score_rate=0.8
        )

        results = ScoreManagementService.calculate_achievement(class_obj.id)
        assert len(results) > 0
        student1_result = [r for r in results if r['student'] == students[0].id]
        assert len(student1_result) >= 1

    def test_calculate_achievement_nonexistent_class(self, db):
        with pytest.raises(ValidationError, match='班级不存在'):
            ScoreManagementService.calculate_achievement(99999)

    def test_calculate_achievement_empty_class(self, class_data):
        results = ScoreManagementService.calculate_achievement(class_data.id)
        assert results == []

    def test_calculate_batch(self, full_setup):
        items = full_setup['items']
        students = full_setup['students']

        StudentScore.objects.create(
            student=students[0], item=items[0],
            raw_score='85', actual_score=8.5, score_rate=0.85
        )

        results = ScoreManagementService.calculate_batch([full_setup['class'].id])
        assert len(results) > 0

    def test_calculate_batch_with_invalid_id(self, db):
        results = ScoreManagementService.calculate_batch([99999])
        assert any('error' in r for r in results)

    def test_get_default_conversion_rules(self, db):
        rules = ScoreManagementService._get_default_conversion_rules()
        assert 'five_level' in rules
        assert 'grade' in rules
        assert rules['five_level']['5'] == 100
        assert rules['grade']['优'] == 95

    def test_get_custom_conversion_rules(self, db):
        ScoreConversionRule.objects.create(
            rule_name='自定义', rule_type='five_level',
            conversion_json=json.dumps({'5': 100, '4': 90, '3': 80, '2': 70, '1': 50})
        )
        rules = ScoreManagementService._get_default_conversion_rules()
        assert rules['five_level']['4'] == 90


# ============================================================
# View 测试
# ============================================================

class TestStudentScoreViewSet:
    """StudentScoreViewSet 测试"""

    def test_create_score(self, teacher_client, student_data, assessment_item_data):
        response = teacher_client.post('/api/scores/scores/', {
            'student': student_data.id,
            'item': assessment_item_data.id,
            'raw_score': '85',
            'percentage_score': 85,
            'actual_score': 8.5,
            'score_rate': 0.85
        })
        assert response.status_code == 201

    def test_list_scores(self, teacher_client, student_data, assessment_item_data):
        StudentScore.objects.create(
            student=student_data, item=assessment_item_data,
            raw_score='90', actual_score=9.0
        )
        response = teacher_client.get('/api/scores/scores/')
        assert response.status_code == 200

    def test_scores_by_class(self, teacher_client, student_data, assessment_item_data, class_data):
        StudentScore.objects.create(
            student=student_data, item=assessment_item_data,
            raw_score='90', actual_score=9.0
        )
        response = teacher_client.get(f'/api/scores/scores/by_class/?class_id={class_data.id}')
        assert response.status_code == 200

    def test_scores_by_class_missing_param(self, teacher_client):
        response = teacher_client.get('/api/scores/scores/by_class/')
        assert response.status_code == 400

    def test_update_score(self, teacher_client, student_data, assessment_item_data):
        score = StudentScore.objects.create(
            student=student_data, item=assessment_item_data,
            raw_score='80', actual_score=8.0
        )
        response = teacher_client.patch(f'/api/scores/scores/{score.id}/', {
            'raw_score': '95'
        })
        assert response.status_code == 200

    def test_delete_score(self, teacher_client, student_data, assessment_item_data):
        score = StudentScore.objects.create(
            student=student_data, item=assessment_item_data,
            raw_score='80', actual_score=8.0
        )
        response = teacher_client.delete(f'/api/scores/scores/{score.id}/')
        assert response.status_code == 200


class TestAchievementResultViewSet:
    """AchievementResultViewSet 测试"""

    def test_list_results(self, teacher_client, student_data, objective_data):
        AchievementResult.objects.create(
            student=student_data, objective=objective_data,
            actual_score=25, achievement_rate=0.8333
        )
        response = teacher_client.get('/api/scores/achievements/')
        assert response.status_code == 200

    def test_results_by_class(self, teacher_client, student_data, objective_data, class_data):
        AchievementResult.objects.create(
            student=student_data, objective=objective_data,
            actual_score=25, achievement_rate=0.8333
        )
        response = teacher_client.get(f'/api/scores/achievements/by_class/?class_id={class_data.id}')
        assert response.status_code == 200

    def test_results_by_class_missing_param(self, teacher_client):
        response = teacher_client.get('/api/scores/achievements/by_class/')
        assert response.status_code == 400

    def test_statistics(self, teacher_client, student_data, objective_data, class_data):
        AchievementResult.objects.create(
            student=student_data, objective=objective_data,
            actual_score=25, achievement_rate=0.8333
        )
        response = teacher_client.get(f'/api/scores/achievements/statistics/?class_id={class_data.id}')
        assert response.status_code == 200
        assert 'objective_stats' in response.data['data']
        assert 'total_avg' in response.data['data']


class TestScoreConversionRuleViewSet:
    """ScoreConversionRuleViewSet 测试"""

    def test_create_rule(self, teacher_client):
        response = teacher_client.post('/api/scores/conversion-rules/', {
            'rule_name': '自定义规则',
            'rule_type': 'five_level',
            'conversion_json': json.dumps({'5': 100, '4': 80, '3': 70, '2': 60, '1': 40})
        })
        assert response.status_code == 201

    def test_list_rules(self, teacher_client):
        response = teacher_client.get('/api/scores/conversion-rules/')
        assert response.status_code == 200

    def test_default_rules(self, teacher_client):
        response = teacher_client.get('/api/scores/conversion-rules/default_rules/')
        assert response.status_code == 200
        assert 'five_level' in response.data['data']


class TestScoreUploadViewSet:
    """ScoreUploadViewSet 测试"""

    def test_upload_no_file(self, teacher_client, class_data):
        response = teacher_client.post('/api/scores/uploads/upload/', {
            'class_id': class_data.id
        })
        assert response.status_code == 400

    def test_upload_no_class_id(self, teacher_client):
        response = teacher_client.post('/api/scores/uploads/upload/', {})
        assert response.status_code == 400

    def test_calculate_no_class_id(self, teacher_client):
        response = teacher_client.post('/api/scores/uploads/calculate/', {})
        assert response.status_code == 400

    def test_calculate_batch_empty_ids(self, teacher_client):
        response = teacher_client.post('/api/scores/uploads/calculate_batch/', {
            'class_ids': []
        })
        assert response.status_code == 400

    def test_calculate_batch_not_list(self, teacher_client):
        response = teacher_client.post('/api/scores/uploads/calculate_batch/', {
            'class_ids': 'not_a_list'
        })
        assert response.status_code == 400

    def test_calculate_success(self, teacher_client, full_setup):
        items = full_setup['items']
        students = full_setup['students']
        StudentScore.objects.create(
            student=students[0], item=items[0],
            raw_score='90', actual_score=9.0, score_rate=0.9
        )
        response = teacher_client.post('/api/scores/uploads/calculate/', {
            'class_id': full_setup['class'].id
        })
        assert response.status_code == 200
        assert response.data['data']['count'] > 0
