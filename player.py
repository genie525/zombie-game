# 플레이어(좀비): 상태, 이동, 휴식, 공격 시작, 경험치/진화, 피격
import config
from constants import *


def pressed(btns, name):
    # 버튼은 눌렸을 때 value가 False
    return not btns[name].value


class Player:
    def __init__(self):
        self.facing = "RIGHT"
        self.walk_tick = 0.0
        self.walk_idx = 0
        self.attack_timer = 0.0
        self.attack_cooldown = 0.0
        self.rest_timer = 0.0
        self.reset()

    def reset(self):
        """재시작할 때 초기화되는 값들."""
        self.hp = START_HP
        self.max_hp = START_HP
        self.exp = 0
        self.next_exp = NEXT_EXP
        self.stage = 0
        self.x = MAP_WIDTH // 2 - SPRITE_SIZE // 2
        self.y = MAP_HEIGHT // 2 - SPRITE_SIZE // 2
        self.is_resting = False

    @property
    def center(self):
        return (self.x + SPRITE_SIZE // 2, self.y + SPRITE_SIZE // 2)

    # ---------------- 타이머 ----------------
    def tick_timers(self, dt):
        if self.attack_timer > 0:
            self.attack_timer -= dt
        if self.attack_cooldown > 0:
            self.attack_cooldown -= dt

    # ---------------- 휴식 (6번 버튼) ----------------
    def try_start_rest(self, btns):
        if (pressed(btns, "BTN6") and not self.is_resting
                and self.attack_timer <= 0 and self.hp < self.max_hp):
            self.is_resting = True
            self.rest_timer = REST_DURATION

    def update_rest(self, dt):
        self.rest_timer -= dt
        if self.rest_timer <= 0:
            self.is_resting = False
            self.hp = min(self.max_hp, self.hp + REST_HEAL)

    # ---------------- 이동 (조이스틱) ----------------
    def update_movement(self, dt, btns):
        moving = False
        if pressed(btns, "LEFT"):
            self.x -= ZOMBIE_SPEED
            self.facing = "LEFT"
            moving = True
        if pressed(btns, "RIGHT"):
            self.x += ZOMBIE_SPEED
            self.facing = "RIGHT"
            moving = True
        if pressed(btns, "UP"):
            self.y -= ZOMBIE_SPEED
            moving = True
        if pressed(btns, "DOWN"):
            self.y += ZOMBIE_SPEED
            moving = True

        self.x = max(8, min(MAP_WIDTH - SPRITE_SIZE - 8, self.x))
        self.y = max(config.UI_HEIGHT + 4, min(MAP_HEIGHT - SPRITE_SIZE - 8, self.y))

        if moving:
            self.walk_tick += dt
            if self.walk_tick >= 0.1:
                self.walk_tick = 0.0
                self.walk_idx = (self.walk_idx + 1) % 4
        else:
            self.walk_idx = 0

    # ---------------- 공격 (5번 버튼) ----------------
    def wants_attack(self, btns):
        return pressed(btns, "BTN5") and self.attack_cooldown <= 0

    def start_attack(self):
        self.attack_timer = ATTACK_DURATION
        self.attack_cooldown = ATTACK_COOLDOWN

    def in_attack_range(self, tx, ty):
        zx, zy = self.center
        return abs(tx - zx) < ATTACK_RANGE_X and abs(ty - zy) < ATTACK_RANGE_Y

    # ---------------- 성장 ----------------
    def gain_exp(self, amount):
        """경험치를 얻고, 진화했으면 True 반환."""
        self.exp += amount
        if self.exp >= self.next_exp and self.stage < len(STAGE_NAMES) - 1:
            self.stage += 1
            self.exp = 0
            self.max_hp += HP_PER_STAGE
            self.hp = self.max_hp
            return True
        return False

    # ---------------- 피격 ----------------
    def touches(self, tx, ty):
        zx, zy = self.center
        return abs(tx - zx) < HIT_RANGE_X and abs(ty - zy) < HIT_RANGE_Y

    def take_hit(self, damage=None):
        """맞았을 때. damage를 안 주면 몸통 충돌 데미지. 죽었으면 True 반환.
        휴식 중에 맞으면 데미지 2배."""
        if damage is None:
            damage = HIT_DAMAGE_RESTING if self.is_resting else HIT_DAMAGE
        elif self.is_resting:
            damage *= 2
        self.hp = max(0, self.hp - damage)
        self.is_resting = False
        return self.hp <= 0