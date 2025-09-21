"""
Main game class that manages the overall game state
"""

import pygame
import random
from player import Player
from level import Level
from camera import Camera
from sounds import SoundManager

class Game:
    def __init__(self):
        """Initialize the game"""
        self.screen_width = 1024
        self.screen_height = 768
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("Mega Man Clone")
        
        # Game state
        self.state = "playing"  # playing, paused, game_over, menu
        self.restart_message_timer = 0
        self.restart_message_duration = 120  # frames (2 seconds)
        
        # Level progression
        self.current_level = 1
        self.max_level = 2
        self.level_complete_timer = 0
        self.level_complete_duration = 180  # frames (3 seconds)
        
        # Rain effect
        self.rain_drops = []
        self.rain_intensity = 50  # number of rain drops
        self.rain_speed = 3
        
        # Initialize game objects
        self.player = Player(100, 500)
        self.level = Level()
        self.camera = Camera(self.screen_width, self.screen_height)
        self.sound_manager = SoundManager()
        
        # Initialize controller
        self.controller = None
        self.init_controller()
        
        # Game groups for collision detection
        self.all_sprites = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.platforms = pygame.sprite.Group()
        
        # Add player to sprite group
        self.all_sprites.add(self.player)
        
        # Load level
        self.load_current_level()
        
        # Initialize rain
        self.init_rain()
        
        # Colors
        self.bg_color = (0, 0, 0)  # Black background
    
    def init_controller(self):
        """Initialize game controller if available"""
        pygame.joystick.init()
        if pygame.joystick.get_count() > 0:
            self.controller = pygame.joystick.Joystick(0)
            self.controller.init()
            print(f"Controller connected: {self.controller.get_name()}")
        else:
            print("No controller detected")
    
    def handle_event(self, event):
        """Handle pygame events"""
        if self.state == "playing":
            self.player.handle_event(event)
            
            # Handle shooting
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                bullet = self.player.shoot()
                if bullet:
                    self.bullets.add(bullet)
                    self.all_sprites.add(bullet)
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if self.state == "paused":
                    self.state = "playing"
                else:
                    self.state = "paused"
        elif event.type == pygame.JOYBUTTONDOWN:
            if event.button == 7:  # Start button
                if self.state == "paused":
                    self.state = "playing"
                else:
                    self.state = "paused"
    
    def update(self):
        """Update game state"""
        if self.state == "playing":
            # Handle charging and shooting
            keys = pygame.key.get_pressed()
            if keys[pygame.K_SPACE]:
                # Handle charging
                if not self.player.charging:
                    self.player.charging = True
                    self.player.charge_level = 0
                else:
                    self.player.charge_level += 1
                    if self.player.charge_level >= self.player.max_charge:
                        self.player.charge_level = self.player.max_charge
            else:
                # Release charge
                if self.player.charging:
                    if self.player.charge_level >= self.player.max_charge and self.player.charge_blast_cooldown <= 0:
                        bullet = self.player.shoot_charge_blast()
                        if bullet:
                            self.bullets.add(bullet)
                            self.all_sprites.add(bullet)
                            self.sound_manager.play_charge_blast()
                    elif self.player.shoot_cooldown <= 0:
                        bullet = self.player.shoot()
                        if bullet:
                            self.bullets.add(bullet)
                            self.all_sprites.add(bullet)
                            self.sound_manager.play_shoot()
                    self.player.charging = False
                    self.player.charge_level = 0
            
            # Handle special weapons (X key or Y/Triangle button)
            special_weapon_pressed = keys[pygame.K_x]
            if self.controller:
                # Y button (button 3) for special weapons
                special_weapon_pressed = special_weapon_pressed or self.controller.get_button(3)
            
            if special_weapon_pressed:
                if self.player.shoot_cooldown <= 0:
                    weapon_bullets = self.player.shoot_special_weapon()
                    if weapon_bullets:
                        if isinstance(weapon_bullets, list):
                            for bullet in weapon_bullets:
                                self.bullets.add(bullet)
                                self.all_sprites.add(bullet)
                        else:
                            self.bullets.add(weapon_bullets)
                            self.all_sprites.add(weapon_bullets)
                        
                        # Play appropriate weapon sound
                        if self.player.current_weapon == "fire_storm":
                            self.sound_manager.play_fire_storm()
                        elif self.player.current_weapon == "ice_slasher":
                            self.sound_manager.play_ice_slasher()
                        elif self.player.current_weapon == "thunder_beam":
                            self.sound_manager.play_thunder_beam()
            
            # Handle jumping with sound
            if keys[pygame.K_UP] or keys[pygame.K_w]:
                if self.player.jump():
                    self.sound_manager.play_jump()
            
            # Handle level advancement
            if self.level_complete_timer > 0 and keys[pygame.K_SPACE]:
                self.advance_level()
            
            # Update player with controller support
            self.player.update(self.controller)
            
            # Update all other sprites (excluding player)
            for sprite in self.all_sprites:
                if sprite != self.player and hasattr(sprite, 'update'):
                    sprite.update()
            
            # Update enemies with smart AI
            for enemy in self.enemies:
                if hasattr(enemy, 'update'):
                    enemy.update(self.player)
            
            # Update camera to follow player
            self.camera.update(self.player)
            
            # Check if player fell off edge
            if self.player.fell_off_edge:
                self.restart_game()
            
            # Check level completion
            if len(self.enemies) == 0 and self.level_complete_timer == 0:
                self.complete_level()
            
            # Update rain
            self.update_rain()
            
            # Check collisions
            self.check_collisions()
    
    def check_collisions(self):
        """Check for collisions between game objects"""
        # Player vs platforms
        platform_hits = pygame.sprite.spritecollide(self.player, self.platforms, False)
        if platform_hits:
            self.player.handle_platform_collision(platform_hits)
        
        # Player vs enemies
        enemy_hits = pygame.sprite.spritecollide(self.player, self.enemies, False)
        if enemy_hits:
            self.player.take_damage()
        
        # Bullets vs enemies
        for bullet in self.bullets:
            enemy_hits = pygame.sprite.spritecollide(bullet, self.enemies, False)
            if enemy_hits:
                # Check if it's a piercing weapon
                if not getattr(bullet, 'piercing', False):
                    bullet.kill()
                
                for enemy in enemy_hits:
                    # Check if it's a charge blast for extra damage
                    damage = getattr(bullet, 'damage', 1)
                    if enemy.health > damage:
                        enemy.take_damage(damage)
                        self.sound_manager.play_hit()
                    else:
                        enemy.take_damage(damage)
                        self.sound_manager.play_death()
        
        # Bullets vs platforms
        for bullet in self.bullets:
            platform_hits = pygame.sprite.spritecollide(bullet, self.platforms, False)
            if platform_hits:
                # Check if it's a bouncing weapon
                if hasattr(bullet, 'bounce'):
                    bullet.bounce()
                else:
                    bullet.kill()
    
    def render(self):
        """Render the game"""
        self.screen.fill(self.bg_color)
        
        if self.state == "playing":
            # Render all sprites with camera offset
            for sprite in self.all_sprites:
                self.screen.blit(sprite.image, self.camera.apply(sprite))
            
            # Render platforms
            for platform in self.platforms:
                self.screen.blit(platform.image, self.camera.apply(platform))
            
            # Render charge indicator
            if self.player.charging:
                self.render_charge_indicator()
            
            # Render weapon energy meter
            self.render_weapon_energy_meter()
            
            # Render weapon selection
            self.render_weapon_selection()
            
            # Render level indicator
            self.render_level_indicator()
            
            # Render restart message
            if self.restart_message_timer > 0:
                self.render_restart_message()
                self.restart_message_timer -= 1
            
            # Render level complete message
            if self.level_complete_timer > 0:
                self.render_level_complete_message()
                self.level_complete_timer -= 1
            
            # Render rain
            self.render_rain()
            
            # Render bullet effects
            self.render_bullet_effects()
        
        elif self.state == "paused":
            # Render game with pause overlay
            for sprite in self.all_sprites:
                self.screen.blit(sprite.image, self.camera.apply(sprite))
            for platform in self.platforms:
                self.screen.blit(platform.image, self.camera.apply(platform))
            
            # Pause overlay
            overlay = pygame.Surface((self.screen_width, self.screen_height))
            overlay.set_alpha(128)
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 0))
            
            font = pygame.font.Font(None, 74)
            text = font.render("PAUSED", True, (255, 255, 255))
            text_rect = text.get_rect(center=(self.screen_width//2, self.screen_height//2))
            self.screen.blit(text, text_rect)
        
        pygame.display.flip()
    
    def restart_game(self):
        """Restart the game when player falls off edge"""
        # Reset player
        self.player.reset_player()
        
        # Reset camera
        self.camera.x = 0
        self.camera.y = 0
        
        # Clear all bullets
        self.bullets.empty()
        
        # Reset enemies (remove and recreate)
        self.enemies.empty()
        self.load_current_level()
        
        # Show restart message
        self.restart_message_timer = self.restart_message_duration
        
        print("Game restarted - Player fell off the edge!")
    
    def render_charge_indicator(self):
        """Render charge blast indicator"""
        # Calculate charge percentage
        charge_percent = self.player.charge_level / self.player.max_charge
        
        # Draw charge bar above player
        bar_width = 40
        bar_height = 6
        bar_x = self.player.rect.centerx - bar_width // 2
        bar_y = self.player.rect.top - 15
        
        # Apply camera offset
        bar_x -= self.camera.x
        bar_y -= self.camera.y
        
        # Draw background bar
        pygame.draw.rect(self.screen, (50, 50, 50), (bar_x, bar_y, bar_width, bar_height))
        
        # Draw charge bar
        if charge_percent > 0:
            charge_width = int(bar_width * charge_percent)
            color = (255, 255, 0) if charge_percent < 1.0 else (255, 0, 0)  # Yellow to red when fully charged
            pygame.draw.rect(self.screen, color, (bar_x, bar_y, charge_width, bar_height))
        
        # Draw border
        pygame.draw.rect(self.screen, (255, 255, 255), (bar_x, bar_y, bar_width, bar_height), 1)
    
    def render_weapon_energy_meter(self):
        """Render weapon energy meter"""
        # Calculate energy percentage
        energy_percent = self.player.weapon_energy / self.player.max_weapon_energy
        
        # Draw energy bar in top-left corner
        bar_width = 200
        bar_height = 20
        bar_x = 10
        bar_y = 10
        
        # Draw background bar
        pygame.draw.rect(self.screen, (50, 50, 50), (bar_x, bar_y, bar_width, bar_height))
        
        # Draw energy bar
        if energy_percent > 0:
            energy_width = int(bar_width * energy_percent)
            color = (0, 255, 0) if energy_percent > 0.5 else (255, 255, 0) if energy_percent > 0.2 else (255, 0, 0)
            pygame.draw.rect(self.screen, color, (bar_x, bar_y, energy_width, bar_height))
        
        # Draw border
        pygame.draw.rect(self.screen, (255, 255, 255), (bar_x, bar_y, bar_width, bar_height), 2)
        
        # Draw energy text
        font = pygame.font.Font(None, 24)
        text = font.render(f"Energy: {int(self.player.weapon_energy)}/{self.player.max_weapon_energy}", True, (255, 255, 255))
        self.screen.blit(text, (bar_x, bar_y + 25))
    
    def render_weapon_selection(self):
        """Render current weapon selection"""
        # Draw weapon selection in top-right corner
        font = pygame.font.Font(None, 24)
        
        # Current weapon
        current_weapon = self.player.current_weapon.replace("_", " ").title()
        text = font.render(f"Weapon: {current_weapon}", True, (255, 255, 255))
        self.screen.blit(text, (self.screen_width - 200, 10))
        
        # Weapon costs
        y_offset = 35
        for weapon_name, weapon_data in self.player.weapons.items():
            if weapon_name != "mega_buster":
                weapon_display = weapon_name.replace("_", " ").title()
                cost_text = f"{weapon_display}: {weapon_data['energy_cost']}"
                color = (255, 255, 255) if weapon_name == self.player.current_weapon else (150, 150, 150)
                text = font.render(cost_text, True, color)
                self.screen.blit(text, (self.screen_width - 200, y_offset))
                y_offset += 20
    
    def render_restart_message(self):
        """Render restart message"""
        font = pygame.font.Font(None, 48)
        text = font.render("GAME RESTARTED!", True, (255, 255, 0))
        text_rect = text.get_rect(center=(self.screen_width//2, self.screen_height//2 - 50))
        self.screen.blit(text, text_rect)
        
        font_small = pygame.font.Font(None, 24)
        text2 = font_small.render("Player fell off the edge", True, (255, 255, 255))
        text2_rect = text2.get_rect(center=(self.screen_width//2, self.screen_height//2))
        self.screen.blit(text2, text2_rect)
    
    def load_current_level(self):
        """Load the current level"""
        # Clear existing level
        self.platforms.empty()
        self.enemies.empty()
        
        # Load appropriate level
        if self.current_level == 1:
            self.level.load_level_1(self.platforms, self.enemies, self.all_sprites)
        elif self.current_level == 2:
            self.level.load_level_2(self.platforms, self.enemies, self.all_sprites)
    
    def complete_level(self):
        """Handle level completion"""
        if self.current_level < self.max_level:
            self.level_complete_timer = self.level_complete_duration
            print(f"Level {self.current_level} Complete!")
        else:
            print("All levels complete! Game finished!")
    
    def advance_level(self):
        """Advance to next level"""
        if self.current_level < self.max_level:
            self.current_level += 1
            self.player.reset_player()
            self.camera.x = 0
            self.camera.y = 0
            self.bullets.empty()
            self.load_current_level()
            print(f"Starting Level {self.current_level}!")
    
    def init_rain(self):
        """Initialize rain drops"""
        self.rain_drops = []
        for _ in range(self.rain_intensity):
            drop = {
                'x': random.randint(0, self.screen_width),
                'y': random.randint(-100, 0),
                'speed': random.randint(2, 5),
                'bounces': 0,
                'max_bounces': random.randint(1, 3),
                'bounce_speed': random.randint(1, 3)
            }
            self.rain_drops.append(drop)
    
    def update_rain(self):
        """Update rain drop positions with bouncing"""
        for drop in self.rain_drops:
            # Calculate ground level (considering camera offset)
            ground_level = 700 - self.camera.y
            
            # Move rain drop down
            drop['y'] += drop['speed']
            
            # Check if rain hits the ground
            if drop['y'] >= ground_level and drop['bounces'] < drop['max_bounces']:
                # Bounce the rain drop
                drop['y'] = ground_level - random.randint(5, 15)  # Slight bounce height
                drop['speed'] = -drop['bounce_speed']  # Reverse direction
                drop['bounces'] += 1
            elif drop['speed'] < 0:  # Rain is bouncing up
                # Apply gravity to bouncing rain
                drop['speed'] += 0.2
                if drop['speed'] >= 0:  # Start falling again
                    drop['speed'] = random.randint(2, 5)
            
            # Reset rain drop if it goes off screen or bounces too much
            if drop['y'] > self.screen_height or drop['bounces'] >= drop['max_bounces']:
                drop['y'] = random.randint(-100, 0)
                drop['x'] = random.randint(0, self.screen_width)
                drop['speed'] = random.randint(2, 5)
                drop['bounces'] = 0
    
    def render_rain(self):
        """Render rain effect with bouncing"""
        for drop in self.rain_drops:
            # Apply camera offset to rain
            screen_x = drop['x'] - self.camera.x
            screen_y = drop['y'] - self.camera.y
            
            # Only render if on screen
            if 0 <= screen_x <= self.screen_width and 0 <= screen_y <= self.screen_height:
                # Different colors and sizes for bouncing rain
                if drop['speed'] < 0:  # Bouncing up
                    # Smaller, more scattered droplets
                    rain_surface = pygame.Surface((1, 3), pygame.SRCALPHA)
                    rain_surface.fill((150, 180, 255, 40))  # Lighter, more transparent
                    self.screen.blit(rain_surface, (screen_x, screen_y))
                else:  # Falling down
                    # Normal rain drops
                    rain_surface = pygame.Surface((2, 10), pygame.SRCALPHA)
                    rain_surface.fill((100, 150, 255, 60))  # More transparent (60 instead of 255)
                    self.screen.blit(rain_surface, (screen_x, screen_y))
    
    def render_level_complete_message(self):
        """Render level complete message"""
        if self.current_level < self.max_level:
            font = pygame.font.Font(None, 48)
            text = font.render(f"LEVEL {self.current_level} COMPLETE!", True, (0, 255, 0))
            text_rect = text.get_rect(center=(self.screen_width//2, self.screen_height//2 - 50))
            self.screen.blit(text, text_rect)
            
            font_small = pygame.font.Font(None, 24)
            text2 = font_small.render("Press SPACE to continue to next level", True, (255, 255, 255))
            text2_rect = text2.get_rect(center=(self.screen_width//2, self.screen_height//2))
            self.screen.blit(text2, text2_rect)
        else:
            font = pygame.font.Font(None, 48)
            text = font.render("ALL LEVELS COMPLETE!", True, (255, 255, 0))
            text_rect = text.get_rect(center=(self.screen_width//2, self.screen_height//2 - 50))
            self.screen.blit(text, text_rect)
            
            font_small = pygame.font.Font(None, 24)
            text2 = font_small.render("Congratulations! You've beaten the game!", True, (255, 255, 255))
            text2_rect = text2.get_rect(center=(self.screen_width//2, self.screen_height//2))
            self.screen.blit(text2, text2_rect)
    
    def render_level_indicator(self):
        """Render current level indicator"""
        font = pygame.font.Font(None, 36)
        text = font.render(f"Level {self.current_level}", True, (255, 255, 255))
        self.screen.blit(text, (10, 60))
    
    def render_bullet_effects(self):
        """Render visual effects for bullets"""
        for bullet in self.bullets:
            # Apply camera offset
            bullet_screen_x = bullet.rect.centerx - self.camera.x
            bullet_screen_y = bullet.rect.centery - self.camera.y
            
            # Only render if bullet is on screen
            if -50 <= bullet_screen_x <= self.screen_width + 50 and -50 <= bullet_screen_y <= self.screen_height + 50:
                
                # Fire Storm trail effect
                if hasattr(bullet, 'trail_particles'):
                    for particle in bullet.trail_particles:
                        particle_x = particle['x'] - self.camera.x
                        particle_y = particle['y'] - self.camera.y
                        if 0 <= particle_x <= self.screen_width and 0 <= particle_y <= self.screen_height:
                            alpha = particle['life'] / 10.0
                            color = (int(255 * alpha), int(100 * alpha), 0)
                            pygame.draw.circle(self.screen, color, (int(particle_x), int(particle_y)), 2)
                
                # Ice Slasher crystal effect
                if hasattr(bullet, 'ice_crystals'):
                    for crystal in bullet.ice_crystals:
                        crystal_x = crystal['x'] - self.camera.x
                        crystal_y = crystal['y'] - self.camera.y
                        if 0 <= crystal_x <= self.screen_width and 0 <= crystal_y <= self.screen_height:
                            alpha = crystal['life'] / 15.0
                            color = (int(100 * alpha), int(200 * alpha), int(255 * alpha))
                            pygame.draw.circle(self.screen, color, (int(crystal_x), int(crystal_y)), 1)
                
                # Thunder Beam spark effect
                if hasattr(bullet, 'lightning_sparks'):
                    for spark in bullet.lightning_sparks:
                        spark_x = spark['x'] - self.camera.x
                        spark_y = spark['y'] - self.camera.y
                        if 0 <= spark_x <= self.screen_width and 0 <= spark_y <= self.screen_height:
                            alpha = spark['life'] / 8.0
                            color = (int(255 * alpha), int(255 * alpha), int(100 * alpha))
                            pygame.draw.circle(self.screen, color, (int(spark_x), int(spark_y)), 1)
