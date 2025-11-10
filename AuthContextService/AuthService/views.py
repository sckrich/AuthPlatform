from rest_framework import status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics
from django.db.models import Q
from .models import Service, Permission, Application
from .serializers import (
    ServiceSerializer, PermissionSerializer, ApplicationSerializer, 
    ApplicationCreateSerializer, CustomUserSerializer
)
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiParameter, OpenApiTypes

@extend_schema_view(
    get=extend_schema(
        summary="Профиль",
        description="Получить профиль текущего пользователя",
        responses={200: CustomUserSerializer}
    ),
    put=extend_schema(
        summary="Обновить профиль", 
        description="Обновить профиль текущего пользователя",
        request=CustomUserSerializer,
        responses={200: CustomUserSerializer}
    ),
    patch=extend_schema(
        summary="Частично обновить профиль",
        description="Частично обновить профиль текущего пользователя", 
        request=CustomUserSerializer,
        responses={200: CustomUserSerializer}
    )
)
class UserProfileView(generics.RetrieveUpdateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = CustomUserSerializer
    
    def get_object(self):
        return self.request.user

class UserAvatarUpdateView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    @extend_schema(
        summary="Обновить аватарку",
        description="Обновление аватарки пользователя",
        request={
            'multipart/form-data': {
                'type': 'object',
                'properties': {
                    'avatar': {
                        'type': 'string',
                        'format': 'binary',
                        'description': 'Файл изображения для аватарки'
                    }
                }
            }
        },
        responses={200: CustomUserSerializer}
    )
    def patch(self, request, *args, **kwargs):
        user = request.user
        
        if 'avatar' not in request.FILES:
            return Response(
                {'error': 'The avatar file is not provided'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        avatar_file = request.FILES['avatar']
        
        if avatar_file.size > 5 * 1024 * 1024:
            return Response(
                {'error': 'The file size should not exceed 5MB'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        allowed_types = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
        if avatar_file.content_type not in allowed_types:
            return Response(
                {'error': 'Unsupported file format. Use JPEG, PNG, GIF, or WebP'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user.avatar = avatar_file
        user.save()
        
        serializer = CustomUserSerializer(user)
        return Response(serializer.data)

@extend_schema(tags=['Сервисы'])
class ServiceListView(APIView):
    @extend_schema(
        summary="Получить список сервисов",
        description="Получить список всех активных сервисов",
        responses={200: ServiceSerializer(many=True)}
    )
    def get(self, request):
        services = Service.objects.filter(is_active=True)
        serializer = ServiceSerializer(services, many=True)
        return Response(serializer.data)
    
    @extend_schema(
        summary="Создать сервис",
        description="Создать новый сервис (только для админов платформы)",
        request=ServiceSerializer,
        responses={
            201: ServiceSerializer,
            403: "Доступ запрещен"
        }
    )
    def post(self, request):
        if request.user.role != 'platform_admin':
            return Response({'error': 'Forbidden'}, status=403)
        
        serializer = ServiceSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(created_by=request.user)
            return Response(serializer.data, status=201)
        return Response(serializer.errors, status=400)

@extend_schema(tags=['Заявки'])
class ApplicationView(APIView):
    @extend_schema(
        summary="Подать заявку",
        description="Подать заявку на доступ к сервису",
        request=ApplicationCreateSerializer,
        responses={
            201: ApplicationSerializer,
            404: "Сервис не найден"
        }
    )
    def post(self, request, service_id):
        service = get_object_or_404(Service, id=service_id, is_active=True)
        
        serializer = ApplicationCreateSerializer(data=request.data)
        if serializer.is_valid():
            application = serializer.save(
                user=request.user,
                service=service
            )
            return_serializer = ApplicationSerializer(application)
            return Response(return_serializer.data, status=201)
        return Response(serializer.errors, status=400)

@extend_schema(tags=['Заявки'])
class ApplicationListView(generics.ListAPIView):
    serializer_class = ApplicationSerializer
    
    @extend_schema(
        summary="Получить список заявок", 
        description="Получить список заявок (доступ зависит от роли пользователя)",
        responses={200: ApplicationSerializer(many=True)}
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
    def get_queryset(self):
        user = self.request.user
        
        if user.role == 'platform_admin':
            return Application.objects.all()
        
        elif user.role == 'service_admin':
            admin_services = Permission.objects.filter(
                user=user, 
                role='admin'
            ).values_list('service_id', flat=True)
            return Application.objects.filter(service_id__in=admin_services)
        
        else:
            return Application.objects.filter(user=user)

@extend_schema(tags=['Заявки'])
class ApplicationDetailView(generics.RetrieveAPIView):
    serializer_class = ApplicationSerializer
    
    @extend_schema(
        summary="Получить заявку по ID",
        description="Получить детальную информацию о заявке",
        responses={
            200: ApplicationSerializer,
            404: "Заявка не найдена",
            403: "Доступ запрещен"
        }
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
    def get_queryset(self):
        user = self.request.user
        
        if user.role == 'platform_admin':
            return Application.objects.all()
        elif user.role == 'service_admin':
            admin_services = Permission.objects.filter(
                user=user, 
                role='admin'
            ).values_list('service_id', flat=True)
            return Application.objects.filter(service_id__in=admin_services)
        else:
            return Application.objects.filter(user=user)

@extend_schema(tags=['Заявки'])
class ApplicationApproveView(APIView):
    @extend_schema(
        summary="Одобрить заявку",
        description="Одобрить заявку на доступ к сервису",
        responses={
            200: ApplicationSerializer,
            403: "Доступ запрещен",
            404: "Заявка не найдена"
        }
    )
    def post(self, request, application_id):
        application = get_object_or_404(Application, id=application_id)
        
        is_service_admin = Permission.objects.filter(
            user=request.user,
            service=application.service,
            role='admin'
        ).exists()
        
        if not is_service_admin and request.user.role != 'platform_admin':
            return Response({'error': 'Forbidden'}, status=403)
        
        application.status = 'approved'
        application.processed_at = timezone.now()
        application.processed_by = request.user
        application.save()
        
        Permission.objects.get_or_create(
            user=application.user,
            service=application.service,
            defaults={'role': 'user'}
        )
        
        serializer = ApplicationSerializer(application)
        return Response(serializer.data)
    