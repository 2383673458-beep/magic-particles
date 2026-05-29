import pygame

from audio import SoundManager
from config import FPS, HEIGHT, MAX_SCALE, MIN_SCALE, SCALE_STEP, WIDTH
from gestures import HandController
from particles import ParticleSystem
from renderer import Render

def clamp(value, low, high):
    return max(low, min(high, value))

def main():
    pygame.init()
    pygame.display.set_caption("Solid Magic Particles")
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()

    particles = ParticleSystem()
    renderer = Render(screen)
    hand_controller = HandController()
    sound = SoundManager()

    mode = "heart"
    center = [WIDTH / 2, HEIGHT / 2 + 35]
    scale = 1.0
    running = True
    control_count = 0
    switch_unlock_timer = 0
    scale_sound_timer = 0
    was_control_active = False
    was_thumb = False

    def change_mode(new_mode):
        nonlocal mode
        if mode != new_mode:
            mode = new_mode
            sound.play("shift")

    try:
        while running:
            dt = clock.tick(FPS) / 1000.0
            t = pygame.time.get_ticks() / 1000.0
            hand_controller.update()
            gesture = hand_controller.get_gesture()
            hand_pos = hand_controller.get_position()
            hand_control_pos = hand_controller.get_control_position()
            if switch_unlock_timer > 0:
                switch_unlock_timer -= 1
            if scale_sound_timer > 0:
                scale_sound_timer -= 1
        
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_1:
                        change_mode("heart")
                    elif event.key == pygame.K_2:
                        change_mode("sword")
                    elif event.key == pygame.K_3:
                        change_mode("fireball")

            keys = pygame.key.get_pressed()
            move_speed = 430 * dt
            if keys[pygame.K_LEFT]:
                center[0] -= move_speed
            if keys[pygame.K_RIGHT]:
                center[0] += move_speed
            if keys[pygame.K_UP]:
                center[1] -= move_speed
            if keys[pygame.K_DOWN]:
                center[1] += move_speed

            if gesture == "thumb":
                switch_unlock_timer = FPS * 2
                if not was_thumb:
                    sound.play("unlock")
            was_thumb = gesture == "thumb"

            if switch_unlock_timer > 0:
                if gesture == "one":
                    change_mode("heart")
                    switch_unlock_timer = 0
                elif gesture == "two":
                    change_mode("sword")
                    switch_unlock_timer = 0
                elif gesture == "three":
                    change_mode("fireball")
                    switch_unlock_timer = 0

            if gesture == "control":
                control_count += 1
            else:
                control_count = 0

            control_active = control_count >= 3 and hand_control_pos is not None
            if control_active and not was_control_active:
                sound.play("control")
            was_control_active = control_active

            if control_active:
                follow_strength = 0.045
                center[0] += (hand_control_pos[0] - center[0]) * follow_strength
                center[1] += (hand_control_pos[1] - center[1]) * follow_strength

            if gesture == "fist":
                scale = clamp(scale - SCALE_STEP, MIN_SCALE, MAX_SCALE)
                if scale_sound_timer == 0:
                    sound.play("scale")
                    scale_sound_timer = 10
            elif gesture == "open":
                scale = clamp(scale + SCALE_STEP, MIN_SCALE, MAX_SCALE)
                if scale_sound_timer == 0:
                    sound.play("scale")
                    scale_sound_timer = 10

            if keys[pygame.K_q]:
                scale = clamp(scale - SCALE_STEP, MIN_SCALE, MAX_SCALE)
                if scale_sound_timer == 0:
                    sound.play("scale")
                    scale_sound_timer = 10
            if keys[pygame.K_e]:
                scale = clamp(scale + SCALE_STEP, MIN_SCALE, MAX_SCALE)
                if scale_sound_timer == 0:
                    sound.play("scale")
                    scale_sound_timer = 10

            particles.update(mode, center, scale, t)
            renderer.draw(particles.sorted_particles(), mode, scale, hand_pos, hand_control_pos, gesture)
            pygame.display.flip()
    finally:
        hand_controller.release()

    pygame.quit()


if __name__ == "__main__":
    main()
