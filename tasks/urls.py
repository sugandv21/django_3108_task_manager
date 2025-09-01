from django.urls import path
from django.contrib.auth import views as auth_views
from .views import (
    TaskListView, TaskDetailView, home,
    task_create, task_edit, task_delete, task_complete,
    register
)

urlpatterns = [
    path("", home, name="home"), 
    path("tasks/", TaskListView.as_view(), name="task_list"),
    path("task/<int:pk>/", TaskDetailView.as_view(), name="task_detail"),
    path("task/new/", task_create, name="task_create"),
    path("task/<int:pk>/edit/", task_edit, name="task_edit"),
    path("task/<int:pk>/delete/", task_delete, name="task_delete"),
    path("task/<int:pk>/complete/", task_complete, name="task_complete"),

    path("accounts/login/", auth_views.LoginView.as_view(template_name="tasks/layout/login.html"), name="login"),
    path("accounts/logout/", auth_views.LogoutView.as_view(template_name="tasks/layout/logged_out.html"), name="logout"),
    path("register/", register, name="register"),
]
