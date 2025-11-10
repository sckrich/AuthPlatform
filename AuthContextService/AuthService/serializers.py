from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Service, Permission, Application

User = get_user_model()

class CustomUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name', 'patronymic', 
            'phone_number', 'city', 'date_of_birth', 'role', 'avatar', 'created_at'
        ]
        read_only_fields = ['id', 'role', 'created_at']


class ServiceSerializer(serializers.ModelSerializer):
    created_by_email = serializers.CharField(source='created_by.email', read_only=True)
    
    class Meta:
        model = Service
        fields = ('id', 'name', 'description', 'url', 'client_id', 'client_secret', 
                 'created_by', 'created_by_email', 'is_active', 'created_at')
        read_only_fields = ('client_id', 'client_secret', 'created_by', 'created_at')

class PermissionSerializer(serializers.ModelSerializer):
    user_email = serializers.CharField(source='user.email', read_only=True)
    service_name = serializers.CharField(source='service.name', read_only=True)
    
    class Meta:
        model = Permission
        fields = '__all__'

class ApplicationSerializer(serializers.ModelSerializer):
    user_email = serializers.CharField(source='user.email', read_only=True)
    service_name = serializers.CharField(source='service.name', read_only=True)
    service_url = serializers.CharField(source='service.url', read_only=True)
    
    class Meta:
        model = Application
        fields = '__all__'
        read_only_fields = ('created_at', 'processed_at', 'processed_by')

class ApplicationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Application
        fields = ('service', 'message')

class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    re_password = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = [
            'username', 'email', 'password', 're_password',
            'first_name', 'last_name', 'patronymic'
        ]
    
    def validate(self, attrs):
        # Проверяем, что пароли совпадают
        if attrs['password'] != attrs['re_password']:
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        return attrs
    
    def create(self, validated_data):
        # Убираем подтверждение пароля
        validated_data.pop('re_password')
        password = validated_data.pop('password')
        
        # Создаем пользователя
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        
        return user