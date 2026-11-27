def longest_ones(nums: list[int], k: int) -> int:
    """
    @param nums: binary array
    @param k:    flips allowed
    @return:     longest subarray with at most k zeros
    """
    left = 0
    budget = k
    right = 0

    while right < len(nums):
        if nums[right] == 0:                 # entering a zero spends the budget
            budget -= 1
        right += 1

        if budget < 0:                       # over budget: drop the leftmost element
            if nums[left] == 0:
                budget += 1                  # refund the spent zero
            left += 1

    return right - left                      # the window never shrank below the max
