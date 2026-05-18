"""
报表生成模块单元测试
覆盖: models, views, services
"""
import pytest
import json
import os
from unittest.mock import patch

from apps.reports.models import ReportRecord, DataSharing
from apps.reports.services import ReportGenerationService
from apps.utils.exceptions import ValidationError
from apps.scores.models import StudentScore, AchievementResult


# ============================================================
# Model 测试
# ============================================================

class TestReportRecordModel:
    """ReportRecord 模型测试"""

    def test_create_record(self, class_data, teacher_user):
        record = ReportRecord.objects.create(
            class_obj=class_data,
            report_type='raw_scores',
            file_name='测试报表.xlsx',
            file_path='/tmp/test.xlsx',
            file_size=1024,
            creator=teacher_user
        )
        assert record.report_type == 'raw_scores'
        assert str(record) == '测试报表.xlsx (原始考核成绩表)'

    def test_report_type_choices(self, class_data, teacher_user):
        for rtype in ['raw_scores', 'achievement', 'chart', 'merged_achievement']:
            record = ReportRecord.objects.create(
                class_obj=class_data,
                report_type=rtype,
                file_name=f'{rtype}.xlsx',
                file_path=f'/tmp/{rtype}.xlsx',
                creator=teacher_user
            )
            assert record.report_type == rtype

    def test_record_without_class(self, teacher_user):
        record = ReportRecord.objects.create(
            report_type='merged_achievement',
            file_name='合并报表.xlsx',
            file_path='/tmp/merged.xlsx',
            creator=teacher_user
        )
        assert record.class_obj is None

    def test_ordering(self, class_data, teacher_user):
        r1 = ReportRecord.objects.create(
            class_obj=class_data, report_type='raw_scores',
            file_name='r1.xlsx', file_path='/tmp/r1.xlsx', creator=teacher_user
        )
        r2 = ReportRecord.objects.create(
            class_obj=class_data, report_type='achievement',
            file_name='r2.xlsx', file_path='/tmp/r2.xlsx', creator=teacher_user
        )
        records = list(ReportRecord.objects.all())
        assert records[0].id == r2.id


class TestDataSharingModel:
    """DataSharing 模型测试"""

    def test_create_sharing(self, class_data, teacher_user, teacher_user2):
        sharing = DataSharing.objects.create(
            class_obj=class_data,
            shared_by=teacher_user,
            shared_to=teacher_user2,
            note='仅供查看'
        )
        assert sharing.status == 'active'
        assert str(sharing) == f'计算机2301班 -> {teacher_user2.real_name}'

    def test_revoke_sharing(self, class_data, teacher_user, teacher_user2):
        sharing = DataSharing.objects.create(
            class_obj=class_data,
            shared_by=teacher_user,
            shared_to=teacher_user2
        )
        sharing.status = 'revoked'
        sharing.save()
        assert sharing.status == 'revoked'


# ============================================================
# Service 测试
# ============================================================

