"""
日志工具模块
"""

import logging
import traceback
from functools import wraps
from datetime import datetime

logger = logging.getLogger(__name__)


def log_exception(func):
    """
    异常日志装饰器
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            logger.error(
                f"Error in {func.__name__}: {str(e)}",
                exc_info=True,
                extra={
                    'function': func.__name__,
                    'args': str(args)[:200],
                    'kwargs': str(kwargs)[:200]
                }
            )
            raise
    return wrapper


def log_api_request(view_func):
    """
    API 请求日志装饰器
    """
    @wraps(view_func)
    def wrapper(self, request, *args, **kwargs):
        start_time = datetime.now()

        # 记录请求信息
        logger.info(
            f"API Request: {request.method} {request.path}",
            extra={
                'method': request.method,
                'path': request.path,
                'user': str(request.user) if hasattr(request, 'user') else 'anonymous',
                'ip': get_client_ip(request),
                'params': dict(request.GET),
                'body': str(request.data)[:500] if hasattr(request, 'data') else ''
            }
        )

        try:
            response = view_func(self, request, *args, **kwargs)

            # 记录响应信息
            duration = (datetime.now() - start_time).total_seconds()
            logger.info(
                f"API Response: {request.method} {request.path} - Status: {response.status_code}",
                extra={
                    'method': request.method,
                    'path': request.path,
                    'status_code': response.status_code,
                    'duration': duration
                }
            )

            return response
        except Exception as e:
            duration = (datetime.now() - start_time).total_seconds()
            logger.error(
                f"API Error: {request.method} {request.path} - Error: {str(e)}",
                exc_info=True,
                extra={
                    'method': request.method,
                    'path': request.path,
                    'duration': duration,
                    'error': str(e)
                }
            )
            raise

    return wrapper


def get_client_ip(request):
    """
    获取客户端 IP 地址
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def log_business_operation(operation, user, details=None):
    """
    业务操作日志
    :param operation: 操作名称
    :param user: 用户对象
    :param details: 操作详情
    """
    logger.info(
        f"Business Operation: {operation} by {user}",
        extra={
            'operation': operation,
            'user': str(user),
            'user_id': user.id if hasattr(user, 'id') else None,
            'details': details or {}
        }
    )


def log_data_change(model, instance, operation, user=None):
    """
    数据变更日志
    :param model: 模型类
    :param instance: 实例对象
    :param operation: 操作类型 (create/update/delete)
    :param user: 操作用户
    """
    logger.info(
        f"Data Change: {model.__name__} {operation} - {instance}",
        extra={
            'model': model.__name__,
            'instance_id': instance.id if hasattr(instance, 'id') else None,
            'operation': operation,
            'user': str(user) if user else None
        }
    )


def log_calculation(course_id, class_id, calculation_type, details=None):
    """
    计算操作日志
    :param course_id: 课程 ID
    :param class_id: 班级 ID
    :param calculation_type: 计算类型
    :param details: 计算详情
    """
    logger.info(
        f"Calculation: {calculation_type} for course {course_id}, class {class_id}",
        extra={
            'course_id': course_id,
            'class_id': class_id,
            'calculation_type': calculation_type,
            'details': details or {}
        }
    )


def log_file_upload(user, filename, file_size, class_id):
    """
    文件上传日志
    :param user: 上传用户
    :param filename: 文件名
    :param file_size: 文件大小
    :param class_id: 班级 ID
    """
    logger.info(
        f"File Upload: {filename} ({file_size}KB) by {user}",
        extra={
            'filename': filename,
            'file_size': file_size,
            'class_id': class_id,
            'user': str(user)
        }
    )


def log_report_generation(report_type, class_id, user, file_name):
    """
    报表生成日志
    :param report_type: 报表类型
    :param class_id: 班级 ID
    :param user: 生成用户
    :param file_name: 文件名
    """
    logger.info(
        f"Report Generated: {report_type} for class {class_id} - {file_name}",
        extra={
            'report_type': report_type,
            'class_id': class_id,
            'user': str(user),
            'file_name': file_name
        }
    )


def log_performance_warning(operation, duration, threshold=5.0):
    """
    性能警告日志
    :param operation: 操作名称
    :param duration: 执行时长（秒）
    :param threshold: 阈值（秒）
    """
    if duration > threshold:
        logger.warning(
            f"Performance Warning: {operation} took {duration:.2f}s (threshold: {threshold}s)",
            extra={
                'operation': operation,
                'duration': duration,
                'threshold': threshold
            }
        )


class QueryLogger:
    """
    数据库查询日志器
    """

    @staticmethod
    def log_query(model, query_type, params=None, result_count=None):
        """
        记录数据库查询
        :param model: 模型类
        :param query_type: 查询类型
        :param params: 查询参数
        :param result_count: 结果数量
        """
        logger.debug(
            f"DB Query: {model.__name__} - {query_type}",
            extra={
                'model': model.__name__,
                'query_type': query_type,
                'params': str(params)[:200] if params else '',
                'result_count': result_count
            }
        )

    @staticmethod
    def log_slow_query(model, query_type, duration, params=None):
        """
        记录慢查询
        :param model: 模型类
        :param query_type: 查询类型
        :param duration: 执行时长（秒）
        :param params: 查询参数
        """
        logger.warning(
            f"Slow Query: {model.__name__} - {query_type} took {duration:.2f}s",
            extra={
                'model': model.__name__,
                'query_type': query_type,
                'duration': duration,
                'params': str(params)[:200] if params else ''
            }
        )
