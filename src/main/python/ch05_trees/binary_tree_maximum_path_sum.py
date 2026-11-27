def max_path_sum(root: TreeNode | None) -> int:
    """
    @param root: the root of the binary tree
    @return:     the maximum sum over all paths in the tree
    """
    ans = float("-inf")

    def get_max_path_sum(node: TreeNode | None) -> int:
        nonlocal ans
        if node is None:
            return 0

        left = get_max_path_sum(node.left)
        right = get_max_path_sum(node.right)

        current_max = max(max(left, right) + node.val, node.val)  # straight-up
        max_so_far = max(current_max, left + right + node.val)    # through node
        ans = max(max_so_far, ans)                                # global best

        return current_max                                        # hand to parent

    get_max_path_sum(root)
    return ans
