def asteroid_collision(asteroids: list[int]) -> list[int]:
    """
    @param asteroids: signed asteroid sizes
    @return:          survivors after all collisions
    """
    stack = []

    for a in asteroids:
        if a > 0:
            stack.append(a)
            continue

        while stack and stack[-1] > 0 and stack[-1] < -a:
            stack.pop()                 # the + loses

        if not stack or stack[-1] < 0:
            stack.append(a)
        elif stack[-1] == -a:
            stack.pop()                 # both die

    return stack
