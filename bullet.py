"""
Bullet class for Mega Man's Mega Buster
"""

import pygame
import random

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, facing_right=True):
        super().__init__()
        
        # Create bullet sprite
        self.image = pygame.Surface((8, 4))
        self.image.fill((255, 255, 0))  # Yellow bullet
        self.rect = pygame.Rect(x, y, 8, 4)
        
        # Movement
        self.speed = 10
        self.facing_right = facing_right
        self.velocity_x = self.speed if facing_right else -self.speed
        
        # Life
        self.lifetime = 120  # frames (2 seconds at 60fps)
        self.age = 0
    
    def update(self):
        """Update bullet position and lifetime"""
        self.rect.x += self.velocity_x
        self.age += 1
        
        # Remove bullet if it's too old
        if self.age >= self.lifetime:
            self.kill()
        
        # Remove bullet if it goes off screen (handled by game)
        if self.rect.x < -100 or self.rect.x > 2000:
            self.kill()

class ChargeBlast(pygame.sprite.Sprite):
    """Powerful charge blast bullet"""
    def __init__(self, x, y, facing_right=True):
        super().__init__()
        
        # Create larger, more powerful bullet
        self.image = pygame.Surface((16, 8))
        self.image.fill((255, 255, 0))  # Yellow
        # Add some visual effects
        pygame.draw.rect(self.image, (255, 200, 0), (0, 0, 16, 8), 2)  # Orange border
        pygame.draw.circle(self.image, (255, 255, 255), (8, 4), 2)  # White center
        
        self.rect = pygame.Rect(x, y, 16, 8)
        
        # Movement
        self.speed = 15  # Faster than regular bullets
        self.facing_right = facing_right
        self.velocity_x = self.speed if facing_right else -self.speed
        
        # Life
        self.lifetime = 180  # frames (3 seconds at 60fps)
        self.age = 0
        
        # Damage
        self.damage = 3  # More damage than regular bullets
    
    def update(self):
        """Update charge blast position and lifetime"""
        self.rect.x += self.velocity_x
        self.age += 1
        
        # Remove bullet if it's too old
        if self.age >= self.lifetime:
            self.kill()
        
        # Remove bullet if it goes off screen
        if self.rect.x < -100 or self.rect.x > 2000:
            self.kill()

class FireStorm(pygame.sprite.Sprite):
    """Fire Storm special weapon - multiple fireballs"""
    def __init__(self, x, y, facing_right=True):
        super().__init__()
        
        # Create fireball sprite
        self.image = pygame.Surface((10, 10))
        self.image.fill((255, 100, 0))  # Orange fire
        pygame.draw.circle(self.image, (255, 200, 0), (5, 5), 3)  # Yellow center
        
        self.rect = pygame.Rect(x, y, 10, 10)
        
        # Movement
        self.speed = 8
        self.facing_right = facing_right
        self.velocity_x = self.speed if facing_right else -self.speed
        self.velocity_y = 0
        
        # Life
        self.lifetime = 90  # frames
        self.age = 0
        
        # Damage
        self.damage = 2
        
        # Fire effect
        self.trail_particles = []
    
    def update(self):
        """Update fireball position and lifetime"""
        self.rect.x += self.velocity_x
        self.rect.y += self.velocity_y
        self.age += 1
        
        # Add fire trail effect
        if self.age % 3 == 0:  # Add particle every 3 frames
            self.trail_particles.append({
                'x': self.rect.centerx,
                'y': self.rect.centery,
                'life': 10
            })
        
        # Update trail particles
        for particle in self.trail_particles[:]:
            particle['life'] -= 1
            if particle['life'] <= 0:
                self.trail_particles.remove(particle)
        
        # Remove bullet if it's too old
        if self.age >= self.lifetime:
            self.kill()
        
        # Remove bullet if it goes off screen
        if self.rect.x < -100 or self.rect.x > 2000:
            self.kill()

