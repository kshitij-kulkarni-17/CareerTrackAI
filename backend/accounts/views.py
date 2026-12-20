from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework.throttling import ScopedRateThrottle
from rest_framework import status

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from rest_framework.permissions import IsAuthenticated

from rest_framework.generics import GenericAPIView

from .serializers import RegisterSerializer,LoginSerializer,UserSerializer,LogoutSerializer,UserProfileSerializer


class RegisterView(APIView):

    permission_classes = [AllowAny]

    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "registration"

    def post(self, request):

        serializer = RegisterSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        serializer.save()

        return Response(
            {
                "message": "User registered successfully",
                "user": serializer.data
            },
            status=status.HTTP_201_CREATED
        )

class LoginView(TokenObtainPairView):

    serializer_class = LoginSerializer

    permission_classes = [AllowAny]

    throttle_classes = [ScopedRateThrottle]

    throttle_scope = "login"


class RefreshView(TokenRefreshView):

    permission_classes = [AllowAny]

    throttle_classes = [ScopedRateThrottle]

    throttle_scope = "token_refresh"

class LogoutView(APIView):

    permission_classes = [IsAuthenticated]

    throttle_classes = [ScopedRateThrottle]

    throttle_scope = "logout"

    def post(self, request):

        serializer = LogoutSerializer(
            data=request.data,
            context={"request": request}
        )

        serializer.is_valid(
            raise_exception=True
        )

        serializer.save()

        return Response(
            {
                "message": "Logout successful"
            },
            status=status.HTTP_200_OK
        )


class CurrentUserView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        serializer = UserSerializer(
            request.user
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )


class UserProfileView(GenericAPIView):

    serializer_class = UserProfileSerializer

    permission_classes = [IsAuthenticated]

    def get_object(self):

        user = self.request.user

        self.check_object_permissions(
            self.request,
            user
        )

        return user

    def get(self, request, *args, **kwargs):

        user = self.get_object()

        serializer = self.get_serializer(user)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    def patch(self, request, *args, **kwargs):

        user = self.get_object()

        serializer = self.get_serializer(
            user,
            data=request.data,
            partial=True
        )

        serializer.is_valid(
            raise_exception=True
        )

        serializer.save()

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )
