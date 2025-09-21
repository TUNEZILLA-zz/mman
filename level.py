"""
Level management and platform creation
"""

import pygame
from game_platform import Platform
from enemy import Mettaur

class Level:
    def __init__(self):
        self.platforms = []
        self.enemies = []
    
    def load_level_1(self, platform_group, enemy_group, all_sprites_group):
        """Load the first level with platforms and enemies"""
        # Ground platforms
        for i in range(20):
            platform = Platform(i * 64, 700, 64, 64)
            platform_group.add(platform)
            all_sprites_group.add(platform)
        
        # Floating platforms
        platforms_data = [
            (200, 600, 128, 32),
            (400, 500, 96, 32),
            (600, 400, 128, 32),
            (800, 300, 96, 32),
            (1000, 200, 128, 32),
            (300, 300, 64, 32),
            (700, 200, 64, 32),
        ]
        
        for x, y, width, height in platforms_data:
            platform = Platform(x, y, width, height)
            platform_group.add(platform)
            all_sprites_group.add(platform)
        
        # Add some enemies
        enemies_data = [
            (300, 650),  # Ground level
            (500, 450),  # On platform
            (750, 350),  # On platform
            (1100, 150), # On platform
        ]
        
        for x, y in enemies_data:
            enemy = Mettaur(x, y)
            # Set ground level for each enemy
            if y >= 650:  # Ground level enemies
                enemy.ground_level = 700
            else:  # Platform enemies
                enemy.ground_level = y + 32
            enemy_group.add(enemy)
            all_sprites_group.add(enemy)
    
    def load_level_2(self, platform_group, enemy_group, all_sprites_group):
        """Load the second level with more challenging layout"""
        # Ground platforms
        for i in range(25):  # Longer level
            platform = Platform(i * 64, 700, 64, 64)
            platform_group.add(platform)
            all_sprites_group.add(platform)
        
        # More complex floating platforms
        platforms_data = [
            (150, 600, 96, 32),   # Lower platform
            (300, 500, 64, 32),   # Medium platform
            (450, 400, 128, 32),  # Wide platform
            (650, 300, 64, 32),   # High platform
            (800, 200, 96, 32),   # Very high platform
            (1000, 350, 64, 32),  # Mid-high platform
            (1200, 250, 96, 32),  # High platform
            (1400, 150, 64, 32),  # Highest platform
            (200, 300, 64, 32),   # Hidden platform
            (600, 100, 96, 32),   # Secret platform
        ]
        
        for x, y, width, height in platforms_data:
            platform = Platform(x, y, width, height)
            platform_group.add(platform)
            all_sprites_group.add(platform)
        
        # More enemies for level 2
        enemies_data = [
            (200, 650),   # Ground level
            (350, 450),   # On platform
            (500, 350),   # On platform
            (700, 250),   # On platform
            (850, 150),   # On platform
            (1100, 300),  # On platform
            (1300, 200),  # On platform
            (1500, 100),  # On platform
            (250, 250),   # Hidden enemy
            (650, 50),    # Secret enemy
        ]
        
        for x, y in enemies_data:
            enemy = Mettaur(x, y)
            # Set ground level for each enemy
            if y >= 650:  # Ground level enemies
                enemy.ground_level = 700
            else:  # Platform enemies
                enemy.ground_level = y + 32
            # Make level 2 enemies slightly faster
            enemy.speed = 1.5
            enemy_group.add(enemy)
            all_sprites_group.add(enemy)