class TestReportGenerationService:
    """ReportGenerationService 测试"""

    def test_generate_raw_scores_report(self, full_setup, teacher_user, tmp_media_dir):
        items = full_setup['items']
        students = full_setup['students']

        StudentScore.objects.create(
            student=students[0], item=items[0],
            raw_score='90', actual_score=9.0
        )
        StudentScore.objects.create(
            student=students[0], item=items[1],
            raw_score='80', actual_score=16.0
        )

        record = ReportGenerationService.generate_raw_scores_report(
            full_setup['class'].id, teacher_user
        )
        assert record.report_type == 'raw_scores'
        assert '原始考核成绩表' in record.file_name
        assert record.file_size > 0

    def test_generate_raw_scores_nonexistent_class(self, teacher_user):
        with pytest.raises(ValidationError, match='班级不存在'):
            ReportGenerationService.generate_raw_scores_report(99999, teacher_user)

    def test_generate_raw_scores_permission_denied(self, full_setup, teacher_user2):
        with pytest.raises(ValidationError, match='权限不足'):
            ReportGenerationService.generate_raw_scores_report(
                full_setup['class'].id, teacher_user2
            )

    def test_generate_achievement_report(self, full_setup, teacher_user, tmp_media_dir):
        items = full_setup['items']
        objectives = full_setup['objectives']
        students = full_setup['students']

        StudentScore.objects.create(
            student=students[0], item=items[0],
            raw_score='90', percentage_score=90, actual_score=9.0, score_rate=0.9
        )
        AchievementResult.objects.create(
            student=students[0], objective=objectives[0],
            actual_score=25.0, achievement_rate=0.8333
        )

        record = ReportGenerationService.generate_achievement_report(
            full_setup['class'].id, teacher_user
        )
        assert record.report_type == 'achievement'
        assert '达成度' in record.file_name

    def test_generate_achievement_chart(self, full_setup, teacher_user, tmp_media_dir):
        objectives = full_setup['objectives']
        students = full_setup['students']

        AchievementResult.objects.create(
            student=students[0], objective=objectives[0],
            actual_score=25.0, achievement_rate=0.85
        )

        record = ReportGenerationService.generate_achievement_chart(
            full_setup['class'].id, teacher_user
        )
        assert record.report_type == 'chart'
        assert record.file_name.endswith('.png')

    def test_generate_merged_report(self, full_setup, teacher_user, tmp_media_dir):
        record = ReportGenerationService.generate_merged_achievement_report(
            [full_setup['class'].id], teacher_user
        )
        assert record.report_type == 'merged_achievement'

    def test_generate_merged_report_empty_ids(self, teacher_user):
        with pytest.raises(ValidationError, match='班级不存在'):
            ReportGenerationService.generate_merged_achievement_report(
                [99999], teacher_user
            )

    def test_generate_merged_report_permission_denied(self, full_setup, teacher_user2):
        with pytest.raises(ValidationError, match='无权访问'):
            ReportGenerationService.generate_merged_achievement_report(
                [full_setup['class'].id], teacher_user2
            )


# ============================================================
# View 测试
# ============================================================

class TestReportViewSet:
    """ReportViewSet 测试"""

    def test_list_reports(self, teacher_client, class_data, teacher_user, tmp_media_dir):
        ReportRecord.objects.create(
            class_obj=class_data, report_type='raw_scores',
            file_name='test.xlsx', file_path='/tmp/test.xlsx', creator=teacher_user
        )
        response = teacher_client.get('/api/reports/reports/')
        assert response.status_code == 200

    def test_generate_raw_scores(self, teacher_client, full_setup, tmp_media_dir):
        response = teacher_client.post('/api/reports/reports/generate/', {
            'class_id': full_setup['class'].id,
            'report_type': 'raw_scores'
        })
        assert response.status_code == 200

    def test_generate_achievement(self, teacher_client, full_setup, tmp_media_dir):
        response = teacher_client.post('/api/reports/reports/generate/', {
            'class_id': full_setup['class'].id,
            'report_type': 'achievement'
        })
        assert response.status_code == 200

    def test_generate_chart(self, teacher_client, full_setup, tmp_media_dir):
        response = teacher_client.post('/api/reports/reports/generate/', {
            'class_id': full_setup['class'].id,
            'report_type': 'chart'
        })
        assert response.status_code == 200

    def test_generate_invalid_type(self, teacher_client, full_setup):
        response = teacher_client.post('/api/reports/reports/generate/', {
            'class_id': full_setup['class'].id,
            'report_type': 'invalid_type'
        })
        assert response.status_code == 400

    def test_generate_batch(self, teacher_client, full_setup, tmp_media_dir):
        response = teacher_client.post('/api/reports/reports/generate_batch/', {
            'class_ids': [full_setup['class'].id],
            'report_type': 'merged_achievement'
        }, format='json')
        assert response.status_code == 200

    def test_download_nonexistent_file(self, teacher_client, class_data, teacher_user):
        record = ReportRecord.objects.create(
            class_obj=class_data, report_type='raw_scores',
            file_name='missing.xlsx', file_path='/nonexistent/missing.xlsx',
            creator=teacher_user
        )
        response = teacher_client.get(f'/api/reports/reports/{record.id}/download/')
        assert response.status_code == 404

    def test_delete_report(self, teacher_client, class_data, teacher_user, tmp_media_dir):
        path = os.path.join(tmp_media_dir, 'delete_test.xlsx')
        with open(path, 'w') as f:
            f.write('test')
        record = ReportRecord.objects.create(
            class_obj=class_data, report_type='raw_scores',
            file_name='delete_test.xlsx', file_path=path, creator=teacher_user
        )
        response = teacher_client.delete(f'/api/reports/reports/{record.id}/delete_file/')
        assert response.status_code == 200
        assert not ReportRecord.objects.filter(id=record.id).exists()

    def test_delete_report_non_owner_denied(self, teacher_client2, class_data, teacher_user, tmp_media_dir):
        record = ReportRecord.objects.create(
            class_obj=class_data, report_type='raw_scores',
            file_name='other.xlsx', file_path='/tmp/other.xlsx', creator=teacher_user
        )
        response = teacher_client2.delete(f'/api/reports/reports/{record.id}/delete_file/')
        assert response.status_code == 404

    def test_send_email_placeholder(self, teacher_client, class_data, teacher_user):
        record = ReportRecord.objects.create(
            class_obj=class_data, report_type='raw_scores',
            file_name='email_test.xlsx', file_path='/tmp/email_test.xlsx',
            creator=teacher_user
        )
        response = teacher_client.post('/api/reports/reports/send_email/', {
            'report_id': record.id,
            'to_email': 'test@example.com',
            'subject': '测试',
            'message': '内容'
        }, format='json')
        assert response.status_code == 200


