# Mega Man Clone

A Python implementation of the classic Mega Man game using Pygame.

## Features

- **Mega Man Character**: Blue character with classic movement and shooting mechanics
- **Advanced Movement**: Double jump, dash/slide, and wall jump abilities
- **Weapon System**: Mega Buster, Charge Blast, and 3 special weapons
- **Weapon Energy**: Energy meter system for special weapons
- **Special Weapons**: Fire Storm, Ice Slasher, and Thunder Beam
- **Death Animations**: Animated death sequences for player and enemies
- **Impact Frames**: Visual feedback when enemies are hit
- **Smart Enemy AI**: Mettaurs that detect, chase, and respond to the player
- **Game Restart**: Automatic restart when player falls off the edge
- **Level Progression**: Multiple levels that unlock when all enemies are defeated
- **Rain Effect**: Atmospheric rain that follows the camera
- **Level System**: Multiple platforms and obstacles
- **Camera System**: Smooth camera following the player
- **Game States**: Playing and pause functionality
- **Sound Effects**: Basic sound effects for actions

## Controls

### Keyboard Controls

#### Basic Movement
- **Arrow Keys** or **WASD**: Move left/right and jump
- **Shift**: Dash/Slide (horizontal boost)
- **Escape**: Pause/Unpause game

#### Combat
- **Spacebar**: Shoot Mega Buster (tap) or Charge Blast (hold)
- **X**: Fire special weapon (uses energy)
- **1-4**: Switch weapons (1=Mega Buster, 2=Fire Storm, 3=Ice Slasher, 4=Thunder Beam)

### Controller Controls

#### Basic Movement
- **Left Stick / D-Pad**: Move left/right
- **A / Cross**: Jump (double jump supported)
- **Right Trigger**: Dash/Slide (horizontal boost)
- **Start / Options**: Pause/Unpause game

#### Combat
- **B / Square**: Shoot Mega Buster (tap) or Charge Blast (hold)
- **Y / Triangle**: Fire special weapon (uses energy)
- **L/R Bumpers**: Cycle weapons (L=previous, R=next)

### Advanced Movement
- **Double Jump**: Press jump twice in the air
- **Wall Jump**: Jump while sliding on walls
- **Dash Jump**: Dash then jump for extra distance
- **Wall Slide**: Slide down walls when touching them

### Visual Indicators
- **Charge Bar**: Yellow/red bar above player when charging
- **Energy Meter**: Green/yellow/red bar in top-left corner
- **Weapon Display**: Current weapon and costs in top-right corner
- **Restart Message**: Yellow message when game restarts

### Game Features
- **Fall Detection**: Game restarts automatically if player falls off the edge
- **Smart AI**: Enemies detect and chase the player when nearby
- **Ground-Based Enemies**: Enemies stay on platforms and ground properly
- **Level System**: Complete Level 1 to unlock Level 2 with more challenges
- **Rain Atmosphere**: Dynamic rain effect that creates mood
- **Level Completion**: Defeat all enemies to advance to the next level

## Installation

1. Install Python 3.7 or higher
2. Install required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Game

### Full Version (with Pygame)
```bash
python3 main.py
```

### Alternative Versions
If you encounter pygame compatibility issues, try these alternatives:

**Text-based Version (No Dependencies):**
```bash
python3 text_game.py
```

**Simplified Version:**
```bash
python3 simple_game.py
```

### Troubleshooting
If you get pygame import errors, it's likely a compatibility issue with your Python version. The text-based version demonstrates all the same features without graphics dependencies.

## Game Mechanics

### Player (Mega Man)
- Blue character with 32x32 pixel sprite
- Can move left/right and jump
- Shoots yellow bullets with the Mega Buster
- Has health system (currently 100 HP)
- Takes damage from enemy contact

### Enemies
- **Mettaurs**: Red enemies that move back and forth
- Hide in their shells periodically (turn gray)
- Can be defeated by shooting them

### Level Design
- Ground platforms at the bottom
- Floating platforms at various heights
- Enemies placed strategically on platforms

## Technical Details

- Built with Pygame 2.5.2
- 60 FPS gameplay
- Sprite-based collision detection
- Camera system for scrolling levels
- Modular class structure for easy expansion

## Future Enhancements

- More enemy types (Sniper Joe, etc.)
- Special weapons system
- Boss battles
- Multiple levels
- Sound effects and music
- Better graphics and animations
- Power-ups and collectibles

## File Structure

- `main.py`: Entry point and main game loop
- `game.py`: Main game class managing overall state
- `player.py`: Mega Man character implementation
- `bullet.py`: Bullet/projectile system
- `enemy.py`: Enemy classes (Mettaur, Sniper Joe)
- `level.py`: Level loading and platform management
- `platform.py`: Platform/obstacle class
- `camera.py`: Camera system for scrolling
- `requirements.txt`: Python dependencies
