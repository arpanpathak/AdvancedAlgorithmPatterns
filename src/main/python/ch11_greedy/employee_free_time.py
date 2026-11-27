def employee_free_time(schedule: list[list[list[int]]]) -> list[list[int]]:
    """
    @param schedule: per-employee busy intervals
    @return:         common free intervals
    """
    all_intervals = sorted(iv for emp in schedule for iv in emp)
    free = []

    prev_end = all_intervals[0][1]

    for start, end in all_intervals[1:]:
        if start > prev_end:
            free.append([prev_end, start])
        prev_end = max(prev_end, end)

    return free
