def diameter_of_binary_tree(root: Optional["TreeNode"]) -> int:
    """
    @param root: tree root
    @return:     longest path between any two nodes (in edges)
    """
    max_d = 0

    def height(node) -> int:
        nonlocal max_d
        if node is None:
            return -1                      # edge-based height: null = -1

        left = height(node.left)
        right = height(node.right)

        max_d = max(max_d, 2 + left + right)   # path through this node
        return 1 + max(left, right)            # this node's height for the parent

    height(root)
    return max_d
