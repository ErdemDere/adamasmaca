// ===========================
// Hangman Game - Main JavaScript
// ===========================

// Utility Functions
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.textContent = message;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 15px 20px;
        background: ${type === 'success' ? '#10b981' : type === 'error' ? '#ef4444' : '#6366f1'};
        color: white;
        border-radius: 8px;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
        z-index: 2000;
        animation: slideIn 0.4s ease-out;
        font-weight: 600;
    `;
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.remove();
    }, 3000);
}

function enableDarkMode() {
    document.body.style.backgroundColor = '#0f172a';
}

function toggleFullscreen() {
    if (!document.fullscreenElement) {
        document.documentElement.requestFullscreen().catch(() => {
            // Fallback if fullscreen not available
        });
    } else {
        document.exitFullscreen();
    }
}

// Initialize dark mode on page load
document.addEventListener('DOMContentLoaded', () => {
    enableDarkMode();
});

// Performance tracking
class PerformanceTracker {
    constructor() {
        this.startTime = Date.now();
        this.guessCount = 0;
        this.correctGuesses = 0;
    }

    addGuess(isCorrect) {
        this.guessCount++;
        if (isCorrect) {
            this.correctGuesses++;
        }
    }

    getAccuracy() {
        if (this.guessCount === 0) return 0;
        return (this.correctGuesses / this.guessCount) * 100;
    }

    getTimeElapsed() {
        return Math.floor((Date.now() - this.startTime) / 1000);
    }
}

// Accessibility improvements
document.addEventListener('keydown', (e) => {
    // Ctrl+F should activate fullscreen toggle if game is running
    if (e.ctrlKey && e.key === 'f') {
        e.preventDefault();
        toggleFullscreen();
    }
});

// Session storage for game state
const GameState = {
    save: (key, value) => {
        sessionStorage.setItem(key, JSON.stringify(value));
    },
    get: (key) => {
        const value = sessionStorage.getItem(key);
        return value ? JSON.parse(value) : null;
    },
    clear: (key) => {
        sessionStorage.removeItem(key);
    }
};

// Sound effects (if audio context is available)
class SoundEffects {
    constructor() {
        this.audioContext = null;
        this.initialized = false;
    }

    initialize() {
        if (!this.initialized) {
            try {
                const AudioContext = window.AudioContext || window.webkitAudioContext;
                this.audioContext = new AudioContext();
                this.initialized = true;
            } catch (e) {
                console.log('Web Audio API not available');
            }
        }
    }

    playSuccess() {
        if (!this.initialized) return;
        this.playTone(523.25, 0.1, 0.1); // C5 note
    }

    playError() {
        if (!this.initialized) return;
        this.playTone(261.63, 0.1, 0.2); // C4 note, longer duration
    }

    playTone(frequency, duration, volume = 0.3) {
        try {
            const osc = this.audioContext.createOscillator();
            const gain = this.audioContext.createGain();

            osc.connect(gain);
            gain.connect(this.audioContext.destination);

            osc.frequency.value = frequency;
            osc.type = 'sine';

            gain.gain.setValueAtTime(volume, this.audioContext.currentTime);
            gain.gain.exponentialRampToValueAtTime(0.01, this.audioContext.currentTime + duration);

            osc.start(this.audioContext.currentTime);
            osc.stop(this.audioContext.currentTime + duration);
        } catch (e) {
            console.log('Error playing tone:', e);
        }
    }
}

const soundEffects = new SoundEffects();

// Analytics helper
class Analytics {
    static trackEvent(eventName, eventData = {}) {
        // Can be used with analytics services
        console.log(`Event: ${eventName}`, eventData);
    }

    static trackGameStart(difficulty) {
        this.trackEvent('game_start', { difficulty });
    }

    static trackGuess(letter, correct) {
        this.trackEvent('guess_made', { letter, correct });
    }

    static trackGameEnd(result, score) {
        this.trackEvent('game_end', { result, score });
    }
}

// Particle effects for animations
class ParticleSystem {
    static createConfetti() {
        const colors = ['#6366f1', '#ec4899', '#10b981', '#f59e0b'];
        for (let i = 0; i < 50; i++) {
            const particle = document.createElement('div');
            particle.style.cssText = `
                position: fixed;
                width: 10px;
                height: 10px;
                background: ${colors[Math.floor(Math.random() * colors.length)]};
                border-radius: 50%;
                pointer-events: none;
                z-index: 1500;
                left: ${Math.random() * window.innerWidth}px;
                top: -10px;
            `;
            document.body.appendChild(particle);

            let top = -10;
            let opacity = 1;
            const speed = 2 + Math.random() * 5;
            const sway = (Math.random() - 0.5) * 4;

            const animate = () => {
                top += speed;
                opacity -= 0.01;
                particle.style.top = top + 'px';
                particle.style.left = (parseFloat(particle.style.left) + sway) + 'px';
                particle.style.opacity = opacity;

                if (opacity > 0 && top < window.innerHeight) {
                    requestAnimationFrame(animate);
                } else {
                    particle.remove();
                }
            };

            animate();
        }
    }
}

// Export for use in other scripts
window.GameUtils = {
    getCookie,
    showNotification,
    GameState,
    SoundEffects,
    Analytics,
    ParticleSystem,
    PerformanceTracker
};
