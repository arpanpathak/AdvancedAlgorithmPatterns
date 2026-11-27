def count_collisions(directions: str) -> int:
    """
    @param directions: car directions (R, L, S)
    @return:           number of colliding cars
    """
    n = len(directions)

    left = 0

    while left < n and directions[left] == "L":
        left += 1

    right = n - 1

    while right >= 0 and directions[right] == "R":
        right -= 1

    if left > right:
        return 0

    return sum(1 for i in range(left, right + 1) if directions[i] != "S")
