def average_of_subtree(root: Optional["TreeNode"]) -> int:
    """
    @param root: tree root
    @return:     count of nodes equal to their subtree average
    """
    count = 0

    def dfs(node):
        nonlocal count
        if not node:
            return (0, 0)

        left_sum, left_count = dfs(node.left)
        right_sum, right_count = dfs(node.right)

        total_sum = node.val + left_sum + right_sum
        size = 1 + left_count + right_count

        if node.val == total_sum // size:
            count += 1

        return (total_sum, size)

    dfs(root)
    return count
