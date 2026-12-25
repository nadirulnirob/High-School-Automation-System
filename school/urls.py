from django.urls import path
from . import views
urlpatterns = [
    path("admin/", admin.site.urls),

    path(
        "accounts/login/",
        auth_views.LoginView.as_view(
            template_name="registration/login.html"
        ),
        name="login"
    ),

    path(
        "accounts/logout/",
        auth_views.LogoutView.as_view(),
        name="logout"
    ),

    path("", views.home, name="home"),

    path("dashboard/", views.dashboard, name="dashboard"),

    path(
        "modules/<slug:module>/",
        views.module_list,
        name="module_list"
    ),

    path(
        "students/<int:pk>/",
        views.student_detail,
        name="student_detail"
    ),
]