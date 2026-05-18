"""
工具函数模块单元测试
覆盖: helpers, response, exceptions, permissions
"""
import pytest
import os
import tempfile
from decimal import Decimal
from unittest.mock import patch, MagicMock

from apps.utils.helpers import (
    generate_filename, read_excel_file, convert_score_to_percentage,
    calculate_achievement_score, calculate_score_rate, validate_weight_sum,
    format_datetime, get_file_size, clean_filename
)
from apps.utils.response import SuccessResponse, ErrorResponse, PaginatedResponse
from apps.utils.exceptions import (
    ValidationError, PermissionDeniedError, ResourceNotFoundError,
    BusinessException, custom_exception_handler
)
from apps.utils.permissions import (
    IsAdminUser, IsTeacherOrAdmin, IsOwnerOrReadOnly, IsSharedOrOwner
)


# ============================================================
# helpers.py 测试
# ============================================================

class TestGenerateFilename:
    """generate_filename 测试"""

    def test_with_extension_and_prefix(self):
        result = generate_filename('test.xlsx', 'upload')
        assert result.startswith('upload_')
        assert result.endswith('.xlsx')
        assert len(result.split('_')[1].split('.')[0]) == 8

    def test_without_extension(self):
        result = generate_filename('noext', 'prefix')
        assert '.' not in result
        assert result.startswith('prefix_')

    def test_without_prefix(self):
        result = generate_filename('file.doc')
        assert 'prefix' not in result
        assert result.endswith('.doc')

    def test_no_extension_no_prefix(self):
        result = generate_filename('simple')
        assert '.' not in result
        assert len(result) == 8

    def test_uniqueness(self):
        r1 = generate_filename('a.txt')
        r2 = generate_filename('a.txt')
        assert r1 != r2


class TestConvertScoreToPercentage:
    """convert_score_to_percentage 测试"""

    def test_percentage_normal(self):
        assert convert_score_to_percentage(85, 'percentage') == 85

    def test_percentage_boundary_max(self):
        assert convert_score_to_percentage(100, 'percentage') == 100

    def test_percentage_boundary_min(self):
        assert convert_score_to_percentage(0, 'percentage') == 0

    def test_percentage_float(self):
        assert convert_score_to_percentage(85.5, 'percentage') == 85.5

    def test_percentage_out_of_range_high(self):
        with pytest.raises(ValueError):
            convert_score_to_percentage(101, 'percentage')

    def test_percentage_out_of_range_low(self):
        with pytest.raises(ValueError):
            convert_score_to_percentage(-1, 'percentage')

    def test_percentage_invalid_string(self):
        with pytest.raises(ValueError, match='无效的百分制成绩'):
            convert_score_to_percentage('abc', 'percentage')

    def test_five_level_5(self):
        assert convert_score_to_percentage('5', 'five_level') == 100

    def test_five_level_4(self):
        assert convert_score_to_percentage('4', 'five_level') == 85

    def test_five_level_3(self):
        assert convert_score_to_percentage('3', 'five_level') == 75

    def test_five_level_2(self):
        assert convert_score_to_percentage('2', 'five_level') == 60

    def test_five_level_1(self):
        assert convert_score_to_percentage('1', 'five_level') == 40

    def test_five_level_invalid(self):
        with pytest.raises(ValueError, match='无法转换'):
            convert_score_to_percentage('6', 'five_level')

    def test_grade_excellent(self):
        assert convert_score_to_percentage('优', 'grade') == 95

    def test_grade_good(self):
        assert convert_score_to_percentage('良', 'grade') == 85

    def test_grade_medium(self):
        assert convert_score_to_percentage('中', 'grade') == 75

    def test_grade_pass(self):
        assert convert_score_to_percentage('合格', 'grade') == 60

    def test_grade_fail(self):
        assert convert_score_to_percentage('不合格', 'grade') == 40

    def test_grade_invalid(self):
        with pytest.raises(ValueError, match='无法转换'):
            convert_score_to_percentage('缺考', 'grade')

    def test_custom_rules_override(self):
        custom = {'5': 100, '4': 90, '3': 80, '2': 70, '1': 50}
        assert convert_score_to_percentage('4', 'five_level', custom) == 90

    def test_percentage_string_number(self):
        assert convert_score_to_percentage('90', 'percentage') == 90.0

    def test_none_score(self):
        with pytest.raises((ValueError, TypeError)):
            convert_score_to_percentage(None, 'percentage')


