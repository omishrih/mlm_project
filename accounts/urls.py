from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = "accounts"

urlpatterns = [
    path("register/", views.register_view, name="register"),
    path("downline/", views.downline_view, name="downline"),
    path("downline/<int:user_id>/", views.downline_view, name="downline_for_user"),
    path('dashboard/', views.dashboard, name='dashboard'),

    path("login/", auth_views.LoginView.as_view(template_name="accounts/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(next_page="accounts:login"), name="logout"),
]
