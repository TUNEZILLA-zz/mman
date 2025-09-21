"""
Sound effects and music management
"""

import pygame
import os

class SoundManager:
    def __init__(self):
        """Initialize sound manager"""
        pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        
        # Sound effects (using simple tones for now)
        self.sounds = {}
        self.create_sound_effects()
        
        # Volume settings
        self.sfx_volume = 0.7
        self.music_volume = 0.5
    
    def create_sound_effects(self):
        """Create simple sound effects using pygame's sound generation"""
        # Mega Buster sound - short beep
        shoot_sound = pygame.sndarray.make_sound(self.generate_tone(800, 0.1))
        self.sounds['shoot'] = shoot_sound
        
        # Charge Blast sound - deeper, longer tone
        charge_sound = pygame.sndarray.make_sound(self.generate_tone(400, 0.3))
        self.sounds['charge'] = charge_sound
        
        # Fire Storm sound - crackling fire effect
        fire_sound = pygame.sndarray.make_sound(self.generate_fire_effect())
        self.sounds['fire'] = fire_sound
        
        # Ice Slasher sound - sharp, crystalline tone
        ice_sound = pygame.sndarray.make_sound(self.generate_tone(1200, 0.2))
        self.sounds['ice'] = ice_sound
        
        # Thunder Beam sound - electric crack
        thunder_sound = pygame.sndarray.make_sound(self.generate_thunder_effect())
        self.sounds['thunder'] = thunder_sound
        
        # Jump sound - quick ascending tone
        jump_sound = pygame.sndarray.make_sound(self.generate_tone(400, 0.15))
        self.sounds['jump'] = jump_sound
        
        # Enemy hit sound - lower tone
        hit_sound = pygame.sndarray.make_sound(self.generate_tone(200, 0.2))
        self.sounds['hit'] = hit_sound
        
        # Enemy death sound - descending tone
        death_sound = pygame.sndarray.make_sound(self.generate_tone(300, 0.3))
        self.sounds['death'] = death_sound
    
    def generate_tone(self, frequency, duration):
        """Generate a simple tone for sound effects"""
        import numpy as np
        
        sample_rate = 22050
        frames = int(duration * sample_rate)
        arr = np.zeros((frames, 2))
        
        for i in range(frames):
            # Simple sine wave
            wave = 4096 * np.sin(2 * np.pi * frequency * i / sample_rate)
            arr[i] = [wave, wave]
        
        return arr.astype(np.int16)
    
    def generate_fire_effect(self):
        """Generate crackling fire sound effect"""
        import numpy as np
        
        sample_rate = 22050
        duration = 0.4
        frames = int(duration * sample_rate)
        arr = np.zeros((frames, 2))
        
        for i in range(frames):
            # Crackling fire effect with noise and varying frequency
            noise = np.random.normal(0, 0.3)
            frequency = 600 + 200 * np.sin(i * 0.01) + noise * 100
            wave = 2048 * np.sin(2 * np.pi * frequency * i / sample_rate) * (1 - i / frames)
            arr[i] = [wave, wave]
        
        return arr.astype(np.int16)
    
    def generate_thunder_effect(self):
        """Generate electric thunder sound effect"""
        import numpy as np
        
        sample_rate = 22050
        duration = 0.3
        frames = int(duration * sample_rate)
        arr = np.zeros((frames, 2))
        
        for i in range(frames):
            # Sharp electric crack with high frequency
            frequency = 1500 + 500 * np.sin(i * 0.05)
            wave = 3072 * np.sin(2 * np.pi * frequency * i / sample_rate) * np.exp(-i / (frames * 0.3))
            arr[i] = [wave, wave]
        
        return arr.astype(np.int16)
    
    def play_sound(self, sound_name):
        """Play a sound effect"""
        if sound_name in self.sounds:
            sound = self.sounds[sound_name]
            sound.set_volume(self.sfx_volume)
            sound.play()
    
    def play_shoot(self):
        """Play shooting sound"""
        self.play_sound('shoot')
    
    def play_jump(self):
        """Play jumping sound"""
        self.play_sound('jump')
    
    def play_hit(self):
        """Play enemy hit sound"""
        self.play_sound('hit')
    
    def play_death(self):
        """Play enemy death sound"""
        self.play_sound('death')
    
    def play_charge_blast(self):
        """Play charge blast sound"""
        self.play_sound('charge')
    
    def play_fire_storm(self):
        """Play fire storm sound"""
        self.play_sound('fire')
    
    def play_ice_slasher(self):
        """Play ice slasher sound"""
        self.play_sound('ice')
    
    def play_thunder_beam(self):
        """Play thunder beam sound"""
        self.play_sound('thunder')
