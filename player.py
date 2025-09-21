"""
Mega Man player character
"""

import pygame
import math
from bullet import Bullet, ChargeBlast, FireStorm, IceSlasher, ThunderBeam

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        
        # Create a simple blue rectangle for Mega Man
        self.image = pygame.Surface((32, 32))
        self.image.fill((0, 100, 255))  # Blue color
        self.rect = pygame.Rect(x, y, 32, 32)
        
        # Movement properties
        self.velocity_x = 0
        self.velocity_y = 0
        self.speed = 5
        self.jump_power = 15
        self.gravity = 0.8
        self.max_fall_speed = 15
        
        # State
        self.on_ground = False
        self.facing_right = True
        self.health = 100
        self.max_health = 100
        
        # Double jump
        self.jumps_remaining = 2
        self.max_jumps = 2
        
        # Shooting
        self.shoot_cooldown = 0
        self.shoot_delay = 10  # frames
        
        # Charge blast
        self.charge_level = 0
        self.max_charge = 60  # frames (1 second at 60fps)
        self.charging = False
        self.charge_blast_cooldown = 0
        self.charge_blast_delay = 30  # frames
        
        # Dash/Slide mechanics
        self.dashing = False
        self.dash_direction = 1
        self.dash_timer = 0
        self.dash_duration = 10  # frames
        self.dash_cooldown = 0
        self.dash_delay = 30  # frames
        self.dash_speed = 8
        
        # Wall jump
        self.wall_sliding = False
        self.wall_slide_speed = 2
        self.wall_jump_cooldown = 0
        self.wall_jump_delay = 10  # frames
        
        # Weapon energy system
        self.weapon_energy = 100
        self.max_weapon_energy = 100
        self.energy_regen_rate = 0.5  # per frame
        self.energy_drain_rate = 10  # per shot
        
        # Special weapons
        self.current_weapon = "mega_buster"
        self.weapons = {
            "mega_buster": {"energy_cost": 0, "unlocked": True},
            "fire_storm": {"energy_cost": 20, "unlocked": True},
            "ice_slasher": {"energy_cost": 15, "unlocked": True},
            "thunder_beam": {"energy_cost": 25, "unlocked": True}
        }
        
        # Death animation
        self.dying = False
        self.death_timer = 0
        self.death_duration = 60  # frames
        
        # Fall detection
        self.fell_off_edge = False
        self.fall_threshold = 800  # Y position where player is considered fallen
        
        # Animation
        self.animation_frame = 0
        self.animation_speed = 0.2
        
        # Input handling
        self.keys_pressed = set()
    
    def handle_event(self, event):
        """Handle input events"""
        if event.type == pygame.KEYDOWN:
            self.keys_pressed.add(event.key)
            if event.key == pygame.K_SPACE:
                self.shoot()
        elif event.type == pygame.KEYUP:
            self.keys_pressed.discard(event.key)
    
    def update(self, controller=None):
        """Update player state"""
        self.handle_input(controller)
        self.apply_physics()
        self.update_animation()
        
        # Update cooldowns
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1
        if self.charge_blast_cooldown > 0:
            self.charge_blast_cooldown -= 1
        if self.dash_cooldown > 0:
            self.dash_cooldown -= 1
        if self.wall_jump_cooldown > 0:
            self.wall_jump_cooldown -= 1
        
        # Update dash
        if self.dashing:
            self.dash_timer += 1
            if self.dash_timer >= self.dash_duration:
                self.dashing = False
                self.dash_timer = 0
                self.dash_cooldown = self.dash_delay
        
        # Update weapon energy
        if self.weapon_energy < self.max_weapon_energy:
            self.weapon_energy += self.energy_regen_rate
            if self.weapon_energy > self.max_weapon_energy:
                self.weapon_energy = self.max_weapon_energy
        
        # Update death animation
        if self.dying:
            self.death_timer += 1
            if self.death_timer >= self.death_duration:
                self.dying = False
                self.death_timer = 0
                # Reset player position or trigger game over
                self.health = self.max_health
                self.rect.x = 100
                self.rect.y = 500
    
    def handle_input(self, controller=None):
        """Handle continuous input from keyboard and controller"""
        if self.dying:
            return  # No input during death animation
            
        # Horizontal movement (only if not dashing)
        if not self.dashing:
            self.velocity_x = 0
            
            # Keyboard input
            if pygame.K_LEFT in self.keys_pressed or pygame.K_a in self.keys_pressed:
                self.velocity_x = -self.speed
                self.facing_right = False
            if pygame.K_RIGHT in self.keys_pressed or pygame.K_d in self.keys_pressed:
                self.velocity_x = self.speed
                self.facing_right = True
            
            # Controller input (Left stick and D-pad)
            if controller:
                # Left stick (axis 0)
                left_stick_x = controller.get_axis(0)
                if abs(left_stick_x) > 0.3:  # Dead zone
                    self.velocity_x = left_stick_x * self.speed
                    self.facing_right = left_stick_x > 0
                
                # D-pad
                hat = controller.get_hat(0)
                if hat[0] < 0:  # Left
                    self.velocity_x = -self.speed
                    self.facing_right = False
                elif hat[0] > 0:  # Right
                    self.velocity_x = self.speed
                    self.facing_right = True
        
        # Dash (Shift key or Right trigger)
        dash_pressed = (pygame.K_LSHIFT in self.keys_pressed or pygame.K_RSHIFT in self.keys_pressed)
        if controller:
            # Right trigger (axis 5) for dash
            right_trigger = controller.get_axis(5)
            dash_pressed = dash_pressed or right_trigger > 0.5
        
        if dash_pressed:
            if not self.dashing and self.dash_cooldown <= 0:
                self.start_dash()
        
        # Jumping (double jump and wall jump) - A/Cross button
        jump_pressed = (pygame.K_UP in self.keys_pressed or pygame.K_w in self.keys_pressed)
        if controller:
            # A button (button 0) for jump
            jump_pressed = jump_pressed or controller.get_button(0)
        
        if jump_pressed:
            if self.jumps_remaining > 0:
                self.velocity_y = -self.jump_power
                self.jumps_remaining -= 1
                self.on_ground = False
            elif self.wall_sliding and self.wall_jump_cooldown <= 0:
                self.wall_jump()
        
        # Weapon switching (1-4 keys or L/R bumpers)
        if pygame.K_1 in self.keys_pressed:
            self.current_weapon = "mega_buster"
        elif pygame.K_2 in self.keys_pressed:
            self.current_weapon = "fire_storm"
        elif pygame.K_3 in self.keys_pressed:
            self.current_weapon = "ice_slasher"
        elif pygame.K_4 in self.keys_pressed:
            self.current_weapon = "thunder_beam"
        
        # Controller weapon switching (L/R bumpers)
        if controller:
            # L bumper (button 4) - cycle weapons left
            if controller.get_button(4):
                weapons = ["mega_buster", "fire_storm", "ice_slasher", "thunder_beam"]
                current_index = weapons.index(self.current_weapon)
                self.current_weapon = weapons[(current_index - 1) % len(weapons)]
            # R bumper (button 5) - cycle weapons right
            elif controller.get_button(5):
                weapons = ["mega_buster", "fire_storm", "ice_slasher", "thunder_beam"]
                current_index = weapons.index(self.current_weapon)
                self.current_weapon = weapons[(current_index + 1) % len(weapons)]
        
        # Charging and shooting (Space key or B/Square button)
        shoot_pressed = pygame.K_SPACE in self.keys_pressed
        if controller:
            # B button (button 1) for shooting
            shoot_pressed = shoot_pressed or controller.get_button(1)
        
        if shoot_pressed:
            if not self.charging:
                self.charging = True
                self.charge_level = 0
            else:
                self.charge_level += 1
                if self.charge_level >= self.max_charge:
                    self.charge_level = self.max_charge
        else:
            if self.charging:
                # Release charge
                if self.charge_level >= self.max_charge and self.charge_blast_cooldown <= 0:
                    self.shoot_charge_blast()
                elif self.shoot_cooldown <= 0:
                    self.shoot()
                self.charging = False
                self.charge_level = 0
    
    def apply_physics(self):
        """Apply physics to player"""
        # Apply gravity
        if not self.on_ground:
            self.velocity_y += self.gravity
            if self.velocity_y > self.max_fall_speed:
                self.velocity_y = self.max_fall_speed
        
        # Update position
        self.rect.x += self.velocity_x
        self.rect.y += self.velocity_y
        
        # Check if player fell off the edge
        if self.rect.y > self.fall_threshold:
            self.fell_off_edge = True
        
        # Reset ground state and restore jumps when on ground
        if self.on_ground:
            self.jumps_remaining = self.max_jumps
        else:
            self.on_ground = False
    
    def shoot(self):
        """Shoot a bullet"""
        if self.shoot_cooldown <= 0:
            # Create bullet
            bullet_x = self.rect.right if self.facing_right else self.rect.left
            bullet_y = self.rect.centery
            bullet = Bullet(bullet_x, bullet_y, self.facing_right)
            
            # Add to game groups (this will be handled by the game class)
            self.shoot_cooldown = self.shoot_delay
            return bullet
        return None
    
    def jump(self):
        """Make the player jump (double jump enabled)"""
        if self.jumps_remaining > 0:
            self.velocity_y = -self.jump_power
            self.jumps_remaining -= 1
            self.on_ground = False
            return True
        return False
    
    def shoot_charge_blast(self):
        """Shoot a powerful charge blast"""
        if self.charge_blast_cooldown <= 0:
            # Create charge blast bullet
            bullet_x = self.rect.right if self.facing_right else self.rect.left
            bullet_y = self.rect.centery
            bullet = ChargeBlast(bullet_x, bullet_y, self.facing_right)
            
            self.charge_blast_cooldown = self.charge_blast_delay
            return bullet
        return None
    
    def start_dash(self):
        """Start a dash move"""
        self.dashing = True
        self.dash_timer = 0
        self.dash_direction = 1 if self.facing_right else -1
        self.velocity_x = self.dash_speed * self.dash_direction
        self.velocity_y = 0  # Cancel vertical velocity during dash
    
    def wall_jump(self):
        """Perform a wall jump"""
        self.velocity_y = -self.jump_power * 0.8  # Slightly weaker than normal jump
        self.velocity_x = -self.dash_direction * self.speed * 2  # Push away from wall
        self.wall_sliding = False
        self.wall_jump_cooldown = self.wall_jump_delay
    
    def shoot_special_weapon(self):
        """Shoot special weapon based on current selection"""
        weapon = self.weapons[self.current_weapon]
        if self.weapon_energy >= weapon["energy_cost"]:
            self.weapon_energy -= weapon["energy_cost"]
            
            if self.current_weapon == "fire_storm":
                return self.shoot_fire_storm()
            elif self.current_weapon == "ice_slasher":
                return self.shoot_ice_slasher()
            elif self.current_weapon == "thunder_beam":
                return self.shoot_thunder_beam()
        return None
    
    def shoot_fire_storm(self):
        """Shoot fire storm - multiple fireballs"""
        bullets = []
        for i in range(3):
            bullet_x = self.rect.right if self.facing_right else self.rect.left
            bullet_y = self.rect.centery + (i - 1) * 10
            bullet = FireStorm(bullet_x, bullet_y, self.facing_right)
            bullets.append(bullet)
        return bullets
    
    def shoot_ice_slasher(self):
        """Shoot ice slasher - bouncing ice projectile"""
        bullet_x = self.rect.right if self.facing_right else self.rect.left
        bullet_y = self.rect.centery
        bullet = IceSlasher(bullet_x, bullet_y, self.facing_right)
        return bullet
    
    def shoot_thunder_beam(self):
        """Shoot thunder beam - piercing lightning"""
        bullet_x = self.rect.right if self.facing_right else self.rect.left
        bullet_y = self.rect.centery
        bullet = ThunderBeam(bullet_x, bullet_y, self.facing_right)
        return bullet
    
    def start_death_animation(self):
        """Start death animation"""
        self.dying = True
        self.death_timer = 0
        self.velocity_x = 0
        self.velocity_y = -5  # Small upward movement
    
    def reset_player(self):
        """Reset player to starting position"""
        self.rect.x = 100
        self.rect.y = 500
        self.velocity_x = 0
        self.velocity_y = 0
        self.health = self.max_health
        self.weapon_energy = self.max_weapon_energy
        self.dying = False
        self.death_timer = 0
        self.fell_off_edge = False
        self.jumps_remaining = self.max_jumps
        self.on_ground = False
    
    def handle_platform_collision(self, platforms):
        """Handle collision with platforms"""
        self.wall_sliding = False
        
        for platform in platforms:
            # Check if landing on top of platform
            if (self.velocity_y > 0 and 
                self.rect.bottom > platform.rect.top and 
                self.rect.bottom < platform.rect.top + 20):
                self.rect.bottom = platform.rect.top
                self.velocity_y = 0
                self.on_ground = True
            
            # Check if hitting platform from below
            elif (self.velocity_y < 0 and 
                  self.rect.top < platform.rect.bottom and 
                  self.rect.top > platform.rect.bottom - 20):
                self.rect.top = platform.rect.bottom
                self.velocity_y = 0
            
            # Check horizontal collisions for wall sliding
            elif self.velocity_x > 0 and self.rect.right > platform.rect.left:
                self.rect.right = platform.rect.left
                # Check if we can wall slide
                if not self.on_ground and self.velocity_y > 0:
                    self.wall_sliding = True
                    self.velocity_y = min(self.velocity_y, self.wall_slide_speed)
            elif self.velocity_x < 0 and self.rect.left < platform.rect.right:
                self.rect.left = platform.rect.right
                # Check if we can wall slide
                if not self.on_ground and self.velocity_y > 0:
                    self.wall_sliding = True
                    self.velocity_y = min(self.velocity_y, self.wall_slide_speed)
    
    def take_damage(self, damage=10):
        """Take damage from enemies"""
        if not self.dying:
            self.health -= damage
            if self.health <= 0:
                self.health = 0
                self.start_death_animation()
    
    def update_animation(self):
        """Update player animation"""
        self.animation_frame += self.animation_speed
        if self.animation_frame >= 4:  # Simple 4-frame animation
            self.animation_frame = 0
        
        # Update visual appearance based on state
        if self.dying:
            # Death animation - flashing red
            if self.death_timer % 4 < 2:
                self.image.fill((255, 0, 0))  # Red flash
            else:
                self.image.fill((100, 0, 0))  # Dark red
        elif self.dashing:
            # Dashing - bright blue with trail effect
            self.image.fill((0, 200, 255))  # Bright blue
        elif self.wall_sliding:
            # Wall sliding - purple tint
            self.image.fill((100, 0, 255))  # Purple
        elif self.charging:
            # Charging - pulsing yellow
            pulse = int(155 + 100 * (self.charge_level / self.max_charge))
            self.image.fill((pulse, pulse, 0))  # Pulsing yellow
        elif self.velocity_x != 0:
            # Moving - slightly different blue
            self.image.fill((0, 120, 255))
        else:
            # Standing - normal blue
            self.image.fill((0, 100, 255))
