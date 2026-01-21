#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hangman_project.settings')
django.setup()

from hangman_app.models import Player, Game

games = Game.objects.all().order_by('-created_at')[:5]
print("Recent 5 games:")
for game in games:
    print(f"  Game {game.id}: {game.word.word if game.word else 'No word'}, Status: {game.status}, Player: {game.player.id}")
print(f"Total players: {Player.objects.count()}")
print(f"Total games: {Game.objects.count()}")
