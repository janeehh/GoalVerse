from django.urls import path
from django.contrib.auth.views import LoginView, LogoutView
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('add/', views.add_goal, name='add_goal'),
    path('edit/<int:pk>/', views.edit_goal, name='edit_goal'),
    path('delete/<int:pk>/', views.delete_goal, name='delete_goal'),
    path('checkin/<int:pk>/', views.checkin, name='checkin'),
    path(
        'signup/',
        views.signup_view,
        name='signup'
    ),

    path(
        'login/',
        LoginView.as_view(
            template_name='registration/login.html'
        ),
        name='login'
    ),

    path(
        'logout/',
        LogoutView.as_view(),
        name='logout'
    ),
]