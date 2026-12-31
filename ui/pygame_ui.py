import math
import random
import re
import pygame

from core.skills import HealSkill


# ---------------------------------------------------------------------------
# Color Palette (Dark-Fantasy Dusk Arena)
# ---------------------------------------------------------------------------
WIDTH, HEIGHT = 1100, 680
FPS = 60

SKY_TOP = (22, 26, 52)
SKY_BOTTOM = (62, 54, 96)
MOUNTAIN_FAR = (38, 36, 68)
MOUNTAIN_NEAR = (28, 30, 54)
GROUND_TOP = (44, 52, 56)
GROUND_BOTTOM = (28, 34, 38)
GROUND_LINE = (72, 86, 92)

PANEL_BG = (20, 24, 36)
PANEL_BORDER = (92, 108, 148)
CARD_BG = (32, 38, 56)
CARD_ACTIVE = (52, 62, 92)

TEXT_LIGHT = (242, 244, 250)
TEXT_MUTED = (165, 174, 198)
GOLD = (246, 200, 76)
HP_GREEN = (72, 198, 118)
HP_YELLOW = (242, 192, 68)
HP_RED = (226, 76, 84)
MP_BLUE = (76, 152, 244)
TRAIL_WHITE = (250, 232, 170)

BTN_NORMAL = (48, 58, 86)
BTN_HOVER = (74, 90, 134)
BTN_ACCENT = (178, 118, 44)
BTN_ACCENT_HOVER = (212, 144, 54)
BTN_DISABLED = (36, 40, 54)

EFFECT_COLORS = {
    "Shield": (86, 176, 238),
    "Poison": (132, 210, 78),
    "Stun": (244, 206, 64),
}


# ---------------------------------------------------------------------------
# Small Reusable UI / Visual Classes (OOP inside the UI layer!)
# ---------------------------------------------------------------------------
class Button:
    def __init__(self, rect, label, sublabel="", accent=False, enabled=True):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.sublabel = sublabel
        self.accent = accent
        self.enabled = enabled

    def is_hovered(self, mouse_pos):
        return self.enabled and self.rect.collidepoint(mouse_pos)

    def draw(self, surface, font, small_font, mouse_pos):
        if not self.enabled:
            bg = BTN_DISABLED
            border = (62, 68, 88)
            text_color = (112, 118, 138)
        elif self.is_hovered(mouse_pos):
            bg = BTN_ACCENT_HOVER if self.accent else BTN_HOVER
            border = GOLD
            text_color = TEXT_LIGHT
        else:
            bg = BTN_ACCENT if self.accent else BTN_NORMAL
            border = GOLD if self.accent else PANEL_BORDER
            text_color = TEXT_LIGHT

        pygame.draw.rect(surface, bg, self.rect, border_radius=10)
        pygame.draw.rect(surface, border, self.rect, width=2, border_radius=10)

        label_surf = font.render(self.label, True, text_color)
        if self.sublabel:
            label_rect = label_surf.get_rect(center=(self.rect.centerx, self.rect.centery - 9))
            sub_surf = small_font.render(self.sublabel, True, TEXT_MUTED if self.enabled else (95, 100, 118))
            sub_rect = sub_surf.get_rect(center=(self.rect.centerx, self.rect.centery + 12))
            surface.blit(label_surf, label_rect)
            surface.blit(sub_surf, sub_rect)
        else:
            surface.blit(label_surf, label_surf.get_rect(center=self.rect.center))


class FloatingText:
    def __init__(self, text, x, y, color=TEXT_LIGHT, duration=1.05):
        self.text = text
        self.x = x
        self.y = y
        self.color = color
        self.duration = duration
        self.elapsed = 0.0

    def update(self, dt):
        self.elapsed += dt
        self.y -= 44 * dt

    @property
    def alive(self):
        return self.elapsed < self.duration

    def draw(self, surface, font):
        alpha = max(0, int(255 * (1 - self.elapsed / self.duration)))
        shadow = font.render(self.text, True, (10, 12, 18))
        shadow.set_alpha(alpha)
        surf = font.render(self.text, True, self.color)
        surf.set_alpha(alpha)
        rect = surf.get_rect(center=(int(self.x), int(self.y)))
        surface.blit(shadow, (rect.x + 2, rect.y + 2))
        surface.blit(surf, rect)


