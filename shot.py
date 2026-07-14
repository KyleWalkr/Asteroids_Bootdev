import pygame
from pathlib import Path
from constants import SHOT_RADIUS, BOMB_EXPLOSION_RADIUS
from circleshape import CircleShape

class Shot(CircleShape):
    def __init__(self, x: float, y: float, radius: float | None = None) -> None:
        shot_radius = SHOT_RADIUS if radius is None else radius
        super().__init__(x, y, shot_radius)
        image_path = Path(__file__).resolve().parent / "assets" / "shot.png"
        self.image = pygame.image.load(image_path).convert_alpha()

    def draw(self, screen: pygame.Surface) -> None:
        scaled_image = pygame.transform.scale(
            self.image,
            (int(self.radius * 4), int(self.radius * 4)),
        )
        image_rect = scaled_image.get_rect(center=(int(self.position.x), int(self.position.y)))
        screen.blit(scaled_image, image_rect)

    def update(self, dt: float) -> None:
        self.position += self.velocity * dt

class BombExplosion(CircleShape):
    def __init__(self, x: float, y: float, radius: float | None = None) -> None:
        shot_radius = BOMB_EXPLOSION_RADIUS if radius is None else radius
        super().__init__(x, y, shot_radius)
        image_path = Path(__file__).resolve().parent / "assets" / "shot.png"
        self.image = pygame.image.load(image_path).convert_alpha()
        self.lifetime = 1.2
        self.initial_lifetime = self.lifetime

    def draw(self, screen: pygame.Surface) -> None:
        progress = 1 - (self.lifetime / self.initial_lifetime)
        
        scaled_radius = self.radius * progress
        
        scaled_image = pygame.transform.scale(
            self.image,
            (int(scaled_radius * 4), int(scaled_radius * 4)),
        )
        alpha = int(255 * (1 - progress))
        scaled_image.set_alpha(alpha)

        image_rect = scaled_image.get_rect(center=(int(self.position.x), int(self.position.y)))
        screen.blit(scaled_image, image_rect)

    def update(self, dt: float) -> None:
        self.position += self.velocity * dt
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.kill()
        else:
            self.wrap_position()