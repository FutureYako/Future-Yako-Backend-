from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from . import views

# Create a router for ViewSets
router = DefaultRouter()
router.register(r'regions', views.RegionViewSet, basename='region')
router.register(r'universities', views.UniversityViewSet, basename='university')

urlpatterns = [
    # JWT Authentication endpoints
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # Registration and verification endpoints
    path('api/register/', views.RegisterView.as_view(), name='register'),
    path('api/verify-phone/', views.verify_phone, name='verify_phone'),
    path('api/resend-verification-code/', views.resend_verification_code, name='resend_verification_code'),
    
    # Profile information endpoint (Phase 2)
    path('api/profile-information/', views.profile_information, name='profile_information'),
    
    # Include router URLs for regions and universities
    path('api/', include(router.urls)),
]