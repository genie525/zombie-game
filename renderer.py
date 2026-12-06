# renderer.py : 화면에 그리는 코드
import config
from constants import *


def get_camera(player):
    """좀비가 화면 가운데에 오도록 카메라 위치를 정한다."""
    zombie_x, zombie_y = player.get_center()
    cam_x = int(zombie_x - config.WIDTH // 2)
    cam_y = int(zombie_y - VIEW_H // 2)

    # 카메라가 맵 밖을 비추지 않게 막는다 (맵 끝에서는 카메라가 멈춤)
    if cam_x < 0:
        cam_x = 0
    if cam_x > MAP_WIDTH - config.WIDTH:
        cam_x = MAP_WIDTH - config.WIDTH
    if cam_y < 0:
        cam_y = 0
    if cam_y > MAP_HEIGHT - VIEW_H:
        cam_y = MAP_HEIGHT - VIEW_H

    return cam_x, cam_y


def render(image, draw, game, assets):
    """한 프레임 그리기. 순서가 중요하다: 나중에 그린 것이 위에 덮인다."""
    cam_x, cam_y = get_camera(game.player)

    # 1. 배경
    visible_bg = assets.world_bg.crop((cam_x, cam_y, cam_x + config.WIDTH, cam_y + VIEW_H))
    image.paste(visible_bg, (0, 0))

    # 2. 미스터리 단계의 벽
    draw_walls(draw, game, cam_x, cam_y)

    # 3. 캐릭터들
    draw_zombie(image, draw, game.player, assets, cam_x, cam_y)
    draw_humans(image, draw, game, assets, cam_x, cam_y)
    draw_bullets(image, game, assets, cam_x, cam_y)

    # 4. UI 바
    draw_ui(draw, game)

    # 5. 알림창들
    draw_overlays(draw, game)


# 상단 UI 바
def draw_ui(draw, game):
    p = game.player
    # 바탕
    draw.rectangle((0, 0, config.WIDTH, UI_BAR_H), fill=(25, 30, 40))
    draw.line((0, UI_BAR_H, config.WIDTH, UI_BAR_H), fill=(150, 160, 180))

    # HP: 글자 + 막대
    draw.text((6, 3), "HP:" + str(int(p.hp)), fill=(255, 110, 110))
    draw.rectangle((48, 4, 108, 12), outline=(120, 60, 60), fill=(40, 20, 20))
    hp_bar_w = int(60 * p.hp / p.max_hp)
    if hp_bar_w > 0:
        draw.rectangle((48, 4, 48 + hp_bar_w, 12), fill=(230, 55, 55))

    # EXP: 글자 + 막대
    draw.text((118, 3), "EXP:" + str(p.exp), fill=(100, 220, 255))
    draw.rectangle((166, 4, 232, 12), outline=(50, 100, 130), fill=(20, 35, 45))
    exp_ratio = p.exp / p.next_exp
    if exp_ratio > 1:
        exp_ratio = 1 
    exp_bar_w = int(66 * exp_ratio)
    if exp_bar_w > 0:
        draw.rectangle((166, 4, 166 + exp_bar_w, 12), fill=(70, 200, 255))

    # 단계 이름, 버튼 안내
    if game.in_mystery:
        draw.text((6, 18), "STAGE:?:MYSTERY", fill=(255, 200, 80))
    else:
        draw.text((6, 18), "STAGE:" + STAGE_NAMES[p.stage], fill=(150, 255, 150))
    draw.text((132, 18), "[5]ATK [6]HEAL", fill=(200, 200, 200))


# 미스터리 단계의 벽
def draw_walls(draw, game, cam_x, cam_y):
    """벽 하나 = (x, y, 가로, 세로). 맵 좌표 → 화면 좌표로 바꿔서 사각형을 그린다."""
    for wall in game.walls:
        sx = wall[0] - cam_x
        sy = wall[1] - cam_y
        w = wall[2]
        h = wall[3]
        draw.rectangle((sx, sy, sx + w, sy + h), fill=(110, 80, 60), outline=(60, 40, 30), width=2)


# 좀비
def zombie_frame_index(p, frames):
    """지금 보여 줄 좀비 그림 번호를 고른다.
    스프라이트 시트: 0~3번 칸 = 걷기, 4번 칸부터 끝까지 = 공격 모션"""
    if p.attack_timer > 0:
        atk_frames = len(frames) - 4           # 공격 그림 개수
        if atk_frames > 0:
            # 공격이 얼마나 진행됐는지 (0.0 = 막 시작, 1.0 = 끝)
            progress = 1.0 - p.attack_timer / ATTACK_DURATION
            index = 4 + int(progress * atk_frames)
            if index > len(frames) - 1: 
                index = len(frames) - 1
            return index
    return p.walk_idx % len(frames)


def draw_zombie(image, draw, p, assets, cam_x, cam_y):
    frames = assets.zombie_frames(p.stage, p.facing)
    sprite = frames[zombie_frame_index(p, frames)]

    # 맵 좌표 → 화면 좌표 (p.x, p.y는 그림의 왼쪽 위)
    sx = int(p.x - cam_x)
    sy = int(p.y - cam_y)
    image.paste(sprite, (sx, sy), sprite) 

    # 휴식 중이면 파란 테두리 + 남은 시간
    if p.is_resting:
        draw.rectangle((sx - 3, sy - 3, sx + SPRITE_SIZE + 3, sy + SPRITE_SIZE + 3),
                       outline=(80, 190, 255), width=2)
        draw.text((sx - 6, sy - 13), "HEAL " + str(round(p.rest_timer, 1)) + "s", fill=(80, 190, 255))


# 인간들
def draw_humans(image, draw, game, assets, cam_x, cam_y):
    for h in game.humans:
        frames = assets.human_frames(game.player.stage, h.is_moving_right())
        sprite = frames[game.human_idx % len(frames)]   # % = 그림 개수를 넘으면 0부터 다시
        w, hgt = sprite.size 

        # h.x, h.y는 인간의 "가운데" → 그림을 붙일 "왼쪽 위"로 바꾼다
        sx = int(h.x - cam_x) - w // 2
        sy = int(h.y - cam_y) - hgt // 2
        image.paste(sprite, (sx, sy), sprite) 

        if h.warn > 0:
            draw_warning(draw, game, h, cam_x, cam_y, sy)


def draw_warning(draw, game, h, cam_x, cam_y, top):
    """쏘기 직전 신호: 머리 위 깜빡이는 '!' + 쏠 방향 선.
    top = 인간 그림의 맨 위 y좌표"""
    # 빨강/노랑 번갈아 (human_idx가 짝수면 빨강, 홀수면 노랑)
    if game.human_idx % 2 == 0:
        color = (255, 60, 60)
    else:
        color = (255, 220, 60)

    cx = int(h.x - cam_x)
    cy = int(h.y - cam_y)

    # 머리 위 동그라미 + '!'
    draw.ellipse((cx - 6, top - 14, cx + 6, top - 2), fill=color)
    draw.text((cx - 1, top - 14), "!", fill=(255, 255, 255))

    # 쏠 방향마다 선 긋기 (가운데에서 14px ~ 30px 떨어진 곳)
    for direction in h.directions:
        dx = direction[0]
        dy = direction[1]
        draw.line((cx + dx * 14, cy + dy * 14, cx + dx * 30, cy + dy * 30), fill=color, width=2)


# 불꽃들
def draw_bullets(image, game, assets, cam_x, cam_y):
    for b in game.bullets:
        # 날아가는 방향에 맞게 미리 돌려 둔 그림을 꺼낸다 (main.py의 load_bullet_images 참고)
        img = assets.bullet_imgs[(b.dx, b.dy)]
        w, hgt = img.size
        # 불꽃 가운데 → 왼쪽 위로 바꿔서 붙이기
        sx = int(b.x - cam_x) - w // 2
        sy = int(b.y - cam_y) - hgt // 2
        image.paste(img, (sx, sy), img)


# 알림창: 진화 / 일시정지 / 게임 오버 / 엔딩
def draw_overlays(draw, game):
    # 진화 / 미스터리 단계 알림 (초록)
    if game.stage_notice_timer > 0 and not game.game_over and not game.cleared:
        draw.rectangle((45, 52, config.WIDTH - 45, 96), fill=(15, 20, 30), outline=(150, 255, 150), width=2)
        draw.text((76, 61), game.stage_notice_text, fill=(150, 255, 150))
        draw.text((70, 77), game.stage_notice_sub, fill=(255, 220, 100))

    # 일시정지 (파랑)
    if game.paused:
        draw.rectangle((50, 70, config.WIDTH - 50, 140), fill=(10, 15, 25), outline=(120, 200, 255), width=2)
        draw.text((102, 80), "PAUSED", fill=(120, 200, 255))
        draw.text((64, 102), "[CENTER] RESUME", fill=(230, 230, 230))
        draw.text((64, 120), "[5] RESTART", fill=(230, 230, 230))

    # 게임 오버 (빨강)
    if game.game_over:
        draw.rectangle((30, 50, config.WIDTH - 30, 105), fill=(0, 0, 0), outline=(255, 60, 60), width=2)
        draw.text((75, 62), "GAME OVER", fill=(255, 60, 60))
        draw.text((56, 80), "Press [5] to Retry", fill=(220, 220, 220))

    # 엔딩 (금색): 3단계를 끝내면
    if game.cleared:
        draw_ending(draw, game)


def draw_ending(draw, game):
    """엔딩 화면: 화면 전체를 덮는 축하 창."""
    gold = (255, 210, 80)
    draw.rectangle((0, 0, config.WIDTH, config.HEIGHT), fill=(10, 10, 20))
    draw.rectangle((16, 40, config.WIDTH - 16, 200), outline=gold, width=2)

    draw.text((84, 58), "GAME CLEAR!", fill=gold)
    draw.text((58, 84), "You are the ZOMBIE KING", fill=(150, 255, 150))
    draw.text((40, 104), "The humans are all gone...", fill=(200, 200, 200))
    draw.text((72, 132), "KILLS: " + str(game.kills), fill=(255, 110, 110))
    draw.text((72, 148), "MAX HP: " + str(game.player.max_hp), fill=(255, 110, 110))
    draw.text((56, 176), "Press [5] to Restart", fill=(220, 220, 220))