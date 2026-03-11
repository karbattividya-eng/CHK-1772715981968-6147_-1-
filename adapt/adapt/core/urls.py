from django.contrib import admin
from django.urls import path,include
from . import views

urlpatterns = [
    path("",views.home,name="home"),
    path("login/",views.login_view,name="login"),
    path('signup/', views.signup_view, name='signup'),
    path("dashboard/",views.dashboard,name='dashboard'),
    path('logout/', views.logout_view, name='logout'),

    path("api/alert/", views.alert_api, name="alert_api"),
]