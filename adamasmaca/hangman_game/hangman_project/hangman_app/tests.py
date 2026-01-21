from django.test import TestCase
from .models import Player, Game, GameWord
from .ai_agent import HangmanAI


class PlayerModelTest(TestCase):
    def setUp(self):
        self.player = Player.objects.create()

    def test_player_creation(self):
        self.assertEqual(self.player.total_games, 0)
        self.assertEqual(self.player.current_difficulty, 'easy')

    def test_calculate_win_rate(self):
        self.player.total_games = 10
        self.player.wins = 7
        self.player.save()
        self.assertEqual(self.player.calculate_win_rate(), 70.0)

    def test_difficulty_update(self):
        # Test easy difficulty
        self.player.total_games = 10
        self.player.wins = 3  # 30% win rate
        self.player.save()
        self.player.update_difficulty()
        self.assertEqual(self.player.current_difficulty, 'easy')

        # Test medium difficulty
        self.player.wins = 6  # 60% win rate
        self.player.save()
        self.player.update_difficulty()
        self.assertEqual(self.player.current_difficulty, 'medium')

        # Test hard difficulty
        self.player.wins = 8  # 80% win rate
        self.player.save()
        self.player.update_difficulty()
        self.assertEqual(self.player.current_difficulty, 'hard')


class GameWordModelTest(TestCase):
    def setUp(self):
        self.word = GameWord.objects.create(
            word='python',
            difficulty='medium',
            hint='A programming language',
            category='Technology'
        )

    def test_gameword_creation(self):
        self.assertEqual(self.word.word, 'python')
        self.assertEqual(self.word.difficulty, 'medium')
        self.assertEqual(self.word.uses, 0)


class GameModelTest(TestCase):
    def setUp(self):
        self.player = Player.objects.create()
        self.word = GameWord.objects.create(
            word='python',
            difficulty='easy',
            hint='A programming language',
            category='Technology'
        )
        self.game = Game.objects.create(
            player=self.player,
            word=self.word,
            difficulty='easy',
            guesses_left=6
        )

    def test_game_creation(self):
        self.assertEqual(self.game.status, 'active')
        self.assertEqual(self.game.guesses_left, 6)

    def test_get_masked_word(self):
        masked = self.game.get_masked_word()
        self.assertEqual(masked, '______')

    def test_make_guess_correct(self):
        result = self.game.make_guess('p')
        self.assertTrue(result.get('correct', False))
        self.assertIn('p', self.game.guessed_letters)

    def test_make_guess_incorrect(self):
        result = self.game.make_guess('z')
        self.assertFalse(result.get('correct', False))
        self.assertEqual(self.game.guesses_left, 5)

    def test_score_calculation(self):
        score = self.game.calculate_score()
        self.assertGreater(score, 0)


class AIAgentTest(TestCase):
    def setUp(self):
        self.player = Player.objects.create()
        self.ai = HangmanAI(self.player)
        # Create game words
        GameWord.objects.create(word='cat', difficulty='easy', hint='Pet', category='Animals')
        GameWord.objects.create(word='python', difficulty='medium', hint='Language', category='Tech')
        GameWord.objects.create(word='algorithm', difficulty='hard', hint='Procedure', category='Tech')

    def test_analyze_player_performance_new_player(self):
        difficulty = self.ai.analyze_player_performance()
        self.assertEqual(difficulty, 'easy')

    def test_select_word(self):
        word = self.ai.select_word('easy')
        self.assertIsNotNone(word)
        self.assertEqual(word.difficulty, 'easy')

    def test_create_game(self):
        game = self.ai.create_game()
        self.assertIsNotNone(game)
        self.assertEqual(game.player, self.player)
