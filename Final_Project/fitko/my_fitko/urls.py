from django.urls import path
from . import views

urlpatterns = [
    path("", views.add_exercise, name="add_exercise"),
    path("home/", views.home, name="home"),
    path("register/", views.register, name="register"),
    path("login/", views.login_in, name="login"),
    path("logout/", views.logout_view, name="logout_view"),
    path("profile/", views.profile, name="profile"),
    path("while_exercise/", views.while_exercise, name="while_exercise" ),
    path("history/", views.history, name="history"),
    path("streak/", views.streak, name="streak"),
    path("settings/", views.my_fitko_settings, name="my_fitko_settings")
]