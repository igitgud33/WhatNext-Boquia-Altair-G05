from django.urls import reverse_lazy
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render
from django.views.generic import CreateView, UpdateView
from .forms import CustomUserCreationForm, ProfileUpdateForm
from .models import CustomUser
from catalog.models import MediaItem, UserMedia

class SignUpView(CreateView):
    form_class = CustomUserCreationForm
    template_name = "registration/signup.html"
    success_url = reverse_lazy("login")

    def form_valid(self, form):
        messages.success(self.request, "Account created successfully! You may now log in.")
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, "Error! Please correct your credentials.")
        return super().form_invalid(form)

class ProfileView(LoginRequiredMixin, UpdateView):
    template_name = "accounts/profile.html"
    model = CustomUser
    form_class = ProfileUpdateForm
    success_url = reverse_lazy("profile")

    def get_object(self):
        return self.request.user


User = get_user_model()
def is_admin(user):
    return user.is_authenticated and user.role == "ADMIN"


@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    context = {
        "total_users": User.objects.filter(role="USER").count(),
        "total_admins": User.objects.filter(role="ADMIN").count(),
        "total_media": MediaItem.objects.count(),
        "total_backlog_entries": UserMedia.objects.count(),
        "recent_users": User.objects.order_by("-date_joined")[:5],
    }
    return render(request, "accounts/admin_dashboard.html", context)