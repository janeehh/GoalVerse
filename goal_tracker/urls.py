from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from goals import views as goal_views

urlpatterns = [
    path('admin/', admin.site.urls),

    # ── django-allauth (handles /accounts/google/login/ etc.) ──
    path('accounts/', include('allauth.urls')),

    # ── Standard login / logout ──────────────────────────────
    path('login/',  auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('signup/', goal_views.signup_view, name='signup'),

    # ── App ──────────────────────────────────────────────────
    path('', include('goals.urls')),
]