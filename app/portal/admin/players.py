from django.contrib import admin

from ..models import NPC, Player


@admin.register(Player)
class PlayerAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "username",
        "handle",
        "email",
        "is_active",
        "is_public"
    )

    list_filter = (
        "is_active",
        "is_public",
    )

    search_fields = (
        "name",
        "user__username",
        "user__email",
    )

    list_select_related = ("user",)

    @admin.display(description="Username")
    def username(self, obj):
        if obj.user is None:
            return "—"

        return obj.user.username

    @admin.display(description="Email")
    def email(self, obj):
        if obj.user is None:
            return "—"

        return obj.user.email


@admin.register(NPC)
class NPCAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "difficulty",
    )

    list_filter = (
        "difficulty",
    )

    search_fields = (
        "name",
        "difficulty",
    )

    ordering = (
        "name",
    )