class FighterView:
    """Wraps a core Character with visual position, animations & bar trails."""

    def __init__(self, character, home_x, home_y, is_hero):
        self.character = character
        self.home_x = home_x
        self.home_y = home_y
        self.is_hero = is_hero

        self.hp_display = float(character.hp)
        self.lunge_timer = 0.0
        self.flash_timer = 0.0
        self.shake_timer = 0.0
        self.bob_offset = random.uniform(0, math.tau)
        self.hitbox = pygame.Rect(home_x - 56, home_y - 118, 112, 132)

    def trigger_lunge(self):
        self.lunge_timer = 0.28

    def trigger_hit(self):
        self.flash_timer = 0.16
        self.shake_timer = 0.22

    def update(self, dt):
        # Smooth HP bar drain trail
        target_hp = float(self.character.hp)
        if self.hp_display > target_hp:
            self.hp_display = max(target_hp, self.hp_display - 75 * dt)
        else:
            self.hp_display = target_hp

        self.lunge_timer = max(0.0, self.lunge_timer - dt)
        self.flash_timer = max(0.0, self.flash_timer - dt)
        self.shake_timer = max(0.0, self.shake_timer - dt)

    def draw_pos(self, time_s):
        x, y = self.home_x, self.home_y
        if self.character.is_alive():
            y += math.sin(time_s * 3.0 + self.bob_offset) * 3.5

        if self.lunge_timer > 0:
            progress = math.sin((self.lunge_timer / 0.28) * math.pi)
            direction = 1 if self.is_hero else -1
            x += direction * 54 * progress

        if self.shake_timer > 0:
            x += math.sin(self.shake_timer * 75) * 7
        return int(x), int(y)


# ---------------------------------------------------------------------------
# Procedural Character Sprites (no external image files required!)
# ---------------------------------------------------------------------------
def _draw_warrior(s, cx, by):
    # Cloak
    pygame.draw.polygon(s, (162, 42, 48), [(cx - 18, by - 66), (cx - 34, by - 14), (cx - 6, by - 18)])
    # Legs
    pygame.draw.rect(s, (74, 82, 98), (cx - 14, by - 26, 11, 26), border_radius=3)
    pygame.draw.rect(s, (74, 82, 98), (cx + 3, by - 26, 11, 26), border_radius=3)
    # Torso armor
    pygame.draw.rect(s, (148, 162, 186), (cx - 18, by - 66, 36, 42), border_radius=6)
    pygame.draw.rect(s, (94, 108, 132), (cx - 18, by - 46, 36, 6))
    # Head & Helmet
    pygame.draw.circle(s, (238, 198, 166), (cx, by - 82), 14)
    pygame.draw.arc(s, (176, 188, 210), (cx - 16, by - 99, 32, 28), 0, math.pi, 10)
    pygame.draw.polygon(s, (206, 52, 56), [(cx - 4, by - 99), (cx - 24, by - 114), (cx + 4, by - 106)])
    # Shield
    pygame.draw.rect(s, (124, 84, 46), (cx - 29, by - 62, 18, 28), border_radius=5)
    pygame.draw.rect(s, GOLD, (cx - 29, by - 62, 18, 28), width=2, border_radius=5)
    # Sword
    pygame.draw.line(s, (226, 234, 246), (cx + 22, by - 48), (cx + 46, by - 96), 5)
    pygame.draw.line(s, GOLD, (cx + 16, by - 52), (cx + 30, by - 44), 4)


def _draw_mage(s, cx, by):
    # Robe
    pygame.draw.polygon(s, (66, 74, 166), [(cx - 16, by - 66), (cx + 16, by - 66), (cx + 24, by), (cx - 24, by)])
    pygame.draw.line(s, GOLD, (cx, by - 64), (cx, by - 2), 3)
    # Head
    pygame.draw.circle(s, (242, 206, 178), (cx, by - 80), 13)
    # Wizard hat
    pygame.draw.ellipse(s, (46, 52, 128), (cx - 24, by - 94, 48, 12))
    pygame.draw.polygon(s, (62, 70, 162), [(cx - 16, by - 89), (cx + 16, by - 89), (cx - 6, by - 122)])
    # Glowing Staff
    pygame.draw.line(s, (128, 86, 52), (cx + 26, by), (cx + 28, by - 94), 5)
    pygame.draw.circle(s, (108, 204, 255), (cx + 28, by - 98), 10)
    pygame.draw.circle(s, (225, 246, 255), (cx + 26, by - 101), 4)


