import pygame
import sys
import math
import random
from typing import List, Tuple, Optional, Dict
from dataclasses import dataclass
from enum import Enum, auto

# ────────────────────────────────────────────────
# КОНФИГУРАЦИЯ
# ────────────────────────────────────────────────

PARTICLE_COLORS = [(255, 220, 100), (255, 180, 80), (255, 140, 60)]


@dataclass
class Config:
    WIDTH: int = 1024
    HEIGHT: int = 576
    FPS: int = 60

    GRASS_DARK: Tuple[int, int, int] = (34, 110, 34)
    GRASS_MID: Tuple[int, int, int] = (60, 140, 60)
    GRASS_LIGHT: Tuple[int, int, int] = (90, 190, 90)

    ROAD: Tuple[int, int, int] = (180, 160, 140)
    ROAD_EDGE: Tuple[int, int, int] = (140, 120, 100)
    ROAD_HIGHLIGHT: Tuple[int, int, int] = (220, 200, 180)
    ROAD_SHADOW: Tuple[int, int, int] = (100, 80, 60)

    TREE_DARK: Tuple[int, int, int] = (45, 110, 45)
    TREE_MID: Tuple[int, int, int] = (70, 150, 70)
    TREE_LIGHT: Tuple[int, int, int] = (110, 200, 110)

    SLOT_BG: Tuple[int, int, int] = (245, 245, 250)
    SLOT_BORDER: Tuple[int, int, int] = (160, 190, 230)

    BASE_RED: Tuple[int, int, int] = (230, 60, 60)
    BASE_DARK: Tuple[int, int, int] = (190, 45, 45)

    UI_BG_DARK: Tuple[int, int, int] = (25, 25, 40)
    UI_BG_LIGHT: Tuple[int, int, int] = (35, 35, 55)
    UI_ACCENT: Tuple[int, int, int] = (80, 190, 250)
    UI_ACCENT_HOVER: Tuple[int, int, int] = (100, 210, 255)
    UI_SUCCESS: Tuple[int, int, int] = (60, 200, 100)
    UI_SUCCESS_HOVER: Tuple[int, int, int] = (80, 220, 120)
    UI_WARNING: Tuple[int, int, int] = (220, 160, 40)
    UI_DANGER: Tuple[int, int, int] = (220, 80, 80)

    GOLD: Tuple[int, int, int] = (255, 225, 90)
    TEXT: Tuple[int, int, int] = (250, 250, 255)
    TEXT_DIM: Tuple[int, int, int] = (190, 190, 210)

    HP_BG: Tuple[int, int, int] = (70, 25, 25)
    HP_FORE: Tuple[int, int, int] = (90, 255, 110)
    HP_BOSS: Tuple[int, int, int] = (255, 110, 110)

    PROJECTILE: Tuple[int, int, int] = (255, 245, 130)
    MERGE_GLOW: Tuple[int, int, int] = (255, 235, 90)

    HERO_ATTACK_RANGE_BASE: int = 180
    HERO_DAMAGE_BASE: int = 7
    HERO_COST_BASE: int = 65
    CREEP_HP_BASE: int = 38
    CREEP_SPEED_BASE: float = 0.038
    CREEP_SPAWN_INTERVAL: int = 1400
    BOSS_EVERY_KILLS: int = 12
    BOSS_HP_MULT: float = 1.7
    BOSS_SPEED_MULT: float = 1.12
    BOSS_REWARD: int = 95
    NORMAL_REWARD: int = 14
    CREEP_DAMAGE_TO_BASE: int = 10
    BOSS_DAMAGE_TO_BASE: int = 25
    BASE_MAX_HP: int = 100

    WAVE_DELAY_MIN: int = 3500
    WAVE_DELAY_MAX: int = 5500
    WAVE_CLEAR_DELAY: int = 2000

    ROAD_WIDTH: int = 52
    SLOT_SIZE: int = 46
    CORNER_RADIUS: int = 28

    UI_PANEL_HEIGHT: int = 140
    BUTTON_WIDTH: int = 280
    BUTTON_HEIGHT: int = 60


# ────────────────────────────────────────────────
# ЧАСТИЦЫ
# ────────────────────────────────────────────────

class Particle:
    def __init__(self, x: float, y: float, color: Tuple, speed: float, lifetime: float, size: float):
        self.x, self.y, self.color = x, y, color
        angle = random.uniform(0, math.pi * 2)
        self.vx = math.cos(angle) * speed * random.uniform(0.5, 1.5)
        self.vy = math.sin(angle) * speed * random.uniform(0.5, 1.5)
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.size = size

    def update(self, dt: float):
        self.x += self.vx * dt * 60
        self.y += self.vy * dt * 60
        self.lifetime -= dt
        self.size *= 0.975

    def draw(self, surface: pygame.Surface):
        if self.lifetime <= 0:
            return
        alpha = int(255 * (self.lifetime / self.max_lifetime))
        surf = pygame.Surface((int(self.size * 2), int(self.size * 2)), pygame.SRCALPHA)
        pygame.draw.circle(surf, (*self.color[:3], alpha), (int(self.size), int(self.size)), int(self.size))
        surface.blit(surf, (int(self.x - self.size), int(self.y - self.size)))

    def is_dead(self) -> bool:
        return self.lifetime <= 0


class ParticleSystem:
    def __init__(self):
        self.particles: List[Particle] = []

    def emit(self, x: float, y: float, color: Tuple, count: int = 10, speed: float = 2.0,
             lifetime: float = 0.6, size: float = 4.0):
        for _ in range(count):
            self.particles.append(Particle(x, y, color, speed, lifetime, size))

    def update(self, dt: float):
        i = 0
        while i < len(self.particles):
            p = self.particles[i]
            p.update(dt)
            if p.is_dead():
                self.particles.pop(i)
            else:
                i += 1

    def draw(self, surface: pygame.Surface):
        for p in self.particles:
            p.draw(surface)


