from django.contrib import admin
from django.db.models import Count, Q

from .models import (
    Player, 
    NPC,
    Game, 
    GameResult,
    FriendRequest,
    Friendship,
    Achievement,
    PlayerAchievement,
)
from .score_categories import SCORE_CATEGORIES

class GameResultInline(admin.TabularInline):
    model = GameResult
    extra = 0

    fields = (
        "player",
        "npc",
        "participant_type",
        "turn_order",
        "score",
        "is_confirmed",
    )

    readonly_fields = (
        "participant_type",
    )

    @admin.display(description="Participant Type")
    def participant_type(self, obj):
        if obj.is_human:
            return "Human"

        if obj.is_npc:
            return "NPC"

        return "—"
    

class ConfirmationStatusFilter(admin.SimpleListFilter):
    title = "Confirmation Status"
    parameter_name = "confirmation_status"

    def lookups(self, request, model_admin):
        return (
            ("confirmed", "Confirmed"),
            ("pending", "Pending"),
            ("not_applicable", "Not Applicable"),
        )

    def queryset(self, request, queryset):
        if self.value() == "confirmed":
            return queryset.filter(
                player__isnull=False,
                is_confirmed=True,
            )

        if self.value() == "pending":
            return queryset.filter(
                player__isnull=False,
                is_confirmed=False,
            )

        if self.value() == "not_applicable":
            return queryset.filter(
                npc__isnull=False,
            )

        return queryset

class ScoreBreakdownFilter(admin.SimpleListFilter):
    title = "Score breakdown"
    parameter_name = "score_breakdown"

    def lookups(self, request, model_admin):
        return (
            ("itemized", "Itemized"),
            ("none", "None"),
        )

    def queryset(self, request, queryset):
        all_fields_blank = {
            f"{category.field_name}__isnull": True
            for category in SCORE_CATEGORIES.values()
        }

        if self.value() == "itemized":
            return queryset.exclude(**all_fields_blank)

        if self.value() == "none":
            return queryset.filter(**all_fields_blank)

        return queryset


class ParticipantTypeFilter(admin.SimpleListFilter):
    title = "Participant Type"
    parameter_name = "participant_type"

    def lookups(self, request, model_admin):
        return (
            ("human", "Human"),
            ("npc", "NPC"),
        )

    def queryset(self, request, queryset):
        if self.value() == "human":
            return queryset.filter(
                player__isnull=False,
            )

        if self.value() == "npc":
            return queryset.filter(
                npc__isnull=False,
            )

        return queryset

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

@admin.register(Game)
class GameAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "date_played",
        "human_player_mode",
        "human_count",
        "npc_count",
        "participant_count",
    )

    list_filter = (
        "date_played",
        "human_player_mode",
    )

    date_hierarchy = "date_played"

    inlines = [
        GameResultInline,
    ]

    def get_queryset(self, request):
        queryset = super().get_queryset(request)

        return queryset.annotate(
            human_result_count=Count(
                "results",
                filter=Q(
                    results__player__isnull=False,
                ),
            ),
            npc_result_count=Count(
                "results",
                filter=Q(
                    results__npc__isnull=False,
                ),
            ),
            total_result_count=Count(
                "results",
            ),
        )

    @admin.display(
        description="Humans",
        ordering="human_result_count",
    )
    def human_count(self, obj):
        return obj.human_result_count

    @admin.display(
        description="NPCs",
        ordering="npc_result_count",
    )
    def npc_count(self, obj):
        return obj.npc_result_count

    @admin.display(
        description="Total Participants",
        ordering="total_result_count",
    )
    def participant_count(self, obj):
        return obj.total_result_count
    

@admin.register(GameResult)
class GameResultAdmin(admin.ModelAdmin):
    score_breakdown_fields = tuple(
        category.field_name for category in SCORE_CATEGORIES.values()
    )

    fieldsets = (
        (
            None,
            {
                "fields": (
                    "game",
                    "player",
                    "npc",
                    "turn_order",
                    "score",
                    "is_confirmed",
                ),
            },
        ),
        ("Score breakdown", {"fields": score_breakdown_fields}),
    )

    list_display = (
        "confirmation_status",
        "game__date_played",
        "game__mode",
        "game__id",
        "participant_name",
        "participant_type",
        "npc_difficulty",
        "turn_order",
        "score",
        "score_breakdown_status",
    )

    list_filter = (
        "game__date_played",
        "game__human_player_mode",
        ParticipantTypeFilter,
        "player",
        "npc",
        ConfirmationStatusFilter,
        ScoreBreakdownFilter,
    )

    search_fields = (
        "player__name",
        "player__handle",
        "player__user__username",
        "player__user__email",
        "npc__name",
        "npc__difficulty",
        "=game__id",
    )

    list_select_related = (
        "game",
        "player",
        "npc",
    )

    date_hierarchy = "game__date_played"

    @admin.display(description="Score breakdown")
    def score_breakdown_status(self, obj):
        if any(
            getattr(obj, field_name) is not None
            for field_name in self.score_breakdown_fields
        ):
            return "Itemized"
        return "None"

    @admin.display(description="Game Type")
    def game__mode(self, obj):
        return obj.game.get_human_player_mode_display()

    @admin.display(description="Participant")
    def participant_name(self, obj):
        participant = obj.participant

        if participant is None:
            return "—"

        return participant.name

    @admin.display(description="Participant Type")
    def participant_type(self, obj):
        if obj.is_human:
            return "Human"

        if obj.is_npc:
            return "NPC"

        return "—"

    @admin.display(
        description="NPC Difficulty",
        ordering="npc__difficulty",
        empty_value="—",
    )
    def npc_difficulty(self, obj):
        if obj.is_npc:
            return obj.npc.difficulty

        return None

    @admin.display(
        description="Confirmed",
        boolean=True,
    )
    def confirmation_status(self, obj):
        return obj.is_confirmed
    

@admin.register(FriendRequest)
class FriendRequestAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "requestor",
        "requestee",
        "status",
        "requested_at",
        "resolved_at",
    )

    list_filter = (
        "status",
        "requested_at",
        "resolved_at",
    )

    search_fields = (
        "requestor__name",
        "requestor__handle",
        "requestee__name",
        "requestee__handle",
    )

    ordering = (
        "-requested_at",
    )

    readonly_fields = (
        "requested_at",
    )


@admin.register(Friendship)
class FriendshipAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "player_a",
        "player_b",
        "established_at",
        "ended_at",
        "ended_by_player",
    )

    list_filter = (
        "established_at",
        "ended_at",
    )

    search_fields = (
        "player_a__name",
        "player_a__handle",
        "player_b__name",
        "player_b__handle",
    )

    ordering = (
        "-established_at",
    )

    readonly_fields = (
        "established_at",
    )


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
