import random
from .models import GameWord, Player, Game, GameSession


class HangmanAI:
    """AI Agent that manages game flow and difficulty"""

    def __init__(self, player):
        self.player = player
        self.difficulty_mapping = {
            'easy': {'attempts': 8, 'categories': ['animals', 'fruits', 'countries']},
            'medium': {'attempts': 6, 'categories': ['sports', 'movies', 'general']},
            'hard': {'attempts': 4, 'categories': ['science', 'technology', 'geography']},
        }

    def analyze_player_performance(self):
        """Analyze player performance to determine difficulty"""
        if self.player.total_games == 0:
            return 'easy'

        win_rate = self.player.calculate_win_rate()
        games_played = self.player.total_games

        # AI decision logic
        if games_played < 3:
            return 'easy'  # Start with easy
        elif win_rate >= 75 and games_played >= 5:
            return 'hard'  # Player is very good
        elif win_rate >= 55 and games_played >= 3:
            return 'medium'  # Player is good
        elif win_rate < 40 and games_played >= 5:
            return 'easy'  # Player needs easier words
        else:
            return self.player.current_difficulty  # Keep current

    def select_word(self, difficulty):
        """AI selects appropriate word based on difficulty and analysis"""
        available_words = GameWord.objects.filter(difficulty=difficulty)

        if not available_words.exists():
            # Fallback to any available word
            available_words = GameWord.objects.all()

        if not available_words.exists():
            return None

        # Select word with least uses (fairness mechanism)
        word = available_words.order_by('uses').first()
        word.uses += 1
        word.save()

        return word

    def create_game(self):
        """Create a new game with AI-determined difficulty and word"""
        # Analyze player and determine difficulty
        difficulty = self.analyze_player_performance()
        self.player.current_difficulty = difficulty
        self.player.save()

        # Select word
        word = self.select_word(difficulty)
        if not word:
            return None

        # Determine guesses based on difficulty
        guesses = self.difficulty_mapping.get(difficulty, {}).get('attempts', 6)

        # Create game
        game = Game.objects.create(
            player=self.player,
            word=word,
            difficulty=difficulty,
            guesses_left=guesses,
        )

        return game

    def create_game_with_difficulty(self, difficulty):
        """Create a new game with specified difficulty level"""
        # Validate difficulty
        if difficulty not in ['easy', 'medium', 'hard']:
            return None

        # Select word
        word = self.select_word(difficulty)
        if not word:
            return None

        # Determine guesses based on difficulty
        guesses = self.difficulty_mapping.get(difficulty, {}).get('attempts', 6)

        # Create game
        game = Game.objects.create(
            player=self.player,
            word=word,
            difficulty=difficulty,
            guesses_left=guesses,
        )

        return game

    def get_game_hint(self, game):
        """Provide hint based on word"""
        if game.word:
            return game.word.hint
        return "No hint available"

    def evaluate_game_result(self, game):
        """Evaluate game result and provide feedback"""
        if game.status == 'won':
            self.player.wins += 1
            self.player.total_score += game.score
        elif game.status == 'lost':
            self.player.losses += 1

        self.player.total_games += 1
        self.player.save()

        # Update difficulty based on new performance
        self.player.update_difficulty()

        return {
            'status': game.status,
            'score': game.score if game.status == 'won' else 0,
            'new_difficulty': self.player.current_difficulty,
            'win_rate': f"{self.player.calculate_win_rate():.1f}%"
        }
