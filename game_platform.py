"""
Platform class for level geometry
"""

import pygame

class Platform(pygame.sprite.Sprite):
    def __init__(self, x, y, width, height):
        super().__init__()
        
        # Create platform sprite
        self.image = pygame.Surface((width, height))
        self.image.fill((100, 100, 100))  # Gray color
        
        # Add some visual detail
        pygame.draw.rect(self.image, (150, 150, 150), (0, 0, width, 4))  # Top border
        pygame.draw.rect(self.image, (80, 80, 80), (0, height-4, width, 4))  # Bottom border
        
        self.rect = pygame.Rect(x, y, width, height)
