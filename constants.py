# constants.py : 게임 밸런스 숫자 모음 (HP, 데미지, 경험치, 인간 수, 벽 배치 등)

# 맵 크기 (화면의 3x2배)
MAP_WIDTH = 720
MAP_HEIGHT = 480

# 캐릭터 그림 크기 (16px을 2배로 → 32px)
SCALE = 2
SPRITE_SIZE = 16 * SCALE

# 3단계 인간 그림 (12칸, 원래 크기)
HUMAN3_FRAMES = 12
HUMAN3_SCALE = 1

# 화면 / UI 바 높이
VIEW_H = 240
UI_BAR_H = 32

# 좀비: 이동 속도, 공격 시간·쿨타임·범위
ZOMBIE_SPEED = 6
ATTACK_DURATION = 0.24
ATTACK_COOLDOWN = 0.45
ATTACK_RANGE_X = 34
ATTACK_RANGE_Y = 36

# 휴식: 시간(초), 회복량
REST_DURATION = 2.0
REST_HEAL = 25

# 인간과 몸으로 부딪혔을 때: 범위, 데미지(평소 / 휴식 중)
HIT_RANGE_X = 18
HIT_RANGE_Y = 20
HIT_DAMAGE = 15
HIT_DAMAGE_RESTING = 30

# 단계별 인간 수 (1단계, 2단계, 3단계)
NUM_HUMANS_BY_STAGE = [12, 10, 7]

# 인간의 원거리 공격: 시작 단계, 범위, 신호·대기 시간, 불꽃 속도·데미지
SHOOT_START_STAGE = 1
SHOOT_ALL_STAGE = 2
SHOOT_RANGE_X = 110
SHOOT_RANGE_Y = 90
SHOOT_FIRST_DELAY = 0.4
SHOOT_WARN_TIME = 0.7
SHOOT_COOLDOWN = 3.0
BULLET_SPEED = 5
BULLET_DAMAGE_BY_STAGE = [0, 15, 25]
BULLET_DAMAGE_RESTING = 20
BULLET_HIT_RANGE = 12

# 성장: 처음 HP, 진화에 필요한 경험치, 진화할 때 늘어나는 HP, 처치당 경험치
START_HP = 100
NEXT_EXP = 100
HP_PER_STAGE = 30
EXP_PER_KILL_BY_STAGE = [15, 20, 20]
STAGE_NAMES = ["1:NEWBIE", "2:WARRIOR", "3:KING"]
STAGE_NOTICE_DURATION = 2.0

# 미스터리 단계: 나올 확률, 보너스 HP, 인간 충돌 크기
MYSTERY_CHANCE = 0.5
MYSTERY_HP_BONUS = 20
HUMAN_BOX = 24

# 벽 배치 3가지 (하나를 랜덤으로 고름). 벽 하나 = (x, y, 가로, 세로)
WALL_LAYOUTS = [
    [(120, 100, 120, 16), (480, 100, 120, 16), (120, 370, 120, 16),
     (480, 370, 120, 16), (250, 200, 16, 90), (454, 200, 16, 90),
     (330, 90, 60, 16), (330, 380, 60, 16), (60, 200, 16, 80),
     (644, 200, 16, 80)],
    [(180, 60, 16, 120), (530, 60, 16, 120), (180, 300, 16, 120),
     (530, 300, 16, 120), (300, 150, 120, 16), (300, 320, 120, 16),
     (60, 230, 80, 16), (580, 230, 80, 16), (360, 60, 16, 60),
     (360, 360, 16, 60)],
    [(80, 230, 140, 16), (500, 230, 140, 16), (330, 70, 16, 100),
     (330, 320, 16, 100), (130, 80, 16, 80), (590, 330, 16, 80),
     (500, 90, 100, 16), (120, 380, 100, 16), (240, 150, 16, 60),
     (470, 280, 16, 60)],
]
