"""
自定义分页类
"""

from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response


class CustomPageNumberPagination(PageNumberPagination):
    """
    自定义分页类，返回与SuccessResponse兼容的格式
    """
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100

    def get_paginated_response(self, data):
        """
        返回分页响应
        格式: {
            'count': 总数,
            'next': 下一页链接,
            'previous': 上一页链接,
            'results': 数据列表
        }
        """
        return Response({
            'count': self.page.paginator.count,
            'next': self.get_next_link(),
            'previous': self.get_previous_link(),
            'results': data
        })
