from django.urls import path
from . import views, pages

urlpatterns = [
    path("", pages.main, name="main"),                              # index.php
    path("login/", views.login_view, name="login"),                 # login.php
    path("register/", views.register, name="u_insert"),             # u_insert.php (POST)
    path("signup/", pages.user_form, name="user_form"),             # user_form.php
    path("recipes/", pages.u_home, name="u_home"),                  # u_home.php
    path("dashboard/", pages.a_home, name="a_home"),                # a_home.php
    path("dashboard/add/", pages.rform, name="rform"),              # rform.php
    path("recipe/add/", views.recipe_add, name="rform_in"),         # rform_in.php (POST)
    path("recipe/delete/", views.recipe_delete, name="a_delete"),   # a_delete.php (POST)
    path("view/", views.view_recipe, name="view"),                  # view.php
    path("logout/", views.user_logout, name="u_logout"),
    path("admin-logout/", views.admin_logout, name="a_logout"),
]
