from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Service, Permission, Application, AuthorizationCode

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('email', 'username', 'role', 'date_of_birth', 'is_staff')
    list_filter = ('role', 'is_staff', 'is_superuser')
    fieldsets = UserAdmin.fieldsets + (
        ('Дополнительная информация', {
            'fields': ('date_of_birth', 'role')
        }),
    )

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('name', 'url', 'client_id', 'created_by', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'url', 'client_id')
    readonly_fields = ('client_id', 'client_secret', 'created_at')

@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    list_display = ('user', 'service', 'role', 'granted_at')
    list_filter = ('role', 'granted_at')
    search_fields = ('user__email', 'service__name')

@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('user', 'service', 'status', 'created_at', 'processed_at')
    list_filter = ('status', 'created_at')
    search_fields = ('user__email', 'service__name')

@admin.register(AuthorizationCode)
class AuthorizationCodeAdmin(admin.ModelAdmin):
    list_display = ('code', 'user', 'service', 'used', 'expires_at', 'created_at')
    list_filter = ('used', 'expires_at')
    search_fields = ('code', 'user__email', 'service__name')
    readonly_fields = ('code', 'created_at')