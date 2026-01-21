from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_POST, require_GET
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.utils import timezone
import json
from .models import Player, Game, GameWord, GameSession
from .ai_agent import HangmanAI
from .forms import GuessForm


def register(request):
    """Register a new user account"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            name = data.get('name', '').strip()
            surname = data.get('surname', '').strip()
            email = data.get('email', '').strip()
            username = data.get('email', '').strip()  # Use email as username
            password = data.get('password', '').strip()
            
            if not name or not surname or not email or not password:
                return JsonResponse({'error': 'Tüm alanlar zorunludur'}, status=400)
            
            # Check if user already exists
            if User.objects.filter(username=username).exists():
                return JsonResponse({'error': 'Bu e-posta adresi zaten kayıtlı'}, status=400)
            
            # Create user account
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=name,
                last_name=surname
            )
            
            # Create player profile
            player, created = Player.objects.get_or_create(user=user)
            player.name = name
            player.surname = surname
            player.email = email
            player.is_registered = True
            player.save()
            
            return JsonResponse({'success': True, 'message': 'Kayıt başarılı'})
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Geçersiz istek'}, status=400)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    # GET request - show registration page
    return render(request, 'hangman_app/registration.html')


def login_view(request):
    """User login"""
    if request.user.is_authenticated:
        return redirect('hangman_app:index')
    
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            email = data.get('email', '').strip()
            password = data.get('password', '').strip()
            
            if not email or not password:
                return JsonResponse({'error': 'E-posta ve şifre zorunludur'}, status=400)
            
            # Authenticate using email as username
            user = authenticate(request, username=email, password=password)
            
            if user is not None:
                login(request, user)
                return JsonResponse({'success': True, 'message': 'Giriş başarılı'})
            else:
                return JsonResponse({'error': 'Geçersiz e-posta veya şifre'}, status=400)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Geçersiz istek'}, status=400)
    
    # GET request - show login page
    return render(request, 'hangman_app/login.html')


def logout_view(request):
    """User logout"""
    logout(request)
    return redirect('hangman_app:login')


@login_required(login_url='hangman_app:login')
def index(request):
    """Home page - Start a new game"""
    player, created = Player.objects.get_or_create(user=request.user)
    
    return render(request, 'hangman_app/index.html', {'player': player})


@login_required(login_url='hangman_app:login')
def difficulty_selection(request):
    """Difficulty selection page"""
    player, created = Player.objects.get_or_create(user=request.user)

    context = {
        'player': player,
        'difficulties': [
            {'level': 'easy', 'name': 'Easy', 'description': 'Simple words, 8 guesses', 'emoji': '🍃'},
            {'level': 'medium', 'name': 'Medium', 'description': 'Moderate words, 6 guesses', 'emoji': '🔥'},
            {'level': 'hard', 'name': 'Hard', 'description': 'Challenging words, 4 guesses', 'emoji': '❄️'},
        ]
    }
    return render(request, 'hangman_app/difficulty_selection.html', context)


@login_required(login_url='hangman_app:login')
def new_game(request):
    """Create a new game using AI agent or selected difficulty"""
    player, created = Player.objects.get_or_create(user=request.user)

    # Close any existing active games for this player to prevent state mixing
    Game.objects.filter(player=player, status='active').update(
        status='abandoned',
        completed_at=timezone.now()
    )

    # Get difficulty from request (either from query parameter or POST data)
    difficulty = request.GET.get('difficulty') or request.POST.get('difficulty')

    ai = HangmanAI(player)

    # If difficulty is specified, use it; otherwise use AI determination
    if difficulty and difficulty in ['easy', 'medium', 'hard']:
        player.current_difficulty = difficulty
        player.save()
        game = ai.create_game_with_difficulty(difficulty)
    else:
        # Use AI agent to determine difficulty
        game = ai.create_game()

    if not game:
        return JsonResponse({'error': 'Oyun oluşturulamadı'}, status=500)

    return JsonResponse({
        'game_id': game.id,
        'difficulty': game.difficulty,
        'guesses_left': game.guesses_left,
        'masked_word': game.get_masked_word(),
        'hint': game.word.hint if game.word else '',
        'category': game.word.category if game.word else '',
    })


@login_required(login_url='hangman_app:login')
def game_view(request):
    """Display the game interface"""
    player, created = Player.objects.get_or_create(user=request.user)

    # Get the latest active game or create one
    game = Game.objects.filter(player=player, status='active').first()

    if not game:
        ai = HangmanAI(player)
        game = ai.create_game()

        if not game:
            return render(request, 'hangman_app/game.html', {'error': 'Oyun oluşturulamadı'})

    form = GuessForm()

    return render(request, 'hangman_app/game.html', {
        'player': player,
        'game': game,
        'form': form,
        'masked_word': game.get_masked_word(),
        'guessed_letters': list(game.guessed_letters),
    })


@login_required(login_url='hangman_app:login')
@require_POST
@csrf_exempt
def make_guess(request):
    """Process a player's guess"""
    try:
        data = json.loads(request.body)
        letter = data.get('letter', '').lower()
        game_id = data.get('game_id')  # Get specific game ID from request
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Geçersiz istek'}, status=400)

    player, created = Player.objects.get_or_create(user=request.user)
    
    # Use specific game ID if provided, otherwise fall back to finding active game
    if game_id:
        game = Game.objects.filter(id=game_id, player=player, status='active').first()
    else:
        game = Game.objects.filter(player=player, status='active').first()

    if not game:
        return JsonResponse({'error': 'Aktif oyun bulunamadı'}, status=400)

    # Validate letter
    if not letter or not letter.isalpha() or len(letter) != 1:
        return JsonResponse({'error': 'Lütfen tek bir harf girin'}, status=400)

    # Make guess
    result = game.make_guess(letter)

    if 'error' in result:
        return JsonResponse(result, status=400)

    response = {
        'correct': result.get('correct', False),
        'masked_word': game.get_masked_word(),
        'guesses_left': game.guesses_left,
        'guessed_letters': list(game.guessed_letters),
        'word': game.word.word.lower() if game.status in ['won', 'lost'] else None,
    }

    if result.get('game_over'):
        response['game_over'] = True
        response['status'] = 'lost'

        # Evaluate game and update player stats for loss
        ai = HangmanAI(player)
        evaluation = ai.evaluate_game_result(game)
        response['evaluation'] = evaluation

    if result.get('game_won'):
        response['game_won'] = True
        response['status'] = 'won'
        response['score'] = game.score
        
        # Calculate time taken from backend timestamps (more robust than frontend timer)
        if game.completed_at and game.created_at:
            time_taken = int((game.completed_at - game.created_at).total_seconds())
            
            # Ensure at least 1 second is recorded
            time_taken = max(1, time_taken)
            
            game.time_taken = time_taken
            game.save()
            
            # Update player's best time (lower is better, 0 means no record yet)
            if player.best_time == 0 or time_taken < player.best_time:
                player.best_time = time_taken
                player.save()
            
            response['time_taken'] = time_taken

        # Evaluate game and update player
        ai = HangmanAI(player)
        evaluation = ai.evaluate_game_result(game)
        response['evaluation'] = evaluation

    return JsonResponse(response)


