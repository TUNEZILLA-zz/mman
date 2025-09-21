#!/usr/bin/env python3
"""
Mega Man Clone
A Python implementation of the classic Mega Man game using Pygame
"""

import pygame
import sys
from game import Game

def main():
    """Main game loop"""
    pygame.init()
    
    # Initialize the game
    game = Game()
    
    # Main game loop
    clock = pygame.time.Clock()
    running = True
    
    while running:
        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            else:
                game.handle_event(event)
        
        # Update game state
        game.update()
        
        # Render
        game.render()
        
        # Control frame rate
        clock.tick(60)
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
