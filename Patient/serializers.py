from rest_framework import serializers
from .models import CustomUser
from django.contrib.auth import authenticate
from rest_framework import serializers

class Registrationserializer(serializers.ModelSerializer):
    password=serializers.CharField(
        write_only=True,
        required=True
    )

    class Meta:
        model=CustomUser
        fields=['id','email','phone_number','password']

    def create(self, validated_data):
        return CustomUser.objects.create_user(**validated_data)

class LoginSerializer(serializers.Serializer):
    email=serializers.EmailField()
    password=serializers.CharField(write_only=True)

    def validate(self,attrs):
        email=attrs.get('email')
        password=attrs.get('password')
        user=authenticate(
            request=self.context.get('request'),
            email=email,
            password=password
        )

        if not user:
            raise serializers.Validation_error(
                "Invalid email or password"
            )
        attrs['user']=user
        return attrs
class VerifyOTPSerializer(serializers.Serializer):
    challenge_id=serializers.CharField(
        required=True
    )
    otp=serializers.CharField(
        required=True,
        min_length=6,
        max_length=6
    )

    def validate_otp(self,value):
        if not value.isdigit():
            raise serializers.ValidationError(
                "OTP must contain only 6 digits"
            )
        return value

class ProfileUploadSerializer(serializers.ModelSerializer):
    class Meta:
        model=CustomUser
        fields=['profile_picture','resume']

class LogoutSerializer(serializers.Serializer):
    refresh=serializers.CharField(required=True)