class TestCalculateAchievementScore:
    """calculate_achievement_score 测试"""

    def test_basic_calculation(self):
        # 90 * (5 / 100) = 4.5
        assert calculate_achievement_score(90, 5, 100) == 4.5

    def test_full_score(self):
        assert calculate_achievement_score(100, 30, 100) == 30.0

    def test_zero_score(self):
        assert calculate_achievement_score(0, 30, 100) == 0.0

    def test_custom_max_score(self):
        # 90 * (5 / 50) = 9.0
        assert calculate_achievement_score(90, 5, 50) == 9.0

    def test_default_max_score(self):
        assert calculate_achievement_score(80, 20) == 16.0

    def test_decimal_precision(self):
        result = calculate_achievement_score(85, 15, 100)
        assert result == 12.75


class TestCalculateScoreRate:
    """calculate_score_rate 测试"""

    def test_normal_rate(self):
        # 4.5 / 5 = 0.9
        assert calculate_score_rate(4.5, 5) == 0.9

    def test_full_rate(self):
        assert calculate_score_rate(30, 30) == 1.0

    def test_zero_weight(self):
        assert calculate_score_rate(10, 0) == 0

    def test_zero_actual(self):
        assert calculate_score_rate(0, 30) == 0.0

    def test_decimal_rate(self):
        # 12.75 / 15 = 0.85
        assert calculate_score_rate(12.75, 15) == 0.85


class TestValidateWeightSum:
    """validate_weight_sum 测试"""

    def test_exact_100(self):
        assert validate_weight_sum([30, 70]) is True

    def test_float_precision(self):
        assert validate_weight_sum([33.33, 66.67]) is True

    def test_not_100(self):
        assert validate_weight_sum([30, 80]) is False

    def test_single_100(self):
        assert validate_weight_sum([100]) is True

    def test_three_items(self):
        assert validate_weight_sum([20, 30, 50]) is True

    def test_custom_expected_sum(self):
        assert validate_weight_sum([10, 20], 30) is True

    def test_empty_list(self):
        assert validate_weight_sum([]) is False

    def test_near_boundary(self):
        # 99.99 vs 100，差值 0.01，刚好不满足 < 0.01
        assert validate_weight_sum([99.99]) is False


class TestCleanFilename:
    """clean_filename 测试"""

    def test_normal_name(self):
        assert clean_filename('test_file') == 'test_file'

    def test_remove_angle_brackets(self):
        assert clean_filename('file<name>') == 'file_name_'

    def test_remove_colon(self):
        assert clean_filename('file:name') == 'file_name'

    def test_remove_slash(self):
        assert clean_filename('file/name') == 'file_name'

    def test_remove_backslash(self):
        assert clean_filename('file\\name') == 'file_name'

    def test_remove_pipe(self):
        assert clean_filename('file|name') == 'file_name'

    def test_remove_question_mark(self):
        assert clean_filename('file?name') == 'file_name'

    def test_remove_asterisk(self):
        assert clean_filename('file*name') == 'file_name'

    def test_strip_spaces(self):
        assert clean_filename('  filename  ') == 'filename'

    def test_chinese_name(self):
        assert clean_filename('计算机2301班') == '计算机2301班'


class TestFormatDatetime:
    """format_datetime 测试"""

    def test_default_now(self):
        result = format_datetime()
        assert len(result) == 19

    def test_custom_datetime(self):
        from datetime import datetime
        dt = datetime(2024, 1, 1, 12, 0, 0)
        assert format_datetime(dt) == '2024-01-01 12:00:00'


class TestGetFileSize:
    """get_file_size 测试"""

    def test_file_size(self):
        with tempfile.NamedTemporaryFile(delete=False, suffix='.txt') as f:
            f.write(b'0' * 1024)
            path = f.name
        try:
            size = get_file_size(path)
            assert size == 1.0
        finally:
            os.unlink(path)


