def path_sum(root: Optional["TreeNode"], target_sum: int) -> int:
    """
    @param root:       tree root
    @param target_sum: target path sum
    @return:           number of downward paths summing to target_sum
    """
    prefix = {0: 1}                        # empty prefix

    def dfs(node, cur: int) -> int:
        if node is None:
            return 0
        cur += node.val
        count = prefix.get(cur - target_sum, 0)   # paths ending here with sum == target
        prefix[cur] = prefix.get(cur, 0) + 1      # expose to descendants
        count += dfs(node.left, cur) + dfs(node.right, cur)
        prefix[cur] -= 1                          # restore for siblings
        return count

    return dfs(root, 0)
