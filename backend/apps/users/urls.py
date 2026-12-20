from django.urls import path
from . import views

urlpatterns = [
    path("users/register/", views.register, name="user_register"),
    path("users/login/", views.login_view, name="user_login"),
    path("users/logout/", views.logout_view, name="user_logout"),
    path("users/", views.user_list, name="user_list"),  # 仅管理员，用于 TC-U-4-1/4-2
    path("users/me/", views.me_or_update, name="user_me"),
    path("users/change-password/", views.change_password, name="user_change_password"),
    path("users/forgot-password/", views.forgot_password, name="user_forgot_password"),  # U-7 预留
]
