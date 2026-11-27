import random

def find_kth_largest(nums: list[int], k: int) -> int:
    """
    @param nums: input array
    @param k:    1-indexed rank (largest)
    @return:     the k-th largest element
    """
    def partition(left: int, right: int) -> int:
        pivot_idx = random.randint(left, right)     # random pivot
        nums[pivot_idx], nums[right] = nums[right], nums[pivot_idx]
        pivot = nums[right]

        i = left

        for j in range(left, right):
            if nums[j] <= pivot:
                nums[i], nums[j] = nums[j], nums[i]
                i += 1
        nums[i], nums[right] = nums[right], nums[i]   # pivot to its final spot
        return i

    left, right = 0, len(nums) - 1
    target = len(nums) - k                          # index of the k-th largest

    while left <= right:
        pivot_index = partition(left, right)
        if pivot_index == target:
            return nums[pivot_index]
        if pivot_index < target:
            left = pivot_index + 1
        else:
            right = pivot_index - 1

    return -1
