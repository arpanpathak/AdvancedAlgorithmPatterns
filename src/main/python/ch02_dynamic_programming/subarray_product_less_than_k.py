def num_subarray_product_less_than_k(nums: list[int], k: int) -> int:
    """
    @param nums: input array
    @param k:    bound (exclusive)
    @return:     count of subarrays with product < k
    """
    if k <= 1:
        return 0

    count, product, left = 0, 1, 0

    for right, num in enumerate(nums):
        product *= num

        while product >= k:
            product //= nums[left]
            left += 1

        count += right - left + 1

    return count
