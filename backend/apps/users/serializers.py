"""
用户序列化器
"""

from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from .models import User


class UserSerializer(serializers.ModelSerializer):
    """
    用户详情序列化器
    """
    is_admin = serializers.ReadOnlyField()
    is_teacher = serializers.ReadOnlyField()

    class Meta:
        model = User
        fields = [
            'id', 'username', 'real_name', 'email', 'phone',
            'role', 'status', 'is_admin', 'is_teacher',
            'last_login', 'create_time', 'update_time'
        ]
        read_only_fields = ['id', 'last_login', 'create_time', 'update_time']


class UserCreateSerializer(serializers.ModelSerializer):
    """
    用户创建序列化器
    """
    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
        help_text='密码'
    )
    password_confirm = serializers.CharField(
        write_only=True,
        required=True,
        help_text='确认密码'
    )

    class Meta:
        model = User
        fields = [
            'username', 'password', 'password_confirm',
            'real_name', 'email', 'phone', 'role'
        ]

    def validate(self, attrs):
        """
        验证两次密码是否一致
        """
        if attrs.get('password') != attrs.get('password_confirm'):
            raise serializers.ValidationError('两次密码不一致')
        return attrs

    def create(self, validated_data):
        """
        创建用户
        """
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        user = User.objects.create_user(
            password=password,
            **validated_data
        )
        return user


class UserUpdateSerializer(serializers.ModelSerializer):
    """
    用户更新序列化器
    """
    class Meta:
        model = User
        fields = [
            'real_name', 'email', 'phone', 'role', 'status'
        ]


class ChangePasswordSerializer(serializers.Serializer):
    """
    修改密码序列化器
    """
    old_password = serializers.CharField(required=True, help_text='旧密码')
    new_password = serializers.CharField(
        required=True,
        validators=[validate_password],
        help_text='新密码'
    )
    new_password_confirm = serializers.CharField(required=True, help_text='确认新密码')

    def validate(self, attrs):
        """
        验证旧密码和两次新密码是否一致
        """
        old_password = attrs.get('old_password')
        new_password = attrs.get('new_password')
        new_password_confirm = attrs.get('new_password_confirm')

        # 验证旧密码
        user = self.context['request'].user
        if not user.check_password(old_password):
            raise serializers.ValidationError({'old_password': '旧密码错误'})

        # 验证两次新密码是否一致
        if new_password != new_password_confirm:
            raise serializers.ValidationError({'new_password_confirm': '两次新密码不一致'})

        # 验证新密码是否与旧密码相同
        if old_password == new_password:
            raise serializers.ValidationError({'new_password': '新密码不能与旧密码相同'})

        return attrs


class LoginSerializer(serializers.Serializer):
    """
    登录序列化器
    """
    username = serializers.CharField(required=True, help_text='用户名')
    password = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'},
        help_text='密码'
    )


class RegisterSerializer(serializers.ModelSerializer):
    """
    注册序列化器
    """
    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
        help_text='密码'
    )
    password_confirm = serializers.CharField(
        write_only=True,
        required=True,
        help_text='确认密码'
    )

    class Meta:
        model = User
        fields = ['username', 'password', 'password_confirm', 'real_name', 'email', 'phone']

    def validate(self, attrs):
        """
        验证两次密码是否一致
        """
        if attrs.get('password') != attrs.get('password_confirm'):
            raise serializers.ValidationError('两次密码不一致')
        return attrs

    def create(self, validated_data):
        """
        创建用户（普通用户）
        """
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        user = User.objects.create_user(
            password=password,
            role='teacher',
            **validated_data
        )
        return user
