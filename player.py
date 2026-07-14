import pygame
from pathlib import Path
from constants import (
    PLAYER_RADIUS,
    PLAYER_TURN_SPEED,
    PLAYER_SPEED,
    PLAYER_SHOOT_COOLDOWN_SECONDS,
    PLAYER_SHOOT_SPEED,
    BOMB_DROP_LIFETIME_SECONDS,
    BOMB_EXPLOSION_RADIUS,
)
from shot import Shot, BombExplosion
from circleshape import CircleShape

class Trail(CircleShape):
    def __init__(self, x: float, y: float, radius: float) -> None:
        super().__init__(x, y, radius)
        image_path = Path(__file__).resolve().parent / "assets" / "trail.png"
        self.image = pygame.image.load(image_path).convert_alpha()
        self.lifetime = 0.45
        self.initial_lifetime = self.lifetime

    def draw(self, screen: pygame.Surface) -> None:
        progress = 1 - (self.lifetime / self.initial_lifetime)
        
        scaled_radius = self.radius * (2 + progress)
        
        scaled_image = pygame.transform.scale(
            self.image,
            (int(scaled_radius * 2), int(scaled_radius * 2)),
        )
        
        alpha = int(255 * (1 - progress))
        scaled_image.set_alpha(alpha)
        
        image_rect = scaled_image.get_rect(center=(int(self.position.x), int(self.position.y)))
        screen.blit(scaled_image, image_rect)

    def update(self, dt: float) -> None:
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.kill()
        else:
            self.wrap_position()

class Bomb(CircleShape):
    def __init__(self, x: float, y: float, radius: float, on_expire=None) -> None:
        super().__init__(x, y, radius)
        image_path = Path(__file__).resolve().parent / "assets" / "bomb_drop.png"
        self.image = pygame.image.load(image_path).convert_alpha()
        self.lifetime = BOMB_DROP_LIFETIME_SECONDS
        self.initial_lifetime = self.lifetime
        self.on_expire = on_expire

    def draw(self, screen: pygame.Surface) -> None:
        progress = 1 - (self.lifetime / self.initial_lifetime)
        
        scaled_radius = self.radius * (2 + progress)
        
        scaled_image = pygame.transform.scale(
            self.image,
            (int(scaled_radius * 2), int(scaled_radius * 2)),
        )
        
        image_rect = scaled_image.get_rect(center=(int(self.position.x), int(self.position.y)))
        screen.blit(scaled_image, image_rect)

    def update(self, dt: float) -> None:
        self.lifetime -= dt
        if self.lifetime <= 0:
            if self.on_expire is not None:
                self.on_expire(self.position.copy())
            self.kill()
        else:
            self.wrap_position()

