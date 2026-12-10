from django.contrib import admin
from .models import MediaType, MediaItem, UserMedia, GameAchievement

# Register your models here.
admin.site.register(MediaType)
admin.site.register(MediaItem)
admin.site.register(UserMedia)

@admin.register(GameAchievement)
class GameAchievementAdmin(admin.ModelAdmin):
    list_display = ("name", "game_details")
    search_fields = ("name", "game_details__media__title")
    list_filter = ("game_details__media__media_type",)
