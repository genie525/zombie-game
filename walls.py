# walls.py : 미스터리 단계의 벽

def rects_overlap(ax, ay, aw, ah, bx, by, bw, bh):
    """사각형 A와 사각형 B가 조금이라도 겹치면 True.
    "A가 B의 완전히 왼쪽 / 오른쪽 / 위 / 아래에 있지 않다" = 겹친다."""
    if ax + aw <= bx: # A가 B의 완전히 왼쪽
        return False
    if ax >= bx + bw:  # A가 B의 완전히 오른쪽
        return False
    if ay + ah <= by: # A가 B의 완전히 위
        return False
    if ay >= by + bh:  # A가 B의 완전히 아래
        return False
    return True


def touching_wall(x, y, w, h, walls):
    """사각형 (x, y, w, h)가 벽 중 하나라도 겹치면 True."""
    for wall in walls:
        wall_x = wall[0]
        wall_y = wall[1]
        wall_w = wall[2]
        wall_h = wall[3]
        if rects_overlap(x, y, w, h, wall_x, wall_y, wall_w, wall_h):
            return True
    return False