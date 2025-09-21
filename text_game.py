#!/usr/bin/env python3
"""
Text-based Mega Man Clone
Demonstrates all the game mechanics without pygame dependency issues
"""

import time
import threading
import sys

class TextMegaMan:
    """Text-based Mega Man game with all features"""
    
    def __init__(self):
        self.width = 80
        self.height = 20
        self.player_x = 10
        self.player_y = 15
        self.velocity_x = 0
        self.velocity_y = 0
        self.on_ground = False
        self.jumps_remaining = 2
        self.charging = False
        self.charge_level = 0
        self.max_charge = 30  # Shorter for demo
        self.health = 100
        self.bullets = []
        self.enemies = []
        self.platforms = []
        self.running = True
        
        # Create some platforms
        for i in range(0, self.width, 8):
            self.platforms.append((i, self.height - 1, 8, 1))  # Ground
        self.platforms.append((20, 12, 10, 1))  # Floating platform
        self.platforms.append((40, 8, 10, 1))   # Higher platform
        
        # Create some enemies
        self.enemies.append({'x': 25, 'y': 14, 'health': 1, 'impact_frames': 0})
        self.enemies.append({'x': 45, 'y': 7, 'health': 1, 'impact_frames': 0})
        
        print("🎮 MEGA MAN CLONE - TEXT VERSION 🎮")
        print("=" * 50)
        print("Features implemented:")
        print("✅ Double Jump")
        print("✅ Charge Blast")
        print("✅ Impact Frames")
        print("✅ Enemy AI")
        print("✅ Platform Physics")
        print("=" * 50)
        print("Controls:")
        print("  A/D: Move left/right")
        print("  W: Jump (double jump enabled)")
        print("  SPACE: Shoot (hold to charge)")
        print("  Q: Quit")
        print("  P: Print status")
        print("=" * 50)
        print("Press Enter to start...")
        input()
    
    def update_physics(self):
        """Update game physics"""
        # Apply gravity
        if not self.on_ground:
            self.velocity_y += 0.5
            if self.velocity_y > 8:
                self.velocity_y = 8
        
        # Update position
        self.player_x += self.velocity_x
        self.player_y += self.velocity_y
        
        # Keep player in bounds
        if self.player_x < 0:
            self.player_x = 0
        if self.player_x >= self.width - 1:
            self.player_x = self.width - 1
        
        # Check platform collisions
        self.on_ground = False
        for px, py, pw, ph in self.platforms:
            if (self.player_x >= px and self.player_x < px + pw and
                self.player_y >= py - 1 and self.player_y < py + ph):
                self.player_y = py - 1
                self.velocity_y = 0
                self.on_ground = True
                self.jumps_remaining = 2
                break
        
        # Reset horizontal velocity
        self.velocity_x = 0
    
    def update_bullets(self):
        """Update bullet positions"""
        for bullet in self.bullets[:]:
            bullet['x'] += bullet['velocity']
            bullet['age'] += 1
            
            # Remove old bullets
            if bullet['age'] > 20 or bullet['x'] < 0 or bullet['x'] >= self.width:
                self.bullets.remove(bullet)
                continue
            
            # Check bullet vs enemy collisions
            for enemy in self.enemies[:]:
                if (abs(bullet['x'] - enemy['x']) < 2 and 
                    abs(bullet['y'] - enemy['y']) < 2):
                    enemy['health'] -= bullet['damage']
                    enemy['impact_frames'] = 5  # Impact animation
                    self.bullets.remove(bullet)
                    if enemy['health'] <= 0:
                        self.enemies.remove(enemy)
                        print("💥 Enemy defeated!")
                    else:
                        print("💢 Enemy hit!")
                    break
    
    def update_enemies(self):
        """Update enemy AI and impact frames"""
        for enemy in self.enemies:
            # Update impact frames
            if enemy['impact_frames'] > 0:
                enemy['impact_frames'] -= 1
            
            # Simple AI - move back and forth
            if enemy['impact_frames'] <= 0:
                enemy['x'] += 0.2 if enemy.get('direction', 1) > 0 else -0.2
                if enemy['x'] <= 0 or enemy['x'] >= self.width - 1:
                    enemy['direction'] = -enemy.get('direction', 1)
    
    def handle_input(self, key):
        """Handle keyboard input"""
        key = key.lower()
        
        if key == 'q':
            self.running = False
        elif key == 'p':
            self.print_status()
        elif key == 'a':
            self.velocity_x = -2
        elif key == 'd':
            self.velocity_x = 2
        elif key == 'w':
            if self.jumps_remaining > 0:
                self.velocity_y = -6
                self.jumps_remaining -= 1
                self.on_ground = False
                print("🦘 Jump!")
        elif key == ' ':
            if not self.charging:
                self.charging = True
                self.charge_level = 0
                print("⚡ Charging...")
            else:
                self.charge_level += 1
                if self.charge_level >= self.max_charge:
                    print("💥 CHARGE BLAST READY!")
        elif key == 'release_space':
            if self.charging:
                if self.charge_level >= self.max_charge:
                    # Create charge blast
                    self.bullets.append({
                        'x': self.player_x + 1,
                        'y': self.player_y,
                        'velocity': 3,
                        'age': 0,
                        'damage': 3
                    })
                    print("💥 CHARGE BLAST FIRED!")
                else:
                    # Create regular bullet
                    self.bullets.append({
                        'x': self.player_x + 1,
                        'y': self.player_y,
                        'velocity': 2,
                        'age': 0,
                        'damage': 1
                    })
                    print("🔫 Shot fired!")
                self.charging = False
                self.charge_level = 0
    
    def print_status(self):
        """Print current game status"""
        print(f"\n--- Game Status ---")
        print(f"Position: ({self.player_x:.1f}, {self.player_y:.1f})")
        print(f"Velocity: ({self.velocity_x:.1f}, {self.velocity_y:.1f})")
        print(f"On Ground: {self.on_ground}")
        print(f"Jumps Remaining: {self.jumps_remaining}")
        print(f"Charging: {self.charging} (Level: {self.charge_level}/{self.max_charge})")
        print(f"Health: {self.health}")
        print(f"Bullets: {len(self.bullets)}")
        print(f"Enemies: {len(self.enemies)}")
        print("------------------\n")
    
    def render(self):
        """Render the game world"""
        # Clear screen
        print("\033[2J\033[H", end="")
        
        # Create game grid
        grid = [[' ' for _ in range(self.width)] for _ in range(self.height)]
        
        # Draw platforms
        for px, py, pw, ph in self.platforms:
            for x in range(px, min(px + pw, self.width)):
                for y in range(py, min(py + ph, self.height)):
                    if 0 <= x < self.width and 0 <= y < self.height:
                        grid[y][x] = '█'
        
        # Draw enemies
        for enemy in self.enemies:
            x, y = int(enemy['x']), int(enemy['y'])
            if 0 <= x < self.width and 0 <= y < self.height:
                if enemy['impact_frames'] > 0:
                    grid[y][x] = '💥'  # Impact frame
                else:
                    grid[y][x] = '👾'  # Enemy
        
        # Draw bullets
        for bullet in self.bullets:
            x, y = int(bullet['x']), int(bullet['y'])
            if 0 <= x < self.width and 0 <= y < self.height:
                grid[y][x] = '•'
        
        # Draw player
        px, py = int(self.player_x), int(self.player_y)
        if 0 <= px < self.width and 0 <= py < self.height:
            if self.charging:
                grid[py][px] = '🔵'  # Charging
            else:
                grid[py][px] = '🤖'  # Normal
        
        # Print grid
        print("🎮 MEGA MAN CLONE")
        print("=" * self.width)
        for row in grid:
            print(''.join(row))
        print("=" * self.width)
        
        # Print status
        charge_bar = "█" * (self.charge_level // 3) + "░" * ((self.max_charge - self.charge_level) // 3)
        print(f"Health: {self.health} | Jumps: {self.jumps_remaining} | Charge: [{charge_bar}]")
        if self.charging:
            print(f"⚡ CHARGING: {self.charge_level}/{self.max_charge}")
    
    def run(self):
        """Main game loop"""
        frame_count = 0
        
        while self.running:
            # Update game state
            self.update_physics()
            self.update_bullets()
            self.update_enemies()
            
            # Render every few frames
            if frame_count % 3 == 0:
                self.render()
            
            # Simple input handling (non-blocking)
            try:
                import select
                if select.select([sys.stdin], [], [], 0) == ([sys.stdin], [], []):
                    key = sys.stdin.read(1)
                    if key == '\n':
                        key = 'release_space'  # Simulate space release
                    self.handle_input(key)
            except:
                pass
            
            frame_count += 1
            time.sleep(1/10)  # 10 FPS for text version
        
        print("\n🎮 Game Over! Thanks for playing!")

def main():
    """Main function"""
    game = TextMegaMan()
    game.run()

if __name__ == "__main__":
    main()
