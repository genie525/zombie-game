# 화면 그리기 (카메라, 배경, UI, 좀비, 인간, 총알, 알림창)
import config
from constants import *
from enemy import WARN, AIM


def get_camera(player):
    """좀비를 화면 중앙에 두는 2D 카메라 (맵 밖으로는 안 나감)."""
    cam_x = int(player.x + SPRITE_SIZE // 2 - config.WIDTH // 2)
    cam_y = int(player.y + SPRITE_SIZE // 2 - VIEW_H // 2)
    cam_x = max(0, min(MAP_WIDTH - config.WIDTH, cam_x))
    cam_y = max(0, min(MAP_HEIGHT - VIEW_H, cam_y))
    return cam_x, cam_y


def render(image, draw, game, assets):
    p = game.player
    cam_x, cam_y = get_camera(p)

    draw.rectangle((0, 0, config.WIDTH, config.HEIGHT), fill=(0, 0, 0))
    visible_bg = assets.world_bg.crop((cam_x, cam_y, cam_x + config.WIDTH, cam_y + VIEW_H))
    image.paste(visible_bg, (0, 0))

    draw_ui(draw, p)
    draw_zombie(image, draw, p, assets, cam_x, cam_y)
    draw_humans(image, draw, game, assets, cam_x, cam_y)
    draw_bullets(image, game, assets, cam_x, cam_y)
    draw_overlays(draw, game)


def draw_ui(draw, p):
    """상단 고정 UI 바: HP / EXP / 스테이지."""
    draw.rectangle((0, 0, config.WIDTH, UI_BAR_H), fill=(25, 30, 40))
    draw.line((0, UI_BAR_H, config.WIDTH, UI_BAR_H), fill=(150, 160, 180))

    draw.text((6, 3), f"HP:{int(p.hp)}", fill=(255, 110, 110))
    draw.rectangle((48, 4, 108, 12), outline=(120, 60, 60), fill=(40, 20, 20))
    hp_bar_w = int(60 * (p.hp / p.max_hp))
    if hp_bar_w > 0:
        draw.rectangle((48, 4, 48 + hp_bar_w, 12), fill=(230, 55, 55))

    draw.text((118, 3), f"EXP:{p.exp}", fill=(100, 220, 255))
    draw.rectangle((166, 4, 232, 12), outline=(50, 100, 130), fill=(20, 35, 45))
    exp_bar_w = int(66 * min(1.0, p.exp / p.next_exp))
    if exp_bar_w > 0:
        draw.rectangle((166, 4, 166 + exp_bar_w, 12), fill=(70, 200, 255))

    draw.text((6, 18), f"STAGE:{STAGE_NAMES[p.stage]}", fill=(150, 255, 150))
    draw.text((132, 18), "[5]ATK [6]HEAL", fill=(200, 200, 200))


def zombie_frame_index(p, frames):
    """공격 중이면 4번 이후 프레임(공격 모션), 아니면 걷기 프레임."""
    if p.attack_timer > 0:
        progress = 1.0 - (p.attack_timer / ATTACK_DURATION)
        atk_frames = len(frames) - 4
        if atk_frames > 0:
            return 4 + min(atk_frames - 1, int(progress * atk_frames))
    return p.walk_idx % len(frames)


def draw_zombie(image, draw, p, assets, cam_x, cam_y):
    frames = assets.zombie_frames(p.stage, p.facing)
    sprite = frames[zombie_frame_index(p, frames)]

    sx = int(p.x - cam_x)
    sy = int(p.y - cam_y)
    sy = max(UI_BAR_H, min(VIEW_H - SPRITE_SIZE, sy))
    image.paste(sprite, (sx, sy), sprite)

    if p.is_resting:
        draw.rectangle((sx - 3, sy - 3, sx + SPRITE_SIZE + 3, sy + SPRITE_SIZE + 3),
                       outline=(80, 190, 255), width=2)
        draw.text((sx - 6, sy - 13), f"HEAL {p.rest_timer:.1f}s", fill=(80, 190, 255))


def draw_humans(image, draw, game, assets, cam_x, cam_y):
    for h in game.humans:
        frames = assets.human_frames(game.player.stage, h[2] >= 0)
        sprite = frames[game.human_idx % len(frames)]
        w, hgt = sprite.size  # 1~2단계 32x32, 3단계 51x35
        # h[0], h[1]은 인간의 중심 좌표
        sx = int(h[0] - w // 2 - cam_x)
        sy = int(h[1] - hgt // 2 - cam_y)
        if -w <= sx <= config.WIDTH and UI_BAR_H <= sy <= (VIEW_H - hgt):
            image.paste(sprite, (sx, sy), sprite)
            if h[WARN] > 0:
                draw_shoot_warning(draw, game, h, sx, sy, w, cam_x, cam_y)


def draw_shoot_warning(draw, game, h, sx, sy, w, cam_x, cam_y):
    """쏘기 직전 신호: 머리 위 깜빡이는 '!' + 쏠 방향 표시선."""
    color = (255, 60, 60) if game.human_idx % 2 == 0 else (255, 220, 60)

    # 머리 위 동그라미 안에 '!'
    mx, my = sx + w // 2, sy - 8
    if my - 6 >= UI_BAR_H:
        draw.ellipse((mx - 6, my - 6, mx + 6, my + 6), fill=color)
        draw.text((mx - 1, my - 6), "!", fill=(255, 255, 255))

    dx, dy = h[AIM]
    dirs = [(dx, dy)]
    if game.player.stage >= SHOOT_DOUBLE_STAGE:
        dirs.append((-dx, -dy))  # 3단계: 양쪽 발사 표시
    cx, cy = int(h[0] - cam_x), int(h[1] - cam_y)
    for ddx, ddy in dirs:
        x1, y1 = cx + ddx * 14, cy + ddy * 14
        x2, y2 = cx + ddx * 30, cy + ddy * 30
        if min(y1, y2) >= UI_BAR_H:
            draw.line((x1, y1, x2, y2), fill=color, width=2)


def draw_bullets(image, game, assets, cam_x, cam_y):
    """총알(불꽃) 그리기. 날아가는 방향에 맞게 회전된 이미지를 고른다."""
    for b in game.bullets:
        direction = ((b[2] > 0) - (b[2] < 0), (b[3] > 0) - (b[3] < 0))
        img = assets.bullet_imgs[direction]
        w, hgt = img.size
        # b[0], b[1]은 총알의 중심 좌표
        bx = int(b[0] - w // 2 - cam_x)
        by = int(b[1] - hgt // 2 - cam_y)
        if -w <= bx <= config.WIDTH and UI_BAR_H <= by <= VIEW_H - hgt:
            image.paste(img, (bx, by), img)


def draw_overlays(draw, game):
    """스테이지 업 알림 / 게임 오버 창."""
    if game.stage_notice_timer > 0 and not game.game_over:
        draw.rectangle((45, 52, config.WIDTH - 45, 96), fill=(15, 20, 30), outline=(150, 255, 150), width=2)
        draw.text((76, 61), game.stage_notice_text, fill=(150, 255, 150))
        draw.text((82, 77), f"MAX HP +{HP_PER_STAGE}!", fill=(255, 220, 100))

    if game.paused:
        draw_pause(draw)

    if game.game_over:
        draw.rectangle((30, 50, config.WIDTH - 30, 105), fill=(0, 0, 0), outline=(255, 60, 60), width=2)
        draw.text((75, 62), "GAME OVER", fill=(255, 60, 60))
        draw.text((56, 80), "Press [5] to Retry", fill=(220, 220, 220))


def draw_pause(draw):
    """일시정지 창."""
    draw.rectangle((50, 70, config.WIDTH - 50, 140), fill=(10, 15, 25), outline=(120, 200, 255), width=2)
    draw.text((102, 80), "PAUSED", fill=(120, 200, 255))
    draw.text((64, 102), "[CENTER] RESUME", fill=(230, 230, 230))
    draw.text((64, 120), "[5] RESTART", fill=(230, 230, 230))