from django.contrib import admin
from .models import MediaType, MediaItem, UserMedia, GameAchievement

# Register your models here.
admin.site.register(MediaType)
admin.site.register(MediaItem)
admin.site.register(UserMedia)

@admin.register(GameAchievement)
class GameAchievementAdmin(admin.ModelAdmin):
    list_display = ("name", "media")
    search_fields = ("name", "media__title")
    list_filter = ("media__media_type",)