class TestDataSharingViewSet:
    """DataSharingViewSet 测试"""

    def test_create_sharing(self, teacher_client, class_data, teacher_user2):
        response = teacher_client.post('/api/reports/sharings/', {
            'class_obj': class_data.id,
            'shared_to': teacher_user2.id,
            'note': '共享测试'
        })
        assert response.status_code == 201

    def test_create_sharing_duplicate(self, teacher_client, class_data, teacher_user2):
        DataSharing.objects.create(
            class_obj=class_data,
            shared_by=class_data.course.teacher,
            shared_to=teacher_user2
        )
        response = teacher_client.post('/api/reports/sharings/', {
            'class_obj': class_data.id,
            'shared_to': teacher_user2.id
        })
        assert response.status_code == 400

    def test_create_sharing_non_owner_denied(self, teacher_client2, class_data, teacher_user2):
        response = teacher_client2.post('/api/reports/sharings/', {
            'class_obj': class_data.id,
            'shared_to': teacher_user2.id
        })
        assert response.status_code == 403

    def test_revoke_sharing(self, teacher_client, class_data, teacher_user2, teacher_user):
        sharing = DataSharing.objects.create(
            class_obj=class_data,
            shared_by=teacher_user,
            shared_to=teacher_user2
        )
        response = teacher_client.post(f'/api/reports/sharings/{sharing.id}/revoke/')
        assert response.status_code == 200
        sharing.refresh_from_db()
        assert sharing.status == 'revoked'

    def test_my_shared(self, teacher_client2, class_data, teacher_user, teacher_user2):
        DataSharing.objects.create(
            class_obj=class_data,
            shared_by=teacher_user,
            shared_to=teacher_user2
        )
        response = teacher_client2.get('/api/reports/sharings/my_shared/')
        assert response.status_code == 200

    def test_my_shared_classes(self, teacher_client2, class_data, teacher_user, teacher_user2):
        DataSharing.objects.create(
            class_obj=class_data,
            shared_by=teacher_user,
            shared_to=teacher_user2
        )
        response = teacher_client2.get('/api/reports/sharings/my_shared_classes/')
        assert response.status_code == 200
        assert len(response.data['data']) > 0
