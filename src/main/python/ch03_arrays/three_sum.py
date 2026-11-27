def three_sum(nums: list[int]) -> list[list[int]]:
    """
    @param nums: the input array (may contain duplicates)
    @return:     all distinct triples summing to zero
    """
    nums.sort()
    result: list[list[int]] = []

    for i in range(len(nums)):
        if i > 0 and nums[i] == nums[i - 1]:
            continue                              # skip duplicate pivots
        start, end = i + 1, len(nums) - 1

        while start < end:
            s = nums[i] + nums[start] + nums[end]
            if s == 0:
                result.append([nums[i], nums[start], nums[end]])

                while start < end and nums[start] == nums[start + 1]:
                    start += 1                    # skip duplicate second values
                while start < end and nums[end] == nums[end - 1]:
                    end -= 1                      # skip duplicate third values
                start += 1
                end -= 1
            elif s > 0:
                end -= 1                          # need a smaller sum
            else:
                start += 1                        # need a bigger sum

    return result
