from django.contrib.auth.mixins import (LoginRequiredMixin, UserPassesTestMixin)
from django.views.generic import TemplateView
from accounts.models import CustomUser
from django.shortcuts import render
from catalog.models import UserMedia

# Create your views here.
class AdminPaneView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = "dashboard/admin_panel.html"

    def test_func(self):
        user = self.request.user
        return user.role == CustomUser.Role.ADMIN

class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "dashboard/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user  

        context["member_count"] = CustomUser.objects.count()
        context["is_admin"] = (user.role == CustomUser.Role.ADMIN)
        
        
        # count entries by backlog status
        context["status_counts"] = [
            {
                "label": label,
                "count": UserMedia.objects.filter(user=user, status=value).count()
            }

            for value, label in UserMedia.Status.choices
        ]

        # Retrieve currently active media
        entries = UserMedia.objects.filter(
            user=user, 
            status=UserMedia.Status.IN_PROGRESS
        ).select_related("media", "media__media_type")

        progress_items = []

        for entry in entries:
            media_type = entry.media.media_type.type_name

            if media_type == "Book":
                details = getattr(entry.media, "book_details", None)
                progress = entry.pages_read or 0
                total = details.total_pages if details else None
                unit = "page"
                unit_plural = "pages"
            
            elif media_type == "Movie":
                details = getattr(entry.media, "movie_details", None)
                progress = entry.minutes_watched or 0
                total = details.runtime_minutes if details else None
                unit = "minute"
                unit_plural = "minutes"

            elif media_type == "Game":
                details = getattr(entry.media, "game_details", None)
                progress = entry.achievements_unlocked.count()
                total = entry.media.achievements.count() if details else None
                unit = "achievement"
                unit_plural = "achievements"

            else:
                continue

            
            has_total = total is not None and total > 0
            
            percentage = (min(float(progress / total * 100), 100) if has_total else 0)

            remaining = max(total - progress, 0) if has_total else None

            progress_items.append({
                "entry": entry,
                "progress": progress,
                "total": total,
                "remaining": remaining,
                "unit": unit,
                "unit_plural": unit_plural,
                "percentage": percentage,
                "has_total": has_total,
            })

        context["progress_items"] = progress_items

        return context