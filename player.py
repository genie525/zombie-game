# player.py : 플레이어(좀비)
import config
from constants import *
from walls import touching_wall


def pressed(btns, name):
    """버튼이 눌려 있으면 True.
    풀업 방식이라 버튼을 누르면 value가 False가 된다. (안 누르면 True)"""
    if btns[name].value == False:
        return True
    else:
        return False


class Player:
    def __init__(self):
        # 처음 한 번만 정하는 값들
        self.facing = "RIGHT" 
        self.walk_tick = 0.0
        self.walk_idx = 0
        self.attack_timer = 0.0
        self.attack_cooldown = 0.0 
        self.rest_timer = 0.0
        self.reset()

    def reset(self):
        """게임을 처음부터 다시 시작할 때 되돌리는 값들."""
        self.hp = START_HP
        self.max_hp = START_HP
        self.exp = 0
        self.next_exp = NEXT_EXP
        self.stage = 0              # 0 = 1단계, 1 = 2단계, 2 = 3단계
        # 맵 한가운데에서 시작 (x, y는 그림의 "왼쪽 위" 좌표)
        self.x = MAP_WIDTH // 2 - SPRITE_SIZE // 2
        self.y = MAP_HEIGHT // 2 - SPRITE_SIZE // 2
        self.is_resting = False

    def get_center(self):
        """좀비 그림의 "가운데" 좌표를 (x, y)로 돌려준다.
        x, y는 왼쪽 위 모서리라서, 그림 크기의 절반을 더하면 가운데가 된다."""
        cx = self.x + SPRITE_SIZE // 2
        cy = self.y + SPRITE_SIZE // 2
        return cx, cy

    # ---------------- 타이머 줄이기 (매 프레임) ----------------
    def tick_timers(self, dt):
        """dt = 지난 프레임부터 흐른 시간(초). 남은 시간들을 그만큼 줄인다."""
        if self.attack_timer > 0:
            self.attack_timer = self.attack_timer - dt
        if self.attack_cooldown > 0:
            self.attack_cooldown = self.attack_cooldown - dt

    # ---------------- 휴식 (6번 버튼) ----------------
    def try_start_rest(self, btns):
        """6번을 눌렀고, 조건이 맞으면 휴식을 시작한다."""
        if not pressed(btns, "BTN6"):
            return 
        if self.is_resting:
            return 
        if self.attack_timer > 0:
            return 
        if self.hp >= self.max_hp:
            return 
        self.is_resting = True
        self.rest_timer = REST_DURATION

    def update_rest(self, dt):
        """휴식 시간을 줄이고, 다 끝나면 HP를 회복한다."""
        self.rest_timer = self.rest_timer - dt
        if self.rest_timer <= 0:
            self.is_resting = False
            self.hp = self.hp + REST_HEAL
            if self.hp > self.max_hp:   # 최대 HP를 넘지 않게
                self.hp = self.max_hp

    # ---------------- 이동 (조이스틱) ----------------
    def update_movement(self, dt, btns, walls):
        """조이스틱으로 이동. walls = 미스터리 단계의 벽 목록 (없으면 []).
        가로와 세로를 따로 움직이고, 벽에 들어가면 그 방향만 원래 자리로 되돌린다.
        (그래서 벽에 비스듬히 부딪혀도 벽을 따라 미끄러지듯 움직일 수 있다)"""
        moving = False   # 이번 프레임에 움직였는지

        # ----- 가로 이동 -----
        old_x = self.x
        if pressed(btns, "LEFT"):
            self.x = self.x - ZOMBIE_SPEED
            self.facing = "LEFT"
            moving = True
        if pressed(btns, "RIGHT"):
            self.x = self.x + ZOMBIE_SPEED
            self.facing = "RIGHT"
            moving = True
        # 맵 밖으로 못 나가게
        if self.x < 8:
            self.x = 8
        if self.x > MAP_WIDTH - SPRITE_SIZE - 8:
            self.x = MAP_WIDTH - SPRITE_SIZE - 8
        # 벽에 들어갔으면 되돌리기
        if touching_wall(self.x, self.y, SPRITE_SIZE, SPRITE_SIZE, walls):
            self.x = old_x

        # ----- 세로 이동 -----
        old_y = self.y
        if pressed(btns, "UP"):
            self.y = self.y - ZOMBIE_SPEED 
            moving = True
        if pressed(btns, "DOWN"):
            self.y = self.y + ZOMBIE_SPEED
            moving = True
        if self.y < config.UI_HEIGHT + 4:
            self.y = config.UI_HEIGHT + 4
        if self.y > MAP_HEIGHT - SPRITE_SIZE - 8:
            self.y = MAP_HEIGHT - SPRITE_SIZE - 8
        if touching_wall(self.x, self.y, SPRITE_SIZE, SPRITE_SIZE, walls):
            self.y = old_y

        # 걷기 애니메이션: 움직이는 동안 0.1초마다 그림 번호 0→1→2→3→0...
        if moving:
            self.walk_tick = self.walk_tick + dt
            if self.walk_tick >= 0.1:
                self.walk_tick = 0.0
                self.walk_idx = self.walk_idx + 1
                if self.walk_idx >= 4:
                    self.walk_idx = 0
        else:
            self.walk_idx = 0    # 멈추면 첫 그림

    def move_to_center(self):
        """맵 한가운데로 옮긴다 (미스터리 단계가 시작될 때)."""
        self.x = MAP_WIDTH // 2 - SPRITE_SIZE // 2
        self.y = MAP_HEIGHT // 2 - SPRITE_SIZE // 2

    # ---------------- 공격 (5번 버튼) ----------------
    def wants_attack(self, btns):
        """5번을 눌렀고, 쿨타임이 끝났으면 True."""
        if pressed(btns, "BTN5") and self.attack_cooldown <= 0:
            return True
        return False

    def start_attack(self):
        self.attack_timer = ATTACK_DURATION      # 공격 모션 시작
        self.attack_cooldown = ATTACK_COOLDOWN   # 쿨타임 시작

    def in_attack_range(self, tx, ty):
        """(tx, ty) 위치가 공격 범위 안이면 True.
        abs()는 절댓값: 왼쪽/오른쪽, 위/아래 상관없이 "거리"만 비교하려고 쓴다."""
        zx, zy = self.get_center()
        if abs(tx - zx) < ATTACK_RANGE_X and abs(ty - zy) < ATTACK_RANGE_Y:
            return True
        return False

    # ---------------- 성장(진화) ----------------
    def gain_exp(self, amount):
        """경험치를 얻는다. (진화할지는 game.py에서 정한다)"""
        self.exp = self.exp + amount

    def stage_done(self):
        """지금 단계에 필요한 경험치를 다 모았으면 True."""
        if self.exp >= self.next_exp:
            return True
        return False

    def evolve(self):
        """다음 단계로 진화한다."""
        self.stage = self.stage + 1
        self.exp = 0
        self.max_hp = self.max_hp + HP_PER_STAGE
        self.hp = self.max_hp            # 진화하면 HP 가득

    # ---------------- 맞기 ----------------
    def touches(self, tx, ty):
        """(tx, ty)에 있는 인간과 몸이 부딪혔으면 True."""
        zx, zy = self.get_center()
        if abs(tx - zx) < HIT_RANGE_X and abs(ty - zy) < HIT_RANGE_Y:
            return True
        return False

    def take_hit(self, damage=None):
        """데미지를 받는다. 죽었으면(HP 0) True를 돌려준다.
        damage를 안 넣고 부르면 → 몸으로 부딪힌 데미지
        damage를 넣고 부르면 → 그 값 그대로 (불꽃 데미지는 game.py에서 정해서 넣어 줌)"""
        if damage == None:
            # 몸통 충돌
            if self.is_resting:
                damage = HIT_DAMAGE_RESTING
            else:
                damage = HIT_DAMAGE

        self.hp = self.hp - damage
        if self.hp < 0:
            self.hp = 0
        self.is_resting = False      # 맞으면 휴식이 끊김

        if self.hp <= 0:
            return True
        return False