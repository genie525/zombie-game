# 게임 전역 상수 (화면 크기·FPS 등 하드웨어 관련 값은 config.py에 그대로 둠)

# 월드 맵
MAP_WIDTH = 720
MAP_HEIGHT = 480
NUM_HUMANS_BY_STAGE = [10, 7, 7]   # 단계별 인간 수 (1단계, 2단계, 3단계)

# 스프라이트
SCALE = 2
SPRITE_SIZE = 16 * SCALE

# 3단계 인간 스프라이트 (시트 한 칸 크기)
HUMAN3_W = 51
HUMAN3_H = 35
HUMAN3_FRAMES = 12
HUMAN3_SCALE = 1   # 2로 하면 102x70이 되어 화면에 비해 너무 큼

# 화면 / UI
VIEW_H = 240      # 실제로 사용하는 화면 높이
UI_BAR_H = 32     # 상단 UI 바 높이

# 좀비(플레이어)
ZOMBIE_SPEED = 6
ATTACK_DURATION = 0.24
ATTACK_COOLDOWN = 0.45
ATTACK_RANGE_X = 34
ATTACK_RANGE_Y = 36

# 휴식(회복)
REST_DURATION = 2.0
REST_HEAL = 25

# 인간과 부딪혔을 때
HIT_RANGE_X = 18
HIT_RANGE_Y = 20
HIT_DAMAGE = 15
HIT_DAMAGE_RESTING = 30

# 인간 원거리 공격 (2단계부터)
SHOOT_START_STAGE = 1        # 단계 번호는 0부터 셈: 1 = 2단계(WARRIOR)
SHOOT_WARN_TIME = 0.7        # 쏘기 전에 신호(!)를 보여 주는 시간(초)
SHOOT_COOLDOWN_MIN = 2.5     # 다음 공격까지 기다리는 시간(초), 이 사이에서 랜덤
SHOOT_COOLDOWN_MAX = 4.5
SHOOT_FIRST_DELAY = 0.4      # 화면에 처음 들어온 인간이 신호를 시작하기까지 최대 대기 시간(초)
BULLET_SPEED = 5             # 프레임당 이동 거리(px)
BULLET_RADIUS = 3
BULLET_DAMAGE = 10           # 휴식 중에 맞으면 2배
BULLET_HIT_RANGE = 12        # 좀비 중심에서 이 거리 안이면 맞음
SHOOT_DOUBLE_STAGE = 2       # 이 단계부터 양쪽 동시 발사 (2 = 3단계)
BULLET_IMG_FACING = "RIGHT"   # at.png 원본 속 불꽃이 향하는 방향 (RIGHT/LEFT/UP/DOWN)

# 성장
START_HP = 100
EXP_PER_KILL_BY_STAGE = [15, 20, 20]   # 단계별 처치당 경험치 (1단계는 7명, 2단계부터 5명 처치 시 진화)
NEXT_EXP = 100
HP_PER_STAGE = 30
STAGE_NAMES = ["1:NEWBIE", "2:WARRIOR", "3:KING"]
STAGE_NOTICE_DURATION = 2.0