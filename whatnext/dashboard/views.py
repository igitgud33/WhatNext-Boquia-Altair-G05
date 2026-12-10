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

        # collection stats
        user_media = UserMedia.objects.filter(user=user)

        context["total_media"] = user_media.count()
        
        context["book_count"] = user_media.filter(
            media__media_type__type_name="Book"
        ).count()
        
        context["movie_count"] = user_media.filter(
            media__media_type__type_name="Movie"
        ).count()
        
        context["game_count"] = user_media.filter(
            media__media_type__type_name="Game"
        ).count()

        # recently updated media (five most recent)
        context["recently_updated"] = user_media.select_related(
            "media", "media__media_type"
        ).order_by("-updated_at")[:5]

        # recently wishlisted media (3)
        context["recent_wishlisted"] = user_media.filter(
            status=UserMedia.Status.WISHLISTED
        ).select_related(
            "media", "media__media_type"
        ).order_by("-updated_at")[:3]

        # recently completed media (3)
        context["recent_completed"] = user_media.filter(
                    status=UserMedia.Status.COMPLETED
                ).select_related(
                    "media", "media__media_type"
                ).order_by("-updated_at")[:3]

        # count entries by backlog status
        context["status_counts"] = [
            {
                "label": label,
                "count": UserMedia.objects.filter(user=user, status=value).count()
            }

            for value, label in UserMedia.Status.choices
        ]


        # Retrieve media with progress or In Progress status
        entries = user_media.select_related(
            "media", "media__media_type"
        )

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
                progress = entry.achievements_unlocked.count()
                game_details = getattr(entry.media, "game_details", None)
                total = game_details.achievements.count() if game_details else 0
                unit = "achievement"
                unit_plural = "achievements"

            else:
                continue

            # Include entries with recorded progress or In Progress status
            if entry.status != UserMedia.Status.IN_PROGRESS and progress <= 0:
                continue

            has_total = total is not None and total > 0

            percentage = (
                min(float(progress / total * 100), 100)
                if has_total else 0
            )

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
