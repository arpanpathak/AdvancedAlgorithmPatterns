def merge_k_lists(lists):
    if not lists:
        return None
    interval = 1
    n = len(lists)

    while interval < n:
        for i in range(0, n - interval, interval * 2):
            lists[i] = merge_two_lists(lists[i], lists[i + interval])
        interval *= 2

    return lists[0]
