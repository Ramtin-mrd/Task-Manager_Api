import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status


@pytest.mark.django_db
class TestAuthenticationViews:
    def setup_method(self):
        self.client = APIClient()

    def test_user_registration(self):
        """Test user registration endpoint."""
        response = self.client.post('/api/auth/register/', {
            'username': 'testuser',
            'email': 'testuser@example.com',
            'password': 'securepass123',
            'password_confirm': 'securepass123',
        })
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['user']['username'] == 'testuser'
        assert 'access' in response.data
        assert 'refresh' in response.data

    def test_registration_password_mismatch(self):
        """Test registration with mismatched passwords."""
        response = self.client.post('/api/auth/register/', {
            'username': 'testuser',
            'email': 'testuser@example.com',
            'password': 'securepass123',
            'password_confirm': 'differentpass',
        })
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_user_login(self):
        """Test user login endpoint."""
        User.objects.create_user(
            username='testuser',
            email='testuser@example.com',
            password='securepass123'
        )
        response = self.client.post('/api/auth/login/', {
            'username': 'testuser',
            'password': 'securepass123',
        })
        assert response.status_code == status.HTTP_200_OK
        assert 'access' in response.data
        assert 'refresh' in response.data

    def test_token_refresh(self):
        """Test token refresh endpoint."""
        user = User.objects.create_user(
            username='testuser',
            email='testuser@example.com',
            password='securepass123'
        )
        login_response = self.client.post('/api/auth/login/', {
            'username': 'testuser',
            'password': 'securepass123',
        })
        refresh_token = login_response.data['refresh']

        refresh_response = self.client.post('/api/auth/refresh/', {
            'refresh': refresh_token,
        })
        assert refresh_response.status_code == status.HTTP_200_OK
        assert 'access' in refresh_response.data

    def test_current_user_authenticated(self):
        """Test getting current user details when authenticated."""
        user = User.objects.create_user(
            username='testuser',
            email='testuser@example.com',
            password='securepass123'
        )
        login_response = self.client.post('/api/auth/login/', {
            'username': 'testuser',
            'password': 'securepass123',
        })
        access_token = login_response.data['access']

        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
        response = self.client.get('/api/auth/me/')
        assert response.status_code == status.HTTP_200_OK
        assert response.data['username'] == 'testuser'

    def test_current_user_unauthenticated(self):
        """Test getting current user details when not authenticated."""
        response = self.client.get('/api/auth/me/')
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
