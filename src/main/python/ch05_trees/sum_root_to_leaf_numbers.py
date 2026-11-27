def sum_numbers(root: Optional["TreeNode"]) -> int:
    """
    @param root: tree root
    @return:     sum of all root-to-leaf numbers
    """
    total = 0

    def dfs(node, so_far):
        nonlocal total
        if not node:
            return
        nxt = so_far * 10 + node.val

        if not node.left and not node.right:
            total += nxt
        else:
            dfs(node.left, nxt)
            dfs(node.right, nxt)

    dfs(root, 0)
    return total
