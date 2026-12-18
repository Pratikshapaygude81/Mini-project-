from django.shortcuts import render
from rest_framework import generics,status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from .serializers import Registrationserializer
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import LoginSerializer
from .otp_service import create_and_send_otp
from .serializers import VerifyOTPSerializer
from .otp_service import verify_otp
from .models import CustomUser
# Create your views here.
class RegisterView(generics.CreateAPIView):
    serializer_class=Registrationserializer
    permission_class=[AllowAny]

    def create(self,request,*args,**kwargs):
        serializer=self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(
            {
                "message":"User registered successfully!",
                "data":serializer.data
            },
            status=status.HTTP_201_CREATED
        )

class LoginView(generics.GenericAPIView):
    serializer_class=LoginSerializer
    permission_class=[AllowAny]

    def post(self,request):
        serializer=self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user= serializer.validated_data['user']

        try:
            challenge_id=create_and_send_otp(user)

        except Exception:
            return Response(
                {
                    "message":"unable to send otp. please try again later"
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )
        return Response(
            {
                "message":"OTP sent successfully",
                "otp_required":True,
                "challenge_id":challenge_id
            },
            status=status.HTTP_200_OK
        )

class VerifyOTPView(generics.GenericAPIView):
    serializer_class=VerifyOTPSerializer
    permission_class=[AllowAny]

    def post(self,request):
        serializer=self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        challenge_id=serializer.validated_data['challenge_id']
        otp=serializer.validated_data['otp']
        result =verify_otp(challenge_id,otp)
        if result=="expired":
            return Response(
                {
                    "message":"otp has expired or is invalid"
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        if result=="invalid":
            return Response(
                {
                    "message":"Invalid otp"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if result=="locked":
            return Response(
                {
                    "message":"maximum otp limit exceeded"
                },
                status=status.HTTP_403_FORBIDDEN
            )
        if result=="retry":
            return Response(
                {
                    "message":"please try again"
                },
                status=status.HTTP_409_CONFLICT
            )
        if isinstance(result, tuple) and result[0] == "verified":
            user_id = result[1]

            user = CustomUser.objects.filter(
            id=user_id,
            is_active=True
            ).first()

            if not user:
             return Response(
            {"message": "User not found or inactive"},
            status=status.HTTP_400_BAD_REQUEST
        )

        refresh = RefreshToken.for_user(user)

        return Response({
        "message": "OTP verified successfully",
        "refresh": str(refresh),
        "access": str(refresh.access_token)
    }, status=status.HTTP_200_OK)