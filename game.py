# game.py : 게임 전체를 관리하는 "심판"
import random

from constants import *
from enemy import Human, Bullet
from player import Player, pressed


class Game:
    def __init__(self):
        self.player = Player()
        self.stage_notice_text = "" 
        self.stage_notice_sub = ""
        self.human_tick = 0.0
        self.human_idx = 0

        self.center_was_pressed = False
        self.btn5_was_pressed = False

        self.reset()

    def reset(self):
        """게임을 처음 상태로 되돌린다 (시작할 때, 재시작할 때)."""
        self.player.reset()
        self.stage_notice_timer = 0.0

        # 미스터리 단계
        self.walls = [] 
        self.in_mystery = False 
        self.mystery_used = False 

        # 1단계 인간 수만큼 인간을 만든다
        self.humans = []
        for i in range(NUM_HUMANS_BY_STAGE[0]):
            self.humans.append(Human(self.walls))

        self.bullets = [] 
        self.game_over = False
        self.paused = False 
        self.cleared = False 
        self.kills = 0 

    # dt = 지난 프레임부터 흐른 시간(초), btns = 버튼들
    def update(self, dt, btns):
        # ----- 1. 버튼을 "방금" 눌렀는지 확인 -----
        center_now = pressed(btns, "CENTER")
        btn5_now = pressed(btns, "BTN5")

        center_clicked = False
        if center_now and not self.center_was_pressed:
            center_clicked = True

        btn5_clicked = False
        if btn5_now and not self.btn5_was_pressed:
            btn5_clicked = True

        # 다음 프레임을 위해 지금 상태를 기억해 둔다
        self.center_was_pressed = center_now
        self.btn5_was_pressed = btn5_now

        # ----- 2. 일시정지 중이면: 버튼만 확인하고 끝 -----
        if self.paused:
            if center_clicked:
                self.paused = False
            elif btn5_clicked:
                self.reset()  
            return 

        # ----- 3. 게임 오버 또는 엔딩이면: 버튼만 확인하고 끝 -----
        if self.game_over or self.cleared:
            if center_clicked:
                self.reset()
            return

        # ----- 4. 게임 중에 CENTER를 누르면 일시정지 -----
        if center_clicked:
            self.paused = True
            return

        # ----- 5. 여기부터 실제 게임 진행 -----
        p = self.player
        p.tick_timers(dt)

        if self.stage_notice_timer > 0:
            self.stage_notice_timer = self.stage_notice_timer - dt

        # 좀비: 쉬는 중이면 회복만, 아니면 이동 + 공격
        p.try_start_rest(btns)
        if p.is_resting:
            p.update_rest(dt)
        else:
            p.update_movement(dt, btns, self.walls)
            if p.wants_attack(btns):
                self.attack()

        self.update_humans(dt)
        self.update_bullets()

    # 좀비의 공격: 범위 안의 인간을 모두 처치
    def attack(self):
        p = self.player
        p.start_attack()

        for i in range(len(self.humans)):
            h = self.humans[i]
            if p.in_attack_range(h.x, h.y):
                # 처치한 인간 자리에 새 인간을 만든다 (다른 위치에 다시 생김)
                self.humans[i] = Human(self.walls)
                self.kills = self.kills + 1

                # 경험치 얻기 (단계마다 얻는 양이 다름)
                p.gain_exp(EXP_PER_KILL_BY_STAGE[p.stage])

        # 경험치를 다 모았으면 → 다음은 뭘 할지 정한다
        if p.stage_done():
            self.finish_stage()

    # 한 단계를 끝냈을 때: 미스터리 단계 / 진화 / 엔딩 중 하나
    def finish_stage(self):
        p = self.player
        last_stage = len(STAGE_NAMES) - 1      # 마지막 단계 번호 (= 2, 3단계)

        # 1) 미스터리 단계가 끝난 거라면: 벽 없애고 보너스 HP
        hp_gain = HP_PER_STAGE
        if self.in_mystery:
            self.in_mystery = False
            self.walls = []
            p.max_hp = p.max_hp + MYSTERY_HP_BONUS
            hp_gain = hp_gain + MYSTERY_HP_BONUS
        # 2) 2단계나 3단계를 끝냈고, 이번 판에 아직 안 나왔으면: 50% 확률로 미스터리 단계
        elif p.stage >= 1 and not self.mystery_used:
            # 2단계 직후: 50% 확률 / 3단계 직후: 아직 안 나왔으면 무조건
            if p.stage == last_stage or random.random() < MYSTERY_CHANCE:
                self.start_mystery()
                return 

        # 3) 마지막 단계였으면 엔딩, 아니면 진화
        if p.stage == last_stage:
            self.cleared = True
        else:
            p.evolve()
            self.on_evolve(hp_gain)

    def start_mystery(self):
        """미스터리 단계 시작: 방금 끝낸 단계를 벽이 있는 맵에서 한 번 더 한다."""
        p = self.player
        self.in_mystery = True
        self.mystery_used = True
        p.exp = 0 

        # 벽 배치 3가지 중 하나를 랜덤으로 고른다
        self.walls = random.choice(WALL_LAYOUTS)

        p.move_to_center()

        count = len(self.humans)
        self.humans = []
        for i in range(count):
            self.humans.append(Human(self.walls))
        self.bullets = []

        self.stage_notice_text = "MYSTERY STAGE!"
        self.stage_notice_sub = "Watch out for walls!"
        self.stage_notice_timer = STAGE_NOTICE_DURATION

    def on_evolve(self, hp_gain):
        """진화했을 때: 알림을 띄우고, 인간 수를 새 단계에 맞춘다.
        hp_gain = 이번에 늘어난 최대 HP (미스터리 단계를 깼으면 보너스 포함)"""
        stage_number = self.player.stage + 1     # 화면에 보여 줄 단계 번호 (1부터)
        self.stage_notice_text = "STAGE " + str(stage_number) + " START!"
        self.stage_notice_sub = "MAX HP +" + str(hp_gain) + "!"
        self.stage_notice_timer = STAGE_NOTICE_DURATION

        target = NUM_HUMANS_BY_STAGE[self.player.stage]
        # 너무 많으면 맨 뒤 인간부터 하나씩 지운다
        while len(self.humans) > target:
            self.humans.pop()
        # 너무 적으면 새로 만들어 넣는다
        while len(self.humans) < target:
            self.humans.append(Human(self.walls))

    # 인간들: 이동, 원거리 공격, 좀비와 부딪힘
    def update_humans(self, dt):
        # 인간 걷기 그림
        self.human_tick = self.human_tick + dt
        if self.human_tick >= 0.08:
            self.human_tick = 0.0
            self.human_idx = self.human_idx + 1

        p = self.player
        zombie_x, zombie_y = p.get_center()

        # 지금 단계에서 인간이 불꽃을 쏠 수 있는지
        can_shoot = False
        if p.stage >= SHOOT_START_STAGE:
            can_shoot = True

        for i in range(len(self.humans)):
            h = self.humans[i]

            if h.warn > 0:
                # [쏠 준비 중] 제자리에 멈춰서 신호를 보내다가, 시간이 다 되면 발사
                h.warn = h.warn - dt
                if h.warn <= 0:
                    self.shoot(h)
            else:
                h.move(self.walls)

                if can_shoot:
                    # 좀비와 가까운지 (충돌 판정과 같은 방법: 가로/세로 거리 비교)
                    near = abs(h.x - zombie_x) < SHOOT_RANGE_X and abs(h.y - zombie_y) < SHOOT_RANGE_Y
                    if near:
                        h.cooldown = h.cooldown - dt
                        if h.cooldown <= 0:
                            h.start_warning(p.stage)
                    else:
                        if h.cooldown > SHOOT_FIRST_DELAY:
                            h.cooldown = SHOOT_FIRST_DELAY

            # 좀비와 몸이 부딪혔는지
            if p.touches(h.x, h.y):
                self.humans[i] = Human(self.walls) 
                dead = p.take_hit()
                if dead:
                    self.game_over = True

    def shoot(self, h):
        """인간 h가 정해 둔 방향들로 불꽃을 한 발씩 쏜다.
        (2단계: 좌우 또는 상하 2발, 3단계: 상하좌우 4발)"""
        for direction in h.directions:
            dx = direction[0]
            dy = direction[1]
            self.bullets.append(Bullet(h.x, h.y, dx, dy))

        h.cooldown = SHOOT_COOLDOWN

    # 불꽃들: 이동, 좀비에 맞았는지
    def update_bullets(self):
        p = self.player
        zombie_x, zombie_y = p.get_center()

        # 계속 날아갈 불꽃만 새 리스트에 모은다.
        remaining = []

        for b in self.bullets:
            b.move()

            if b.is_out():
                continue

            # 좀비에 맞으면: 데미지 주고 버림
            if abs(b.x - zombie_x) < BULLET_HIT_RANGE and abs(b.y - zombie_y) < BULLET_HIT_RANGE:
                if p.is_resting:
                    damage = BULLET_DAMAGE_RESTING           # 휴식 중: 20
                else:
                    damage = BULLET_DAMAGE_BY_STAGE[p.stage]  # 2단계 15, 3단계 25
                dead = p.take_hit(damage)
                if dead:
                    self.game_over = True
                continue

            # 아직 날아가는 중 → 남긴다
            remaining.append(b)

        self.bullets = remaining