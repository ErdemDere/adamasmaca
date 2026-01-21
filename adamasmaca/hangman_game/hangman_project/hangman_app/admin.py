from django.contrib import admin
from .models import Player, GameWord, Game, GameSession


@admin.register(Player)
class PlayerAdmin(admin.ModelAdmin):
    list_display = ('id', 'total_games', 'wins', 'losses', 'total_score', 'current_difficulty', 'created_at')
    list_filter = ('current_difficulty', 'created_at')
    search_fields = ('id',)
    readonly_fields = ('created_at', 'updated_at', 'total_games', 'wins', 'losses', 'total_score')


@admin.register(GameWord)
class GameWordAdmin(admin.ModelAdmin):
    list_display = ('word', 'difficulty', 'category', 'uses')
    list_filter = ('difficulty', 'category')
    search_fields = ('word', 'category')


@admin.register(Game)
class GameAdmin(admin.ModelAdmin):
    list_display = ('id', 'player', 'word', 'difficulty', 'status', 'score', 'created_at')
    list_filter = ('status', 'difficulty', 'created_at')
    search_fields = ('player__id', 'word__word')
    readonly_fields = ('created_at', 'updated_at', 'completed_at', 'score')


@admin.register(GameSession)
class GameSessionAdmin(admin.ModelAdmin):
    list_display = ('id', 'player', 'games_played', 'total_score', 'is_active', 'started_at')
    list_filter = ('is_active', 'started_at')
    search_fields = ('player__id',)
    readonly_fields = ('started_at',)
