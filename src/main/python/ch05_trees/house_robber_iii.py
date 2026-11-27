def rob(root: Optional["TreeNode"]) -> int:
    """
    @param root: tree root
    @return:     max loot
    """
    def dfs(node):
        if not node:
            return (0, 0)

        left = dfs(node.left)
        right = dfs(node.right)

        rob_here = node.val + left[1] + right[1]
        skip_here = max(left) + max(right)

        return (rob_here, skip_here)

    return max(dfs(root))
