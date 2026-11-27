def min_operations(boxes: str) -> list[int]:
    """
    @param boxes: binary string
    @return:      moves per box
    """
    n = len(boxes)
    result = [0] * n

    moves = count = 0

    for i in range(n):
        result[i] += moves
        if boxes[i] == "1":
            count += 1
        moves += count

    moves = count = 0

    for i in range(n - 1, -1, -1):
        result[i] += moves
        if boxes[i] == "1":
            count += 1
        moves += count

    return result
