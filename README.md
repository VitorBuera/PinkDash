# Pink Dash 🎮

## 📋 About the Game

**Pink Dash** is a 2D platformer game developed in Python using the Pygame library. 
The project has undergone a **complete professional refactoring**, applying Software Engineering best practices, **Object-Oriented Programming (OOP)**, and **SOLID** principles. All terminology and documentation have been converted to English for professional standards.

## 🏛️ Architecture & Project Structure

The codebase is decoupled to improve maintainability and cohesion while reducing coupling. The structure is organized as follows:

```text
PinkDash/src/
├── main.py                    
├── requirements.txt            
├── assets/                     
├── core/
│   ├── config.py           
│   ├── database.py         
│   └── events.py           
├── entities/
│   ├── base.py            
│   ├── enemies.py          
│   ├── items.py            
│   └── player.py           
├── game/
│   └── level.py            
├── ui/
│   ├── background.py       
│   ├── hud.py              
│   └── menus.py            
└── utils/
    ├── assets.py           
    └── decorators.py       
```

### 🧩 Applied Design Patterns
- **Facade / Factory:** Used in `AssetManager` (`assets.py`) to encapsulate loading, caching, and procedural generation of fallback assets. The `GameEngine` (`main.py`) acts as a Facade for the underlying Pygame complexity.
- **Observer (Event System):** Implemented via `EventManager` (`events.py`). Systems communicate by emitting and listening to events (e.g., `EVENT_PLAYER_DAMAGE`), significantly reducing coupling.
- **DAO (Data Access Object):** SQLite access is isolated within `ScoreRepository` (`database.py`), abstracting the persistence layer for scores.
- **Singleton:** Applied using a custom decorator in `AssetManager` and `EventManager` to ensure unique global instances.

---

## 🎯 Objective
Reach the **purple portal** at the end of the level by collecting coins and avoiding enemies. Your scores are **automatically saved** in a local SQLite database (`scores.db`) when you win or lose!

---

## 🕹️ Controls
| Key | Action |
|---|---|
| `← / A` | Move Left |
| `→ / D` | Move Right |
| `W / ↑ / SPACE` | Jump |
| `SHIFT` | Dash (Rapid burst, with cooldown) |
| `P` | Pause Game |
| `TAB` | View Leaderboard (from Menu) |
| `ESC` | Back to Menu / Quit |
| `ENTER` | Confirm / Restart |

---

## 🛠️ Installation & Running

### 1. Requirements
- Python 3.10+
- Pygame-ce or Pygame 2.x

### 2. Setup Virtual Environment
```bash
# Create virtual environment
python -m venv .venv

# Activate (Windows)
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Run the Game
```bash
python main.py
```

### 4. Build Executable (Windows)
To generate a single standalone `.exe` file:
```bash
pip install pyinstaller
pyinstaller --onefile main.py
```
The executable will be located in the `dist/` folder.

---

## 🎨 Technical Features
- **Procedural Level Generation**: Each run generates a unique level layout.
- **Dynamic Particle System**: Used for movement, jumps, dashes, and damage feedback.
- **Visual Fallback System**: Graphics are prepared for both sprite-based rendering and procedural geometric fallbacks if assets are missing.
- **Advanced Python Decorators**: Custom `@log_execution` for database monitoring and `@singleton` for global manager instances.
- **Responsive Camera**: Smooth camera following the player with bounding limits.