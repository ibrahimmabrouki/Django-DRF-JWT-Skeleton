from django.urls import path
from .views import RegisterView, LoginView, LogoutView, RefreshTokenView, MeView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register_user'),
    path('login/', LoginView.as_view(), name='login_user'),
    path('logout/', LogoutView.as_view(), name='logout_user'),
    path('refresh-token/', RefreshTokenView.as_view(), name='refresh-token'),  # ✅ comma here
    path('current/', MeView.as_view(), name='current_user'),
]