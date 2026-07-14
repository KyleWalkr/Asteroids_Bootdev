import pygame
from pathlib import Path
from logger import log_event
import random
from constants import ASTEROID_MIN_RADIUS
from circleshape import CircleShape

class Explosion(CircleShape):
    def __init__(self, x: float, y: float, radius: float) -> None:
        super().__init__(x, y, radius)
        image_path = Path(__file__).resolve().parent / "assets" / "explosion.png"
        self.image = pygame.image.load(image_path).convert_alpha()
        self.lifetime = 0.5
        self.initial_lifetime = self.lifetime
        self.velocity = pygame.Vector2(0, -100)

    def draw(self, screen: pygame.Surface) -> None:
        progress = 1 - (self.lifetime / self.initial_lifetime)
        
        scaled_image = pygame.transform.scale(
            self.image,
            (int(self.radius * 2), int(self.radius * 2)),
        )
        
        alpha = int(255 * (1 - progress))
        scaled_image.set_alpha(alpha)
        
        image_rect = scaled_image.get_rect(center=(int(self.position.x), int(self.position.y)))
        screen.blit(scaled_image, image_rect)

    def update(self, dt: float) -> None:
        self.position += self.velocity * dt
        self.wrap_position()
        
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.kill()

class Asteroid(CircleShape):
    def __init__(self, x: float, y: float, radius: float) -> None:
        super().__init__(x, y, radius)
        image_path = Path(__file__).resolve().parent / "assets" / "asteroid.png"
        self.image = pygame.image.load(image_path).convert_alpha()

    def draw(self, screen: pygame.Surface) -> None:
        scaled_image = pygame.transform.scale(
            self.image,
            (int(self.radius * 2), int(self.radius * 2)),
        )
        image_rect = scaled_image.get_rect(center=(int(self.position.x), int(self.position.y)))
        screen.blit(scaled_image, image_rect)

    def update(self, dt: float) -> None:
        self.position += self.velocity * dt
        self.wrap_position()

    def split(self):
        self.kill()
        explosion = Explosion(self.position.x, self.position.y, self.radius)
        
        if self.radius >= ASTEROID_MIN_RADIUS:
            log_event("asteroid_split")
            random_angle = random.uniform(20, 50)
            asteroid1_velocity = self.velocity.rotate(random_angle)
            asteroid2_velocity = self.velocity.rotate(-random_angle)
            new_radius = self.radius - ASTEROID_MIN_RADIUS
            if new_radius <= 0:
                return []

            asteroid1 = Asteroid(self.position.x, self.position.y, new_radius)
            asteroid2 = Asteroid(self.position.x, self.position.y, new_radius)
            asteroid1.velocity = asteroid1_velocity
            asteroid2.velocity = asteroid2_velocity
            return [asteroid1, asteroid2]
        else:
            return []