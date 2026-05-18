"""
日志接收视图
"""

import logging
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.utils import timezone

from apps.utils.response import SuccessResponse

# 前端日志记录器
frontend_logger = logging.getLogger('frontend')


class FrontendLogAPIView(APIView):
    """
    前端日志接收接口
    """
    permission_classes = [AllowAny]

    def post(self, request):
        """
        接收前端上报的日志
        """
        try:
            log_data = request.data

            # 构造日志消息
            level = log_data.get('level', 'info').upper()
            module = log_data.get('module', 'frontend')
            message = log_data.get('message', '')
            extra_data = {
                'user_id': log_data.get('userId'),
                'url': log_data.get('url'),
                'user_agent': log_data.get('userAgent'),
                'log_id': log_data.get('id'),
            }

            # 添加额外数据
            if log_data.get('data'):
                extra_data['data'] = log_data['data']

            # 添加错误信息
            if log_data.get('error'):
                error_info = log_data['error']
                extra_data['error_name'] = error_info.get('name')
                extra_data['error_message'] = error_info.get('message')
                extra_data['error_stack'] = error_info.get('stack')

            # 根据级别记录日志
            log_message = f"[{module}] {message}"

            if level == 'ERROR':
                frontend_logger.error(
                    log_message,
                    extra=extra_data,
                    exc_info=True
                )
            elif level == 'WARNING':
                frontend_logger.warning(log_message, extra=extra_data)
            elif level == 'DEBUG':
                frontend_logger.debug(log_message, extra=extra_data)
            else:
                frontend_logger.info(log_message, extra=extra_data)

            return SuccessResponse({'status': 'logged'})

        except Exception as e:
            # 记录日志失败不应该影响前端
            frontend_logger.error(f"Failed to log frontend message: {str(e)}")
            return SuccessResponse({'status': 'failed'})


class SystemLogAPIView(APIView):
    """
    系统日志查询接口（仅管理员）
    """
    def get(self, request):
        """
        获取系统日志
        """
        if not request.user.is_admin:
            return Response({'error': '权限不足'}, status=403)

        # 这里可以返回最近的日志条目
        # 实际项目中可以使用日志读取工具来获取日志内容
        return SuccessResponse({
            'message': '日志功能已启用',
            'log_files': [
                'django.log',
                'django_error.log',
                'api.log',
                'business.log',
                'calculation.log',
                'frontend.log'
            ]
        })
