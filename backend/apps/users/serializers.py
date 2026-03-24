from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth import get_user_model

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """
    用户序列化器
    用于用户信息的序列化和反序列化
    """
    role_display = serializers.CharField(
        source='get_role_display',
        read_only=True
    )

    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'role', 'role_display',
            'phone', 'region', 'company', 'created_at',
            'is_staff', 'is_superuser'
        ]
        read_only_fields = ['id', 'created_at', 'is_staff', 'is_superuser']


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    自定义 JWT 序列化器，登录时返回用户信息
    """
    def validate(self, attrs):
        data = super().validate(attrs)
        user = self.user
        data['user'] = {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'role': user.role,
            'is_staff': user.is_staff,
            'is_superuser': user.is_superuser,
        }
        return data


class RegisterSerializer(serializers.ModelSerializer):
    """
    用户注册序列化器
    处理用户注册请求，验证密码并创建用户
    """
    password = serializers.CharField(write_only=True, min_length=6)
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = [
            'username',
            'password',
            'password_confirm',
            'role',
            'phone',
            'region',
            'company',
        ]

    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError('两次输入的密码不一致')

        allowed_roles = ['cooperative', 'buyer']
        if data.get('role') not in allowed_roles:
            raise serializers.ValidationError('仅允许注册为合作社或采购商')

        return data

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user
