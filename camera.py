"""
Camera system for following the player and scrolling the view
"""

import pygame

class Camera:
    def __init__(self, screen_width, screen_height):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.x = 0
        self.y = 0
        self.target_x = 0
        self.target_y = 0
        self.follow_speed = 0.1
        
    def update(self, target):
        """Update camera to follow target"""
        # Calculate target position (center target on screen)
        self.target_x = target.rect.centerx - self.screen_width // 2
        self.target_y = target.rect.centery - self.screen_height // 2
        
        # Smooth camera movement
        self.x += (self.target_x - self.x) * self.follow_speed
        self.y += (self.target_y - self.y) * self.follow_speed
        
        # Keep camera within level bounds (optional)
        self.x = max(0, self.x)
        self.y = max(0, self.y)
    
    def apply(self, sprite):
        """Apply camera offset to sprite position"""
        return sprite.rect.move(-self.x, -self.y)
    
    def apply_rect(self, rect):
        """Apply camera offset to rectangle"""
        return rect.move(-self.x, -self.y)
