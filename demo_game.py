#!/usr/bin/env python3
"""
Mega Man Clone Demo - Automated demonstration
Shows all features without requiring user input
"""

import time
import random

class MegaManDemo:
    """Automated demo of Mega Man Clone features"""
    
    def __init__(self):
        self.width = 60
        self.height = 15
        self.player_x = 10
        self.player_y = 12
        self.velocity_x = 0
        self.velocity_y = 0
        self.on_ground = False
        self.jumps_remaining = 2
        self.charging = False
        self.charge_level = 0
        self.max_charge = 20
        self.health = 100
        self.bullets = []
        self.enemies = []
        self.platforms = []
        self.running = True
        self.demo_step = 0
        self.demo_timer = 0
        
        # Create platforms
        for i in range(0, self.width, 6):
            self.platforms.append((i, self.height - 1, 6, 1))  # Ground
        self.platforms.append((20, 10, 8, 1))  # Floating platform
        self.platforms.append((35, 7, 8, 1))   # Higher platform
        
        # Create enemies
        self.enemies.append({'x': 25, 'y': 9, 'health': 1, 'impact_frames': 0, 'direction': 1})
        self.enemies.append({'x': 40, 'y': 6, 'health': 1, 'impact_frames': 0, 'direction': -1})
        
        print("🎮 MEGA MAN CLONE - AUTOMATED DEMO 🎮")
        print("=" * 60)
        print("Demonstrating all implemented features:")
        print("✅ Double Jump")
        print("✅ Charge Blast") 
        print("✅ Impact Frames")
        print("✅ Enemy AI")
        print("✅ Platform Physics")
        print("=" * 60)
        print("Watch the demo...")
        time.sleep(2)
    
    def update_physics(self):
        """Update game physics"""
        # Apply gravity
        if not self.on_ground:
            self.velocity_y += 0.3
            if self.velocity_y > 5:
                self.velocity_y = 5
        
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
            if bullet['age'] > 15 or bullet['x'] < 0 or bullet['x'] >= self.width:
                self.bullets.remove(bullet)
                continue
            
            # Check bullet vs enemy collisions
            for enemy in self.enemies[:]:
                if (abs(bullet['x'] - enemy['x']) < 2 and 
                    abs(bullet['y'] - enemy['y']) < 2):
                    enemy['health'] -= bullet['damage']
                    enemy['impact_frames'] = 8  # Impact animation
                    self.bullets.remove(bullet)
                    if enemy['health'] <= 0:
                        self.enemies.remove(enemy)
                    break
    
    def update_enemies(self):
        """Update enemy AI and impact frames"""
        for enemy in self.enemies:
            # Update impact frames
            if enemy['impact_frames'] > 0:
                enemy['impact_frames'] -= 1
            
            # Simple AI - move back and forth
            if enemy['impact_frames'] <= 0:
                enemy['x'] += 0.1 * enemy['direction']
                if enemy['x'] <= 0 or enemy['x'] >= self.width - 1:
                    enemy['direction'] = -enemy['direction']
    
    def demo_actions(self):
        """Perform demo actions automatically"""
        self.demo_timer += 1
        
        # Demo sequence
        if self.demo_step == 0 and self.demo_timer > 10:
            # Move right
            self.velocity_x = 1
            if self.demo_timer > 30:
                self.demo_step = 1
                self.demo_timer = 0
                
        elif self.demo_step == 1 and self.demo_timer > 5:
            # Jump
            if self.jumps_remaining > 0:
                self.velocity_y = -4
                self.jumps_remaining -= 1
                self.on_ground = False
            self.demo_step = 2
            self.demo_timer = 0
            
        elif self.demo_step == 2 and self.demo_timer > 10:
            # Double jump
            if self.jumps_remaining > 0:
                self.velocity_y = -4
                self.jumps_remaining -= 1
            self.demo_step = 3
            self.demo_timer = 0
            
        elif self.demo_step == 3 and self.demo_timer > 20:
            # Start charging
            self.charging = True
            self.charge_level += 1
            if self.charge_level >= self.max_charge:
                self.demo_step = 4
                self.demo_timer = 0
                
        elif self.demo_step == 4 and self.demo_timer > 5:
            # Fire charge blast
            self.bullets.append({
                'x': self.player_x + 1,
                'y': self.player_y,
                'velocity': 2,
                'age': 0,
                'damage': 3
            })
            self.charging = False
            self.charge_level = 0
            self.demo_step = 5
            self.demo_timer = 0
            
        elif self.demo_step == 5 and self.demo_timer > 20:
            # Move to second enemy
            self.velocity_x = 1
            if self.demo_timer > 40:
                self.demo_step = 6
                self.demo_timer = 0
                
        elif self.demo_step == 6 and self.demo_timer > 10:
            # Fire regular shots
            self.bullets.append({
                'x': self.player_x + 1,
                'y': self.player_y,
                'velocity': 2,
                'age': 0,
                'damage': 1
            })
            if self.demo_timer > 30:
                self.demo_step = 7
                self.demo_timer = 0
                
        elif self.demo_step == 7 and self.demo_timer > 20:
            # End demo
            self.running = False
    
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
                if bullet['damage'] > 1:
                    grid[y][x] = '💥'  # Charge blast
                else:
                    grid[y][x] = '•'   # Regular bullet
        
        # Draw player
        px, py = int(self.player_x), int(self.player_y)
        if 0 <= px < self.width and 0 <= py < self.height:
            if self.charging:
                grid[py][px] = '🔵'  # Charging
            else:
                grid[py][px] = '🤖'  # Normal
        
        # Print grid
        print("🎮 MEGA MAN CLONE - LIVE DEMO")
        print("=" * self.width)
        for row in grid:
            print(''.join(row))
        print("=" * self.width)
        
        # Print status
        charge_bar = "█" * (self.charge_level // 2) + "░" * ((self.max_charge - self.charge_level) // 2)
        print(f"Health: {self.health} | Jumps: {self.jumps_remaining} | Charge: [{charge_bar}]")
        
        # Print demo status
        demo_actions = [
            "Moving right...",
            "Jumping!",
            "Double jump!",
            "Charging blast...",
            "CHARGE BLAST FIRED!",
            "Moving to next enemy...",
            "Firing regular shots...",
            "Demo complete!"
        ]
        if self.demo_step < len(demo_actions):
            print(f"Demo: {demo_actions[self.demo_step]}")
        
        if self.charging:
            print(f"⚡ CHARGING: {self.charge_level}/{self.max_charge}")
    
    def run(self):
        """Main demo loop"""
        while self.running:
            # Update game state
            self.update_physics()
            self.update_bullets()
            self.update_enemies()
            self.demo_actions()
            
            # Render
            self.render()
            
            time.sleep(0.2)  # 5 FPS for demo
        
        print("\n🎮 Demo Complete!")
        print("All features demonstrated:")
        print("✅ Player movement and physics")
        print("✅ Double jump mechanics")
        print("✅ Charge blast system")
        print("✅ Impact frames on enemies")
        print("✅ Enemy AI and movement")
        print("✅ Bullet collision detection")
        print("✅ Platform collision system")

def main():
    """Main function"""
    demo = MegaManDemo()
    demo.run()

if __name__ == "__main__":
    main()