# ────────────────────────────────────────────────
# ГРАФИКА
# ────────────────────────────────────────────────

class Graphics:
    @staticmethod
    def create_hero_surface(level: int, size: int = 44) -> pygame.Surface:
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        center = size // 2
        pygame.draw.circle(surf, (0, 0, 0, 50), (center + 3, center + 4), size // 2 - 1)
        base_col = {1: (90, 130, 180), 2: (140, 100, 200), 4: (200, 80, 80)}.get(level, (120, 120, 220))
        pygame.draw.circle(surf, base_col, (center, center), size // 2 - 2)
        for r in range(size // 3, 0, -2):
            ratio = r / (size // 3)
            color = tuple(int(c * ratio + 255 * (1 - ratio)) for c in base_col)
            pygame.draw.circle(surf, color, (center, center), r)
        return surf

    @staticmethod
    def create_creep_surface(is_boss: bool, size: int = 36) -> pygame.Surface:
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        center = size // 2
        if is_boss:
            pygame.draw.circle(surf, (0, 0, 0, 60), (center + 3, center + 4), size // 2)
            pygame.draw.circle(surf, (180, 50, 50), (center, center), size // 2 - 2)
            pygame.draw.circle(surf, (220, 90, 90), (center, center), size // 2 - 6, 4)
        else:
            pygame.draw.circle(surf, (0, 0, 0, 40), (center + 2, center + 3), size // 2 - 1)
            pygame.draw.circle(surf, (80, 160, 80), (center, center), size // 2 - 2)
            pygame.draw.circle(surf, (110, 200, 110), (center, center), size // 2 - 6, 3)
            pygame.draw.circle(surf, (255, 255, 255), (center - 7, center - 4), 5)
            pygame.draw.circle(surf, (255, 255, 255), (center + 7, center - 4), 5)
            pygame.draw.circle(surf, (30, 30, 50), (center - 7, center - 3), 3)
            pygame.draw.circle(surf, (30, 30, 50), (center + 7, center - 3), 3)
        return surf

    @staticmethod
    def create_bush_surface(size: int = 64) -> pygame.Surface:
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        center = size // 2
        pygame.draw.ellipse(surf, (0, 0, 0, 50), (center - 30, center + 12, 60, 24))
        colors = [(50, 120, 50), (80, 160, 80), (110, 200, 110)]
        offsets = [(-12, -10), (12, -10), (0, 8)]
        for i, (dx, dy) in enumerate(offsets):
            pygame.draw.circle(surf, colors[i], (center + dx, center + dy), size // 3)
        return surf

    @staticmethod
    def create_tree_surface(size: int = 90) -> pygame.Surface:
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        center = size // 2
        pygame.draw.ellipse(surf, (0, 0, 0, 70), (center - 40, center + 30, 80, 30))
        pygame.draw.rect(surf, (110, 75, 40), (center - 7, center + 8, 14, 22), border_radius=3)
        layers = [
            (center, center - 10, 58, (50, 130, 50)),
            (center - 22, center - 32, 42, (80, 170, 80)),
            (center + 22, center - 32, 42, (80, 170, 80)),
            (center, center - 55, 50, (110, 210, 110)),
        ]
        for x, y, r, col in layers:
            pygame.draw.circle(surf, col, (x, y), r)
        return surf

    @staticmethod
    def draw_hp_bar(surface: pygame.Surface, x: int, y: int, width: int, current: int,
                    maximum: int, is_boss: bool = False, height: int = 6):
        if current >= maximum:
            return
        ratio = max(0, current / maximum)
        color = Config.HP_BOSS if is_boss else Config.HP_FORE
        pygame.draw.rect(surface, (40, 40, 40), (x - 1, y - 1, width + 2, height + 2), border_radius=3)
        pygame.draw.rect(surface, Config.HP_BG, (x, y, width, height), border_radius=3)
        pygame.draw.rect(surface, color, (x, y, int(width * ratio), height), border_radius=3)


# ────────────────────────────────────────────────
# БАЗА
# ────────────────────────────────────────────────

class Base:
    def __init__(self, position: Tuple[int, int], max_hp: int = Config.BASE_MAX_HP):
        self.position = position
        self.max_hp = max_hp
        self.hp = max_hp
        self.damage_flash = 0
        self.size = 56
        self.rect = pygame.Rect(position[0] - self.size // 2, position[1] - self.size // 2, self.size, self.size)

    def take_damage(self, amount: int):
        self.hp = max(0, self.hp - amount)
        self.damage_flash = 14
        return self.hp <= 0

    def update(self):
        if self.damage_flash > 0:
            self.damage_flash -= 1

    def draw(self, surface: pygame.Surface):
        x, y = self.position
        if self.damage_flash > 0 and self.damage_flash % 2 == 0:
            pygame.draw.circle(surface, (255, 140, 140), (x, y), self.size // 2 + 6)
        else:
            pygame.draw.circle(surface, (0, 0, 0, 80), (x + 6, y + 8), self.size // 2)
            pygame.draw.circle(surface, Config.BASE_DARK, (x, y), self.size // 2)
            pygame.draw.circle(surface, Config.BASE_RED, (x, y), self.size // 2 - 4)
            points = [(x, y - self.size // 2 + 4), (x - self.size // 3, y - self.size // 4),
                      (x + self.size // 3, y - self.size // 4)]
            pygame.draw.polygon(surface, (200, 40, 40), points)
        if self.hp < self.max_hp:
            bar_w, bar_x, bar_y = 80, x - 40, y + self.size // 2 + 12
            Graphics.draw_hp_bar(surface, bar_x, bar_y, bar_w, self.hp, self.max_hp, height=8)


# ────────────────────────────────────────────────
# ДОРОГА
# ────────────────────────────────────────────────

class Road:
    def __init__(self, width: int, height: int):
        self.width, self.height = width, height
        self.path_points: List[Tuple[float, float]] = []
        self.build_slots: List[pygame.Rect] = []
        self.decorations: List[Tuple[Tuple[int, int], pygame.Surface]] = []
        self.base_position = (width - 54, height - 54)
        self._generate_map()

    def _generate_map(self):
        w, h = self.width, self.height
        segments = [
            ((0, h * 0.28), (w * 0.15, h * 0.28)),
            ((w * 0.15, h * 0.28), (w * 0.15, h * 0.48)),
            ((w * 0.15, h * 0.48), (w * 0.38, h * 0.48)),
            ((w * 0.38, h * 0.48), (w * 0.38, h * 0.28)),
            ((w * 0.38, h * 0.28), (w * 0.62, h * 0.28)),
            ((w * 0.62, h * 0.28), (w * 0.62, h * 0.72)),
            ((w * 0.62, h * 0.72), (w * 0.78, h * 0.72)),
            ((w * 0.78, h * 0.72), (w * 0.78, h * 0.15)),
            ((w * 0.78, h * 0.15), (w * 0.92, h * 0.15)),
            ((w * 0.92, h * 0.15), (w * 0.92, h * 0.72)),
            ((w * 0.92, h * 0.72), self.base_position)
        ]
        self.path_points = []
        for start, end in segments:
            steps = 24
            for t in range(steps + 1):
                ratio = t / steps
                x = start[0] + (end[0] - start[0]) * ratio
                y = start[1] + (end[1] - start[1]) * ratio
                self.path_points.append((x, y))
        self.path_points.append(self.base_position)

        slot_pos = [
            (w * 0.06, h * 0.12), (w * 0.28, h * 0.38), (w * 0.48, h * 0.38),
            (w * 0.52, h * 0.58), (w * 0.70, h * 0.58), (w * 0.85, h * 0.25),
            (w * 0.85, h * 0.62), (w * 0.95, h * 0.42), (w * 0.95, h * 0.72),
        ]
        self.build_slots = [pygame.Rect(int(x) - Config.SLOT_SIZE // 2, int(y) - Config.SLOT_SIZE // 2,
                                        Config.SLOT_SIZE, Config.SLOT_SIZE) for x, y in slot_pos]

        decor_data = [
            (w * 0.05, h * 0.18, 'bush'), (w * 0.18, h * 0.08, 'bush'),
            (w * 0.18, h * 0.42, 'bush'), (w * 0.28, h * 0.42, 'bush'),
            (w * 0.45, h * 0.18, 'tree'), (w * 0.65, h * 0.35, 'bush'),
            (w * 0.72, h * 0.55, 'bush'), (w * 0.92, h * 0.08, 'bush'),
            (w * 0.95, h * 0.25, 'bush'), (w * 0.22, h * 0.68, 'bush'),
            (w * 0.38, h * 0.68, 'bush'), (w * 0.52, h * 0.68, 'bush'),
        ]
        self.decorations = []
        for x, y, typ in decor_data:
            if typ == 'tree':
                surf = Graphics.create_tree_surface(90)
            else:
                surf = Graphics.create_bush_surface(64)
            self.decorations.append(((int(x), int(y)), surf))

    def draw(self, surface: pygame.Surface):
        for (x, y), img in self.decorations:
            surface.blit(img, (x - img.get_width() // 2, y - img.get_height() // 2))

        if len(self.path_points) > 1:
            for offset, col in [(12, Config.ROAD_SHADOW), (7, (140, 120, 100)), (3, Config.ROAD_EDGE)]:
                pygame.draw.lines(surface, col, False, self.path_points, Config.ROAD_WIDTH + offset * 2)
            pygame.draw.lines(surface, Config.ROAD, False, self.path_points, Config.ROAD_WIDTH)
            pygame.draw.lines(surface, Config.ROAD_HIGHLIGHT, False, self.path_points, Config.ROAD_WIDTH - 20)

        for slot in self.build_slots:
            cx, cy = slot.center
            pygame.draw.circle(surface, (0, 0, 0, 50), (cx + 3, cy + 4), Config.SLOT_SIZE // 2 + 3)
            pygame.draw.circle(surface, Config.SLOT_BG, (cx, cy), Config.SLOT_SIZE // 2)
            pygame.draw.circle(surface, Config.SLOT_BORDER, (cx, cy), Config.SLOT_SIZE // 2, 4)

    def get_slot_at_pos(self, pos: Tuple[int, int]) -> Optional[int]:
        for i, slot in enumerate(self.build_slots):
            if slot.collidepoint(pos):
                return i
        return None

    def get_path_position(self, progress: float) -> Tuple[float, float]:
        if not self.path_points or len(self.path_points) < 2:
            return (0, 0)
        total = sum(math.hypot(self.path_points[i + 1][0] - self.path_points[i][0],
                               self.path_points[i + 1][1] - self.path_points[i][1])
                    for i in range(len(self.path_points) - 1))
        if total == 0:
            return self.path_points[0]
        target = progress * total
        dist = 0
        for i in range(len(self.path_points) - 1):
            p1, p2 = self.path_points[i], self.path_points[i + 1]
            seg = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
            if dist + seg >= target:
                t = (target - dist) / seg if seg > 0 else 0
                return (p1[0] + (p2[0] - p1[0]) * t, p1[1] + (p2[1] - p1[1]) * t)
            dist += seg
        return self.path_points[-1]


# ────────────────────────────────────────────────
# СУЩНОСТИ
# ────────────────────────────────────────────────

class Creep(pygame.sprite.Sprite):
    def __init__(self, is_boss: bool, difficulty: float, road: Road):
        super().__init__()
        self.is_boss = is_boss
        self.road = road
        self.progress = 0.0
        self.speed = Config.CREEP_SPEED_BASE * (Config.BOSS_SPEED_MULT if is_boss else 1.0) * difficulty ** 0.3
        self.image = Graphics.create_creep_surface(is_boss)
        self.rect = self.image.get_rect()
        hp_mult = Config.BOSS_HP_MULT if is_boss else 1.0
        self.max_hp = int(Config.CREEP_HP_BASE * hp_mult * difficulty)
        self.hp = self.max_hp
        self._update_position()

    def _update_position(self):
        x, y = self.road.get_path_position(self.progress)
        self.rect.center = (int(x), int(y))

    def update(self, dt: float, base: Optional[Base]) -> bool:
        self.progress += self.speed * dt
        if self.progress >= 1.0:
            if base:
                base.take_damage(Config.BOSS_DAMAGE_TO_BASE if self.is_boss else Config.CREEP_DAMAGE_TO_BASE)
            return True
        self._update_position()
        return False

    def draw_hp(self, surface: pygame.Surface):
        w = 44 if self.is_boss else 32
        Graphics.draw_hp_bar(surface, self.rect.centerx - w // 2, self.rect.top - 12, w, self.hp, self.max_hp,
                             self.is_boss, height=7)


class Hero(pygame.sprite.Sprite):
    def __init__(self, level: int, position: Tuple[int, int], slot_idx: Optional[int] = None):
        super().__init__()
        self.level = level
        self.slot_idx: Optional[int] = slot_idx
        self.cooldown = 0.0
        self.target = None
        self.attack_timer = 0
        self.image = Graphics.create_hero_surface(level)
        self.rect = self.image.get_rect(center=position)

    def get_stats(self, dmg_mult: float, range_bonus: int) -> Dict:
        return {
            'damage': Config.HERO_DAMAGE_BASE * self.level * dmg_mult,
            'range': Config.HERO_ATTACK_RANGE_BASE + self.level * 16 + range_bonus,
            'cooldown': max(10, 58 - self.level * 5)
        }

    def update(self, creeps: List[Creep], dmg_mult: float, range_bonus: int, dt: float):
        if self.cooldown > 0:
            self.cooldown = max(0, self.cooldown - dt * 60)
            self.attack_timer = max(0, self.attack_timer - dt * 18)
            return

        stats = self.get_stats(dmg_mult, range_bonus)
        closest, min_dist = None, float('inf')
        for c in creeps:
            d = math.hypot(self.rect.centerx - c.rect.centerx, self.rect.centery - c.rect.centery)
            if d <= stats['range'] and d < min_dist:
                min_dist, closest = d, c

        if closest:
            closest.hp -= stats['damage']
            self.cooldown = stats['cooldown']
            self.target = closest
            self.attack_timer = 12


    def draw_attack_effect(self, surface: pygame.Surface, particles: ParticleSystem):
        if self.target and self.attack_timer > 4:
            p = (10 - self.attack_timer) / 8
            x = self.rect.centerx + (self.target.rect.centerx - self.rect.centerx) * p
            y = self.rect.centery + (self.target.rect.centery - self.rect.centery) * p
            pygame.draw.circle(surface, Config.PROJECTILE, (int(x), int(y)), 6)


# ────────────────────────────────────────────────
# UI
# ────────────────────────────────────────────────

class UI:
    @staticmethod
    def draw_rounded_rect(surface: pygame.Surface, rect: pygame.Rect, color: Tuple,
                          border_radius: int = 12, border_width: int = 0, border_color: Tuple = None):
        pygame.draw.rect(surface, color, rect, border_radius=border_radius)
        if border_width > 0 and border_color:
            pygame.draw.rect(surface, border_color, rect, border_width, border_radius=border_radius)

    @staticmethod
    def draw_button(surface: pygame.Surface, rect: pygame.Rect, text: str,
                    base_color: Tuple, hover_color: Tuple, font,
                    hover: bool = False, enabled: bool = True) -> bool:
        if not enabled:
            base_color = (100, 100, 100)
            hover = False

        shadow_rect = rect.copy()
        shadow_rect.y += 4
        pygame.draw.rect(surface, (0, 0, 0, 80), shadow_rect, border_radius=12)

        color = hover_color if hover and enabled else base_color
        UI.draw_rounded_rect(surface, rect, color, border_radius=12)

        highlight_rect = pygame.Rect(rect.x, rect.y, rect.width, rect.height // 2)
        pygame.draw.rect(surface, (255, 255, 255, 40), highlight_rect, border_radius=12)

        pygame.draw.rect(surface, (255, 255, 255, 150), rect, 2, border_radius=12)

        txt = font.render(text, True, (255, 255, 255))
        txt_shadow = font.render(text, True, (0, 0, 0))
        surface.blit(txt_shadow, (rect.centerx - txt.get_width() // 2 + 2,
                                  rect.centery - txt.get_height() // 2 + 2))
        surface.blit(txt, txt.get_rect(center=rect.center))

        return hover and enabled and pygame.mouse.get_pressed()[0]

    @staticmethod
    def draw_tooltip(surface: pygame.Surface, text: str, pos: Tuple[int, int], font):
        txt_surface = font.render(text, True, (255, 255, 255))
        padding = 10
        rect = pygame.Rect(pos[0], pos[1], txt_surface.get_width() + padding * 2,
                           txt_surface.get_height() + padding)

        UI.draw_rounded_rect(surface, rect, (30, 30, 50, 240), border_radius=8)
        pygame.draw.rect(surface, (255, 220, 100), rect, 2, border_radius=8)

        surface.blit(txt_surface, (pos[0] + padding, pos[1] + padding // 2))

    @staticmethod
    def draw_panel(surface: pygame.Surface, width: int, height: int):
        for i in range(height):
            ratio = i / height
            r = int(25 + 10 * ratio)
            g = int(25 + 10 * ratio)
            b = int(40 + 15 * ratio)
            pygame.draw.line(surface, (r, g, b), (0, i), (width, i))

        pygame.draw.line(surface, (100, 160, 240), (0, 0), (width, 0), 2)
        pygame.draw.line(surface, (60, 100, 160), (0, height - 1), (width, height - 1), 2)

    @staticmethod
    def draw_stats(surface: pygame.Surface, coins: int, wave: int, diff: float, killed: int,
                   font, base_hp: int, base_max: int):
        x = 360

        pygame.draw.circle(surface, Config.GOLD, (x + 22, 58), 20)
        pygame.draw.circle(surface, (200, 160, 40), (x + 22, 58), 20, 2)
        coin_text = font.render(str(coins), True, (255, 255, 240))
        surface.blit(coin_text, (x + 52, 48))

        info_text = f"Волна: {wave}   x{diff:.1f}   Убито: {killed}"
        info_surf = font.render(info_text, True, (210, 210, 230))
        surface.blit(info_surf, (x + 52, 80))

        bw, bh = 180, 22
        bx, by = x + 340, 50
        pygame.draw.rect(surface, (30, 30, 30), (bx - 2, by - 2, bw + 4, bh + 4), border_radius=8)
        pygame.draw.rect(surface, Config.HP_BG, (bx, by, bw, bh), border_radius=8)
        rw = int(bw * base_hp / base_max)
        col = Config.HP_FORE if base_hp > base_max * 0.4 else Config.HP_BOSS
        pygame.draw.rect(surface, col, (bx, by, rw, bh), border_radius=8)

        hp_text = font.render(f"База: {base_hp}/{base_max}", True, (255, 255, 255))
        surface.blit(hp_text, (bx + 10, by + 2))

    @staticmethod
    def draw_main_menu(surface: pygame.Surface, font_large, font) -> str:
        overlay = pygame.Surface((Config.WIDTH, Config.HEIGHT))
        overlay.fill((20, 20, 40))
        surface.blit(overlay, (0, 0))

        title = font_large.render("MERGE KINGDOM DEFENSE", True, (100, 220, 255))
        title_shadow = font_large.render("MERGE KINGDOM DEFENSE", True, (0, 0, 0))
        surface.blit(title_shadow, (Config.WIDTH // 2 - title.get_width() // 2 + 3,
                                    Config.HEIGHT // 2 - 180 + 3))
        surface.blit(title, (Config.WIDTH // 2 - title.get_width() // 2, Config.HEIGHT // 2 - 180))

        subtitle = font.render("Защити свою базу от волн врагов!", True, (180, 180, 200))
        surface.blit(subtitle, (Config.WIDTH // 2 - subtitle.get_width() // 2, Config.HEIGHT // 2 - 130))

        button_width = 300
        button_height = 65
        center_x = Config.WIDTH // 2

        play_rect = pygame.Rect(center_x - button_width // 2, Config.HEIGHT // 2 - 40,
                                button_width, button_height)
        play_hover = play_rect.collidepoint(pygame.mouse.get_pos())
        UI.draw_button(surface, play_rect, "ИГРАТЬ", Config.UI_SUCCESS,
                       Config.UI_SUCCESS_HOVER, font_large, hover=play_hover)

        quit_rect = pygame.Rect(center_x - button_width // 2, Config.HEIGHT // 2 + 45,
                                button_width, button_height)
        quit_hover = quit_rect.collidepoint(pygame.mouse.get_pos())
        UI.draw_button(surface, quit_rect, "ВЫХОД", Config.UI_DANGER,
                       (240, 100, 100), font_large, hover=quit_hover)

        controls_y = Config.HEIGHT // 2 + 150
        controls = [
            "ЛКМ — купить / переместить / слить башни",
            "ПКМ — продать башню",
            "P / ESC — пауза",
            "R — рестарт"
        ]
        for i, text in enumerate(controls):
            ctrl_text = font.render(text, True, (160, 160, 180))
            surface.blit(ctrl_text, (Config.WIDTH // 2 - ctrl_text.get_width() // 2,
                                     controls_y + i * 30))

        if pygame.mouse.get_pressed()[0]:
            if play_rect.collidepoint(pygame.mouse.get_pos()):
                return "play"
            if quit_rect.collidepoint(pygame.mouse.get_pos()):
                return "quit"

        return None


# ────────────────────────────────────────────────
# ИГРА
# ────────────────────────────────────────────────

class GameState(Enum):
    MENU = auto()
    PLAYING = auto()
    PAUSED = auto()
    GAME_OVER = auto()


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Merge Kingdom Defense")
        self.screen = pygame.display.set_mode((Config.WIDTH, Config.HEIGHT))
        self.clock = pygame.time.Clock()
        self.font_s = pygame.font.SysFont("consolas", 18, bold=True)
        self.font = pygame.font.SysFont("consolas", 22, bold=True)
        self.font_l = pygame.font.SysFont("consolas", 42, bold=True)
        self.font_xl = pygame.font.SysFont("consolas", 48, bold=True)

        self.state = GameState.MENU
        self.coins = 220
        self.wave = 1
        self.difficulty = 1.0
        self.killed = 0

        self.road = Road(Config.WIDTH, Config.HEIGHT)
        self.base = Base(self.road.base_position)
        self.heroes = pygame.sprite.Group()
        self.creeps = pygame.sprite.Group()
        self.occupied_slots: set[int] = set()
        self.particles = ParticleSystem()

        self.last_spawn = 0
        self.next_wave_time = 0
        self.wave_active = False

        self.dragged_hero: Optional[Hero] = None
        self.drag_start = None
        self.drag_slot: Optional[int] = None
        self.pending_purchase = False

        self.shop_open = False
        self.shop_rect = pygame.Rect(130, 160, 400, 380)

        self.btn_buy = pygame.Rect(20, 20, Config.BUTTON_WIDTH, Config.BUTTON_HEIGHT)
        self.btn_shop = pygame.Rect(20, 90, Config.BUTTON_WIDTH, Config.BUTTON_HEIGHT)

        self.prices = {'t1': 65, 't2': 260, 'dmg': 210, 'range': 180}
        self.global_dmg_mult = 1.0
        self.global_range_bonus = 0
        self.victory = False
        self.tooltip_text = None
        self.tooltip_pos = None

    def _free_slot(self, hero: Optional[Hero]):
        """Безопасно освобождает слот, если герой занимал какой-то слот"""
        if hero is None:
            return
        if hero.slot_idx is not None and hero.slot_idx >= 0:
            self.occupied_slots.discard(hero.slot_idx)
            hero.slot_idx = None

    def _schedule_wave(self, instant=False):
        if instant:
            self.next_wave_time = pygame.time.get_ticks()
            self.wave_active = True
        else:
            delay = random.randint(Config.WAVE_DELAY_MIN, Config.WAVE_DELAY_MAX)
            self.next_wave_time = pygame.time.get_ticks() + delay
            self.wave_active = False

    def purchase_tower(self, tier=1) -> bool:
        if self.dragged_hero:
            return False
        cost = self.prices['t1'] if tier == 1 else self.prices['t2']
        if self.coins < cost:
            return False
        self.coins -= cost
        hero = Hero(tier, (120, 120))
        self.heroes.add(hero)
        self.dragged_hero = hero
        self.drag_start = (120, 120)
        self.drag_slot = None
        self.pending_purchase = True
        return True

    def spawn_creep(self, now: int):
        if (not self.wave_active and now < self.next_wave_time) or \
           (self.wave_active and now - self.last_spawn < Config.CREEP_SPAWN_INTERVAL):
            return
        is_boss = (self.killed + 1) % Config.BOSS_EVERY_KILLS == 0
        creep = Creep(is_boss, self.difficulty, self.road)
        self.creeps.add(creep)
        self.last_spawn = now
        self.wave_active = True

    def handle_input(self):
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"

            if event.type == pygame.KEYDOWN:
                if self.state == GameState.PLAYING:
                    if event.key in (pygame.K_p, pygame.K_ESCAPE):
                        self.state = GameState.PAUSED
                    elif event.key == pygame.K_r and self.state == GameState.GAME_OVER:
                        return "restart"
                elif self.state == GameState.PAUSED:
                    if event.key in (pygame.K_p, pygame.K_ESCAPE):
                        self.state = GameState.PLAYING
                    elif event.key == pygame.K_ESCAPE:
                        self.state = GameState.MENU
                elif self.state == GameState.GAME_OVER:
                    if event.key == pygame.K_r:
                        return "restart"
                    elif event.key == pygame.K_ESCAPE:
                        self.state = GameState.MENU

            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # left
                    if self.state == GameState.MENU:
                        pass

                    elif self.state == GameState.PLAYING:
                        pos = event.pos

                        if self.shop_open and not self.shop_rect.collidepoint(pos) and not self.btn_shop.collidepoint(pos):
                            self.shop_open = False

                        if self.btn_shop.collidepoint(pos):
                            self.shop_open = not self.shop_open

                        elif self.btn_buy.collidepoint(pos) and not self.shop_open and not self.dragged_hero:
                            self.purchase_tower(1)

                        elif not self.dragged_hero:
                            for h in self.heroes:
                                if h.rect.collidepoint(pos):
                                    self.dragged_hero = h
                                    self.drag_start = h.rect.center
                                    self.drag_slot = h.slot_idx
                                    break

                elif event.button == 3:  # right - sell
                    if self.state == GameState.PLAYING:
                        for h in list(self.heroes):
                            if h.rect.collidepoint(event.pos):
                                refund = int(Config.HERO_COST_BASE * (h.level ** 0.8) * 0.75)
                                self.coins += refund
                                self._free_slot(h)
                                h.kill()
                                break

        if self.dragged_hero and not pygame.mouse.get_pressed()[0]:
            self._handle_drop(mouse_pos)

        return None

    def _handle_drop(self, pos):
        placed = False

        # СЛИЯНИЕ
        for other in list(self.heroes):
            if other is not self.dragged_hero and other.level == self.dragged_hero.level:
                d = math.hypot(pos[0] - other.rect.centerx, pos[1] - other.rect.centery)
                if d < 70:
                    new_level = self.dragged_hero.level * 2

                    merged_slot = other.slot_idx

                    # Освобождаем слоты обеих башен
                    self._free_slot(other)
                    self._free_slot(self.dragged_hero)

                    other.kill()
                    self.dragged_hero.kill()

                    new_h = Hero(new_level, other.rect.center)
                    new_h.slot_idx = merged_slot

                    if merged_slot is not None and merged_slot >= 0:
                        self.occupied_slots.add(merged_slot)

                    self.heroes.add(new_h)
                    self.particles.emit(new_h.rect.centerx, new_h.rect.centery, Config.MERGE_GLOW, 20, 0.8, 6)
                    placed = True
                    break

        # РАЗМЕЩЕНИЕ НА СЛОТ
        if not placed:
            slot_i = self.road.get_slot_at_pos(pos)
            if slot_i is not None:
                if slot_i not in self.occupied_slots or slot_i == self.drag_slot:
                    slot = self.road.build_slots[slot_i]
                    self.dragged_hero.rect.center = slot.center

                    # Если был на другом слоте — освобождаем старый
                    if self.dragged_hero.slot_idx is not None and self.dragged_hero.slot_idx != slot_i:
                        self._free_slot(self.dragged_hero)

                    self.dragged_hero.slot_idx = slot_i
                    self.occupied_slots.add(slot_i)
                    placed = True

        # Возврат / отмена покупки
        if not placed:
            if self.pending_purchase:
                cost = self.prices['t1'] if self.dragged_hero.level == 1 else self.prices['t2']
                self.coins += cost
                self._free_slot(self.dragged_hero)
                self.dragged_hero.kill()
            elif self.drag_start:
                self.dragged_hero.rect.center = self.drag_start
                # Возвращаем старый слот, если был
                if self.drag_slot is not None and self.drag_slot >= 0:
                    self.dragged_hero.slot_idx = self.drag_slot
                else:
                    self._free_slot(self.dragged_hero)

        self.dragged_hero = None
        self.drag_start = None
        self.drag_slot = None
        self.pending_purchase = False

    def update(self, now: int):
        if self.state != GameState.PLAYING:
            return

        dt = self.clock.get_time() / 1000.0
        self.particles.update(dt)
        self.spawn_creep(now)

        creeps_list = list(self.creeps)
        for h in self.heroes:
            h.update(creeps_list, self.global_dmg_mult, self.global_range_bonus, dt)

        for c in list(self.creeps):
            if c.update(dt, self.base):
                c.kill()
            elif c.hp <= 0:
                reward = Config.BOSS_REWARD if c.is_boss else Config.NORMAL_REWARD
                self.coins += reward
                self.killed += 1
                self.particles.emit(c.rect.centerx, c.rect.centery,
                                    random.choice(PARTICLE_COLORS), 14, 3.4, 5)
                if c.is_boss:
                    self.wave += 1
                    self.difficulty *= 1.28
                c.kill()

        self.base.update()

        if self.base.hp <= 0:
            self.state = GameState.GAME_OVER
            self.victory = False

        if self.wave > 12 and len(self.creeps) == 0 and not self.wave_active:
            self.state = GameState.GAME_OVER
            self.victory = True

        if self.wave_active and len(self.creeps) == 0 and now - self.last_spawn > Config.WAVE_CLEAR_DELAY:
            self.wave_active = False
            self._schedule_wave()

        if not self.wave_active and now >= self.next_wave_time:
            self.wave_active = True
            self.last_spawn = now - Config.CREEP_SPAWN_INTERVAL

    def draw(self):
        if self.state == GameState.MENU:
            action = UI.draw_main_menu(self.screen, self.font_xl, self.font)
            if action == "play":
                self.__init__()
                self.state = GameState.PLAYING
                self._schedule_wave(instant=True)
            elif action == "quit":
                pygame.quit()
                sys.exit()
            pygame.display.flip()
            return

        self.screen.fill(Config.GRASS_DARK)

        for y in range(0, Config.HEIGHT, 40):
            shade = int(30 + (y / Config.HEIGHT) * 40)
            color = (34 + shade, 110 + shade // 2, 34 + shade // 3)
            pygame.draw.rect(self.screen, color, (0, y, Config.WIDTH, 40))

        self.road.draw(self.screen)
        self.base.draw(self.screen)

        for c in self.creeps:
            c.draw_hp(self.screen)
        self.creeps.draw(self.screen)

        for h in self.heroes:
            h.draw_attack_effect(self.screen, self.particles)
        self.heroes.draw(self.screen)
        self.particles.draw(self.screen)

        UI.draw_panel(self.screen, Config.WIDTH, Config.UI_PANEL_HEIGHT)
        UI.draw_stats(self.screen, self.coins, self.wave, self.difficulty, self.killed,
                      self.font, self.base.hp, self.base.max_hp)

        mx, my = pygame.mouse.get_pos()

        buy_hover = self.btn_buy.collidepoint((mx, my))
        shop_hover = self.btn_shop.collidepoint((mx, my))

        if buy_hover:
            self.tooltip_text = f"Купить башню 1 уровня за {self.prices['t1']} монет"
            self.tooltip_pos = (mx + 20, my + 20)
        elif shop_hover:
            self.tooltip_text = "Открыть магазин улучшений"
            self.tooltip_pos = (mx + 20, my + 20)

        UI.draw_button(self.screen, self.btn_buy, f"Башня lvl 1 ({self.prices['t1']})",
                       Config.UI_SUCCESS, Config.UI_SUCCESS_HOVER, self.font,
                       hover=buy_hover, enabled=self.coins >= self.prices['t1'] and not self.shop_open)

        UI.draw_button(self.screen, self.btn_shop, "Магазин",
                       Config.UI_ACCENT, Config.UI_ACCENT_HOVER, self.font,
                       hover=shop_hover)

        if self.dragged_hero:
            txt = "Поставь на круг или перетащи на башню того же уровня для слияния!"
            UI.draw_tooltip(self.screen, txt, (mx + 20, my + 30), self.font_s)

            slot_i = self.road.get_slot_at_pos((mx, my))
            if slot_i is not None:
                s = self.road.build_slots[slot_i]
                col = (100, 255, 140) if slot_i not in self.occupied_slots else (255, 100, 100)
                pygame.draw.circle(self.screen, col, s.center, Config.SLOT_SIZE // 2 + 12, 4)

            for h in self.heroes:
                if h is not self.dragged_hero and h.level == self.dragged_hero.level:
                    d = math.hypot(mx - h.rect.centerx, my - h.rect.centery)
                    if d < 80:
                        pygame.draw.circle(self.screen, Config.MERGE_GLOW, h.rect.center, 60, 5)

        if self.shop_open:
            self.draw_shop(mx, my)

        if self.tooltip_text and self.tooltip_pos:
            UI.draw_tooltip(self.screen, self.tooltip_text, self.tooltip_pos, self.font_s)
            self.tooltip_text = None
            self.tooltip_pos = None

        if self.state == GameState.PAUSED:
            self.draw_pause_menu()

        if self.state == GameState.GAME_OVER:
            self.draw_game_over()

        pygame.display.flip()

    def draw_shop(self, mx, my):
        r = self.shop_rect

        UI.draw_rounded_rect(self.screen, r, (20, 20, 40), border_radius=16)
        pygame.draw.rect(self.screen, (100, 200, 255), r, 3, border_radius=16)

        title = self.font.render("МАГАЗИН УЛУЧШЕНИЙ", True, Config.GOLD)
        self.screen.blit(title, (r.x + 20, r.y + 15))

        close_rect = pygame.Rect(r.right - 40, r.y + 10, 30, 30)
        close_hover = close_rect.collidepoint((mx, my))
        close_color = (240, 80, 80) if close_hover else (200, 60, 60)
        UI.draw_rounded_rect(self.screen, close_rect, close_color, border_radius=8)
        close_txt = self.font.render("X", True, (255, 255, 255))
        self.screen.blit(close_txt, (close_rect.centerx - close_txt.get_width() // 2,
                                     close_rect.centery - close_txt.get_height() // 2))

        if close_hover and pygame.mouse.get_pressed()[0]:
            self.shop_open = False

        items = [
            ("t1", f"Башня lvl 1  ({self.prices['t1']})", self.prices['t1'], Config.UI_SUCCESS),
            ("t2", f"Башня lvl 2  ({self.prices['t2']})", self.prices['t2'], Config.UI_WARNING),
            ("dmg", f"Урон +25%  ({self.prices['dmg']})", self.prices['dmg'], (180, 100, 240)),
            ("range", f"Дальность +50  ({self.prices['range']})", self.prices['range'], (80, 170, 255))
        ]

        y = r.y + 65
        for key, name, cost, color in items:
            card = pygame.Rect(r.x + 15, y, r.width - 30, 70)
            hover = card.collidepoint((mx, my))
            enabled = self.coins >= cost and not self.dragged_hero

            card_color = (*color[:3], 60 if hover and enabled else 35)
            UI.draw_rounded_rect(self.screen, card, card_color, border_radius=10)

            if enabled and hover:
                pygame.draw.rect(self.screen, (255, 255, 255, 120), card, 2, border_radius=10)
            elif not enabled:
                pygame.draw.rect(self.screen, (150, 150, 150, 80), card, 2, border_radius=10)

            name_text = self.font.render(name, True, (240, 240, 255))
            self.screen.blit(name_text, (card.x + 15, card.y + 12))

            price_text = self.font.render(str(cost), True, Config.GOLD)
            self.screen.blit(price_text, (card.x + 15, card.y + 40))

            if not enabled:
                lock = self.font.render("X", True, (150, 150, 150))
                self.screen.blit(lock, (card.right - 35, card.centery - 10))

            if hover and enabled and pygame.mouse.get_pressed()[0]:
                if key == "t1":
                    self.purchase_tower(1)
                elif key == "t2":
                    self.purchase_tower(2)
                elif key == "dmg":
                    self.coins -= cost
                    self.global_dmg_mult += 0.25
                    self.prices['dmg'] = int(self.prices['dmg'] * 1.75)
                elif key == "range":
                    self.coins -= cost
                    self.global_range_bonus += 50
                    self.prices['range'] = int(self.prices['range'] * 1.75)
                pygame.time.wait(200)  # защита от множественных кликов

            y += 80

    def draw_pause_menu(self):
        overlay = pygame.Surface((Config.WIDTH, Config.HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))

        title = self.font_xl.render("ПАУЗА", True, (100, 220, 255))
        self.screen.blit(title, (Config.WIDTH // 2 - title.get_width() // 2, Config.HEIGHT // 2 - 80))

        hints = [
            "P / ESC — продолжить",
            "R — начать заново",
            "ESC — в главное меню"
        ]
        for i, text in enumerate(hints):
            hint_text = self.font.render(text, True, (220, 220, 240))
            self.screen.blit(hint_text, (Config.WIDTH // 2 - hint_text.get_width() // 2,
                                         Config.HEIGHT // 2 + i * 40))

    def draw_game_over(self):
        overlay = pygame.Surface((Config.WIDTH, Config.HEIGHT))
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

        msg = "ПОБЕДА!" if self.victory else "ПОРАЖЕНИЕ"
        color = (100, 255, 100) if self.victory else (255, 100, 100)

        title = self.font_xl.render(msg, True, color)
        self.screen.blit(title, (Config.WIDTH // 2 - title.get_width() // 2, Config.HEIGHT // 2 - 60))

        hints = [
            "R — начать заново",
            "ESC — в главное меню"
        ]
        for i, text in enumerate(hints):
            hint_text = self.font.render(text, True, (220, 220, 240))
            self.screen.blit(hint_text, (Config.WIDTH // 2 - hint_text.get_width() // 2,
                                         Config.HEIGHT // 2 + 20 + i * 35))

    def run(self):
        running = True
        while running:
            action = self.handle_input()
            if action == "quit":
                running = False
            elif action == "restart":
                self.__init__()
                continue

            now = pygame.time.get_ticks()
            self.update(now)
            self.draw()
            self.clock.tick(Config.FPS)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    print("Merge Kingdom Defense")
    print("ЛКМ — купить / переместить / слить башни")
    print("ПКМ — продать башню")
    print("P/ESC — пауза | R — рестарт")
    print()
    game = Game()
    game.run()