@login_required(login_url='hangman_app:login')
def game_over(request, game_id):
    """Display game over screen"""
    player, created = Player.objects.get_or_create(user=request.user)
    game = get_object_or_404(Game, id=game_id, player=player)

    context = {
        'player': player,
        'game': game,
        'is_won': game.status == 'won',
    }

    return render(request, 'hangman_app/game_over.html', context)


@login_required(login_url='hangman_app:login')
def stats(request):
    """Display player statistics"""
    player, created = Player.objects.get_or_create(user=request.user)
    games = Game.objects.filter(player=player).order_by('-created_at')[:10]

    context = {
        'player': player,
        'games': games,
        'win_rate': player.calculate_win_rate(),
    }

    return render(request, 'hangman_app/stats.html', context)


@login_required(login_url='hangman_app:login')
def api_game_state(request, game_id):
    """API endpoint to get current game state"""
    player, created = Player.objects.get_or_create(user=request.user)
    game = get_object_or_404(Game, id=game_id, player=player)

    return JsonResponse({
        'game_id': game.id,
        'status': game.status,
        'difficulty': game.difficulty,
        'guesses_left': game.guesses_left,
        'incorrect_guesses': game.incorrect_guesses,
        'masked_word': game.get_masked_word(),
        'guessed_letters': list(game.guessed_letters),
        'hint': game.word.hint if game.word else '',
        'category': game.word.category if game.word else '',
        'score': game.score if game.status == 'won' else 0,
    })


@login_required(login_url='hangman_app:login')
def api_player_stats(request):
    """API endpoint to get player statistics"""
    player, created = Player.objects.get_or_create(user=request.user)

    return JsonResponse({
        'player_id': player.id,
        'total_games': player.total_games,
        'wins': player.wins,
        'losses': player.losses,
        'total_score': player.total_score,
        'current_difficulty': player.current_difficulty,
        'win_rate': player.calculate_win_rate(),
    })
