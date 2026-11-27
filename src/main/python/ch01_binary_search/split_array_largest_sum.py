def split_array(nums: list[int], k: int) -> int:
    """
    @param nums: input array
    @param k:    number of subarrays
    @return:     minimized largest subarray sum
    """
    def can_split(cap: int) -> bool:
        parts = 1
        running = 0

        for num in nums:
            if running + num > cap:
                parts += 1
                running = 0
            running += num

        return parts <= k

    lo, hi = max(nums), sum(nums)

    while lo < hi:
        mid = (lo + hi) // 2
        if can_split(mid):
            hi = mid
        else:
            lo = mid + 1

    return lo
