import pygame
import sys
from pygame.locals import *

# Initialize pygame
pygame.init()

# Set up game window
screen = pygame.display.set_mode((640, 480))
pygame.display.set_caption("Snake Game")

# Set up snake body
snake_body = []
for i in range(10):
    snake_body.append((20 + i * 20, 20))

# Set up food locations
food_locations = [(30, 40), (50, 60), (70, 80)]

# Set up game state variables
score = 0
level = 1
paused = False

# Set up game loop
running = True
while running:
    # Handle user input
    for event in pygame.event.get():
        if event.type == QUIT:
            running = False
        elif event.type == KEYDOWN:
            if event.key == K_ESCAPE:
                paused = not paused
                continue
            # Check for arrow key presses to move the snake
            elif event.key in (K_LEFT, K_RIGHT, K_UP, K_DOWN):
                direction = 0
                if event.key == K_LEFT:
                    direction = -1
                elif event.key == K_RIGHT:
                    direction = 1
                elif event.key == K_UP:
                    direction = -2
                elif event.key == K_DOWN:
                    direction = 2
                # Update the snake's direction
                if not paused:
                    snake_body[0] += (direction, 0)
            else:
                continue

    # Update game state
    if not paused:
        # Check for collisions with edges of screen or snake body
        for i in range(len(snake_body)):
            if snake_body[i] == (0, 0) or snake_body[i] == (640, 480):
                # End game if the snake collides with an edge of the screen
                running = False
            elif any(snake_body[i] == x for x in snake_body[i+1:]):
                # End game if the snake collides with its body
                running = False
        else:
            # Update food locations and score
            for i in range(len(food_locations)):
                if snake_body[0] == food_locations[i]:
                    del food_locations[i]
                    score += 1
            if len(food_locations) == 0:
                level += 1
                # Update the speed of the game based on the current level
                for i in range(level):
                    snake_body[i+1] += (2, 0)
                    snake_body[i+1] += (0, 2)
                    snake_body[i+1] += (-2, 0)
                    snake_body[i+1] += (0, -2)
                # Generate new food locations based on the current level
                for i in range(level):
                    while True:
                        x = random.randint(10, 630)
                        y = random.randint(10, 470)
                        if (x, y) not in snake_body:
                            food_locations.append((x, y))
                            break

    # Render game state
    screen.fill((0, 0, 0))
    for i in range(len(snake_body)):
        pygame.draw.rect(screen, (255, 255, 255), pygame.Rect(snake_body[i], (10, 10)))
    for food_location in food_locations:
        pygame.draw.rect(screen, (0, 255, 0), pygame.Rect(food_location, (10, 10)))
    text = font.render("Score: {}".format(score), True, (255, 255, 255))
    screen.blit(text, (0, 0))

    # Update the screen
    pygame.display.update()