class TestReadExcelFile:
    """read_excel_file 测试"""

    def test_read_valid_excel(self):
        import pandas as pd
        with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as f:
            path = f.name
        try:
            df = pd.DataFrame({'学号': ['001', '002'], '姓名': ['张三', '李四']})
            df.to_excel(path, index=False)
            result = read_excel_file(path)
            assert len(result) == 2
            assert list(result.columns) == ['学号', '姓名']
        finally:
            os.unlink(path)

    def test_read_empty_excel(self):
        import pandas as pd
        with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as f:
            path = f.name
        try:
            pd.DataFrame().to_excel(path, index=False)
            with pytest.raises(ValueError, match='为空'):
                read_excel_file(path)
        finally:
            os.unlink(path)

    def test_read_nonexistent_file(self):
        with pytest.raises(ValueError, match='读取 Excel 文件失败'):
            read_excel_file('/nonexistent/path/file.xlsx')


# ============================================================
# response.py 测试
# ============================================================

class TestSuccessResponse:
    """SuccessResponse 测试"""

    def test_default_response(self):
        resp = SuccessResponse()
        assert resp.status_code == 200
        assert resp.data['code'] == 200
        assert resp.data['message'] == '操作成功'
        assert resp.data['data'] is None

    def test_with_data(self):
        resp = SuccessResponse(data={'key': 'value'})
        assert resp.data['data'] == {'key': 'value'}

    def test_custom_message(self):
        resp = SuccessResponse(message='创建成功')
        assert resp.data['message'] == '创建成功'

    def test_custom_code(self):
        from rest_framework import status
        resp = SuccessResponse(code=status.HTTP_201_CREATED)
        assert resp.data['code'] == 201
        assert resp.status_code == 201


class TestErrorResponse:
    """ErrorResponse 测试"""

    def test_default_response(self):
        resp = ErrorResponse()
        assert resp.status_code == 400
        assert resp.data['message'] == '操作失败'

    def test_with_message(self):
        resp = ErrorResponse(message='参数错误')
        assert resp.data['message'] == '参数错误'

    def test_with_errors(self):
        resp = ErrorResponse(message='验证失败', errors=['字段1不能为空', '字段2格式错误'])
        assert 'errors' in resp.data
        assert len(resp.data['errors']) == 2

    def test_custom_code(self):
        resp = ErrorResponse(message='未授权', code=401)
        assert resp.status_code == 401


class TestPaginatedResponse:
    """PaginatedResponse 测试"""

    def test_with_pagination(self):
        pagination = {'total': 100, 'page': 1, 'page_size': 20}
        resp = PaginatedResponse(data=[1, 2, 3], pagination=pagination)
        assert resp.data['pagination'] == pagination
        assert resp.data['data'] == [1, 2, 3]


# ============================================================
# exceptions.py 测试
# ============================================================

class TestBusinessException:
    """BusinessException 测试"""

    def test_default(self):
        exc = BusinessException('业务错误')
        assert exc.message == '业务错误'
        assert exc.code == 400

    def test_custom_code(self):
        exc = BusinessException('未找到', code=404)
        assert exc.code == 404


class TestValidationException:
    """ValidationError 测试"""

    def test_message(self):
        exc = ValidationError('数据校验失败')
        assert str(exc) == '数据校验失败'
        assert exc.code == 400


class TestPermissionDeniedError:
    """PermissionDeniedError 测试"""

    def test_default_message(self):
        exc = PermissionDeniedError()
        assert exc.message == '权限不足'
        assert exc.code == 403

    def test_custom_message(self):
        exc = PermissionDeniedError('无权操作')
        assert exc.message == '无权操作'


class TestResourceNotFoundError:
    """ResourceNotFoundError 测试"""

    def test_default_message(self):
        exc = ResourceNotFoundError()
        assert exc.message == '资源不存在'
        assert exc.code == 404


