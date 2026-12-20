from django.urls import path

from .views import (
    RegisterView,
    LoginView,
    RefreshView,
    LogoutView,
    CurrentUserView,
    UserProfileView,
)


urlpatterns = [

    path(
        "register/",
        RegisterView.as_view(),
        name="register"
    ),

    path(
        "login/",
        LoginView.as_view(),
        name="login"
    ),

    path(
        "refresh/",
        RefreshView.as_view(),
        name="token_refresh"
    ),

    path(
        "logout/",
        LogoutView.as_view(),
        name="logout"
    ),

    path(
        "me/",
        CurrentUserView.as_view(),
        name="current_user"
    ),
    
    path(
        "profile/",
        UserProfileView.as_view(),
        name="user_profile"
    ),
]
