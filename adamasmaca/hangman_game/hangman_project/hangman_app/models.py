from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


def turkish_lower(s):
    """
    Lowercase string with Turkish logic.
    I -> ı
    İ -> i
    """
    return s.replace('I', 'ı').replace('İ', 'i').lower()

class Player(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=100, blank=True, default='')
    surname = models.CharField(max_length=100, blank=True, default='')
    email = models.EmailField(unique=False, blank=True, default='')
    is_registered = models.BooleanField(default=False)
    total_games = models.IntegerField(default=0)
    wins = models.IntegerField(default=0)
    losses = models.IntegerField(default=0)
    total_score = models.IntegerField(default=0)
    best_time = models.IntegerField(default=0, help_text="Best time in seconds (0 means no record)")
    current_difficulty = models.CharField(
        max_length=10,
        choices=[('easy', 'Easy'), ('medium', 'Medium'), ('hard', 'Hard')],
        default='easy'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        if self.name and self.surname:
            return f"{self.name} {self.surname}"
        return f"Player {self.id}"

    def calculate_win_rate(self):
        if self.total_games == 0:
            return 0
        return (self.wins / self.total_games) * 100

    def update_difficulty(self):
        """AI Agent decides difficulty based on performance"""
        win_rate = self.calculate_win_rate()

        if self.total_games < 5:
            self.current_difficulty = 'easy'
        elif win_rate >= 70:
            self.current_difficulty = 'hard'
        elif win_rate >= 50:
            self.current_difficulty = 'medium'
        else:
            self.current_difficulty = 'easy'

        self.save()

    @property
    def best_time_display(self):
        if self.best_time == 0:
            return "--:--"
        minutes = self.best_time // 60
        seconds = self.best_time % 60
        return f"{minutes}:{seconds:02d}"


class GameWord(models.Model):
    DIFFICULTY_CHOICES = [
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
    ]

    word = models.CharField(max_length=50)
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES)
    hint = models.CharField(max_length=200, blank=True)
    category = models.CharField(max_length=50, default='General')
    uses = models.IntegerField(default=0)

    class Meta:
        unique_together = ('word', 'difficulty')

    def __str__(self):
        return f"{self.word} ({self.difficulty})"


class Game(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('won', 'Won'),
        ('lost', 'Lost'),
        ('abandoned', 'Abandoned'),
    ]

    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name='games')
    word = models.ForeignKey(GameWord, on_delete=models.SET_NULL, null=True)
    difficulty = models.CharField(max_length=10, choices=GameWord.DIFFICULTY_CHOICES)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')
    guesses_left = models.IntegerField(default=6)
    incorrect_guesses = models.IntegerField(default=0)
    guessed_letters = models.CharField(max_length=26, default='')
    score = models.IntegerField(default=0)
    time_taken = models.IntegerField(default=0, help_text="Time taken in seconds")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Game {self.id} - {self.status}"

    def calculate_score(self):
        """Calculate score based on difficulty and performance"""
        base_points = {
            'easy': 10,
            'medium': 25,
            'hard': 50,
        }
        base = base_points.get(self.difficulty, 10)

        # Bonus for remaining guesses
        guess_bonus = self.guesses_left * 5

        # Bonus for word length
        word_length = len(self.word.word) if self.word else 0
        length_bonus = word_length * 2

        total = base + guess_bonus + length_bonus
        return max(total, base)  # Minimum score is base

    def get_masked_word(self):
        """Return the word with unguessed letters masked"""
        if not self.word:
            return ''
        masked = ''
        
        # Safe normalization for comparison
        word_lower = turkish_lower(self.word.word)
        guessed_lower = turkish_lower(self.guessed_letters)
        
        for i, letter in enumerate(self.word.word):
            # Using index to match original casing if needed, but here just simple masking
            # Compare lowercased versions
            l_lower = turkish_lower(letter)
            if l_lower in guessed_lower:
                masked += letter # Keep original case
            else:
                masked += '_'
        return masked

    def make_guess(self, letter):
        """Process a guess and update game state"""
        letter = turkish_lower(letter)
        guessed_lower = turkish_lower(self.guessed_letters)
        
        if letter in guessed_lower:
            return {'error': 'Letter already guessed', 'correct': False}

        self.guessed_letters += letter
        word_lower = turkish_lower(self.word.word) if self.word else ""

        if self.word and letter not in word_lower:
            self.guesses_left -= 1
            self.incorrect_guesses += 1

            if self.guesses_left <= 0:
                self.status = 'lost'
                self.completed_at = timezone.now()
                self.save()
                return {'message': 'Game Over! You lost.', 'correct': False, 'game_over': True}

        # Check if word is complete
        if self.word and self.is_word_complete():
            self.status = 'won'
            self.completed_at = timezone.now()
            self.score = self.calculate_score()
            self.save()
            return {'message': 'You won!', 'correct': True, 'game_won': True, 'score': self.score}

        self.save()
        return {'correct': True if self.word and letter in word_lower else False}

    def is_word_complete(self):
        """Check if the word is completely guessed"""
        if not self.word:
            return False
        for letter in self.word.word:
            if turkish_lower(letter) not in turkish_lower(self.guessed_letters):
                return False
        return True


class GameSession(models.Model):
    """Track player sessions and history"""
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name='sessions')
    games_played = models.IntegerField(default=0)
    total_score = models.IntegerField(default=0)
    started_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Session {self.id} - Player {self.player.id}"
