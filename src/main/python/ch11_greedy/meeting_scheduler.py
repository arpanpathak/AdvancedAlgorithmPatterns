def min_available_duration(slots1: list[list[int]], slots2: list[list[int]], duration: int) -> list[int]:
    """
    @param slots1:   person 1's free slots
    @param slots2:   person 2's free slots
    @param duration: meeting length
    @return:         earliest common slot, or []
    """
    slots1.sort()
    slots2.sort()

    i = j = 0

    while i < len(slots1) and j < len(slots2):
        start = max(slots1[i][0], slots2[j][0])
        end = min(slots1[i][1], slots2[j][1])

        if end - start >= duration:
            return [start, start + duration]

        if slots1[i][1] < slots2[j][1]:
            i += 1
        else:
            j += 1

    return []
