"""
用户视图
"""

import logging
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.contrib.auth import login, logout
from rest_framework_simplejwt.tokens import RefreshToken
from django.utils import timezone

from .models import User
from .serializers import (
    UserSerializer, UserCreateSerializer, UserUpdateSerializer,
    ChangePasswordSerializer, LoginSerializer, RegisterSerializer
)
from apps.utils.response import SuccessResponse, ErrorResponse
from apps.utils.permissions import IsAdminUser
from apps.utils.exceptions import PermissionDeniedError
from apps.utils.logger import (
    log_api_request, log_business_operation, log_data_change
)

# 业务日志记录器
business_logger = logging.getLogger('business')
# API 日志记录器
api_logger = logging.getLogger('api')


class UserViewSet(viewsets.ModelViewSet):
    """
    用户管理视图集
    """
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        """
        根据操作选择序列化器
        """
        if self.action == 'create':
            return UserCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return UserUpdateSerializer
        return UserSerializer

    def get_permissions(self):
        """
        根据操作选择权限
        """
        if self.action == 'create':
            # 创建用户需要管理员权限
            return [IsAuthenticated(), IsAdminUser()]
        elif self.action in ['update', 'partial_update', 'destroy']:
            # 更新和删除需要管理员权限或只能修改自己
            return [IsAuthenticated()]
        return [IsAuthenticated()]

    def list(self, request, *args, **kwargs):
        """
        获取用户列表（仅管理员）
        """
        if not request.user.is_admin:
            raise PermissionDeniedError('只有管理员可以查看用户列表')

        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        return SuccessResponse(serializer.data)

    def retrieve(self, request, *args, **kwargs):
        """
        获取用户详情
        """
        instance = self.get_object()
        # 普通用户只能查看自己的信息
        if not request.user.is_admin and instance.id != request.user.id:
            raise PermissionDeniedError('权限不足')
        serializer = self.get_serializer(instance)
        return SuccessResponse(serializer.data)

    def create(self, request, *args, **kwargs):
        """
        创建用户（仅管理员）
        """
        if not request.user.is_admin:
            business_logger.warning(f"非管理员用户 {request.user.username} 尝试创建用户")
            raise PermissionDeniedError('只有管理员可以创建用户')

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        # 记录业务操作日志
        log_business_operation(
            'create_user',
            request.user,
            {'created_user_id': user.id, 'username': user.username, 'role': user.role}
        )
        log_data_change(User, user, 'create', request.user)

        business_logger.info(f"用户 {request.user.username} 创建了新用户 {user.username}")

        return SuccessResponse(
            serializer.data,
            message='用户创建成功',
            code=status.HTTP_201_CREATED
        )

    def update(self, request, *args, **kwargs):
        """
        更新用户
        """
        instance = self.get_object()
        # 普通用户只能修改自己的部分信息
        if not request.user.is_admin and instance.id != request.user.id:
            raise PermissionDeniedError('权限不足')

        # 普通用户不能修改角色和状态
        data = request.data
        if not request.user.is_admin:
            data = data.copy() if hasattr(data, 'copy') else dict(data)
            data.pop('role', None)
            data.pop('status', None)

        serializer = self.get_serializer(instance, data=data, partial=True)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return SuccessResponse(serializer.data)

    def destroy(self, request, *args, **kwargs):
        """
        删除用户（仅管理员）
        """
        if not request.user.is_admin:
            raise PermissionDeniedError('只有管理员可以删除用户')

        instance = self.get_object()
        # 不能删除自己
        if instance.id == request.user.id:
            return ErrorResponse(message='不能删除当前登录用户', code=status.HTTP_400_BAD_REQUEST)
        self.perform_destroy(instance)
        return SuccessResponse(message='用户删除成功')

    @action(detail=False, methods=['get'])
    def me(self, request):
        """
        获取当前用户信息
        """
        serializer = self.get_serializer(request.user)
        return SuccessResponse(serializer.data)

    @action(detail=False, methods=['post'])
    def change_password(self, request):
        """
        修改密码
        """
        serializer = ChangePasswordSerializer(
            data=request.data,
            context={'request': request}
        )
        serializer.is_valid(raise_exception=True)

        user = request.user
        user.set_password(serializer.validated_data['new_password'])
        user.save()

        return SuccessResponse(message='密码修改成功')


class LoginView(APIView):
    """
    登录视图
    """
    permission_classes = [AllowAny]

    def post(self, request):
        """
        用户登录
        """
        # 获取客户端 IP
        client_ip = self.get_client_ip(request)
        api_logger.info(f"登录尝试 - 用户名: {request.data.get('username')}, IP: {client_ip}")

        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        username = serializer.validated_data['username']
        password = serializer.validated_data['password']

        # 验证用户
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            api_logger.warning(f"登录失败 - 用户不存在: {username}, IP: {client_ip}")
            return ErrorResponse(message='用户名或密码错误', code=status.HTTP_401_UNAUTHORIZED)

        # 验证密码
        if not user.check_password(password):
            api_logger.warning(f"登录失败 - 密码错误: {username}, IP: {client_ip}")
            return ErrorResponse(message='用户名或密码错误', code=status.HTTP_401_UNAUTHORIZED)

        # 检查用户状态
        if not user.is_active or user.status == 0:
            api_logger.warning(f"登录失败 - 账号已禁用: {username}, IP: {client_ip}")
            return ErrorResponse(message='账号已被禁用', code=status.HTTP_401_UNAUTHORIZED)

        # 更新最后登录时间
        user.last_login = timezone.now()
        user.save()

        # 生成 JWT Token
        refresh = RefreshToken.for_user(user)
        access = refresh.access_token

        # 登录成功，创建 session
        login(request, user)

        # 记录登录日志
        log_business_operation(
            'user_login',
            user,
            {'ip': client_ip, 'user_agent': request.META.get('HTTP_USER_AGENT', '')[:200]}
        )
        api_logger.info(f"登录成功 - 用户: {username}, IP: {client_ip}")

        # 返回用户信息和 token
        user_serializer = UserSerializer(user)
        return SuccessResponse(
            {
                'user': user_serializer.data,
                'access': str(access),
                'refresh': str(refresh)
            },
            message='登录成功'
        )

    def get_client_ip(self, request):
        """获取客户端 IP 地址"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class LogoutView(APIView):
    """
    登出视图
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        """
        用户登出
        """
        # 刷新 token 加入黑名单（如果配置了）
        try:
            refresh_token = request.data.get('refresh')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
        except Exception:
            pass

        # 登出 session
        logout(request)

        return SuccessResponse(message='登出成功')


class RegisterView(APIView):
    """
    注册视图
    """
    permission_classes = [AllowAny]

    def post(self, request):
        """
        用户注册
        """
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.save()

        # 生成 JWT Token
        refresh = RefreshToken.for_user(user)
        access = refresh.access_token

        user_serializer = UserSerializer(user)
        return SuccessResponse(
            {
                'user': user_serializer.data,
                'access': str(access),
                'refresh': str(refresh)
            },
            message='注册成功',
            code=status.HTTP_201_CREATED
        )

