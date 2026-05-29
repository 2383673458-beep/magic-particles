import pygame
import math
from pathlib import Path

from config import BACKGROUND, HEIGHT, MODES, WIDTH

class Render:
    def __init__(self , screen):
        self.screen=screen
        self.font = pygame.font.Font(None, 24)
        self.fade_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self.fade_surface.fill((*BACKGROUND, 32))
        self.screen.fill(BACKGROUND)
        self.petal_images = self._load_petal_images()

    def _load_petal_images(self):
        petal_dir = Path(__file__).resolve().parent / "assets" / "petals"
        images = []
        for path in sorted(petal_dir.glob("sakura_petal_*.png")):
            try:
                images.append(pygame.image.load(str(path)).convert_alpha())
            except pygame.error:
                pass
        return images

    def draw(self,particles,mode,scale,hand_pos=None,control_pos=None,gesture=None):
        self.screen.blit(self.fade_surface, (0, 0))

        glow_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        visible_particles = []

        for p in particles:
            x = int(p.x)
            y = int(p.y)
            if x < -20 or x > WIDTH + 20 or y < -20 or y > HEIGHT + 20:
                continue

            radius = max(1, int(p.size))
            glow_radius = radius * 4
            glow_alpha = max(8, p.alpha // 7)

            pygame.draw.circle(glow_surface, (*p.color, glow_alpha), (x, y), glow_radius)
            visible_particles.append((p, x, y, radius))
        
        self.screen.blit(glow_surface, (0, 0))
        for p, x, y, radius in visible_particles:
            self._draw_particle_shape(p, x, y, radius, mode)
        self._draw_hand_hint(hand_pos, control_pos, gesture)
        self._draw_help(mode, scale)

    def _draw_particle_shape(self, particle, x, y, radius, mode):
        if mode == "heart":
            self._draw_petal(particle, x, y, radius)
        elif mode == "sword":
            self._draw_bamboo_leaf(particle, x, y, radius)
        else:
            pygame.draw.circle(self.screen, particle.color, (x, y), radius)

    def _rotated_point(self, x, y, angle, distance, side):
        return (
            int(x + math.cos(angle) * distance - math.sin(angle) * side),
            int(y + math.sin(angle) * distance + math.cos(angle) * side),
        )

    def _draw_petal(self, particle, x, y, radius):
        if self.petal_images:
            image_index = int(particle.kind * len(self.petal_images)) % len(self.petal_images)
            source = self.petal_images[image_index]
            base_w, base_h = source.get_size()
            target_h = max(6, int(radius * 5.2))
            target_w = max(5, int(base_w * target_h / max(1, base_h)))
            scaled = pygame.transform.smoothscale(source, (target_w, target_h))
            angle = -math.degrees(
                particle.angle * 0.7
                + particle.phase * 1.8
                + math.sin(particle.z_angle + particle.phase) * 0.45
            )
            rotated = pygame.transform.rotate(scaled, angle)
            rect = rotated.get_rect(center=(x, y))
            self.screen.blit(rotated, rect)
            return

        angle = particle.angle + particle.phase * 0.35
        length = max(5, radius * 4)
        width = max(2, radius * 2)
        tip = self._rotated_point(x, y, angle, length, 0)
        left = self._rotated_point(x, y, angle, 0, width)
        base = self._rotated_point(x, y, angle, -length * 0.45, 0)
        right = self._rotated_point(x, y, angle, 0, -width)
        pygame.draw.polygon(self.screen, particle.color, [tip, left, base, right])
        highlight = (
            min(255, particle.color[0] + 35),
            min(255, particle.color[1] + 35),
            min(255, particle.color[2] + 35),
        )
        pygame.draw.line(self.screen, highlight, base, tip, 1)

    def _draw_bamboo_leaf(self, particle, x, y, radius):
        angle = particle.angle * 0.4 + particle.phase
        length = max(7, radius * 5)
        width = max(2, radius * 1.4)
        tip = self._rotated_point(x, y, angle, length, 0)
        left = self._rotated_point(x, y, angle, -length * 0.15, width)
        base = self._rotated_point(x, y, angle, -length * 0.8, 0)
        right = self._rotated_point(x, y, angle, -length * 0.15, -width)
        pygame.draw.polygon(self.screen, particle.color, [tip, left, base, right])
        vein = (
            min(255, particle.color[0] + 25),
            min(255, particle.color[1] + 35),
            min(255, particle.color[2] + 25),
        )
        pygame.draw.line(self.screen, vein, base, tip, 1)

    def _draw_hand_hint(self, hand_pos, control_pos, gesture):
        hint_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

        if hand_pos is not None:
            pygame.draw.circle(hint_surface, (80, 170, 255, 45), hand_pos, 34, 3)
            pygame.draw.circle(hint_surface, (80, 170, 255, 120), hand_pos, 7)

        if control_pos is not None:
            active = gesture == "control"
            color = (255, 220, 90, 155) if active else (255, 220, 90, 65)
            radius = 46 if active else 28
            pygame.draw.circle(hint_surface, color, control_pos, radius, 3)
            pygame.draw.circle(hint_surface, (255, 245, 170, 170), control_pos, 5)

        if gesture == "thumb":
            pygame.draw.circle(hint_surface, (120, 255, 170, 150), (WIDTH - 58, 58), 26, 4)
            pygame.draw.circle(hint_surface, (120, 255, 170, 80), (WIDTH - 58, 58), 42, 2)

        self.screen.blit(hint_surface, (0, 0))
    def _draw_help(self, mode, scale):
        text = f"1 Heart  2 Sword  3 Fireball   Arrows Move   Q/E Scale   Mode: {MODES[mode]['name']}   Scale: {scale:.2f}"
        label = self.font.render(text, True, (210, 220, 235))
        self.screen.blit(label, (18, 16))
