"""
用户管理模块单元测试
覆盖: models, views, serializers
"""
import pytest
from rest_framework import status
from rest_framework.test import APIClient

from apps.users.models import User


# ============================================================
# Model 测试
# ============================================================

class TestUserModel:
    """User 模型测试"""

    def test_create_user(self, db):
        user = User.objects.create_user(
            username='testuser',
            password='password123'
        )
        assert user.username == 'testuser'
        assert user.role == 'teacher'
        assert user.is_active is True
        assert user.check_password('password123') is True

    def test_create_superuser(self, db):
        user = User.objects.create_superuser(
            username='superadmin',
            password='admin123'
        )
        assert user.is_staff is True
        assert user.is_superuser is True
        assert user.role == 'admin'

    def test_create_user_without_username(self, db):
        with pytest.raises(ValueError, match='用户名不能为空'):
            User.objects.create_user(username='', password='pass')

    def test_is_admin_property(self, admin_user):
        assert admin_user.is_admin is True

    def test_is_admin_property_teacher(self, teacher_user):
        assert teacher_user.is_admin is False

    def test_is_teacher_property(self, teacher_user):
        assert teacher_user.is_teacher is True

    def test_is_teacher_property_admin(self, admin_user):
        assert admin_user.is_teacher is False

    def test_str_representation(self, admin_user):
        assert str(admin_user) == 'admin'

    def test_unique_username(self, db):
        User.objects.create_user(username='dup', password='pass')
        with pytest.raises(Exception):
            User.objects.create_user(username='dup', password='pass')

    def test_user_fields(self, db):
        user = User.objects.create_user(
            username='full_user',
            password='pass',
            real_name='测试用户',
            email='test@example.com',
            phone='13800138000'
        )
        assert user.real_name == '测试用户'
        assert user.email == 'test@example.com'
        assert user.phone == '13800138000'

    def test_status_default(self, db):
        user = User.objects.create_user(username='s1', password='pass')
        assert user.status == 1


# ============================================================
# View 测试 - 登录/登出
# ============================================================

class TestLoginView:
    """登录视图测试"""

    def test_login_success(self, db):
        User.objects.create_user(username='loginuser', password='pass123')
        client = APIClient()
        response = client.post('/api/auth/login/', {
            'username': 'loginuser',
            'password': 'pass123'
        })
        assert response.status_code == 200
        assert response.data['code'] == 200
        assert 'access' in response.data['data']
        assert 'refresh' in response.data['data']
        assert response.data['data']['user']['username'] == 'loginuser'

    def test_login_wrong_password(self, db):
        User.objects.create_user(username='loginuser2', password='pass123')
        client = APIClient()
        response = client.post('/api/auth/login/', {
            'username': 'loginuser2',
            'password': 'wrongpass'
        })
        assert response.status_code == 401

    def test_login_nonexistent_user(self, db):
        client = APIClient()
        response = client.post('/api/auth/login/', {
            'username': 'nonexist',
            'password': 'pass'
        })
        assert response.status_code == 401

    def test_login_disabled_user(self, db):
        user = User.objects.create_user(username='disabled', password='pass')
        user.status = 0
        user.save()
        client = APIClient()
        response = client.post('/api/auth/login/', {
            'username': 'disabled',
            'password': 'pass'
        })
        assert response.status_code == 401

    def test_login_missing_fields(self, db):
        client = APIClient()
        response = client.post('/api/auth/login/', {})
        assert response.status_code == 400


class TestLogoutView:
    """登出视图测试"""

    def test_logout_success(self, teacher_client):
        response = teacher_client.post('/api/auth/logout/')
        assert response.status_code == 200

    def test_logout_unauthenticated(self, api_client):
        response = api_client.post('/api/auth/logout/')
        assert response.status_code == 401


