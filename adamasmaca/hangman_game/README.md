# Hangman Game - Django with AI Agent

A sophisticated web-based Hangman game built with Python Django featuring an AI agent that analyzes player performance and dynamically adjusts difficulty levels.

## Features

### 🎮 Game Features
- **Interactive Hangman Game** - Classic word-guessing game with a modern interface
- **AI Agent System** - Intelligent difficulty adjustment based on player performance
- **Dynamic Word Selection** - Fair word selection mechanism using least-used words
- **Real-time Game Status** - Live feedback on guesses and remaining attempts
- **Beautiful Animations** - Smooth transitions and engaging visual effects

### 🤖 AI Agent Capabilities
- **Performance Analysis** - Analyzes win rate and game history
- **Difficulty Progression** - Automatically adjusts difficulty (Easy → Medium → Hard)
- **Fair Scoring System** - Points based on:
  - Word difficulty
  - Remaining guesses
  - Word length
- **Player Adaptation** - Learns from player patterns and adjusts accordingly

### 💾 Database Features
- **Django ORM** - SQLite database with comprehensive models
- **Player Profiles** - Track player statistics and progress
- **Game History** - Complete game logs with results and scores
- **Score Persistence** - All player data stored in database

### 🎨 User Interface
- **Responsive Design** - Works on desktop, tablet, and mobile
- **Dark Theme** - Easy on the eyes with gradient backgrounds
- **Animated Elements** - Smooth animations and transitions
- **Real-time Updates** - AJAX-based guess submissions

## Project Structure

```
hangman_game/
├── hangman_project/              # Main Django project
│   ├── settings.py              # Django settings
│   ├── urls.py                  # Main URL configuration
│   ├── wsgi.py                  # WSGI configuration
│   └── hangman_app/             # Main app
│       ├── models.py            # Database models
│       ├── views.py             # View functions
│       ├── urls.py              # App URL patterns
│       ├── admin.py             # Admin configuration
│       ├── forms.py             # Django forms
│       ├── ai_agent.py          # AI Agent logic
│       ├── templates/           # HTML templates
│       │   ├── base.html
│       │   ├── hangman_app/
│       │   │   ├── index.html
│       │   │   ├── game.html
│       │   │   └── stats.html
│       │   └── hangman_app/game_over.html
│       ├── static/              # Static files
│       │   ├── css/style.css
│       │   └── js/main.js
│       └── management/commands/ # Management commands
│           └── populate_words.py
├── requirements.txt             # Python dependencies
├── manage.py                    # Django management script
└── README.md                    # This file
```

## Installation & Setup

### Prerequisites
- Python 3.8+
- pip (Python package manager)
- Virtual environment (recommended)

### Step 1: Clone/Download the Project
```bash
cd hangman_game
```

### Step 2: Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Apply Migrations
```bash
python manage.py migrate
```

### Step 5: Populate Game Words
```bash
python manage.py populate_words
```

### Step 6: Create Superuser (Optional - for admin access)
```bash
python manage.py createsuperuser
```

### Step 7: Run Development Server
```bash
python manage.py runserver
```

The game will be available at `http://localhost:8000`

## How to Play

1. **Start a Game** - Click "Start New Game" on the home page
2. **Make Guesses** - Enter letters one at a time
3. **View Hint** - Check the hint section for clues
4. **Complete Word** - Guess all letters to win
5. **AI Adjustment** - The AI learns from your performance
6. **View Stats** - Check your player statistics and game history

## AI Agent Logic

The AI agent uses the following logic to determine game difficulty:

### Win Rate Analysis
- **< 5 games**: Always start with Easy
- **< 40% win rate**: Easy difficulty
- **40-55% win rate**: Medium difficulty
- **55-75% win rate**: Medium/Hard (depends on consistency)
- **> 75% win rate**: Hard difficulty

### Fair Word Selection
- Words are selected from a pool based on current difficulty
- Words with the least usage are prioritized (prevents repetition)
- Selection ensures balanced gameplay

### Scoring System
```
Total Score = Base Points + Guess Bonus + Length Bonus

Base Points:
- Easy: 10 points
- Medium: 25 points
- Hard: 50 points

Guess Bonus: Remaining guesses × 5
Length Bonus: Word length × 2
```

## Models Overview

### Player
- Tracks player statistics
- Current difficulty level
- Win/loss ratio
- Total score

### Game
- Individual game instances
- Word used
- Difficulty level
- Guessed letters
- Game status (active/won/lost)

### GameWord
- Word database
- Difficulty classification
- Hints and categories
- Usage tracking

### GameSession
- Player sessions
- Session statistics
- Active status tracking

## API Endpoints

### Game Endpoints
- `GET /` - Home page
- `POST /new-game/` - Create new game
- `GET /game/` - Game interface
- `POST /make-guess/` - Submit a guess
- `GET /stats/` - Player statistics

### API Endpoints
- `GET /api/game-state/<game_id>/` - Get current game state
- `GET /api/player-stats/` - Get player statistics

## Customization

### Add More Words
Edit `hangman_app/management/commands/populate_words.py`:

```python
custom_words = [
    ('word', 'difficulty', 'hint', 'category'),
]
```

Then run:
```bash
python manage.py populate_words
```

### Change Difficulty Parameters
Edit `hangman_app/ai_agent.py` - Modify `difficulty_mapping` dictionary:

```python
self.difficulty_mapping = {
    'easy': {'attempts': 8, 'categories': [...]},
    'medium': {'attempts': 6, 'categories': [...]},
    'hard': {'attempts': 4, 'categories': [...]},
}
```

### Customize Styling
Edit `hangman_app/static/css/style.css` - Modify CSS variables:

```css
:root {
    --primary-color: #6366f1;
    --secondary-color: #ec4899;
    --success-color: #10b981;
    --danger-color: #ef4444;
    /* ... more colors ... */
}
```

## Technologies Used

- **Backend**: Django 4.2+
- **Database**: SQLite (easily switchable to PostgreSQL)
- **Frontend**: HTML5, CSS3, JavaScript
- **Styling**: Custom CSS with animations
- **API**: Django REST Framework

## Browser Support

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## Performance Optimization

- Session-based player tracking (no login required)
- Efficient database queries
- CSS animations using hardware acceleration
- Async AJAX requests for smooth gameplay

## Troubleshooting

### Database Issues
```bash
# Reset database
python manage.py flush

# Re-apply migrations
python manage.py migrate
```

### Words Not Loading
```bash
python manage.py populate_words
```

### Static Files Not Showing
```bash
python manage.py collectstatic --noinput
```

## Future Enhancements

- [ ] User authentication system
- [ ] Multiplayer support
- [ ] Leaderboard
- [ ] Different game modes
- [ ] Sound effects
- [ ] Mobile app
- [ ] Advanced analytics
- [ ] Achievements/Badges

## License

This project is open source and available under the MIT License.

## Contributing

Contributions are welcome! Feel free to submit pull requests or issues.

## Support

For issues or questions, please refer to the documentation or create an issue in the repository.

---

**Enjoy the game! Challenge the AI agent and climb the difficulty levels! 🎮**
