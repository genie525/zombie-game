# 진입점: 리소스 로딩 + 게임 루프
import time
from PIL import Image, ImageDraw, ImageOps

import config
import hardware
from constants import SCALE, MAP_WIDTH, MAP_HEIGHT, HUMAN3_W, HUMAN3_H, HUMAN3_SCALE
from game import Game
from renderer import render
from constants import BULLET_IMG_FACING
from constants import SCALE, MAP_WIDTH, MAP_HEIGHT, HUMAN3_FRAMES, HUMAN3_SCALE

# ================= 리소스 로딩 =================

def load_sprite_frames(path, scale=SCALE, flip_vertical=False,
                       frame_w=16, frame_h=16, num_frames=None):
    """가로 스프라이트 시트를 잘라 (오른쪽, 왼쪽) 프레임 리스트로 반환.
    num_frames를 주면 시트 크기를 프레임 수로 나눠 한 칸 크기를 자동 계산한다."""
    sheet = Image.open(path).convert("RGBA")
    if num_frames:
        frame_w = sheet.size[0] // num_frames
        frame_h = sheet.size[1]
    else:
        num_frames = sheet.size[0] // frame_w

    frames_right, frames_left = [], []
    for i in range(num_frames):
        crop_box = (i * frame_w, 0, (i + 1) * frame_w, frame_h)
        frame = sheet.crop(crop_box).resize((frame_w * scale, frame_h * scale), Image.NEAREST)
        if flip_vertical:
            frame = ImageOps.flip(frame)
        frames_right.append(frame)
        frames_left.append(ImageOps.mirror(frame))
    return frames_right, frames_left


def build_world_bg(path="assests/background_240.png"):
    """화면 크기 배경을 3x2로 이어 붙여 월드 맵 배경을 만든다."""
    base_bg = Image.open(path).convert("RGB").resize((config.WIDTH, config.HEIGHT))
    world_bg = Image.new("RGB", (MAP_WIDTH, MAP_HEIGHT))
    for gx in range(3):
        for gy in range(2):
            world_bg.paste(base_bg, (gx * config.WIDTH, gy * config.HEIGHT))
    return world_bg

def load_bullet_images(path="assests/at.png", facing=BULLET_IMG_FACING):
    """불꽃 이미지 하나를 상하좌우 4방향으로 돌려 {(dx, dy): 이미지} 로 반환."""
    img = Image.open(path).convert("RGBA")
    angle_of = {"RIGHT": 0, "UP": 90, "LEFT": 180, "DOWN": 270}  # 반시계 방향 각도
    dirs = {(1, 0): "RIGHT", (0, -1): "UP", (-1, 0): "LEFT", (0, 1): "DOWN"}
    result = {}
    for d, name in dirs.items():
        angle = (angle_of[name] - angle_of[facing]) % 360
        result[d] = img.rotate(angle, expand=True)
    return result


# 3) Assets.__init__ 맨 끝에 한 줄 추가
#        self.bullet_imgs = load_bullet_images()



class Assets:
    def __init__(self):
        self.world_bg = build_world_bg()
        # 스테이지 1 좀비 (위아래 반전 적용)
        self.zomb1_right, self.zomb1_left = load_sprite_frames(
            "assests/newb_zomb_atk.png", flip_vertical=True)
        # 스테이지 2 이상 캐릭터 (16px x 10프레임)
        self.zomb2_right, self.zomb2_left = load_sprite_frames("assests/2player.png")
        # 스테이지 3 좀비
        self.zomb3_right, self.zomb3_left = load_sprite_frames("assests/3player.png")
        # 1~2단계 인간 (16px)
        self.human_right, self.human_left = load_sprite_frames("assests/knight_run16.png")
                # 3단계 인간 (프레임 수 기준으로 자동 분할)
        self.human3_right, self.human3_left = load_sprite_frames(
            "assests/3human.png", scale=HUMAN3_SCALE, num_frames=HUMAN3_FRAMES)
        # 총알(불꽃) 이미지, 4방향
        self.bullet_imgs = load_bullet_images() 
    def zombie_frames(self, stage, facing):
        if stage >= 2:      # 3단계
            return self.zomb3_right if facing == "RIGHT" else self.zomb3_left
        if stage == 1:      # 2단계
            return self.zomb2_right if facing == "RIGHT" else self.zomb2_left
        return self.zomb1_right if facing == "RIGHT" else self.zomb1_left

    def human_frames(self, stage, moving_right):
        if stage >= 2:
            return self.human3_right if moving_right else self.human3_left
        return self.human_right if moving_right else self.human_left
    


# ================= 게임 루프 =================
def main():
    disp = hardware.init_display()
    btns = hardware.init_inputs()

    image = Image.new("RGB", (config.WIDTH, config.HEIGHT))
    draw = ImageDraw.Draw(image)

    assets = Assets()
    game = Game()

    prev = time.monotonic()
    while True:
        now = time.monotonic()
        dt = now - prev
        prev = now

        game.update(dt, btns)
        render(image, draw, game, assets)

        try:
            disp.image(image)
        except OSError:
            pass

        if game.game_over:
            time.sleep(0.1)
        else:
            elapsed = time.monotonic() - now
            sleep_time = (1.0 / config.FPS) - elapsed
            if sleep_time > 0:
                time.sleep(sleep_time)


if __name__ == "__main__":
    main()