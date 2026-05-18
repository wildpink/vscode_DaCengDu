"""
用户模型
"""

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone


class UserManager(BaseUserManager):
    """
    自定义用户管理器
    """
    def create_user(self, username, password=None, **extra_fields):
        """
        创建普通用户
        """
        if not username:
            raise ValueError('用户名不能为空')

        user = self.model(
            username=username,
            **extra_fields
        )
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, password=None, **extra_fields):
        """
        创建超级用户
        """
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('role', 'admin')

        if extra_fields.get('is_staff') is not True:
            raise ValueError('超级用户必须设置 is_staff=True')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('超级用户必须设置 is_superuser=True')

        return self.create_user(username, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """
    自定义用户模型
    """
    # 角色选择
    ROLE_CHOICES = [
        ('admin', '管理员'),
        ('teacher', '教师'),
    ]

    # 状态选择
    STATUS_CHOICES = [
        (0, '禁用'),
        (1, '启用'),
    ]

    # 用户名（唯一标识）
    username = models.CharField('用户名', max_length=50, unique=True, db_index=True)

    # 密码（加密存储）
    password = models.CharField('密码', max_length=255)

    # 真实姓名
    real_name = models.CharField('真实姓名', max_length=50, blank=True, null=True)

    # 邮箱
    email = models.EmailField('邮箱', max_length=100, blank=True, null=True)

    # 手机号
    phone = models.CharField('手机号', max_length=20, blank=True, null=True)

    # 角色
    role = models.CharField('角色', max_length=20, choices=ROLE_CHOICES, default='teacher')

    # 状态
    status = models.IntegerField('状态', choices=STATUS_CHOICES, default=1)

    # 是否为员工（用于访问 admin）
    is_staff = models.BooleanField('是否为员工', default=False)

    # 是否为超级用户
    is_superuser = models.BooleanField('是否为超级用户', default=False)

    # 是否激活
    is_active = models.BooleanField('是否激活', default=True)

    # 最后登录时间
    last_login = models.DateTimeField('最后登录时间', null=True, blank=True)

    # 创建时间
    create_time = models.DateTimeField('创建时间', auto_now_add=True)

    # 更新时间
    update_time = models.DateTimeField('更新时间', auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = []

    class Meta:
        db_table = 'sys_user'
        verbose_name = '用户'
        verbose_name_plural = '用户'
        ordering = ['-create_time']

    def __str__(self):
        return self.username

    @property
    def is_admin(self):
        """
        判断是否为管理员
        """
        return self.role == 'admin' or self.is_superuser

    @property
    def is_teacher(self):
        """
        判断是否为教师
        """
        return self.role == 'teacher'
