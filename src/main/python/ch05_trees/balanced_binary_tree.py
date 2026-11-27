def is_balanced(root: Optional["TreeNode"]) -> bool:
    """
    @param root: tree root
    @return:     true iff height-balanced
    """
    def height(node):
        if not node:
            return 0

        left = height(node.left)
        if left == -1:
            return -1

        right = height(node.right)
        if right == -1:
            return -1

        if abs(left - right) > 1:
            return -1

        return max(left, right) + 1

    return height(root) != -1
