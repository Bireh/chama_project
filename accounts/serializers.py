"""
Serializers for accounts app - User, Profile, Registration
"""
from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Profile


class ProfileSerializer(serializers.ModelSerializer):
    """Serializer for user profile"""
    total_contributions = serializers.ReadOnlyField()
    active_loans = serializers.ReadOnlyField()
    
    class Meta:
        model = Profile
        fields = ['id', 'phone_number', 'id_number', 'profile_picture', 'date_joined_chama', 'total_contributions', 'active_loans']
        read_only_fields = ['date_joined_chama']


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model"""
    profile = ProfileSerializer(read_only=True)
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'profile', 'is_staff']
        read_only_fields = ['is_staff']


class RegisterSerializer(serializers.ModelSerializer):
    """Serializer for user registration"""
    password = serializers.CharField(write_only=True, min_length=8)
    password2 = serializers.CharField(write_only=True, min_length=8)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password', 'password2']
    
    def validate(self, data):
        if data['password'] != data['password2']:
            raise serializers.ValidationError("Passwords do not match")
        return data
    
    def create(self, validated_data):
        validated_data.pop('password2')
        user = User.objects.create_user(**validated_data)
        return user


class ProfileUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating profile"""
    class Meta:
        model = Profile
        fields = ['phone_number', 'id_number', 'profile_picture']
