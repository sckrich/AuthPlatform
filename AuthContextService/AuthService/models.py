from django.contrib.auth.models import AbstractUser
from django.db import models
import secrets
from django.utils import timezone

class User(AbstractUser):
    ROLE_CHOICES = (
        ('user', 'Пользователь'),
        ('platform_admin', 'Админ платформы'),
    )
    
    email = models.EmailField(unique=True)
    date_of_birth = models.DateField(null=True, blank=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='user')
    created_at = models.DateTimeField(auto_now_add=True)
    
    first_name = models.CharField(max_length=30, verbose_name='Имя')
    last_name = models.CharField(max_length=30, verbose_name='Фамилия')
    patronymic = models.CharField(max_length=30, verbose_name='Отчество')
    
    phone_number = models.CharField(max_length=20, blank=True, null=True, verbose_name='Номер телефона')
    bio = models.TextField(max_length=500, blank=True, null=True, verbose_name='О себе')
    city = models.CharField(max_length=50, blank=True, null=True, verbose_name='Город')
    
    avatar = models.ImageField(
        upload_to='avatars/%Y/%m/%d/',
        null=True,
        blank=True,
        verbose_name='Аватар',
        help_text='Загрузите изображение для аватарки'
    )
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name', 'patronymic']
    
    def __str__(self):
        return self.email
    

class Service(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    url = models.URLField()
    client_id = models.CharField(max_length=100, unique=True)  
    client_secret = models.CharField(max_length=255)  
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_services')  
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def save(self, *args, **kwargs):
        if not self.client_id:
            self.client_id = secrets.token_urlsafe(32)
        if not self.client_secret:
            self.client_secret = secrets.token_urlsafe(64)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.name

class Permission(models.Model):
    ROLE_CHOICES = (
        ('user', 'Пользователь'),
        ('admin', 'Админ сервиса'), 
    )
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='service_permissions')
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='user_permissions')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='user')
    granted_at = models.DateTimeField(auto_now_add=True)
    granted_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='granted_permissions')  
    
    class Meta:
        unique_together = ['user', 'service']
    
    def __str__(self):
        return f"{self.user.email} - {self.service.name} ({self.role})"

class Application(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Ожидает'),
        ('approved', 'Одобрена'),
        ('rejected', 'Отклонена'),
    )
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applications')
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='applications')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    message = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    processed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='processed_applications')
    
    class Meta:
        unique_together = ['user', 'service']
    
    def __str__(self):
        return f"{self.user.email} - {self.service.name} ({self.status})"

class AuthorizationCode(models.Model):
    code = models.CharField(max_length=255, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    service = models.ForeignKey(Service, on_delete=models.CASCADE)
    redirect_uri = models.URLField()
    expires_at = models.DateTimeField()
    used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def is_valid(self):
        return not self.used and self.expires_at > timezone.now()
    
    def __str__(self):
        return f"{self.code} - {self.user.email}"