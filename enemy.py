# enemy.py : 적(인간)과 인간이 쏘는 불꽃(총알)
import random

import config
from constants import *
from walls import touching_wall


class Human:
    """인간 한 명. Human(walls) 라고 쓰면 맵 아무 데나 새 인간이 하나 생긴다.
    walls = 벽 목록 (벽이 없으면 빈 리스트 []). 벽 안에는 생기지 않는다."""

    def __init__(self, walls):
        while True:
            self.x = random.randint(40, MAP_WIDTH - 40)
            self.y = random.randint(config.UI_HEIGHT + 30, MAP_HEIGHT - 40)
            if not self.touching(walls):
                break

        self.vx = random.choice([-2.2, -1.5, 1.5, 2.2])
        self.vy = random.uniform(-1.0, 1.0)

        # 원거리 공격용 값 (2단계부터 사용)
        self.cooldown = SHOOT_FIRST_DELAY
        self.warn = 0.0 
        self.directions = [] 

    def touching(self, walls):
        """이 인간이 벽에 닿아 있으면 True. (가운데에서 HUMAN_BOX 크기의 사각형으로 확인)"""
        half = HUMAN_BOX // 2
        return touching_wall(self.x - half, self.y - half, HUMAN_BOX, HUMAN_BOX, walls)

    def move(self, walls):
        """한 칸 이동. 맵 가장자리나 미스터리 단계의 벽에 닿으면 반대로 튕긴다.
        가로와 세로를 따로 움직여서, 부딪힌 방향만 튕기게 한다."""
        # 가로로 이동
        self.x = self.x + self.vx
        if self.touching(walls):
            self.x = self.x - self.vx 
            self.vx = -self.vx 
        if self.x < 24 or self.x > MAP_WIDTH - 24:
            self.vx = -self.vx 

        # 세로로 이동
        self.y = self.y + self.vy
        if self.touching(walls):
            self.y = self.y - self.vy
            self.vy = -self.vy
        if self.y < config.UI_HEIGHT + 20 or self.y > MAP_HEIGHT - 24:
            self.vy = -self.vy 

    def is_moving_right(self):
        """오른쪽으로 가고 있으면 True (그림 방향을 정할 때 씀)."""
        if self.vx >= 0:
            return True
        return False

    def start_warning(self, stage):
        """쏠 방향을 정하고, "!" 신호를 시작한다. (좀비를 겨냥하지 않는다)
        방향은 (dx, dy)로 나타낸다: (1, 0) 오른쪽, (-1, 0) 왼쪽, (0, 1) 아래, (0, -1) 위"""
        if stage >= SHOOT_ALL_STAGE:
            # 3단계: 상하좌우 4방향
            self.directions = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        else:
            # 2단계: 좌우 또는 상하 중 하나를 반반 확률로 고른다
            if random.choice([True, False]):
                self.directions = [(1, 0), (-1, 0)]    # 좌우
            else:
                self.directions = [(0, 1), (0, -1)]    # 상하

        self.warn = SHOOT_WARN_TIME


class Bullet:
    """인간이 쏘는 불꽃 하나."""

    def __init__(self, x, y, dx, dy):
        self.x = x 
        self.y = y
        self.dx = dx
        self.dy = dy 

    def move(self):
        # 방향(-1, 0, 1)에 속도를 곱해서 이동
        self.x = self.x + self.dx * BULLET_SPEED
        self.y = self.y + self.dy * BULLET_SPEED

    def is_out(self):
        """맵 밖으로 나갔으면 True."""
        if self.x < 0 or self.x > MAP_WIDTH:
            return True
        if self.y < 0 or self.y > MAP_HEIGHT:
            return True
        return False