class IceSlasher(pygame.sprite.Sprite):
    """Ice Slasher special weapon - bouncing ice projectile"""
    def __init__(self, x, y, facing_right=True):
        super().__init__()
        
        # Create ice projectile sprite
        self.image = pygame.Surface((12, 6))
        self.image.fill((0, 200, 255))  # Light blue ice
        pygame.draw.rect(self.image, (0, 150, 255), (0, 0, 12, 6), 2)  # Border
        
        self.rect = pygame.Rect(x, y, 12, 6)
        
        # Movement
        self.speed = 6
        self.facing_right = facing_right
        self.velocity_x = self.speed if facing_right else -self.speed
        self.velocity_y = 0
        
        # Bouncing
        self.bounces = 0
        self.max_bounces = 3
        
        # Life
        self.lifetime = 120  # frames
        self.age = 0
        
        # Damage
        self.damage = 2
        
        # Ice effect
        self.ice_crystals = []
    
    def update(self):
        """Update ice slasher position and bouncing"""
        self.rect.x += self.velocity_x
        self.rect.y += self.velocity_y
        self.age += 1
        
        # Add ice crystal effect
        if self.age % 5 == 0:  # Add crystal every 5 frames
            self.ice_crystals.append({
                'x': self.rect.centerx + random.randint(-5, 5),
                'y': self.rect.centery + random.randint(-5, 5),
                'life': 15
            })
        
        # Update ice crystals
        for crystal in self.ice_crystals[:]:
            crystal['life'] -= 1
            if crystal['life'] <= 0:
                self.ice_crystals.remove(crystal)
        
        # Remove bullet if it's too old
        if self.age >= self.lifetime:
            self.kill()
        
        # Remove bullet if it goes off screen
        if self.rect.x < -100 or self.rect.x > 2000:
            self.kill()
    
    def bounce(self):
        """Bounce off walls"""
        if self.bounces < self.max_bounces:
            self.velocity_x = -self.velocity_x
            self.bounces += 1
        else:
            self.kill()

class ThunderBeam(pygame.sprite.Sprite):
    """Thunder Beam special weapon - piercing lightning"""
    def __init__(self, x, y, facing_right=True):
        super().__init__()
        
        # Create lightning beam sprite
        self.image = pygame.Surface((20, 8))
        self.image.fill((255, 255, 0))  # Yellow lightning
        pygame.draw.rect(self.image, (255, 200, 0), (0, 0, 20, 8), 2)  # Orange border
        pygame.draw.circle(self.image, (255, 255, 255), (10, 4), 2)  # White center
        
        self.rect = pygame.Rect(x, y, 20, 8)
        
        # Movement
        self.speed = 12  # Fast piercing beam
        self.facing_right = facing_right
        self.velocity_x = self.speed if facing_right else -self.speed
        
        # Life
        self.lifetime = 60  # frames (short but powerful)
        self.age = 0
        
        # Damage
        self.damage = 4  # High damage
        self.piercing = True  # Goes through enemies
        
        # Lightning effect
        self.lightning_sparks = []
    
    def update(self):
        """Update thunder beam position and lifetime"""
        self.rect.x += self.velocity_x
        self.age += 1
        
        # Add lightning sparks effect
        if self.age % 2 == 0:  # Add spark every 2 frames
            self.lightning_sparks.append({
                'x': self.rect.centerx + random.randint(-10, 10),
                'y': self.rect.centery + random.randint(-5, 5),
                'life': 8
            })
        
        # Update lightning sparks
        for spark in self.lightning_sparks[:]:
            spark['life'] -= 1
            if spark['life'] <= 0:
                self.lightning_sparks.remove(spark)
        
        # Remove bullet if it's too old
        if self.age >= self.lifetime:
            self.kill()
        
        # Remove bullet if it goes off screen
        if self.rect.x < -100 or self.rect.x > 2000:
            self.kill()
