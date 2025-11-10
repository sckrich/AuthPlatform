from django.urls import path
from . import views

urlpatterns = [
    path('services/', views.ServiceListView.as_view(), name='service-list'),
    path('services/<int:service_id>/apply/', views.ApplicationView.as_view(), name='application-create'),
    path('applications/<int:application_id>/approve/', views.ApplicationApproveView.as_view(), name='application-approve'),
    path('applications/', views.ApplicationListView.as_view(), name='application-list'),
    path('applications/<int:pk>/', views.ApplicationDetailView.as_view(), name='application-detail'),
    path('user/profile/', views.UserProfileView.as_view(), name='user-profile'),
    path('user/avatar/', views.UserAvatarUpdateView.as_view(), name='user-avatar-update'),
]