def largest_number(nums: list[int]) -> str:
    """
    @param nums: non-negative integers
    @return:     the largest number formed by arranging them, as a string
    """
    from functools import cmp_to_key

    strs = [str(x) for x in nums]
    # Sort descending by concatenation: "b+a" > "a+b" means b first
    strs.sort(key=cmp_to_key(lambda a, b: -1 if a + b > b + a else 1 if a + b < b + a else 0))

    if strs[0] == "0":
        return "0"                               # all elements were zero

    return "".join(strs)
