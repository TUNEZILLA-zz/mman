"""
Enemy classes for the Mega Man clone
"""

import pygame
import random

class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.health = 1
        self.max_health = 1
        self.damage = 10
        self.impact_frames = 0
        self.max_impact_frames = 10
        
    def take_damage(self, damage=1):
        """Take damage from player attacks"""
        if not self.dying:
            self.health -= damage
            self.impact_frames = self.max_impact_frames  # Start impact animation
            if self.health <= 0:
                self.start_death_animation()
    
    def start_death_animation(self):
        """Start death animation"""
        self.dying = True
        self.death_timer = 0
        self.velocity_x = 0
        self.velocity_y = -3  # Small upward movement
    
    def update_impact(self):
        """Update impact animation"""
        if self.impact_frames > 0:
            self.impact_frames -= 1
            # Flash white during impact
            if self.impact_frames % 2 == 0:
                self.image.fill((255, 255, 255))  # White flash
            else:
                self.restore_normal_color()
    
    def restore_normal_color(self):
        """Restore enemy to normal color - override in subclasses"""
        pass

class Mettaur(Enemy):
    """Classic Mettaur enemy that hides in its shell"""
    def __init__(self, x, y):
        super().__init__(x, y)
        
        # Create Mettaur sprite (simple representation)
        self.image = pygame.Surface((32, 32))
        self.image.fill((255, 0, 0))  # Red color
        
        # Add some detail
        pygame.draw.rect(self.image, (200, 0, 0), (4, 4, 24, 24))  # Inner rectangle
        pygame.draw.circle(self.image, (255, 255, 255), (16, 12), 3)  # Eye
        
        self.rect = pygame.Rect(x, y, 32, 32)
        
        # Movement
        self.velocity_x = 0
        self.velocity_y = 0
        self.speed = 1
        self.direction = 1  # 1 for right, -1 for left
        self.move_timer = 0
        self.move_duration = 60  # frames
        
        # Smart AI
        self.player_detection_range = 150
        self.aggressive_mode = False
        self.aggressive_timer = 0
        self.aggressive_duration = 180  # frames
        self.last_player_x = 0
        self.ground_level = 0
        
        # State
        self.hidden = False
        self.hide_timer = 0
        self.hide_duration = 120  # frames
        self.normal_color = (255, 0, 0)
        self.hidden_color = (100, 100, 100)
        
        # Death animation
        self.dying = False
        self.death_timer = 0
        self.death_duration = 30  # frames
        
        # Ground detection
        self.on_ground = False
        self.ground_level = self.rect.bottom
        
    def update(self, player=None):
        """Update Mettaur behavior with smart AI"""
        # Update death animation first
        if self.dying:
            self.death_timer += 1
            self.rect.y += self.velocity_y
            self.velocity_y += 0.2  # Gravity
            
            if self.death_timer >= self.death_duration:
                self.kill()
            return
        
        # Update impact animation
        self.update_impact()
        
        # Only update normal behavior if not in impact frames
        if self.impact_frames <= 0:
            self.move_timer += 1
            self.hide_timer += 1
            
            # Smart AI: detect player and respond
            if player:
                self.smart_ai_update(player)
            else:
                # Fallback to simple AI
                self.simple_ai_update()
            
            # Update position
            self.rect.x += self.velocity_x
            
            # Keep enemy on ground
            if self.rect.bottom > self.ground_level:
                self.rect.bottom = self.ground_level
                self.on_ground = True
            else:
                self.on_ground = False
    
    def smart_ai_update(self, player):
        """Smart AI that responds to player"""
        # Calculate distance to player
        distance_to_player = abs(self.rect.centerx - player.rect.centerx)
        
        # Player detection
        if distance_to_player < self.player_detection_range:
            self.aggressive_mode = True
            self.aggressive_timer = self.aggressive_duration
            
            # Face the player
            if player.rect.centerx > self.rect.centerx:
                self.direction = 1
            else:
                self.direction = -1
            
            # Move towards player if not too close
            if distance_to_player > 50:
                self.velocity_x = self.speed * 1.5 * self.direction  # Faster when chasing
            else:
                self.velocity_x = 0  # Stop when close
            
            # Hide less often when aggressive
            if self.hide_timer >= self.hide_duration * 2:
                self.hidden = not self.hidden
                self.hide_timer = 0
                self.update_appearance()
        else:
            # Not detecting player, use simple AI
            self.simple_ai_update()
        
        # Update aggressive timer
        if self.aggressive_mode:
            self.aggressive_timer -= 1
            if self.aggressive_timer <= 0:
                self.aggressive_mode = False
    
    def simple_ai_update(self):
        """Simple AI for when player is not detected"""
        # Basic patrol behavior
        if self.move_timer >= self.move_duration:
            self.direction *= -1
            self.move_timer = 0
        
        # Move
        if not self.hidden:
            self.velocity_x = self.speed * self.direction
        else:
            self.velocity_x = 0
        
        # Normal hiding behavior
        if self.hide_timer >= self.hide_duration:
            self.hidden = not self.hidden
            self.hide_timer = 0
            self.update_appearance()
    
    def update_appearance(self):
        """Update Mettaur's visual appearance"""
        if self.dying:
            # Death animation - flashing and shrinking
            if self.death_timer % 3 == 0:
                self.image.fill((255, 255, 0))  # Yellow flash
            else:
                self.image.fill((255, 0, 0))  # Red
        elif self.hidden:
            self.image.fill(self.hidden_color)  # Gray when hidden
        else:
            self.image.fill(self.normal_color)  # Red when visible
            pygame.draw.rect(self.image, (200, 0, 0), (4, 4, 24, 24))
            pygame.draw.circle(self.image, (255, 255, 255), (16, 12), 3)
    
    def restore_normal_color(self):
        """Restore Mettaur to normal color"""
        self.update_appearance()

class SniperJoe(Enemy):
    """Sniper Joe enemy that shoots at the player"""
    def __init__(self, x, y):
        super().__init__(x, y)
        
        # Create Sniper Joe sprite
        self.image = pygame.Surface((32, 32))
        self.image.fill((0, 255, 0))  # Green color
        
        # Add detail
        pygame.draw.rect(self.image, (0, 200, 0), (4, 4, 24, 24))
        pygame.draw.circle(self.image, (255, 255, 255), (16, 12), 3)  # Eye
        
        self.rect = pygame.Rect(x, y, 32, 32)
        
        # Shooting
        self.shoot_timer = 0
        self.shoot_delay = 180  # frames (3 seconds)
        self.bullets = []
        
    def update(self):
        """Update Sniper Joe behavior"""
        self.shoot_timer += 1
        
        # Shoot periodically
        if self.shoot_timer >= self.shoot_delay:
            self.shoot()
            self.shoot_timer = 0
    
    def shoot(self):
        """Shoot at player (simplified)"""
        # This would create a bullet, but for now just a placeholder
        pass
