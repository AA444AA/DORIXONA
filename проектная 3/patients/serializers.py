from django.contrib.auth.models import User
from rest_framework import serializers

from .models import Profile


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = ['phone', 'birthday', 'gender', 'address']


class UserSerializer(serializers.ModelSerializer):
    profile = ProfileSerializer(required=False)
    is_moderator = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email', 'profile',
                  'is_staff', 'is_superuser', 'is_moderator']
        read_only_fields = ['username', 'is_staff', 'is_superuser']

    def get_is_moderator(self, obj):
        return obj.is_superuser or obj.groups.filter(name='Модератор').exists()

    def update(self, instance, validated_data):
        profile_data = validated_data.pop('profile', None)
        for key, value in validated_data.items():
            setattr(instance, key, value)
        instance.save()
        if profile_data:
            profile, _ = Profile.objects.get_or_create(user=instance)
            for key, value in profile_data.items():
                setattr(profile, key, value)
            profile.save()
        return instance


class SignUpSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    phone = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = User
        fields = ['username', 'password', 'first_name', 'last_name', 'email', 'phone']

    def validate_username(self, value):
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError('Такой логин уже занят.')
        return value

    def create(self, validated_data):
        phone = validated_data.pop('phone', '')
        user = User.objects.create_user(**validated_data)
        Profile.objects.create(user=user, phone=phone)
        return user
