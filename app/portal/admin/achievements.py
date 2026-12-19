from django.contrib import admin

from ..models import Achievement, PlayerAchievement


@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "code",
        "name",
        "description",
    )

    search_fields = (
        "code",
        "name",
        "description",
    )

    ordering = (
        "code",
    )


@admin.register(PlayerAchievement)
class PlayerAchievementAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "player",
        "achievement",
        "source_result",
        "period_start",
        "period_end",
        "awarded_at",
    )

    list_filter = (
        "achievement",
        "period_start",
        "awarded_at",
        "player",
    )

    search_fields = (
        "player__name",
        "player__handle",
        "achievement__code",
        "achievement__name",
    )

    ordering = (
        "-awarded_at",
    )

    list_select_related = (
        "player",
        "achievement",
        "source_result",
    )
