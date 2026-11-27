from collections import deque

def max_sliding_window(nums: list[int], k: int) -> list[int]:
    """
    @param nums: input array
    @param k:    window size
    @return:     max of each length-k window
    """
    dq = deque()                       # indices, decreasing values
    result = []

    for i, num in enumerate(nums):
        if dq and dq[0] <= i - k:      # expiry: front left the window
            dq.popleft()
        while dq and nums[dq[-1]] <= num:   # dominance: older smaller can never be max
            dq.pop()
        dq.append(i)

        if i >= k - 1:
            result.append(nums[dq[0]])  # window's max

    return result
