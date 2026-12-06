# main.py : 게임을 실행하는 파일 (python main.py)
import os
import time

from PIL import Image, ImageDraw, ImageOps   # 그림을 다루는 라이브러리

import config
import hardware
from constants import SCALE, SPRITE_SIZE, MAP_WIDTH, MAP_HEIGHT, HUMAN3_FRAMES, HUMAN3_SCALE
from game import Game
from renderer import render

RECORD = True


# 그림 불러오기
def load_sprite_frames(path, scale=SCALE, flip=False, num_frames=None):
    """스프라이트 시트(그림 여러 장이 가로로 이어 붙은 파일)를 한 장씩 자른다.

    path       : 파일 경로
    scale      : 몇 배로 키울지 (기본 2배)
    flip       : True면 위아래를 뒤집는다 (1단계 좀비 그림이 뒤집혀 있어서)
    num_frames : 그림 개수. 안 넣으면 16x16 크기로 자른다.

    돌려주는 값: (오른쪽 보는 그림 리스트, 왼쪽 보는 그림 리스트)
    """
    sheet = Image.open(path).convert("RGBA")   # RGBA = 투명도 포함

    # 한 칸의 크기 정하기
    if num_frames == None:
        frame_w = 16
        frame_h = 16
        num_frames = sheet.width // 16
    else:
        frame_w = sheet.width // num_frames
        frame_h = sheet.height

    right_frames = []
    left_frames = []
    for i in range(num_frames):
        # i번째 칸 잘라내기: (왼쪽, 위, 오른쪽, 아래)
        left_edge = i * frame_w
        frame = sheet.crop((left_edge, 0, left_edge + frame_w, frame_h))

        # 크게 만들기 (NEAREST = 픽셀 느낌 그대로, 흐려지지 않게)
        frame = frame.resize((frame_w * scale, frame_h * scale), Image.NEAREST)

        if flip:
            frame = ImageOps.flip(frame)

        right_frames.append(frame)
        left_frames.append(ImageOps.mirror(frame))   # 좌우 뒤집으면 왼쪽 보는 그림

    return right_frames, left_frames


def load_square_frames(path, flip=False):
    """정사각형 칸이 가로 한 줄로 이어진 스프라이트 시트를 자른다. (좀비, 기사)

    한 칸 크기를 그림에서 자동으로 알아낸다:
      - 한 칸의 가로 = 세로 = 시트의 높이 (예: 높이 32면 한 칸 32x32)
      - 칸 개수 = 시트 가로 ÷ 한 칸 크기
    잘라 낸 그림은 원래 크기와 상관없이 화면용 크기(SPRITE_SIZE, 32x32)로 맞춘다.

    돌려주는 값: (오른쪽 보는 그림 리스트, 왼쪽 보는 그림 리스트)
    """
    sheet = Image.open(path).convert("RGBA")
    cell = sheet.height   # 한 칸 크기
    num_frames = sheet.width // cell   # 칸 개수

    right_frames = []
    left_frames = []
    for i in range(num_frames):
        left_edge = i * cell
        frame = sheet.crop((left_edge, 0, left_edge + cell, cell))
        frame = frame.resize((SPRITE_SIZE, SPRITE_SIZE), Image.NEAREST)   # 항상 32x32로
        if flip:
            frame = ImageOps.flip(frame)   # 위아래 뒤집기
        right_frames.append(frame)
        left_frames.append(ImageOps.mirror(frame))

    return right_frames, left_frames


def build_world_bg(path="assests/background_240.png"):
    """화면 크기 배경 한 장을 3x2로 이어 붙여서 큰 맵 배경을 만든다."""
    base_bg = Image.open(path).convert("RGB").resize((config.WIDTH, config.HEIGHT))
    world_bg = Image.new("RGB", (MAP_WIDTH, MAP_HEIGHT))
    for gx in range(3): 
        for gy in range(2): 
            world_bg.paste(base_bg, (gx * config.WIDTH, gy * config.HEIGHT))
    return world_bg


