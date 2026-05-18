"""
自定义异常处理器
"""

from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


def custom_exception_handler(exc, context):
    """
    自定义异常处理器，统一返回格式
    """
    # 调用 DRF 默认的异常处理器
    response = exception_handler(exc, context)

    if response is not None:
        # 统一返回格式
        custom_response_data = {
            'code': response.status_code,
            'message': response.data.get('detail', str(exc)),
            'data': None
        }

        # 如果是字段错误，提取错误信息
        if isinstance(response.data, dict):
            errors = []
            for field, error_list in response.data.items():
                if isinstance(error_list, list):
                    errors.extend(error_list)
                else:
                    errors.append(str(error_list))
            if errors:
                custom_response_data['message'] = '; '.join(str(e) for e in errors)
                custom_response_data['errors'] = errors

        response.data = custom_response_data
    elif isinstance(exc, BusinessException):
        # 处理业务异常（如 PermissionDeniedError, ValidationError 等）
        response = Response(
            {'code': exc.code, 'message': exc.message, 'data': None},
            status=exc.code
        )
    else:
        # 处理未捕获的异常
        import traceback
        from django.conf import settings

        error_data = {
            'code': status.HTTP_500_INTERNAL_SERVER_ERROR,
            'message': '服务器内部错误',
            'data': None
        }

        # 在开发环境下返回详细错误信息
        if settings.DEBUG:
            error_data['message'] = str(exc)
            error_data['traceback'] = traceback.format_exc()

        response = Response(error_data, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    return response


class BusinessException(Exception):
    """
    业务异常
    """
    def __init__(self, message, code=status.HTTP_400_BAD_REQUEST):
        self.message = message
        self.code = code
        super().__init__(self.message)


class ValidationError(BusinessException):
    """数据校验异常"""
    def __init__(self, message):
        super().__init__(message, status.HTTP_400_BAD_REQUEST)


class PermissionDeniedError(BusinessException):
    """权限拒绝异常"""
    def __init__(self, message='权限不足'):
        super().__init__(message, status.HTTP_403_FORBIDDEN)


class ResourceNotFoundError(BusinessException):
    """资源不存在异常"""
    def __init__(self, message='资源不存在'):
        super().__init__(message, status.HTTP_404_NOT_FOUND)
