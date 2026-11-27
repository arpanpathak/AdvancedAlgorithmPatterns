def range_sum_bst(root: Optional["TreeNode"], low: int, high: int) -> int:
    """
    @param root: BST root
    @param low:  range lower bound
    @param high: range upper bound
    @return:     sum of values in [low, high]
    """
    total = 0

    def dfs(node):
        nonlocal total
        if not node:
            return

        if node.val > low:
            dfs(node.left)
        if low <= node.val <= high:
            total += node.val
        if node.val < high:
            dfs(node.right)

    dfs(root)
    return total
