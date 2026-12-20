from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError, transaction

from rest_framework import serializers

from rest_framework_simplejwt.serializers import (
    TokenObtainPairSerializer,
)
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.settings import api_settings

import re

from urllib.parse import urlsplit

from .models import Profile

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):

    email = serializers.EmailField(required=True)

    password = serializers.CharField(
        write_only=True,
        required=True,
        trim_whitespace=False,
        max_length=128
    )

    confirm_password = serializers.CharField(
        write_only=True,
        required=True,
        trim_whitespace=False,
        max_length=128
    )

    class Meta:
        model = User

        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "password",
            "confirm_password",
        ]

        read_only_fields = ["id"]

        extra_kwargs = {
            "first_name": {"required": True, "allow_blank": False},
            "last_name": {"required": True, "allow_blank": False},
        }

    def validate_email(self, value):

        email = value.strip().lower()

        if User.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError(
                "A user with this email already exists."
            )

        return email

    def validate(self, attrs):

        password = attrs["password"]
        confirm_password = attrs["confirm_password"]

        if password != confirm_password:
            raise serializers.ValidationError({
                "confirm_password": "Passwords do not match."
            })

        user = User(
            email=attrs["email"],
            first_name=attrs.get("first_name", ""),
            last_name=attrs.get("last_name", ""),
        )

        try:
            validate_password(password, user=user)

        except DjangoValidationError as error:
            raise serializers.ValidationError({
                "password": error.messages
            })

        return attrs

    def create(self, validated_data):

        validated_data.pop("confirm_password")

        try:
            with transaction.atomic():
                user = User.objects.create_user(
                    **validated_data
                )

        except IntegrityError:
            if User.objects.filter(
                email__iexact=validated_data["email"]
            ).exists():
                raise serializers.ValidationError({
                    "email": "A user with this email already exists."
                })

            raise

        return user

class UserSerializer(serializers.ModelSerializer):

    class Meta:
        model = User

        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
        ]

        read_only_fields = fields


class LoginSerializer(TokenObtainPairSerializer):

    def validate(self, attrs):

        attrs["email"] = attrs["email"].strip().lower()

        data = super().validate(attrs)

        data["user"] = UserSerializer(self.user).data

        data["message"] = "Login successful"

        return data

class LogoutSerializer(serializers.Serializer):

    refresh = serializers.CharField(
        write_only=True,
        trim_whitespace=False,
        max_length=4096,
    )

    def validate_refresh(self, value):

        try:
            token = RefreshToken(value)

        except TokenError:
            raise serializers.ValidationError(
                "Invalid, expired or blacklisted refresh token."
            )

        user = self.context["request"].user

        token_user_id = token.get(
            api_settings.USER_ID_CLAIM
        )

        current_user_id = getattr(
            user,
            api_settings.USER_ID_FIELD
        )

        if str(token_user_id) != str(current_user_id):

            raise serializers.ValidationError(
                "This refresh token does not belong to you."
            )

        return value

    def save(self, **kwargs):

        try:
            token = RefreshToken(
                self.validated_data["refresh"]
            )

            token.blacklist()

        except TokenError:

            raise serializers.ValidationError({
                "refresh": "Invalid or expired refresh token."
            })


class ProfileSerializer(serializers.ModelSerializer):

    class Meta:

        model = Profile

        fields = [
            "phone_number",
            "location",
            "education",
            "skills",
            "experience_years",
            "target_role",
            "linkedin_url",
            "github_url",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "created_at",
            "updated_at",
        ]

        extra_kwargs = {
            "skills": {
                "max_length": 2000
            },
            "experience_years": {
                "min_value": 0,
                "max_value": 60
            },
        }

    def validate_phone_number(self, value):

        if not value:
            return value

        normalized = re.sub(r"[\s()-]", "", value)

        if not re.fullmatch(
            r"\+?[0-9]{7,15}",
            normalized
        ):

            raise serializers.ValidationError(
                "Enter a valid phone number "
                "containing 7 to 15 digits."
            )

        return normalized

    def validate_linkedin_url(self, value):

        if not value:
            return value

        parsed = urlsplit(value)

        allowed_hosts = {
            "linkedin.com",
            "www.linkedin.com",
        }

        if (
            parsed.scheme != "https"
            or parsed.hostname not in allowed_hosts
            or parsed.username is not None
            or parsed.password is not None
        ):

            raise serializers.ValidationError(
                "Enter a valid HTTPS LinkedIn URL."
            )

        return value

    def validate_github_url(self, value):

        if not value:
            return value

        parsed = urlsplit(value)

        if (
            parsed.scheme != "https"
            or parsed.hostname != "github.com"
            or parsed.username is not None
            or parsed.password is not None
        ):

            raise serializers.ValidationError(
                "Enter a valid HTTPS GitHub URL."
            )

        return value


class UserProfileSerializer(serializers.ModelSerializer):

    profile = ProfileSerializer()

    class Meta:

        model = User

        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "profile",
        ]

        read_only_fields = [
            "id",
            "email",
        ]

    @transaction.atomic
    def update(self, instance, validated_data):

        profile_data = validated_data.pop(
            "profile",
            {}
        )

        instance = super().update(
            instance,
            validated_data
        )

        if profile_data:

            profile, _ = Profile.objects.get_or_create(
                user=instance
            )

            for attr, value in profile_data.items():

                setattr(profile, attr, value)

            profile.save()

        return instance
