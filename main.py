import pygame
import random
import sys
from constants import SCREEN_WIDTH, SCREEN_HEIGHT, POWERUP_SPAWN_INTERVAL_SECONDS
from logger import log_state, log_event
from player import Player, Trail, Bomb
from asteroid import Asteroid, Explosion
from asteroidfield import AsteroidField
from shot import Shot, BombExplosion
from powerup import SpeedPowerup, ShotPowerup, Weapon1Powerup, BombPowerup

def main():
    print(f"Starting Asteroids with pygame version: {pygame.version.ver}")
    print(f"Screen width: {SCREEN_WIDTH}, Screen height: {SCREEN_HEIGHT}")
    pygame.init()

    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 30)
    dt = 0.0
    lives = 3
    score = 0
    game_over = False
    updatable = pygame.sprite.Group()
    drawable = pygame.sprite.Group()
    asteroids = pygame.sprite.Group()
    shots = pygame.sprite.Group()
    bombs = pygame.sprite.Group()
    Player.containers = (updatable, drawable)
    Trail.containers = (updatable, drawable)
    Bomb.containers = (updatable, drawable)
    Asteroid.containers = (updatable, drawable, asteroids)
    Explosion.containers = (updatable, drawable)
    AsteroidField.containers = (updatable)
    Shot.containers = (updatable, drawable, shots)
    BombExplosion.containers = (updatable, drawable, bombs)
    SpeedPowerup.containers = (updatable, drawable)
    ShotPowerup.containers = (updatable, drawable)
    Weapon1Powerup.containers = (updatable, drawable)
    BombPowerup.containers = (updatable, drawable)
    asteroid_field = AsteroidField(asteroids)
    player = Player(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)
    powerup_spawn_timer = POWERUP_SPAWN_INTERVAL_SECONDS
    powerup = None
    game_started = False
    
    music = play_background_music()
    try:
        background_image = pygame.image.load("assets/background.jpg")
        background_image = pygame.transform.scale(background_image, (SCREEN_WIDTH, SCREEN_HEIGHT))
    except (pygame.error, FileNotFoundError):
        background_image = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        background_image.fill((0, 0, 45))

    try:
        start_screen_image = pygame.image.load("assets/start_screen.png").convert()
        start_screen_image = pygame.transform.scale(start_screen_image, (SCREEN_WIDTH, SCREEN_HEIGHT))
    except (pygame.error, FileNotFoundError):
        start_screen_image = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        start_screen_image.fill((6, 8, 28))

    try:
        life_image = pygame.image.load("assets/lives.png").convert_alpha()
        life_image = pygame.transform.scale(life_image, (24, 24))
    except (pygame.error, FileNotFoundError):
        life_image = pygame.Surface((24, 24), pygame.SRCALPHA)
        pygame.draw.circle(life_image, (255, 80, 80), (12, 12), 10)
    
    try:
        bomb_image = pygame.image.load("assets/bomb_powerup.png").convert_alpha()
        bomb_image = pygame.transform.scale(bomb_image, (24, 24))
    except (pygame.error, FileNotFoundError):
        bomb_image = pygame.Surface((24, 24), pygame.SRCALPHA)
        pygame.draw.circle(bomb_image, (255, 80, 80), (12, 12), 10)

    while True:
        dt = clock.tick(60) / 1000.0
        powerup_spawn_timer -= dt
        log_state()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                if music is not None:
                    pygame.mixer.music.stop()
                pygame.quit()
                return
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and (not game_started or game_over):
                game_started = True
                game_over = False
                lives = 3
                score = 0
                for sprite in list(updatable):
                    sprite.kill()
                asteroid_field = AsteroidField(asteroids)
                player = Player(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)
                powerup_spawn_timer = POWERUP_SPAWN_INTERVAL_SECONDS
                powerup = None
                continue

        if not game_started:
            screen.blit(start_screen_image, (0, 0))
            start_text = font.render("Press SPACE to start", True, (255, 255, 255))
            start_rect = start_text.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT - 70))
            screen.blit(start_text, start_rect)
            pygame.display.flip()
            continue

        if game_over:
            screen.blit(background_image, (0, 0))
            game_over_surface = font.render(f"GAME OVER     Final Score: {score}", True, (255, 255, 255))
            game_over_rect = game_over_surface.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 20))
            screen.blit(game_over_surface, game_over_rect)
            restart_surface = font.render("Press SPACE to try again", True, (200, 200, 200))
            restart_rect = restart_surface.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 20))
            screen.blit(restart_surface, restart_rect)
            pygame.display.flip()
            continue

        if powerup_spawn_timer <= 0.0 and powerup is None:
            powerup_class = random.choice([SpeedPowerup, ShotPowerup, Weapon1Powerup, BombPowerup])
            powerup = powerup_class(
                random.uniform(0, (SCREEN_WIDTH - 600)),
                random.uniform(0, (SCREEN_HEIGHT - 400)),
            )
            powerup_spawn_timer = POWERUP_SPAWN_INTERVAL_SECONDS

        for sprite in updatable:
            if hasattr(sprite, "update"):
                if isinstance(sprite, (SpeedPowerup, ShotPowerup, Weapon1Powerup, BombPowerup)):
                    sprite.update(dt, player)
                else:
                    sprite.update(dt)
        if powerup is not None and not powerup.alive():
            powerup = None

        for object in asteroids:
            if player.active and not player.invincible and player.collides_with(object):
                log_event("player_hit")
                lives -= 1
                print(f"Player hit! Lives remaining: {lives}")
                Explosion(player.position.x, player.position.y, max(30, int(player.radius * 2)))
                if lives > 0:
                    player.begin_respawn(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)
                else:
                    print(f"Game over! Final Score: {score}")
                    game_over = True
                    player.active = False
            for shot in shots:
                if shot.collides_with(object):
                    log_event("asteroid_shot")
                    object.split()
                    shot.kill()
                    score += 1
            for bomb in bombs:
                if bomb.collides_with(object):
                    object.split()
                    score += 1
        screen.blit(background_image, (0, 0))
        for sprite in drawable:
            sprite.draw(screen)

        score_surface = font.render(f"Score: {score}", True, (255, 255, 255))
        score_rect = score_surface.get_rect(topright=(SCREEN_WIDTH - 20, 20))
        screen.blit(score_surface, score_rect)

        for life_index in range(3):
            if life_index < lives:
                screen.blit(life_image, (20 + life_index * 30, 20))
        
        for bomb_index in range(3):
            if bomb_index < player.bomb_count:
                screen.blit(bomb_image, (20 + bomb_index * 30, 45))

        pygame.display.flip()
        print(dt)

def play_background_music(path="assets/music.mp3", volume=1.0, loop=-1):
    try:
        pygame.mixer.init()
    except pygame.error:
        return False
    try:
        pygame.mixer.music.load(path)
        pygame.mixer.music.set_volume(volume)
        pygame.mixer.music.play(loop)
        return True
    except (pygame.error, FileNotFoundError):
        return False

if __name__ == "__main__":
    main()
