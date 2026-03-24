from django.urls import path, include
from . import views
urlpatterns = [
    path("login/", views.login , name="login"),
    path("logout/", views.logout , name="logout"),
    path("signup/", views.signup , name="signup"),
    path("", views.dashboard , name="dashboard"),
    path("create/", views.createTodo , name="create-todo"),
    path("<int:todo_id>/completed/", views.completed , name="completed"),
    path("<int:todo_id>/update/", views.updateTodo , name="update-todo"),
    path("<int:todo_id>/delete/", views.delete , name="delete-todo"),
]

