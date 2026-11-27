import random

def k_closest(points: list[list[int]], k: int) -> list[list[int]]:
    """
    @param points: points[i] = [x, y]
    @param k:      how many closest to return
    @return:       the k closest points to the origin (any order)
    """
    def dist(p):
        return p[0] * p[0] + p[1] * p[1]        # squared: no sqrt needed

    def partition(start: int, end: int) -> int:
        pivot_idx = random.randint(start, end)   # random pivot
        points[pivot_idx], points[end] = points[end], points[pivot_idx]
        pivot_dist = dist(points[end])

        i = start

        for j in range(start, end):
            if dist(points[j]) <= pivot_dist:
                points[i], points[j] = points[j], points[i]
                i += 1
        points[i], points[end] = points[end], points[i]
        return i

    start, end = 0, len(points) - 1

    while start < end:
        pivot_index = partition(start, end)
        if pivot_index < k - 1:
            start = pivot_index + 1
        elif pivot_index > k - 1:
            end = pivot_index - 1
        else:
            break

    return points[:k]
