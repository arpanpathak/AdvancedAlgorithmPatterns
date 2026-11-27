def depth_sum(nested_list: list) -> int:
    """
    @param nested_list: nested integers
    @return:            depth-weighted sum
    """

    def dfs(nested: list, depth: int) -> int:
        total = 0

        for element in nested:
            if element.isInteger():
                total += element.getInteger() * depth
            else:
                total += dfs(element.getList(), depth + 1)

        return total

    return dfs(nested_list, 1)
