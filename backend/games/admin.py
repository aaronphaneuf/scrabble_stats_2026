from django.contrib import admin
from .models import Player, Game, Play


@admin.register(Player)
class PlayerAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "email")
    search_fields = ("name", "email")


class PlayInline(admin.TabularInline):
    model = Play
    extra = 0


@admin.register(Game)
class GameAdmin(admin.ModelAdmin):
    list_display = ("id", "played_on", "winner")
    list_filter = ("played_on",)
    search_fields = ("winner__name",)
    filter_horizontal = ("players",)
    inlines = [PlayInline]


@admin.register(Play)
class PlayAdmin(admin.ModelAdmin):
    list_display = ("id", "game", "turn", "player", "text", "score", "play_type")
    list_filter = ("play_type", "player")
    search_fields = ("text", "player__name")
