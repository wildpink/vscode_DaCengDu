"""
权限工具类
"""

from rest_framework import permissions


class IsAdminUser(permissions.BasePermission):
    """
    仅管理员可访问
    """
    def has_permission(self, request, view):
        return request.user and request.user.is_admin


class IsTeacherOrAdmin(permissions.BasePermission):
    """
    教师或管理员可访问
    """
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated


class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    资源所有者可修改，其他人只读
    """
    def has_object_permission(self, request, view, obj):
        # 读取权限允许任何已认证用户
        if request.method in permissions.SAFE_METHODS:
            return True

        # 写入权限仅限所有者
        return obj.created_by == request.user or request.user.is_admin


class IsSharedOrOwner(permissions.BasePermission):
    """
    资源被共享给用户或所有者可访问
    """
    def has_object_permission(self, request, view, obj):
        # 管理员可访问
        if request.user.is_admin:
            return True

        # 所有者可访问
        if hasattr(obj, 'created_by') and obj.created_by == request.user:
            return True

        # 检查是否被共享
        if hasattr(obj, 'shared_with'):
            return request.user in obj.shared_with.all()

        return False