def _draw_archer(s, cx, by):
    # Boots / legs
    pygame.draw.rect(s, (86, 62, 42), (cx - 12, by - 26, 10, 26), border_radius=3)
    pygame.draw.rect(s, (86, 62, 42), (cx + 3, by - 26, 10, 26), border_radius=3)
    # Quiver
    pygame.draw.rect(s, (118, 76, 44), (cx - 24, by - 76, 10, 32), border_radius=3)
    pygame.draw.line(s, (230, 232, 240), (cx - 21, by - 76), (cx - 24, by - 88), 2)
    pygame.draw.line(s, (230, 232, 240), (cx - 17, by - 76), (cx - 15, by - 88), 2)
    # Tunic
    pygame.draw.rect(s, (46, 134, 82), (cx - 16, by - 66, 32, 42), border_radius=6)
    pygame.draw.line(s, (148, 102, 54), (cx - 16, by - 36), (cx + 16, by - 36), 5)
    # Head & Hood
    pygame.draw.circle(s, (238, 198, 166), (cx, by - 82), 13)
    pygame.draw.arc(s, (34, 102, 62), (cx - 16, by - 99, 32, 30), 0, math.pi, 11)
    pygame.draw.polygon(s, (238, 86, 72), [(cx - 8, by - 96), (cx - 26, by - 108), (cx - 10, by - 104)])
    # Recurve Bow
    pygame.draw.arc(s, (166, 112, 56), (cx + 12, by - 92, 24, 68), -math.pi / 2, math.pi / 2, 5)
    pygame.draw.line(s, (226, 226, 234), (cx + 24, by - 92), (cx + 24, by - 24), 1)


def _draw_goblin(s, cx, by):
    # Legs
    pygame.draw.rect(s, (74, 126, 56), (cx - 12, by - 22, 9, 22), border_radius=3)
    pygame.draw.rect(s, (74, 126, 56), (cx + 3, by - 22, 9, 22), border_radius=3)
    # Body (tattered vest)
    pygame.draw.rect(s, (108, 82, 54), (cx - 15, by - 54, 30, 34), border_radius=6)
    # Head & pointed ears
    pygame.draw.polygon(s, (92, 162, 66), [(cx - 14, by - 68), (cx - 32, by - 76), (cx - 12, by - 60)])
    pygame.draw.polygon(s, (92, 162, 66), [(cx + 14, by - 68), (cx + 32, by - 76), (cx + 12, by - 60)])
    pygame.draw.circle(s, (104, 178, 72), (cx, by - 68), 16)
    # Glowing eyes
    pygame.draw.circle(s, (246, 214, 68), (cx - 6, by - 70), 3)
    pygame.draw.circle(s, (246, 214, 68), (cx + 5, by - 70), 3)
    # Dagger
    pygame.draw.polygon(s, (206, 216, 230), [(cx - 20, by - 40), (cx - 42, by - 54), (cx - 22, by - 48)])
    pygame.draw.line(s, (124, 86, 48), (cx - 14, by - 36), (cx - 22, by - 42), 5)


def _draw_orc(s, cx, by):
    # Legs
    pygame.draw.rect(s, (76, 108, 62), (cx - 22, by - 32, 16, 32), border_radius=4)
    pygame.draw.rect(s, (76, 108, 62), (cx + 6, by - 32, 16, 32), border_radius=4)
    # Broad torso + armor
    pygame.draw.rect(s, (88, 128, 68), (cx - 30, by - 88, 60, 58), border_radius=10)
    pygame.draw.rect(s, (74, 62, 58), (cx - 30, by - 62, 60, 22), border_radius=4)
    # Shoulder pads
    pygame.draw.circle(s, (112, 108, 118), (cx - 30, by - 78), 14)
    pygame.draw.circle(s, (112, 108, 118), (cx + 30, by - 78), 14)
    # Head & tusks
    pygame.draw.circle(s, (96, 142, 74), (cx, by - 102), 19)
    pygame.draw.circle(s, (236, 72, 68), (cx - 7, by - 105), 3)
    pygame.draw.circle(s, (236, 72, 68), (cx + 7, by - 105), 3)
    pygame.draw.polygon(s, (244, 240, 220), [(cx - 11, by - 94), (cx - 13, by - 103), (cx - 6, by - 95)])
    pygame.draw.polygon(s, (244, 240, 220), [(cx + 11, by - 94), (cx + 13, by - 103), (cx + 6, by - 95)])
    # Battle Axe
    pygame.draw.line(s, (128, 86, 52), (cx - 32, by - 26), (cx - 48, by - 108), 6)
    pygame.draw.polygon(s, (196, 206, 220), [(cx - 48, by - 108), (cx - 72, by - 94), (cx - 64, by - 72), (cx - 44, by - 88)])


def draw_character_sprite(surface, character, cx, by, flash=False):
    cls_name = type(character).__name__
    char_name = character.name.lower()

    if not character.is_alive():
        return

    sprite = pygame.Surface((160, 150), pygame.SRCALPHA)
    scx, sby = 80, 138

    if cls_name == "Warrior":
        _draw_warrior(sprite, scx, sby)
    elif cls_name == "Mage":
        _draw_mage(sprite, scx, sby)
    elif cls_name == "Archer":
        _draw_archer(sprite, scx, sby)
    elif "orc" in char_name:
        _draw_orc(sprite, scx, sby)
    else:
        _draw_goblin(sprite, scx, sby)

    if flash:
        white_mask = pygame.mask.from_surface(sprite).to_surface(
            setcolor=(255, 255, 255, 210), unsetcolor=(0, 0, 0, 0)
        )
        sprite.blit(white_mask, (0, 0))

    surface.blit(sprite, (cx - scx, by - sby))


