"""Triba rules, slow and readable. Points are (x, y) tuples."""

from math import gcd


def cross(o, a, b):
    # zero when o, a and b lie on one line
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def on_segment(p, a, b):
    if cross(a, b, p) != 0:
        return False
    inside_x = min(a[0], b[0]) <= p[0] <= max(a[0], b[0])
    inside_y = min(a[1], b[1]) <= p[1] <= max(a[1], b[1])
    return inside_x and inside_y


def segments_touch(a, b, c, d):
    d1 = cross(c, d, a)
    d2 = cross(c, d, b)
    d3 = cross(a, b, c)
    d4 = cross(a, b, d)
    ab_splits_cd = (d3 > 0 and d4 < 0) or (d3 < 0 and d4 > 0)
    cd_splits_ab = (d1 > 0 and d2 < 0) or (d1 < 0 and d2 > 0)
    if ab_splits_cd and cd_splits_ab:
        return True
    return on_segment(a, c, d) or on_segment(b, c, d) or on_segment(c, a, b) or on_segment(d, a, b)


def sides(triangle):
    a, b, c = triangle
    return [(a, b), (b, c), (c, a)]


def points_on_segment(a, b):
    dx = b[0] - a[0]
    dy = b[1] - a[1]
    steps = gcd(abs(dx), abs(dy))
    step_x = dx // steps
    step_y = dy // steps
    return [(a[0] + i * step_x, a[1] + i * step_y) for i in range(steps + 1)]


def blocked_points(triangles):
    blocked = set()
    for triangle in triangles:
        for a, b in sides(triangle):
            for p in points_on_segment(a, b):
                blocked.add(p)
    return blocked


def inside_board(p, width, height):
    return 0 <= p[0] < width and 0 <= p[1] < height


def side_is_free(a, b, triangles):
    for triangle in triangles:
        for c, d in sides(triangle):
            if segments_touch(a, b, c, d):
                return False
    return True


def move_error(triangle, width, height, removed, triangles):
    """None if the move is legal, otherwise the reason."""
    a, b, c = triangle
    if a == b or b == c or a == c:
        return "Trougao treba tri različite tačke."
    for p in triangle:
        if not inside_board(p, width, height):
            return "Tačka je van table."
        if p in removed:
            return "Izbačena tačka ne može biti vrh trougla."
    if cross(a, b, c) == 0:
        return "Ove tri tačke leže na istoj pravoj."
    blocked = blocked_points(triangles)
    for p in triangle:
        if p in blocked:
            return "Tačka leži na stranici postojećeg trougla i više se ne može koristiti."
    for p, q in sides(triangle):
        if not side_is_free(p, q, triangles):
            return "Stranica novog trougla dodiruje ili siječe postojeći trougao."
    return None


def free_points(width, height, removed, triangles):
    blocked = blocked_points(triangles)
    points = []
    for y in range(height):
        for x in range(width):
            p = (x, y)
            if p not in removed and p not in blocked:
                points.append(p)
    return points


def legal_moves(width, height, removed, triangles):
    """All legal moves. Slow, only for small boards."""
    points = free_points(width, height, removed, triangles)
    free_side = set()
    for i in range(len(points)):
        for j in range(i + 1, len(points)):
            if side_is_free(points[i], points[j], triangles):
                free_side.add((i, j))

    moves = []
    for i in range(len(points)):
        for j in range(i + 1, len(points)):
            if (i, j) not in free_side:
                continue
            for k in range(j + 1, len(points)):
                if (i, k) not in free_side or (j, k) not in free_side:
                    continue
                if cross(points[i], points[j], points[k]) != 0:
                    moves.append((points[i], points[j], points[k]))
    return moves


def play_move(triangles, triangle):
    return triangles + [triangle]