def load_bullet_images(path="assests/at.png"):
    """불꽃 그림(오른쪽을 보고 있음)을 4방향으로 돌려서 딕셔너리로 저장한다.
    키(key)는 날아가는 방향 (dx, dy). 예) bullet_imgs[(0, -1)] = 위로 날아가는 그림
    rotate(각도)는 반시계 방향으로 돌린다."""
    img = Image.open(path).convert("RGBA")
    bullet_imgs = {}
    bullet_imgs[(1, 0)] = img
    bullet_imgs[(0, -1)] = img.rotate(90) 
    bullet_imgs[(-1, 0)] = img.rotate(180)
    bullet_imgs[(0, 1)] = img.rotate(270) 
    return bullet_imgs


class Assets:
    """게임에 쓰는 그림을 시작할 때 한 번에 다 불러 둔다."""

    def __init__(self):
        self.world_bg = build_world_bg()

        # 단계별 좀비 그림: [0] = 1단계, [1] = 2단계, [2] = 3단계
        zombie1 = load_square_frames("assests/newb_zomb_atk.png")
        zombie2 = load_square_frames("assests/2player.png")
        zombie3 = load_square_frames("assests/3player.png")
        self.zombies = [zombie1, zombie2, zombie3]

        knight = load_square_frames("assests/knight_run16.png")
        human3 = load_sprite_frames("assests/3human.png", scale=HUMAN3_SCALE, num_frames=HUMAN3_FRAMES)
        self.humans = [knight, knight, human3]

        # 불꽃 그림 4방향
        self.bullet_imgs = load_bullet_images()

    def zombie_frames(self, stage, facing):
        """지금 단계, 바라보는 방향에 맞는 좀비 그림 리스트."""
        right_frames, left_frames = self.zombies[stage]
        if facing == "RIGHT":
            return right_frames
        else:
            return left_frames

    def human_frames(self, stage, moving_right):
        """지금 단계, 움직이는 방향에 맞는 인간 그림 리스트."""
        right_frames, left_frames = self.humans[stage]
        if moving_right:
            return right_frames
        else:
            return left_frames


# 게임 루프
def main():
    disp = hardware.init_display()     # LCD 켜기
    btns = hardware.init_inputs()      # 버튼 준비

    # 매 프레임 그림을 그릴 빈 도화지 (240x240)
    image = Image.new("RGB", (config.WIDTH, config.HEIGHT))
    draw = ImageDraw.Draw(image)       # 도화지에 도형/글자를 그리는 붓

    assets = Assets()
    game = Game()

    # 녹화 준비: record 폴더 만들기
    frame_no = 0 
    record_start = time.monotonic()
    if RECORD:
        os.makedirs("record", exist_ok=True)
        print("녹화 중... 끝내려면 Ctrl + C")

    prev = time.monotonic() 
    try:
        while True:
            # 지난 프레임부터 몇 초 흘렀는지 (dt)
            now = time.monotonic()
            dt = now - prev
            prev = now

            game.update(dt, btns)          # 1. 게임 진행
            render(image, draw, game, assets)   # 2. 그리기

            # 녹화: 지금 화면을 record/00000.png, 00001.png ... 로 저장
            if RECORD:
                file_name = "record/" + str(frame_no).zfill(5) + ".png"
                image.save(file_name, compress_level=1)   # 1 = 빠르게 저장
                frame_no = frame_no + 1

            # 3. LCD로 보내기 (가끔 나는 전송 에러는 무시하고 계속)
            try:
                disp.image(image)
            except OSError:
                pass

            # 4. 1초에 FPS번만 돌도록, 남은 시간만큼 쉬기
            frame_time = 1.0 / config.FPS
            used_time = time.monotonic() - now
            if used_time < frame_time:
                time.sleep(frame_time - used_time)

    except KeyboardInterrupt:
        # Ctrl + C로 끝냈을 때: 녹화 결과 알려 주기
        if RECORD and frame_no > 0:
            seconds = time.monotonic() - record_start
            real_fps = frame_no / seconds
            print()
            print("저장한 그림:", frame_no, "장")
            print("녹화 시간:", round(seconds, 1), "초")
            print("실제 FPS:", round(real_fps, 1), "  ← 영상 만들 때 이 숫자를 쓸 것")


if __name__ == "__main__":
    main()