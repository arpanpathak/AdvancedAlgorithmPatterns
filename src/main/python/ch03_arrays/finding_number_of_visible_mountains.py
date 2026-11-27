from collections import Counter

def visible_mountains(peaks: list[list[int]]) -> int:
    counts = Counter((x - y, x + y) for x, y in peaks)
    sorted_intervals = sorted(counts.keys(), key=lambda m: (m[0], -m[1]))

    max_reach = float("-inf")
    visible_count = 0

    for start, end in sorted_intervals:
        if end > max_reach:
            if counts[(start, end)] == 1:
                visible_count += 1
            max_reach = end

    return visible_count
