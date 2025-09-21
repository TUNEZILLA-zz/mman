#!/usr/bin/env python3
"""
Simplified Mega Man Clone - Fallback version without sound
This version works around pygame compatibility issues
"""

import sys
import os

# Try to import pygame, fall back to a simple version if it fails
try:
    import pygame
    pygame.init()
    PYGAME_AVAILABLE = True
except Exception as e:
    print(f"Pygame import failed: {e}")
    print("Running in simplified mode without graphics...")
    PYGAME_AVAILABLE = False

class SimpleGame:
    """Simplified game that works without pygame"""
    
    def __init__(self):
        self.running = True
        self.player_x = 100
        self.player_y = 500
        self.velocity_x = 0
        self.velocity_y = 0
        self.on_ground = False
        self.jumps_remaining = 2
        self.charging = False
        self.charge_level = 0
        self.max_charge = 60
        
        print("Mega Man Clone - Simplified Mode")
        print("Controls:")
        print("  A/D or Left/Right: Move")
        print("  W or Up: Jump (double jump enabled)")
        print("  Space: Shoot (hold to charge)")
        print("  Q: Quit")
        print("  P: Print status")
        print("\nGame started! Use keyboard input...")
    
    def update(self):
        """Update game state"""
        # Simple physics
        if not self.on_ground:
            self.velocity_y += 0.8  # gravity
            if self.velocity_y > 15:
                self.velocity_y = 15
        
        # Update position
        self.player_x += self.velocity_x
        self.player_y += self.velocity_y
        
        # Simple ground collision
        if self.player_y >= 500:
            self.player_y = 500
            self.velocity_y = 0
            self.on_ground = True
            self.jumps_remaining = 2
        else:
            self.on_ground = False
        
        # Reset horizontal velocity
        self.velocity_x = 0
    
    def handle_input(self, key):
        """Handle keyboard input"""
        key = key.lower()
        
        if key == 'q':
            self.running = False
        elif key == 'p':
            self.print_status()
        elif key in ['a', 'left']:
            self.velocity_x = -5
        elif key in ['d', 'right']:
            self.velocity_x = 5
        elif key in ['w', 'up']:
            if self.jumps_remaining > 0:
                self.velocity_y = -15
                self.jumps_remaining -= 1
                self.on_ground = False
                print("Jump!")
        elif key == ' ':
            if not self.charging:
                self.charging = True
                self.charge_level = 0
                print("Charging...")
            else:
                self.charge_level += 1
                if self.charge_level >= self.max_charge:
                    print("CHARGE BLAST!")
                    self.charging = False
                    self.charge_level = 0
        elif key == 'release_space':
            if self.charging:
                if self.charge_level >= self.max_charge:
                    print("Fired Charge Blast!")
                else:
                    print("Fired regular shot!")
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
        print("------------------\n")
    
    def run(self):
        """Main game loop"""
        import time
        
        while self.running:
            # Simple input handling
            try:
                import select
                import tty
                import termios
                
                if select.select([sys.stdin], [], [], 0) == ([sys.stdin], [], []):
                    key = sys.stdin.read(1)
                    self.handle_input(key)
            except:
                # Fallback for systems without select
                pass
            
            self.update()
            time.sleep(1/60)  # 60 FPS
        
        print("Game ended!")

def main():
    """Main function"""
    if PYGAME_AVAILABLE:
        print("Pygame is available! You can run the full game with: python3 main.py")
        print("Or run this simplified version for testing.")
        choice = input("Run simplified version? (y/n): ").lower()
        if choice != 'y':
            return
    
    game = SimpleGame()
    game.run()

if __name__ == "__main__":
    main()
