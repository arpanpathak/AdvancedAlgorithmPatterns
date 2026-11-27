def has_path_sum(root: Optional["TreeNode"], target_sum: int) -> bool:
    """
    @param root:       tree root
    @param target_sum: target sum
    @return:           true iff a root-to-leaf path sums to it
    """
    if not root:
        return False
    if not root.left and not root.right:
        return target_sum == root.val

    return (
        has_path_sum(root.left, target_sum - root.val)
        or has_path_sum(root.right, target_sum - root.val)
    )