class TestRegisterView:
    """注册视图测试"""

    def test_register_success(self, db):
        client = APIClient()
        response = client.post('/api/auth/register/', {
            'username': 'newuser',
            'password': 'newpass123',
            'password_confirm': 'newpass123'
        })
        assert response.status_code == 201
        assert 'access' in response.data['data']
        assert User.objects.filter(username='newuser').exists()

    def test_register_duplicate_username(self, db):
        User.objects.create_user(username='dup', password='pass')
        client = APIClient()
        response = client.post('/api/auth/register/', {
            'username': 'dup',
            'password': 'pass',
            'password_confirm': 'pass'
        })
        assert response.status_code == 400


# ============================================================
# ViewSet 测试 - 用户管理
# ============================================================

class TestUserViewSet:
    """用户管理 ViewSet 测试"""

    def test_list_users_admin(self, admin_client, teacher_user):
        response = admin_client.get('/api/auth/users/')
        assert response.status_code == 200

    def test_list_users_teacher_denied(self, teacher_client):
        response = teacher_client.get('/api/auth/users/')
        assert response.status_code == 403

    def test_retrieve_self(self, teacher_client, teacher_user):
        response = teacher_client.get(f'/api/auth/users/{teacher_user.id}/')
        assert response.status_code == 200
        assert response.data['data']['username'] == 'teacher1'

    def test_retrieve_other_denied(self, teacher_client, admin_user):
        response = teacher_client.get(f'/api/auth/users/{admin_user.id}/')
        assert response.status_code == 403

    def test_retrieve_other_admin_allowed(self, admin_client, teacher_user):
        response = admin_client.get(f'/api/auth/users/{teacher_user.id}/')
        assert response.status_code == 200

    def test_create_user_admin(self, admin_client):
        response = admin_client.post('/api/auth/users/', {
            'username': 'newteacher',
            'password': 'pass123',
            'password_confirm': 'pass123',
            'real_name': '新教师',
            'role': 'teacher'
        })
        assert response.status_code == 201
        assert User.objects.filter(username='newteacher').exists()

    def test_create_user_teacher_denied(self, teacher_client):
        response = teacher_client.post('/api/auth/users/', {
            'username': 'attempt',
            'password': 'pass'
        })
        assert response.status_code == 403

    def test_delete_self_denied(self, admin_client, admin_user):
        response = admin_client.delete(f'/api/auth/users/{admin_user.id}/')
        assert response.status_code == 400

    def test_delete_other_admin(self, admin_client, teacher_user):
        response = admin_client.delete(f'/api/auth/users/{teacher_user.id}/')
        assert response.status_code == 200
        assert not User.objects.filter(id=teacher_user.id).exists()

    def test_delete_user_teacher_denied(self, teacher_client, admin_user):
        response = teacher_client.delete(f'/api/auth/users/{admin_user.id}/')
        assert response.status_code == 403

    def test_me_endpoint(self, teacher_client, teacher_user):
        response = teacher_client.get('/api/auth/users/me/')
        assert response.status_code == 200
        assert response.data['data']['username'] == 'teacher1'

    def test_change_password(self, teacher_client, teacher_user):
        response = teacher_client.post('/api/auth/users/change_password/', {
            'old_password': 'teacher123456',
            'new_password': 'newpass12345',
            'new_password_confirm': 'newpass12345'
        })
        assert response.status_code == 200
        teacher_user.refresh_from_db()
        assert teacher_user.check_password('newpass12345')

    def test_update_own_info(self, teacher_client, teacher_user):
        response = teacher_client.patch(f'/api/auth/users/{teacher_user.id}/', {
            'real_name': '更新姓名'
        })
        assert response.status_code == 200

    def test_teacher_cannot_change_role(self, teacher_client, teacher_user):
        response = teacher_client.patch(f'/api/auth/users/{teacher_user.id}/', {
            'role': 'admin'
        })
        assert response.status_code == 200
        teacher_user.refresh_from_db()
        assert teacher_user.role == 'teacher'