# ---------------------------------------------------------------------------
# Background Renderer
# ---------------------------------------------------------------------------
def build_background():
    bg = pygame.Surface((WIDTH, HEIGHT))
    horizon = 330

    # Sky gradient
    for y in range(horizon):
        t = y / horizon
        color = tuple(int(SKY_TOP[i] + (SKY_BOTTOM[i] - SKY_TOP[i]) * t) for i in range(3))
        pygame.draw.line(bg, color, (0, y), (WIDTH, y))

    # Stars
    rng = random.Random(42)
    for _ in range(55):
        sx = rng.randint(20, WIDTH - 20)
        sy = rng.randint(15, horizon - 75)
        r = rng.choice([1, 1, 2])
        pygame.draw.circle(bg, (235, 238, 255), (sx, sy), r)

    # Moon
    moon_center = (860, 110)
    pygame.draw.circle(bg, (84, 82, 128), moon_center, 66)
    pygame.draw.circle(bg, (242, 236, 206), moon_center, 40)

    # Distant mountains
    pygame.draw.polygon(
        bg,
        MOUNTAIN_FAR,
        [(0, horizon), (140, 210), (290, 275), (470, 185), (670, 268), (850, 198), (1020, 252), (WIDTH, 220), (WIDTH, horizon)],
    )
    pygame.draw.polygon(
        bg,
        MOUNTAIN_NEAR,
        [(0, horizon), (100, 265), (250, 295), (390, 240), (570, 300), (760, 252), (960, 292), (WIDTH, 262), (WIDTH, horizon)],
    )

    # Ground gradient
    ground_h = HEIGHT - horizon
    for y in range(ground_h):
        t = y / ground_h
        color = tuple(int(GROUND_TOP[i] + (GROUND_BOTTOM[i] - GROUND_TOP[i]) * t) for i in range(3))
        pygame.draw.line(bg, color, (0, horizon + y), (WIDTH, horizon + y))

    pygame.draw.line(bg, GROUND_LINE, (0, horizon), (WIDTH, horizon), 3)
    # Subtle stone perspective lines
    for lx in range(-120, WIDTH + 200, 120):
        pygame.draw.line(bg, (52, 62, 68), (lx + 60, horizon), (lx - 40, HEIGHT), 1)
    return bg


# ---------------------------------------------------------------------------
# Main Pygame Battle Loop
# ---------------------------------------------------------------------------
def _extract_popup(msg):
    """Turn a core battle message into a crisp floating number/word."""
    if not msg:
        return None
    m = re.search(r"for (\d+) damage", msg)
    if m:
        return f"-{m.group(1)}", HP_RED
    m = re.search(r"(\d+) damage", msg)
    if m:
        return f"-{m.group(1)}", HP_RED
    m = re.search(r"(?:restores|recovers|healed upto) (\d+)", msg)
    if m:
        if "MP" in msg:
            return f"+{m.group(1)} MP", MP_BLUE
        return f"+{m.group(1)}", HP_GREEN
    if "stunned" in msg.lower():
        return "STUNNED!", GOLD
    if "poison" in msg.lower():
        return "POISON!", EFFECT_COLORS["Poison"]
    if "shield" in msg.lower():
        return "SHIELD!", EFFECT_COLORS["Shield"]
    return None


def _layout_views(engine):
    # Classic wide JRPG formation (plenty of horizontal separation, zero overlap)
    hero_spots = [(395, 395), (255, 420), (115, 395)]
    enemy_spots = [(705, 412), (885, 388), (995, 422)]
    views = {}

    for i, hero in enumerate(engine.heroes):
        hx, hy = hero_spots[i % len(hero_spots)]
        views[id(hero)] = FighterView(hero, hx, hy, is_hero=True)
    for i, enemy in enumerate(engine.enemies):
        ex, ey = enemy_spots[i % len(enemy_spots)]
        views[id(enemy)] = FighterView(enemy, ex, ey, is_hero=False)
    return views


