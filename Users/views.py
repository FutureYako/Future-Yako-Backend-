from rest_framework import status, generics, viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.conf import settings
from datetime import timedelta
from .models import PhoneVerification, Region, University
from .serializers import (
    RegistrationSerializer,
    PhoneVerificationSerializer,
    ResendVerificationCodeSerializer,
    RegionSerializer,
    UniversitySerializer,
    ProfileInformationSerializer
)
from .sms_service import SMSService, generate_verification_code
import logging

logger = logging.getLogger(__name__)
User = get_user_model()


class RegisterView(generics.CreateAPIView):
    """
    API endpoint for user registration (Step 1)
    """
    queryset = User.objects.all()
    permission_classes = [AllowAny]
    serializer_class = RegistrationSerializer
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # Generate and send verification code
        verification_code = generate_verification_code()
        
        # Create PhoneVerification record
        phone_verification = PhoneVerification.objects.create(
            user=user,
            phone_number=user.phone_number,
            verification_code=verification_code
        )
        
        # Send SMS
        try:
            SMSService.send_verification_code(user.phone_number, verification_code)
        except Exception as e:
            logger.error(f"Failed to send verification code: {str(e)}")
            # Continue even if SMS fails - user can request resend
        
        return Response({
            'message': 'Registration successful. Please verify your phone number.',
            'user_id': user.id,
            'phone_number': user.phone_number,
            'verification_code': verification_code if settings.DEBUG else None,  # Only in dev mode
        }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([AllowAny])
def verify_phone(request):
    """
    API endpoint for phone number verification (Step 2)
    """
    serializer = PhoneVerificationSerializer(data=request.data)
    
    if serializer.is_valid():
        user = serializer.validated_data['user']
        verification = serializer.validated_data['verification']
        
        return Response({
            'message': 'Phone number verified successfully.',
            'user_id': user.id,
            'phone_number': user.phone_number,
            'is_phone_verified': user.is_phone_verified
        }, status=status.HTTP_200_OK)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def resend_verification_code(request):
    """
    API endpoint for resending verification code
    """
    serializer = ResendVerificationCodeSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    phone_number = serializer.validated_data['phone_number']
    
    try:
        user = User.objects.get(phone_number=phone_number)
    except User.DoesNotExist:
        return Response({
            'error': 'User with this phone number does not exist.'
        }, status=status.HTTP_404_NOT_FOUND)
    
    # Check if already verified
    if user.is_phone_verified:
        return Response({
            'error': 'Phone number is already verified.'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # Generate new verification code
    verification_code = generate_verification_code()
    
    # Create new PhoneVerification record
    phone_verification = PhoneVerification.objects.create(
        user=user,
        phone_number=user.phone_number,
        verification_code=verification_code
    )
    
    # Send SMS
    try:
        SMSService.send_verification_code(user.phone_number, verification_code)
        return Response({
            'message': 'Verification code sent successfully.',
            'phone_number': user.phone_number,
            'verification_code': verification_code if settings.DEBUG else None,  # Only in dev mode
        }, status=status.HTTP_200_OK)
    except Exception as e:
        logger.error(f"Failed to send verification code: {str(e)}")
        return Response({
            'error': 'Failed to send verification code. Please try again.',
            'verification_code': verification_code if settings.DEBUG else None,  # Only in dev mode
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class RegionViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint for listing regions
    """
    queryset = Region.objects.all()
    serializer_class = RegionSerializer
    permission_classes = [AllowAny]


class UniversityViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint for listing universities
    """
    queryset = University.objects.all()
    serializer_class = UniversitySerializer
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        """
        Optionally filter universities by region
        """
        queryset = University.objects.all()
        region = self.request.query_params.get('region', None)
        if region is not None:
            queryset = queryset.filter(region__name__icontains=region)
        return queryset


@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def profile_information(request):
    """
    API endpoint for updating profile information (Phase 2)
    This endpoint is accessed after phone verification
    """
    try:
        user = request.user
    except:
        return Response({
            'error': 'User not authenticated.'
        }, status=status.HTTP_401_UNAUTHORIZED)
    
    # Check if phone is verified (prerequisite for this phase)
    if not user.is_phone_verified:
        return Response({
            'error': 'Phone number must be verified before updating profile information.'
        }, status=status.HTTP_403_FORBIDDEN)
    
    # Initialize serializer with current user data
    serializer = ProfileInformationSerializer(user, data=request.data, partial=request.method == 'PATCH')
    
    if serializer.is_valid():
        updated_user = serializer.save()
        
        return Response({
            'message': 'Profile information updated successfully.',
            'user': {
                'id': updated_user.id,
                'email': updated_user.email,
                'phone_number': updated_user.phone_number,
                'user_type': updated_user.user_type,
                'first_name': updated_user.first_name,
                'last_name': updated_user.last_name,
                'date_of_birth': updated_user.date_of_birth,
                'registration_number': updated_user.registration_number,
                'university': updated_user.university,
                'company_name': updated_user.company_name,
                'region': updated_user.region,
                'country': updated_user.country,
                'is_phone_verified': updated_user.is_phone_verified,
            }
        }, status=status.HTTP_200_OK)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)