class TestCustomExceptionHandler:
    """custom_exception_handler 测试"""

    def test_handles_validation_error(self):
        from rest_framework.serializers import ValidationError as DRFValidationError
        from rest_framework import status

        exc = DRFValidationError({'field': ['This field is required.']})
        response = custom_exception_handler(exc, None)
        assert response is not None
        assert response.status_code == 400
        assert 'message' in response.data

    def test_handles_not_found(self):
        from django.http import Http404
        response = custom_exception_handler(Http404('Not found'), None)
        assert response is not None
        assert response.status_code == 404

    def test_handles_none_exception_in_debug(self):
        with patch('django.conf.settings') as mock_settings:
            mock_settings.DEBUG = True
            exc = RuntimeError('unexpected')
            response = custom_exception_handler(exc, None)
            assert response is not None
            assert response.status_code == 500


# ============================================================
# permissions.py 测试
# ============================================================

class TestIsAdminUser:
    """IsAdminUser 权限测试"""

    def test_admin_granted(self, admin_user):
        perm = IsAdminUser()
        request = MagicMock()
        request.user = admin_user
        assert perm.has_permission(request, None) is True

    def test_teacher_denied(self, teacher_user):
        perm = IsAdminUser()
        request = MagicMock()
        request.user = teacher_user
        assert perm.has_permission(request, None) is False

    def test_unauthenticated_denied(self):
        perm = IsAdminUser()
        request = MagicMock()
        request.user = None
        assert not perm.has_permission(request, None)


class TestIsTeacherOrAdmin:
    """IsTeacherOrAdmin 权限测试"""

    def test_admin_granted(self, admin_user):
        perm = IsTeacherOrAdmin()
        request = MagicMock()
        request.user = admin_user
        assert perm.has_permission(request, None) is True

    def test_teacher_granted(self, teacher_user):
        perm = IsTeacherOrAdmin()
        request = MagicMock()
        request.user = teacher_user
        assert perm.has_permission(request, None) is True

    def test_unauthenticated_denied(self):
        perm = IsTeacherOrAdmin()
        request = MagicMock()
        request.user = MagicMock()
        request.user.is_authenticated = False
        assert perm.has_permission(request, None) is False


class TestIsOwnerOrReadOnly:
    """IsOwnerOrReadOnly 权限测试"""

    def test_safe_method_allowed(self, teacher_user):
        perm = IsOwnerOrReadOnly()
        request = MagicMock()
        request.method = 'GET'
        obj = MagicMock()
        obj.created_by = admin_user = MagicMock()
        assert perm.has_object_permission(request, None, obj) is True

    def test_owner_write_allowed(self, admin_user):
        perm = IsOwnerOrReadOnly()
        request = MagicMock()
        request.method = 'PUT'
        request.user = admin_user
        obj = MagicMock()
        obj.created_by = admin_user
        assert perm.has_object_permission(request, None, obj) is True

    def test_non_owner_write_denied(self, teacher_user, admin_user):
        perm = IsOwnerOrReadOnly()
        request = MagicMock()
        request.method = 'PUT'
        request.user = teacher_user
        obj = MagicMock()
        obj.created_by = admin_user
        assert perm.has_object_permission(request, None, obj) is False


class TestIsSharedOrOwner:
    """IsSharedOrOwner 权限测试"""

    def test_admin_allowed(self, admin_user):
        perm = IsSharedOrOwner()
        request = MagicMock()
        request.user = admin_user
        obj = MagicMock()
        assert perm.has_object_permission(request, None, obj) is True

    def test_owner_allowed(self, teacher_user):
        perm = IsSharedOrOwner()
        request = MagicMock()
        request.user = teacher_user
        obj = MagicMock()
        obj.created_by = teacher_user
        assert perm.has_object_permission(request, None, obj) is True

    def test_shared_user_allowed(self, teacher_user):
        perm = IsSharedOrOwner()
        request = MagicMock()
        request.user = teacher_user
        obj = MagicMock()
        del obj.created_by
        obj.shared_with = MagicMock()
        obj.shared_with.all.return_value = [teacher_user]
        assert perm.has_object_permission(request, None, obj) is True
