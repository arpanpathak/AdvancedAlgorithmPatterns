def right_side_view(root: Optional["TreeNode"]) -> list[int]:
    """
    @param root: tree root
    @return:     the rightmost value of each level
    """
    right_side = []

    def dfs(node, level: int) -> None:
        if node is None:
            return
        if level == len(right_side):      # first visit to this depth
            right_side.append(node.val)
        dfs(node.right, level + 1)        # right first
        dfs(node.left, level + 1)

    dfs(root, 0)
    return right_side
