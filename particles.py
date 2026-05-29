import math
import random

from config import MODES, PARTICLE_COUNT
from shape import fire_ball, heart, feijian


class Particle:
    def __init__(self):
        self.angle = random.random() * math.tau
        self.z_angle = random.random() * math.tau
        self.u = math.sqrt(random.random())
        self.speed = random.uniform(0.008, 0.032) * random.choice((-1, 1))
        self.z_speed = random.uniform(0.012, 0.036)
        self.phase = random.random() * math.tau
        self.chaos = random.uniform(3.0, 18.0)
        self.flame_power = random.uniform(0.0, 30.0)
        self.kind = random.random()
        self.depth_offset = random.uniform(0.75, 1.25)
        self.drift = random.uniform(4.0, 16.0)
        self.warp = random.uniform(-1.0, 1.0)
        self.layer = random.random()
        self.spin = random.choice((-1.0, 1.0))
        self.wild = random.random() < 0.18
        self.escape_power = random.uniform(18.0, 95.0)
        self.escape_speed = random.uniform(0.8, 2.4)
        self.x = 0.0
        self.y = 0.0
        self.z = 0.0
        self.size = 1.0
        self.alpha = 255
        self.color = (255, 255, 255)
        self.trail = []
        self.transition_start = (0.0, 0.0)
        self.transition_burst = (0.0, 0.0)


class ParticleSystem:
    def __init__(self):
        self.particles = [Particle() for _ in range(PARTICLE_COUNT)]
        self.last_center = None
        self.sword_angle = -0.42
        self.current_mode = None
        self.previous_mode = None
        self.transition_frame = 0
        self.transition_frames = 48

    def _smooth_angle(self, current, target, amount):
        diff = (target - current + math.pi) % math.tau - math.pi
        return current + diff * amount

    def _ease(self, value):
        value = max(0.0, min(1.0, value))
        return value * value * (3.0 - 2.0 * value)

    def _mix_color(self, color_a, color_b, amount):
        return (
            int(color_a[0] * (1.0 - amount) + color_b[0] * amount),
            int(color_a[1] * (1.0 - amount) + color_b[1] * amount),
            int(color_a[2] * (1.0 - amount) + color_b[2] * amount),
        )

    def _shape_position(self, mode, particle, t):
        if mode == "heart":
            return heart(particle, t)
        if mode == "sword":
            return feijian(particle, t, self.sword_angle)
        return fire_ball(particle, t)

    def _begin_transition(self, next_mode, center):
        self.previous_mode = self.current_mode or next_mode
        self.current_mode = next_mode
        self.transition_frame = self.transition_frames

        for particle in self.particles:
            start_x = particle.x if particle.x != 0.0 or particle.y != 0.0 else center[0]
            start_y = particle.y if particle.x != 0.0 or particle.y != 0.0 else center[1]
            angle = math.atan2(start_y - center[1], start_x - center[0])
            if start_x == center[0] and start_y == center[1]:
                angle = particle.angle + particle.phase

            burst = random.uniform(90.0, 230.0) * (0.6 + particle.u)
            burst_angle = angle + random.uniform(-0.9, 0.9)
            particle.transition_start = (start_x, start_y)
            particle.transition_burst = (
                math.cos(burst_angle) * burst,
                math.sin(burst_angle) * burst,
            )
    
    def update(self, mode, center, scale, t):
        if self.current_mode is None:
            self.current_mode = mode
        elif mode != self.current_mode:
            self._begin_transition(mode, center)

        mode_data = MODES[self.current_mode]
        base_color=mode_data["color"]
        glow_color=mode_data["glow"]
        base_size=mode_data["base_size"]
        transition_progress = 1.0
        if self.transition_frame > 0:
            transition_progress = 1.0 - self.transition_frame / self.transition_frames
            transition_progress = self._ease(transition_progress)

        if self.last_center is None:
            self.last_center = [center[0], center[1]]

        move_x = center[0] - self.last_center[0]
        move_y = center[1] - self.last_center[1]
        move_distance = math.hypot(move_x, move_y)

        if move_distance > 0.25:
            target_angle = math.atan2(move_y, move_x)
            self.sword_angle = self._smooth_angle(self.sword_angle, target_angle, 0.09)
        else:
            idle_angle = -0.42 + math.sin(t * 0.6) * 0.12
            self.sword_angle = self._smooth_angle(self.sword_angle, idle_angle, 0.025)

        for particle in self.particles:
            particle.angle+=particle.speed
            particle.z_angle+=particle.z_speed

            ox,oy,z=self._shape_position(self.current_mode, particle, t)
            
            #限制z的范围
            z=max(-1,min(z,1))
            depth=(z+1.0)*0.5

            if particle.x != 0.0 or particle.y != 0.0:
                particle.trail.append((particle.x, particle.y, particle.size, particle.alpha, particle.color))
                if len(particle.trail) > 7:
                    particle.trail.pop(0)

            perspective = 1.0 + z * 0.18 * particle.depth_offset
            parallax_x = math.cos(particle.z_angle * 0.7 + particle.phase) * particle.drift * (1.0 - particle.u)
            parallax_y = math.sin(particle.z_angle * 0.9 + particle.phase) * particle.drift * (1.0 - particle.u)

            if particle.wild:
                burst = max(0.0, math.sin(t * particle.escape_speed + particle.phase)) ** 2
                escape = burst * particle.escape_power
                escape_angle = particle.angle * 0.7 + particle.phase + math.sin(t * 0.6 + particle.phase)
                parallax_x += math.cos(escape_angle) * escape
                parallax_y += math.sin(escape_angle) * escape * 0.75

            target_x=center[0]+(ox * perspective + parallax_x)*scale
            target_y=center[1]+(oy * (1.0 - z * 0.08) + parallax_y)*scale

            if self.transition_frame > 0:
                start_x, start_y = particle.transition_start
                burst_x, burst_y = particle.transition_burst
                scatter = math.sin(transition_progress * math.pi)
                particle.x = start_x * (1.0 - transition_progress) + target_x * transition_progress + burst_x * scatter
                particle.y = start_y * (1.0 - transition_progress) + target_y * transition_progress + burst_y * scatter
            else:
                particle.x=target_x
                particle.y=target_y
            particle.z=z
            particle.size = base_size * (0.70 + depth * 1.35)
            particle.alpha = int(45 + depth * 210)

            mix=depth

            target_color = (
                int(base_color[0] * (1 - mix) + glow_color[0] * mix),
                int(base_color[1] * (1 - mix) + glow_color[1] * mix),
                int(base_color[2] * (1 - mix) + glow_color[2] * mix),
            )

            if self.transition_frame > 0 and self.previous_mode in MODES:
                old_data = MODES[self.previous_mode]
                old_color = self._mix_color(old_data["color"], old_data["glow"], mix)
                particle.color = self._mix_color(old_color, target_color, transition_progress)
            else:
                particle.color = target_color

        self.last_center = [center[0], center[1]]
        if self.transition_frame > 0:
            self.transition_frame -= 1
    def sorted_particles(self):
        return sorted(self.particles, key=lambda p: p.z)
