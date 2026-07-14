import pygame
from pathlib import Path

from circleshape import CircleShape

class SpeedPowerup(CircleShape):
    def __init__(self, x: float, y: float) -> None:
        image_path = Path(__file__).resolve().parent / "assets" / "speed_powerup.png"
        self.image = pygame.image.load(image_path).convert_alpha()
        radius = self.image.get_width() / 2
        super().__init__(x, y, radius)

    def draw(self, screen: pygame.Surface) -> None:
        image_rect = self.image.get_rect(center=(int(self.position.x), int(self.position.y)))
        screen.blit(self.image, image_rect)

    def update(self, dt: float, player=None) -> None:
        if player is not None and self.collides_with(player):
            player.power_up(1, self.position)
            self.kill()


class ShotPowerup(CircleShape):
    def __init__(self, x: float, y: float) -> None:
        image_path = Path(__file__).resolve().parent / "assets" / "shot_powerup.png"
        self.image = pygame.image.load(image_path).convert_alpha()
        radius = self.image.get_width() / 2
        super().__init__(x, y, radius)

    def draw(self, screen: pygame.Surface) -> None:
        image_rect = self.image.get_rect(center=(int(self.position.x), int(self.position.y)))
        screen.blit(self.image, image_rect)

    def update(self, dt: float, player=None) -> None:
        if player is not None and self.collides_with(player):
            player.power_up(2)
            self.kill()

class Weapon1Powerup(CircleShape):
    def __init__(self, x: float, y: float) -> None:
        image_path = Path(__file__).resolve().parent / "assets" / "weapon1_powerup.png"
        self.image = pygame.image.load(image_path).convert_alpha()
        radius = self.image.get_width() / 2
        super().__init__(x, y, radius)

    def draw(self, screen: pygame.Surface) -> None:
        image_rect = self.image.get_rect(center=(int(self.position.x), int(self.position.y)))
        screen.blit(self.image, image_rect)

    def update(self, dt: float, player=None) -> None:
        if player is not None and self.collides_with(player):
            player.power_up(3)
            self.kill()

class BombPowerup(CircleShape):
    def __init__(self, x: float, y: float) -> None:
        image_path = Path(__file__).resolve().parent / "assets" / "bomb_powerup.png"
        self.image = pygame.image.load(image_path).convert_alpha()
        radius = self.image.get_width() / 2
        super().__init__(x, y, radius)

    def draw(self, screen: pygame.Surface) -> None:
        image_rect = self.image.get_rect(center=(int(self.position.x), int(self.position.y)))
        screen.blit(self.image, image_rect)

    def update(self, dt: float, player=None) -> None:
        if player is not None and self.collides_with(player):
            player.power_up(4)
            self.kill()
