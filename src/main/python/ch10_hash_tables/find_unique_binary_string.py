def find_different_binary_string(nums: list[str]) -> str:
    """
    @param nums: n binary strings of length n
    @return:     a binary string not in nums
    """
    return "".join("1" if nums[i][i] == "0" else "0" for i in range(len(nums)))
