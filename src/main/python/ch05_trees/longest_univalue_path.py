def longest_univalue_path(root: Optional["TreeNode"]) -> int:
    """
    @param root: tree root
    @return:     length of the longest univalue path (in edges)
    """
    best = 0

    def dfs(node):
        nonlocal best
        if not node:
            return 0

        left = dfs(node.left)
        right = dfs(node.right)

        cl = left + 1 if node.left and node.left.val == node.val else 0
        cr = right + 1 if node.right and node.right.val == node.val else 0

        best = max(best, cl + cr)        # bend through current node
        return max(cl, cr)               # straight chain upward

    dfs(root)
    return best
