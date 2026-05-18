"""
统一响应工具类
"""

from rest_framework.response import Response
from rest_framework import status


class SuccessResponse(Response):
    """
    成功响应
    """
    def __init__(self, data=None, message='操作成功', code=status.HTTP_200_OK, **kwargs):
        response_data = {
            'code': code,
            'message': message,
            'data': data
        }
        super().__init__(response_data, status=code, **kwargs)


class ErrorResponse(Response):
    """
    错误响应
    """
    def __init__(self, message='操作失败', code=status.HTTP_400_BAD_REQUEST, data=None, errors=None, **kwargs):
        response_data = {
            'code': code,
            'message': message,
            'data': data
        }
        if errors:
            response_data['errors'] = errors
        super().__init__(response_data, status=code, **kwargs)


class PaginatedResponse(Response):
    """
    分页响应
    """
    def __init__(self, data, pagination, message='操作成功', code=status.HTTP_200_OK, **kwargs):
        response_data = {
            'code': code,
            'message': message,
            'data': data,
            'pagination': pagination
        }
        super().__init__(response_data, status=code, **kwargs)
