from django.urls import path
from .views import SignUpView, ProfileView, admin_dashboard

urlpatterns = [
    path("signup/", SignUpView.as_view(), name="signup"),
    path("profile/", ProfileView.as_view(), name="profile"),
    path("admin-panel/", admin_dashboard, name="admin_dashboard"),
]