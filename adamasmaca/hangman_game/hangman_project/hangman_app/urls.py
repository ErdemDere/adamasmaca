from django.urls import path
from . import views

app_name = 'hangman_app'

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('', views.index, name='index'),
    path('difficulty/', views.difficulty_selection, name='difficulty_selection'),
    path('game/', views.game_view, name='game'),
    path('new-game/', views.new_game, name='new_game'),
    path('make-guess/', views.make_guess, name='make_guess'),
    path('game-over/<int:game_id>/', views.game_over, name='game_over'),
    path('stats/', views.stats, name='stats'),
    path('api/game-state/<int:game_id>/', views.api_game_state, name='api_game_state'),
    path('api/player-stats/', views.api_player_stats, name='api_player_stats'),
]
