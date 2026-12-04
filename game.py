# 게임 전체 흐름: 플레이어와 적을 연결 (사냥/피격 판정, 인간의 원거리 공격, 스테이지 알림, 일시정지, 게임 오버/재시작)
import config
from constants import *
from enemy import (spawn_human, move_human, random_cooldown, first_delay, aim_direction,
                   make_bullet, move_bullet, bullet_out, WARN, AIM, COOLDOWN)
from player import Player, pressed
from renderer import get_camera


class Game:
    def __init__(self):
        self.player = Player()
        self.stage_notice_text = ""
        self.human_tick = 0.0
        self.human_idx = 0
        # 지난 프레임에 버튼이 눌려 있었는지 (방금 눌렀는지 판단용)
        self.center_was_pressed = False
        self.btn5_was_pressed = False
        self.reset()

    def reset(self):
        self.player.reset()
        self.stage_notice_timer = 0.0
        self.humans = [spawn_human() for _ in range(NUM_HUMANS_BY_STAGE[0])]
        self.bullets = []
        self.game_over = False
        self.paused = False         # 일시정지 중이면 True

    # ---------------- 메인 업데이트 ----------------
    def update(self, dt, btns):
        # ----- 버튼을 "방금" 눌렀는지 확인 -----
        # 지금 눌려 있고, 지난 프레임에는 안 눌려 있었으면 → 방금 누른 것
        center_now = pressed(btns, "CENTER")
        btn5_now = pressed(btns, "BTN5")
        center_clicked = center_now and not self.center_was_pressed
        btn5_clicked = btn5_now and not self.btn5_was_pressed
        self.center_was_pressed = center_now
        self.btn5_was_pressed = btn5_now

        # ----- 일시정지 중: CENTER = 계속, 5번 = 처음부터 다시 -----
        if self.paused:
            if center_clicked:
                self.paused = False
            elif btn5_clicked:
                self.reset()
            return  # 멈춰 있으니 아래 게임 진행은 건너뜀

        # ----- 게임 중에 CENTER → 일시정지 -----
        if not self.game_over and center_clicked:
            self.paused = True
            return

        p = self.player
        p.tick_timers(dt)
        if self.stage_notice_timer > 0:
            self.stage_notice_timer -= dt

        if self.game_over:
            if btn5_clicked or center_clicked:
                self.reset()
            return

        p.try_start_rest(btns)
        if p.is_resting:
            p.update_rest(dt)
        else:
            p.update_movement(dt, btns)
            if p.wants_attack(btns):
                self._attack()

        self._update_humans(dt)
        self._update_bullets()

    # ---------------- 사냥: 범위 안의 인간 모두 ----------------
    def _attack(self):
        p = self.player
        p.start_attack()
        for i, h in enumerate(self.humans):
            if p.in_attack_range(h[0], h[1]):
                self.humans[i] = spawn_human()
                if p.gain_exp(EXP_PER_KILL_BY_STAGE[p.stage]):
                    self.stage_notice_timer = STAGE_NOTICE_DURATION
                    self.stage_notice_text = f"STAGE {p.stage + 1} START!"
        self._fit_human_count()

    def _fit_human_count(self):
        """현재 단계의 인간 수에 맞게 늘리거나 줄인다.
        줄일 때는 화면 밖에 있는 인간부터 없앤다 (보이던 적이 갑자기 사라지지 않게)."""
        target = NUM_HUMANS_BY_STAGE[self.player.stage]
        if len(self.humans) > target:
            cam_x, cam_y = get_camera(self.player)
            off = [h for h in self.humans if not self._on_screen(h, cam_x, cam_y)]
            on = [h for h in self.humans if self._on_screen(h, cam_x, cam_y)]
            self.humans = (on + off)[:target] if len(on) <= target else on[:target]
        while len(self.humans) < target:
            self.humans.append(spawn_human())

    # ---------------- 인간 이동 + 원거리 공격 + 부딪힘 ----------------
    def _update_humans(self, dt):
        self.human_tick += dt
        if self.human_tick >= 0.08:
            self.human_tick = 0.0
            self.human_idx += 1  # 스테이지마다 프레임 수가 달라서 renderer에서 % 처리

        p = self.player
        can_shoot = p.stage >= SHOOT_START_STAGE
        cam_x, cam_y = get_camera(p)
        zx, zy = p.center

        for i, h in enumerate(self.humans):
            if h[WARN] > 0:
                # 신호 중: 제자리에 멈춰 있다가 시간이 다 되면 발사
                h[WARN] -= dt
                if h[WARN] <= 0:
                    self.bullets.append(make_bullet(h, h[AIM]))
                    if p.stage >= SHOOT_DOUBLE_STAGE:
                        # 3단계: 반대쪽으로도 동시에 발사 (좌우 또는 상하)
                        dx, dy = h[AIM]
                        self.bullets.append(make_bullet(h, (-dx, -dy)))
                    h[AIM] = None
                    h[COOLDOWN] = random_cooldown()
            else:
                move_human(h)
                if can_shoot:
                    if self._on_screen(h, cam_x, cam_y):
                        # 화면 안에 보이는 인간만 공격 준비
                        h[COOLDOWN] -= dt
                        if h[COOLDOWN] <= 0:
                            h[WARN] = SHOOT_WARN_TIME
                            h[AIM] = aim_direction(h, zx, zy)  # 방향은 신호 시작할 때 고정
                    elif h[COOLDOWN] > SHOOT_FIRST_DELAY:
                        # 화면 밖: 들어오자마자 쏘도록 대기 시간을 짧게 줄여 둠
                        h[COOLDOWN] = first_delay()

            if not self.game_over and p.touches(h[0], h[1]):
                self.humans[i] = spawn_human()
                if p.take_hit():
                    self.game_over = True

    @staticmethod
    def _on_screen(h, cam_x, cam_y):
        return (cam_x <= h[0] <= cam_x + config.WIDTH
                and cam_y + UI_BAR_H <= h[1] <= cam_y + VIEW_H)

    # ---------------- 총알 이동 + 명중 ----------------
    def _update_bullets(self):
        p = self.player
        zx, zy = p.center
        alive = []
        for b in self.bullets:
            move_bullet(b)
            if bullet_out(b):
                continue
            if (not self.game_over
                    and abs(b[0] - zx) < BULLET_HIT_RANGE
                    and abs(b[1] - zy) < BULLET_HIT_RANGE):
                if p.take_hit(BULLET_DAMAGE):
                    self.game_over = True
                continue  # 맞은 총알은 사라짐
            alive.append(b)
        self.bullets = alive