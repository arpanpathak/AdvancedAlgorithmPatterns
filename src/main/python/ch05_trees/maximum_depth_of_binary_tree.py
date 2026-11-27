def max_depth(root: TreeNode | None) -> int:
    """
    @param root: the root of the binary tree
    @return:     the maximum depth (longest root-to-leaf node count)
    """
    if root is None:
        return 0

    return 1 + max(max_depth(root.left), max_depth(root.right))
