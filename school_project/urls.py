
from django.contrib import admin
from django.urls import path
from django.contrib.auth.views import LogoutView
from django.conf import settings
from django.conf.urls.static import static

from school import views


urlpatterns = [

    # ==================================
    # DJANGO ADMIN
    # ==================================

    path("admin/", admin.site.urls),


    # ==================================
    # PUBLIC HOMEPAGE
    # ==================================

    path("", views.home, name="home"),


    # ==================================
    # ROLE BASED LOGIN
    # ==================================

    path(
        "admin-login/",
        views.admin_login,
        name="admin_login"
    ),

    path(
        "teacher-login/",
        views.teacher_login,
        name="teacher_login"
    ),

    path(
        "student-login/",
        views.student_login,
        name="student_login"
    ),


    # ==================================
    # LOGOUT
    # ==================================

    path(
        "accounts/logout/",
        LogoutView.as_view(),
        name="logout"
    ),


    # ==================================
    # ADMIN DASHBOARD
    # ==================================

    path(
        "dashboard/",
        views.dashboard,
        name="dashboard"
    ),


    # ==================================
    # TEACHER DASHBOARD
    # ==================================

    path(
        "teacher-dashboard/",
        views.teacher_dashboard,
        name="teacher_dashboard"
    ),


    # ==================================
    # STUDENT DASHBOARD
    # ==================================

    path(
        "student-dashboard/",
        views.student_dashboard,
        name="student_dashboard"
    ),


    # ==================================
    # ADMIN MANAGEMENT MODULES
    # ==================================

    path(
        "modules/<slug:module>/",
        views.module_list,
        name="module_list"
    ),


    # ==================================
    # STUDENT DETAILS
    # ==================================

    path(
        "students/<int:pk>/",
        views.student_detail,
        name="student_detail"
    ),
    path("parent-login/",
          views.parent_login, 
          name="parent_login"),
    path("parent-dashboard/", 
         views.parent_dashboard, 
         name="parent_dashboard"),

]


# ==================================
# MEDIA FILE CONFIGURATION
# ==================================

if settings.DEBUG:

    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
