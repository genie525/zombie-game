# 적(인간) 생성과 이동, 총알
# 인간 하나 = [x, y, vx, vy, 공격 대기 시간, 신호 남은 시간, 발사 방향]
# 총알 하나 = [x, y, vx, vy]
import random

import config
from constants import (MAP_WIDTH, MAP_HEIGHT, BULLET_SPEED,
                       SHOOT_COOLDOWN_MIN, SHOOT_COOLDOWN_MAX, SHOOT_FIRST_DELAY)

# 인간 리스트에서 공격 관련 칸 번호 (0~3은 기존 x, y, vx, vy)
COOLDOWN = 4   # 다음 공격까지 남은 시간
WARN = 5       # 신호(!)가 남은 시간, 0보다 크면 멈춰서 쏠 준비 중
AIM = 6        # 쏠 방향 (dx, dy), 준비 중이 아니면 None


def random_cooldown():
    """한 번 쏜 뒤 다음 공격까지 대기 시간."""
    return random.uniform(SHOOT_COOLDOWN_MIN, SHOOT_COOLDOWN_MAX)


def first_delay():
    """화면에 처음 들어왔을 때 첫 공격까지 대기 시간 (짧음)."""
    return random.uniform(0.0, SHOOT_FIRST_DELAY)


def spawn_human():
    x = random.randint(40, MAP_WIDTH - 40)
    y = random.randint(config.UI_HEIGHT + 30, MAP_HEIGHT - 40)
    vx = random.choice([-2.2, -1.5, 1.5, 2.2])
    vy = random.uniform(-1.0, 1.0)
    return [x, y, vx, vy, first_delay(), 0.0, None]


def move_human(h):
    """한 칸 이동하고 맵 가장자리에 닿으면 튕겨 나온다."""
    h[0] += h[2]
    h[1] += h[3]
    if h[0] < 24 or h[0] > MAP_WIDTH - 24:
        h[2] *= -1
    if h[1] < config.UI_HEIGHT + 20 or h[1] > MAP_HEIGHT - 24:
        h[3] *= -1


# ---------------- 원거리 공격 ----------------
def aim_direction(h, tx, ty):
    """목표(tx, ty) 쪽으로 상하좌우 중 더 가까운 방향 하나를 (dx, dy)로 반환."""
    dx = tx - h[0]
    dy = ty - h[1]
    if abs(dx) >= abs(dy):
        return (1 if dx >= 0 else -1, 0)
    return (0, 1 if dy >= 0 else -1)


def make_bullet(h, direction):
    dx, dy = direction
    return [h[0], h[1], dx * BULLET_SPEED, dy * BULLET_SPEED]


def move_bullet(b):
    b[0] += b[2]
    b[1] += b[3]


def bullet_out(b):
    """맵 밖으로 나갔으면 True."""
    return not (0 <= b[0] <= MAP_WIDTH and 0 <= b[1] <= MAP_HEIGHT)