def _draw_fighter_hud(surface, view, is_active, is_target_candidate, is_hovered, small_font, tiny_font):
    char = view.character
    cx, by = view.home_x, view.home_y

    # Name & HP bar sit neatly below feet
    bar_w = 112
    bar_h = 10
    bx = cx - bar_w // 2
    name_y = by + 12

    if not char.is_alive():
        lbl = tiny_font.render(f"{char.name} (KO)", True, (130, 134, 150))
        surface.blit(lbl, lbl.get_rect(center=(cx, name_y + 4)))
        return

    name_color = GOLD if (is_active or is_hovered) else TEXT_LIGHT
    name_surf = small_font.render(char.name, True, name_color)
    surface.blit(name_surf, name_surf.get_rect(center=(cx, name_y)))

    # HP bar with delayed trail
    hp_y = name_y + 12
    pygame.draw.rect(surface, (18, 22, 30), (bx - 1, hp_y - 1, bar_w + 2, bar_h + 2), border_radius=4)
    trail_ratio = max(0.0, min(1.0, view.hp_display / char.max_hp)) if char.max_hp else 0
    hp_ratio = max(0.0, min(1.0, char.hp / char.max_hp)) if char.max_hp else 0
    if trail_ratio > hp_ratio:
        pygame.draw.rect(surface, TRAIL_WHITE, (bx, hp_y, int(bar_w * trail_ratio), bar_h), border_radius=3)

    hp_color = HP_GREEN if hp_ratio > 0.5 else (HP_YELLOW if hp_ratio > 0.25 else HP_RED)
    if hp_ratio > 0:
        pygame.draw.rect(surface, hp_color, (bx, hp_y, max(4, int(bar_w * hp_ratio)), bar_h), border_radius=3)

    hp_text = tiny_font.render(f"{char.hp}/{char.max_hp}", True, TEXT_LIGHT)
    surface.blit(hp_text, hp_text.get_rect(center=(cx, hp_y + bar_h + 9)))

    # MP bar for heroes
    pill_y = hp_y + bar_h + 20
    if view.is_hero and char.max_mp > 0:
        mp_y = hp_y + bar_h + 18
        mp_h = 6
        mp_ratio = max(0.0, min(1.0, char.mp / char.max_mp))
        pygame.draw.rect(surface, (18, 22, 30), (bx, mp_y, bar_w, mp_h), border_radius=3)
        if mp_ratio > 0:
            pygame.draw.rect(surface, MP_BLUE, (bx, mp_y, max(3, int(bar_w * mp_ratio)), mp_h), border_radius=3)
        pill_y = mp_y + mp_h + 6

    # Active status effect pills (centered under the bar)
    if char.effects:
        pills = []
        total_w = 0
        for eff in char.effects:
            txt = tiny_font.render(f"{eff.name} {eff.duration}", True, (16, 18, 26))
            pw = txt.get_width() + 12
            pills.append((eff, txt, pw))
            total_w += pw + 4
        px = cx - (total_w - 4) // 2
        for eff, txt, pw in pills:
            color = EFFECT_COLORS.get(eff.name, (180, 180, 210))
            rect = pygame.Rect(px, pill_y, pw, 17)
            pygame.draw.rect(surface, color, rect, border_radius=6)
            surface.blit(txt, txt.get_rect(center=rect.center))
            px += pw + 4

    # Subtle target indicator dot above selectable characters
    if is_target_candidate:
        return  # target ring is drawn beneath the fighter's feet so it never overlaps labels


