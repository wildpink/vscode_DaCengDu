"""
用户模块 URL 配置
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import UserViewSet, LoginView, LogoutView, RegisterView

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')

urlpatterns = [
    # 用户管理
    path('', include(router.urls)),

    # 登录
    path('login/', LoginView.as_view(), name='login'),

    # 登出
    path('logout/', LogoutView.as_view(), name='logout'),

    # 注册
    path('register/', RegisterView.as_view(), name='register'),
]
