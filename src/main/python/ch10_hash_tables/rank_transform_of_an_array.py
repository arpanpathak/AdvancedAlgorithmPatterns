def array_rank_transform(arr: list[int]) -> list[int]:
    """
    @param arr: input array
    @return:    rank of each element (equal elements share a rank)
    """
    rank = {}
    r = 1

    for num in sorted(arr):
        if num not in rank:
            rank[num] = r          # first occurrence only
            r += 1

    return [rank[num] for num in arr]