def run_battle_pygame(engine, rebuild_engine=None):
    """Run the Turn-Based RPG BattleEngine inside a 2D Pygame window."""
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Turn-Based RPG Battle")
    clock = pygame.time.Clock()

    title_font = pygame.font.SysFont("segoeui,arial", 28, bold=True)
    btn_font = pygame.font.SysFont("segoeui,arial", 20, bold=True)
    msg_font = pygame.font.SysFont("segoeui,arial", 19)
    small_font = pygame.font.SysFont("segoeui,arial", 15, bold=True)
    tiny_font = pygame.font.SysFont("segoeui,arial", 12, bold=True)
    popup_font = pygame.font.SysFont("segoeui,arial", 24, bold=True)

    background = build_background()

    def init_state(cur_engine):
        return {
            "engine": cur_engine,
            "views": _layout_views(cur_engine),
            "popups": [],
            "turn_num": 1,
            "hero_queue": list(cur_engine.get_alive_heroes()),
            "enemy_queue": [],
            "active_hero": None,
            "phase": "ADVANCE",        # ADVANCE, HERO_MENU, CHOOSE_SKILL, CHOOSE_ITEM, CHOOSE_TARGET, ENEMY_WAIT, GAME_OVER
            "pending_action": None,    # ("attack", None) | ("skill", skill) | ("item", item)
            "target_pool": [],
            "message": "Battle Start!",
            "enemy_timer": 0.0,
            "time": 0.0,
            "buttons": [],
            "button_actions": {},
        }

    state = init_state(engine)

    def spawn_popup(char, text, color):
        view = state["views"].get(id(char))
        if view:
            state["popups"].append(FloatingText(text, view.home_x, view.home_y - 134, color))

    def process_start_turn(actor):
        eng = state["engine"]
        stunned, msgs = eng.start_turn(actor)
        if msgs:
            state["message"] = " | ".join(msgs)
            for m in msgs:
                pop = _extract_popup(m)
                if pop:
                    spawn_popup(actor, pop[0], pop[1])
                if "poison" in m.lower():
                    state["views"][id(actor)].trigger_hit()
        return stunned

    def advance_turn():
        eng = state["engine"]
        if eng.is_battle_over():
            state["active_hero"] = None
            state["phase"] = "GAME_OVER"
            winner = eng.get_winner()
            state["message"] = "Victory! The heroes win!" if winner == "heroes" else "Defeat! The enemies win!"
            return

        # Pop next living hero
        while state["hero_queue"]:
            hero = state["hero_queue"].pop(0)
            if not hero.is_alive():
                continue
            stunned = process_start_turn(hero)
            if not hero.is_alive() or stunned:
                state["active_hero"] = None
                state["enemy_timer"] = 0.75
                state["phase"] = "WAIT_AFTER_SKIP"
                return
            state["active_hero"] = hero
            state["phase"] = "HERO_MENU"
            state["pending_action"] = None
            state["target_pool"] = []
            return

        # Start enemy phase if queue empty and heroes finished
        if not state["enemy_queue"]:
            state["enemy_queue"] = list(eng.get_alive_enemies())
            state["active_hero"] = None
            state["enemy_timer"] = 0.55
            state["phase"] = "ENEMY_WAIT"
            return

    def build_panel_buttons():
        eng = state["engine"]
        phase = state["phase"]
        hero = state["active_hero"]
        buttons = []
        actions = {}

        panel_y = 548
        if phase == "HERO_MENU" and hero:
            b1 = Button((46, panel_y, 200, 62), "Attack", f"{hero.get_total_attack()} ATK")
            buttons.append(b1)
            actions[id(b1)] = ("menu_attack", None)

            b2 = Button(
                (266, panel_y, 200, 62),
                "Skills",
                f"{len(hero.skills)} available" if hero.skills else "None",
                enabled=bool(hero.skills),
            )
            buttons.append(b2)
            actions[id(b2)] = ("menu_skills", None)

            b3 = Button(
                (486, panel_y, 200, 62),
                "Items",
                f"{len(eng.inventory.items)} left",
                enabled=not eng.inventory.is_empty(),
            )
            buttons.append(b3)
            actions[id(b3)] = ("menu_items", None)

        elif phase == "CHOOSE_SKILL" and hero:
            x = 46
            for skill in hero.skills:
                can = skill.can_use(hero)
                b = Button((x, panel_y, 200, 62), skill.name, f"{skill.mp_cost} MP", enabled=can)
                buttons.append(b)
                actions[id(b)] = ("pick_skill", skill)
                x += 216
            back = Button((920, panel_y, 134, 62), "Back")
            buttons.append(back)
            actions[id(back)] = ("back", None)

        elif phase == "CHOOSE_ITEM":
            x = 46
            for item in eng.inventory.items[:4]:
                b = Button((x, panel_y, 198, 62), item.name, "Consumable")
                buttons.append(b)
                actions[id(b)] = ("pick_item", item)
                x += 212
            back = Button((920, panel_y, 134, 62), "Back")
            buttons.append(back)
            actions[id(back)] = ("back", None)

        elif phase == "CHOOSE_TARGET":
            x = 46
            for target in state["target_pool"]:
                b = Button((x, panel_y, 195, 62), target.name, f"HP {target.hp}/{target.max_hp}", accent=True)
                buttons.append(b)
                actions[id(b)] = ("pick_target", target)
                x += 210
            back = Button((920, panel_y, 134, 62), "Back")
            buttons.append(back)
            actions[id(back)] = ("back", None)

        elif phase == "GAME_OVER":
            if rebuild_engine:
                retry = Button((WIDTH // 2 - 205, 365, 190, 56), "Play Again", accent=True)
                buttons.append(retry)
                actions[id(retry)] = ("restart", None)
                quit_btn = Button((WIDTH // 2 + 15, 365, 190, 56), "Quit")
                buttons.append(quit_btn)
                actions[id(quit_btn)] = ("quit", None)
            else:
                quit_btn = Button((WIDTH // 2 - 95, 365, 190, 56), "Close")
                buttons.append(quit_btn)
                actions[id(quit_btn)] = ("quit", None)

        state["buttons"] = buttons
        state["button_actions"] = actions

    def execute_target(target):
        eng = state["engine"]
        hero = state["active_hero"]
        kind, payload = state["pending_action"]

        if kind == "attack":
            state["views"][id(hero)].trigger_lunge()
            msg = eng.perform_basic_attack(hero, target)
            state["views"][id(target)].trigger_hit()
        elif kind == "skill":
            state["views"][id(hero)].trigger_lunge()
            msg = eng.perform_skill(hero, payload, target)
            if not isinstance(payload, HealSkill):
                state["views"][id(target)].trigger_hit()
        else:  # item
            msg = eng.perform_item(payload, target)

        state["message"] = msg
        pop = _extract_popup(msg)
        if pop:
            spawn_popup(target, pop[0], pop[1])

        state["pending_action"] = None
        state["target_pool"] = []
        state["phase"] = "ADVANCE"

    def handle_action(action, data):
        nonlocal state
        eng = state["engine"]
        if action == "menu_attack":
            state["pending_action"] = ("attack", None)
            state["target_pool"] = eng.get_alive_enemies()
            state["phase"] = "CHOOSE_TARGET"
        elif action == "menu_skills":
            state["phase"] = "CHOOSE_SKILL"
        elif action == "menu_items":
            state["phase"] = "CHOOSE_ITEM"
        elif action == "pick_skill":
            state["pending_action"] = ("skill", data)
            state["target_pool"] = eng.get_alive_heroes() if isinstance(data, HealSkill) else eng.get_alive_enemies()
            state["phase"] = "CHOOSE_TARGET"
        elif action == "pick_item":
            state["pending_action"] = ("item", data)
            state["target_pool"] = eng.get_alive_heroes()
            state["phase"] = "CHOOSE_TARGET"
        elif action == "pick_target":
            execute_target(data)
        elif action == "back":
            state["pending_action"] = None
            state["target_pool"] = []
            state["phase"] = "HERO_MENU"
        elif action == "restart" and rebuild_engine:
            state = init_state(rebuild_engine())
        elif action == "quit":
            pygame.event.post(pygame.event.Event(pygame.QUIT))

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        state["time"] += dt
        mouse_pos = pygame.mouse.get_pos()

        # Update timers & animations
        for view in state["views"].values():
            view.update(dt)
        for p in state["popups"]:
            p.update(dt)
        state["popups"] = [p for p in state["popups"] if p.alive]

        # Advance state machine
        if state["phase"] == "ADVANCE":
            advance_turn()
        elif state["phase"] == "WAIT_AFTER_SKIP":
            state["enemy_timer"] -= dt
            if state["enemy_timer"] <= 0:
                state["phase"] = "ADVANCE"
        elif state["phase"] == "ENEMY_WAIT":
            state["enemy_timer"] -= dt
            if state["enemy_timer"] <= 0:
                eng = state["engine"]
                if eng.is_battle_over():
                    state["phase"] = "ADVANCE"
                elif state["enemy_queue"]:
                    enemy = state["enemy_queue"].pop(0)
                    if not enemy.is_alive():
                        continue
                    stunned = process_start_turn(enemy)
                    if enemy.is_alive() and not stunned:
                        prev_hp = {id(h): h.hp for h in eng.heroes}
                        state["views"][id(enemy)].trigger_lunge()
                        msg = eng.perform_enemy_turn(enemy)
                        if msg:
                            state["message"] = msg
                            pop = _extract_popup(msg)
                            hit_target = next((h for h in eng.heroes if h.hp < prev_hp[id(h)]), None)
                            if hit_target:
                                state["views"][id(hit_target)].trigger_hit()
                                if pop:
                                    spawn_popup(hit_target, pop[0], pop[1])
                            elif pop:
                                spawn_popup(enemy, pop[0], pop[1])
                    state["enemy_timer"] = 0.8
                else:
                    # Next round!
                    state["turn_num"] += 1
                    state["hero_queue"] = list(eng.get_alive_heroes())
                    state["phase"] = "ADVANCE"

        build_panel_buttons()

        # Events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                if state["phase"] in ("CHOOSE_SKILL", "CHOOSE_ITEM", "CHOOSE_TARGET"):
                    handle_action("back", None)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                clicked = False
                for btn in state["buttons"]:
                    if btn.is_hovered(event.pos):
                        act, data = state["button_actions"][id(btn)]
                        handle_action(act, data)
                        clicked = True
                        break
                # Allow clicking directly on a fighter sprite during target selection!
                if not clicked and state["phase"] == "CHOOSE_TARGET":
                    for target in state["target_pool"]:
                        if state["views"][id(target)].hitbox.collidepoint(event.pos):
                            execute_target(target)
                            break

        # -------------------------------------------------------------------
        # Render
        # -------------------------------------------------------------------
        screen.blit(background, (0, 0))

        # Top battle banner
        banner_rect = pygame.Rect(24, 18, WIDTH - 48, 52)
        pygame.draw.rect(screen, PANEL_BG, banner_rect, border_radius=12)
        pygame.draw.rect(screen, PANEL_BORDER, banner_rect, width=2, border_radius=12)
        turn_surf = small_font.render(f"TURN {state['turn_num']}", True, GOLD)
        screen.blit(turn_surf, (banner_rect.x + 20, banner_rect.centery - turn_surf.get_height() // 2))
        msg_surf = msg_font.render(state["message"], True, TEXT_LIGHT)
        screen.blit(msg_surf, msg_surf.get_rect(center=(banner_rect.centerx + 30, banner_rect.centery)))

        # Draw fighters sorted back-to-front by Y position
        ordered = sorted(state["views"].values(), key=lambda v: v.home_y)
        for view in ordered:
            char = view.character
            is_active = char is state["active_hero"]
            is_cand = state["phase"] == "CHOOSE_TARGET" and char in state["target_pool"]
            is_hov = is_cand and view.hitbox.collidepoint(mouse_pos)

            # Ground shadow
            if char.is_alive():
                shadow_w = 88 if "orc" in char.name.lower() else 66
                pygame.draw.ellipse(
                    screen,
                    (18, 22, 26),
                    (view.home_x - shadow_w // 2, view.home_y - 8, shadow_w, 16),
                )

            if is_active and char.is_alive():
                pulse = 4 * math.sin(state["time"] * 6)
                pygame.draw.ellipse(
                    screen,
                    GOLD,
                    (view.home_x - 48 - pulse / 2, view.home_y - 14, 96 + pulse, 24),
                    3,
                )
            elif is_cand and char.is_alive():
                ring_color = GOLD if is_hov else ((112, 232, 152) if view.is_hero else (238, 128, 118))
                pygame.draw.ellipse(
                    screen,
                    ring_color,
                    (view.home_x - 46, view.home_y - 12, 92, 22),
                    3,
                )

            dx, dy = view.draw_pos(state["time"])
            draw_character_sprite(screen, char, dx, dy, flash=view.flash_timer > 0)
            _draw_fighter_hud(screen, view, is_active, is_cand, is_hov, small_font, tiny_font)

        # Floating damage / heal pop-ups
        for p in state["popups"]:
            p.draw(screen, popup_font)

        # Bottom action panel
        panel_rect = pygame.Rect(24, 514, WIDTH - 48, 146)
        pygame.draw.rect(screen, PANEL_BG, panel_rect, border_radius=14)
        pygame.draw.rect(screen, PANEL_BORDER, panel_rect, width=2, border_radius=14)

        if state["phase"] == "HERO_MENU" and state["active_hero"]:
            hdr = small_font.render(f"{state['active_hero'].name}'s Turn — Choose an action", True, GOLD)
            screen.blit(hdr, (48, 524))
        elif state["phase"] == "CHOOSE_SKILL" and state["active_hero"]:
            hdr = small_font.render(f"{state['active_hero'].name} — Choose a Skill (MP: {state['active_hero'].mp}/{state['active_hero'].max_mp})", True, GOLD)
            screen.blit(hdr, (48, 524))
        elif state["phase"] == "CHOOSE_ITEM":
            hdr = small_font.render("Choose an Item from Inventory", True, GOLD)
            screen.blit(hdr, (48, 524))
        elif state["phase"] == "CHOOSE_TARGET":
            hdr = small_font.render("Click a glowing fighter on the battlefield or pick below:", True, GOLD)
            screen.blit(hdr, (48, 524))
        elif state["phase"] in ("ENEMY_WAIT", "WAIT_AFTER_SKIP"):
            hdr = msg_font.render("Enemies are acting...", True, TEXT_MUTED)
            screen.blit(hdr, hdr.get_rect(center=(WIDTH // 2, 586)))

        if state["phase"] != "GAME_OVER":
            for btn in state["buttons"]:
                btn.draw(screen, btn_font, small_font, mouse_pos)
        else:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((10, 12, 22, 165))
            screen.blit(overlay, (0, 0))
            winner = state["engine"].get_winner()
            title_text = "VICTORY!" if winner == "heroes" else "DEFEAT!"
            title_color = GOLD if winner == "heroes" else HP_RED
            t_surf = title_font.render(title_text, True, title_color)
            sub_surf = msg_font.render(state["message"], True, TEXT_LIGHT)
            screen.blit(t_surf, t_surf.get_rect(center=(WIDTH // 2, 285)))
            screen.blit(sub_surf, sub_surf.get_rect(center=(WIDTH // 2, 330)))
            for btn in state["buttons"]:
                btn.draw(screen, btn_font, small_font, mouse_pos)

        pygame.display.flip()

    pygame.quit()