class Player(CircleShape):
    def __init__(self, x: float, y: float) -> None:
        super().__init__(x, y, PLAYER_RADIUS)
        self.rotation = 0.0
        self.timer = 0.0
        self.shot_timer = 0.0
        self.trail_timer = 0.0
        self.default_trail_interval = 0.25
        self.trail_interval = self.default_trail_interval
        self.speed_multiplier = 1.0
        self.default_shoot_cooldown = PLAYER_SHOOT_COOLDOWN_SECONDS
        self.shoot_cooldown = self.default_shoot_cooldown
        self.powerup_timer = 0.0
        self.bomb_drop_timer = 0.0
        self.active = True
        self.respawn_timer = 0.0
        self.respawn_position = pygame.Vector2(x, y)
        self.invincible = False
        self.invincible_timer = 0.0
        self.pickup_image = None
        self.pickup_timer = 0.0
        self.pickup_duration = 0.7
        self.pickup_position = None
        self.powerup = 0
        self.bomb_count = 0
        image_path = Path(__file__).resolve().parent / "assets" / "player.png"
        self.image = pygame.image.load(image_path).convert_alpha()
        respawn_image_path = Path(__file__).resolve().parent / "assets" / "respawn.png"
        self.respawn_image = pygame.image.load(respawn_image_path).convert_alpha()
        pickup_image_path = Path(__file__).resolve().parent / "assets" / "powerup_pickup.png"
        self.image = pygame.image.load(image_path).convert_alpha()
        try:
            self.pickup_image = pygame.image.load(pickup_image_path).convert_alpha()
        except (pygame.error, FileNotFoundError):
            self.pickup_image = None

    def draw(self, screen: pygame.Surface) -> None:
        if not self.active:
            return
        if self.shot_timer < 0:
            scaled_radius = PLAYER_RADIUS
        else:
            scaled_radius = self.radius * (1 - self.shot_timer)
        scaled_image = pygame.transform.scale(
            self.image,
            (int(scaled_radius * 3), int(scaled_radius * 3)),
        )
        rotated_image = pygame.transform.rotate(scaled_image, -self.rotation)
        image_rect = rotated_image.get_rect(center=(int(self.position.x), int(self.position.y)))
        screen.blit(rotated_image, image_rect)

        if self.invincible and self.invincible_timer > 0:
            fade_progress = self.invincible_timer / 2.0
            size = int((scaled_radius * 3) * 1.7)
            scaled_respawn = pygame.transform.scale(self.respawn_image, (size, size))
            alpha = int(180 * fade_progress)
            scaled_respawn.set_alpha(alpha)
            rotated_respawn = pygame.transform.rotate(scaled_respawn, -self.rotation * 2.0)
            respawn_rect = rotated_respawn.get_rect(center=(int(self.position.x), int(self.position.y)))
            screen.blit(rotated_respawn, respawn_rect)

        if self.pickup_image is not None and self.pickup_timer > 0:
            progress = 1.0 - (self.pickup_timer / self.pickup_duration)
            growth = progress * 1.8
            size = int(self.pickup_image.get_width() * (1.4 + growth))
            scaled_pickup = pygame.transform.scale(self.pickup_image, (size, size))
            alpha = int(255 * max(0.0, 1.0 - (progress * 1.35)))
            scaled_pickup.set_alpha(alpha)
            pickup_position = self.pickup_position if self.pickup_position is not None else self.position
            pickup_rect = scaled_pickup.get_rect(center=(int(pickup_position.x), int(pickup_position.y)))
            screen.blit(scaled_pickup, pickup_rect)

    def rotate(self, dt: float):
        self.rotation += PLAYER_TURN_SPEED * dt

    def begin_respawn(self, x: float, y: float) -> None:
        self.active = False
        self.respawn_timer = 2.0
        self.respawn_position = pygame.Vector2(x, y)
        self.velocity = pygame.Vector2(0, 0)
        self.rotation = 0.0
        self.invincible = False
        self.invincible_timer = 0.0
        self.powerup_timer = 0.0
        self.speed_multiplier = 1.0
        self.powerup = 0
        self.bomb_count = 0
        self.default_trail_interval = 0.25
        self.trail_interval = self.default_trail_interval
        self.shoot_cooldown = self.default_shoot_cooldown

    def update(self, dt: float) -> None:
        keys = pygame.key.get_pressed()
        self.shot_timer -= dt
        self.trail_timer -= dt
        moving = any([keys[pygame.K_a], keys[pygame.K_d], keys[pygame.K_w], keys[pygame.K_s]])
        turn_speed = 0.4 if keys[pygame.K_LSHIFT] or keys[pygame.K_LALT] else 1
        self.trail_interval = self.default_trail_interval * (0.5 if keys[pygame.K_LSHIFT] else 1.0)
        speed = PLAYER_SPEED * self.speed_multiplier * (1.5 if keys[pygame.K_LSHIFT] else 1)

        if self.respawn_timer > 0:
            self.respawn_timer -= dt
            if self.respawn_timer <= 0:
                self.active = True
                self.position = self.respawn_position
                self.velocity = pygame.Vector2(0, 0)
                self.rotation = 0.0
                self.invincible = True
                self.invincible_timer = 2.0
            return

        if self.invincible_timer > 0:
            self.invincible_timer -= dt
            if self.invincible_timer <= 0:
                self.invincible = False

        if self.pickup_timer > 0:
            self.pickup_timer -= dt
            if self.pickup_timer <= 0:
                self.pickup_timer = 0.0
                self.pickup_position = None

        if not self.active:
            return

        if keys[pygame.K_a]:
            self.rotate(-dt * turn_speed)
        if keys[pygame.K_d]:
            self.rotate(dt * turn_speed)
        if self.powerup_timer > 0:
            self.powerup_timer -= dt
            if self.powerup_timer <= 0:
                self.speed_multiplier = 1.0
                self.default_trail_interval = 0.25
                self.trail_interval = self.default_trail_interval
                self.shoot_cooldown = self.default_shoot_cooldown

        if keys[pygame.K_w]:
            self.move(dt, speed)
        if keys[pygame.K_s]:
            self.move(-dt, speed)
        if keys[pygame.K_SPACE]:
            self.shoot()
        self.bomb_drop_timer -= dt
        if keys[pygame.K_b] and self.bomb_drop_timer <= 0:
            self.drop_bomb()
            self.bomb_drop_timer = 0.35
        if moving and self.trail_timer <= 0:
            self.spawn_trail()
            self.trail_timer = self.trail_interval

    def move(self, dt: float, speed: float):
        unit_vector = pygame.Vector2(0, 1)
        rotated_vector = unit_vector.rotate(self.rotation)
        rotated_with_speed_vector = rotated_vector * speed * dt
        self.position += rotated_with_speed_vector
        self.wrap_position()

    def spawn_trail(self):
        forward = pygame.Vector2(0, 1).rotate(self.rotation)
        trail_position = self.position - forward * (self.radius * 0.9)
        trail = Trail(trail_position.x, trail_position.y, max(4, self.radius // 3))
        return trail

    def shoot(self):
        if self.shot_timer > 0:
            return None
        else:
            self.shot_timer = self.shoot_cooldown
            forward = pygame.Vector2(0, 1).rotate(self.rotation)
            shot_position = self.position + forward * (self.radius + 5)
            if self.powerup == 3:
                angles = [-24, 0, 24]
                shots = []
                for a in angles:
                    dir_vec = pygame.Vector2(0, 1).rotate(self.rotation + a)
                    pos = self.position + dir_vec * (self.radius + 5)
                    s = Shot(pos.x, pos.y)
                    s.velocity = dir_vec * PLAYER_SHOOT_SPEED
                    shots.append(s)
                return shots
            elif self.powerup == 4:
                angles = [-100, -60, -24, 0, 24, 60, 100]
                shots = []
                for a in angles:
                    dir_vec = pygame.Vector2(0, 1).rotate(self.rotation + a)
                    pos = self.position + dir_vec * (self.radius + 5)
                    s = Shot(pos.x, pos.y)
                    s.velocity = dir_vec * PLAYER_SHOOT_SPEED
                    shots.append(s)
                return shots
            else:
                shot = Shot(shot_position.x, shot_position.y)
                shot.velocity = forward * PLAYER_SHOOT_SPEED
                return shot

    def drop_bomb(self):
        if self.bomb_count <= 0:
            return None

        self.bomb_count -= 1
        bomb = Bomb(
            self.position.x,
            self.position.y,
            self.radius,
            on_expire=lambda explosion_position: self.spawn_bomb_explosion(explosion_position),
        )
        return bomb

    def spawn_bomb_explosion(self, position: pygame.Vector2) -> Shot:
        explosion = BombExplosion(position.x, position.y)
        explosion.velocity = pygame.Vector2(0, 0)
        return explosion
        
    def power_up(self, powerup: int, pickup_position=None):
        if powerup == 1:
            self.speed_multiplier = 2.0
            self.powerup_timer = 10.0
            if self.default_trail_interval == 0.25:
                self.default_trail_interval -= 0.15
            if pickup_position is not None:
                self.pickup_position = pygame.Vector2(pickup_position)
            else:
                self.pickup_position = pygame.Vector2(self.position)
            self.pickup_timer = self.pickup_duration
        elif powerup == 2:
            self.shoot_cooldown = 0.15
            self.powerup_timer = 10.0
            if pickup_position is not None:
                self.pickup_position = pygame.Vector2(pickup_position)
            else:
                self.pickup_position = pygame.Vector2(self.position)
            self.pickup_timer = self.pickup_duration
        elif powerup == 3:
            if pickup_position is not None:
                self.pickup_position = pygame.Vector2(pickup_position)
            else:
                self.pickup_position = pygame.Vector2(self.position)
            self.pickup_timer = self.pickup_duration
            if self.powerup >= 3:
                self.powerup = 4
            else:
                self.powerup = 3
        elif powerup == 4:
            if pickup_position is not None:
                self.pickup_position = pygame.Vector2(pickup_position)
            else:
                self.pickup_position = pygame.Vector2(self.position)
            self.pickup_timer = self.pickup_duration
            if self.bomb_count <= 2:
                self.bomb_count += 1
        