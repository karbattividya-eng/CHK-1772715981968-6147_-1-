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
    path("api/latest/", views.latest_data),
    path("api/incidents/", views.incident_list),

    path('profile/', views.profile_view, name='profile'),
    path('contacts/', views.contacts_view, name='contacts'),
    path('contacts/add/', views.add_contact, name='add_contact'),
    path('contacts/edit/<int:pk>/', views.edit_contact, name='edit_contact'),
    path('contacts/delete/<int:pk>/', views.delete_contact, name='delete_contact'),
]