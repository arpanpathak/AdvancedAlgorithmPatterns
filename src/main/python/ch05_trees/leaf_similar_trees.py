def leaf_similar(root1: Optional["TreeNode"], root2: Optional["TreeNode"]) -> bool:
    """
    @param root1: first tree
    @param root2: second tree
    @return:      true iff leaf sequences match
    """
    def leaves(node):
        if not node:
            return []
        if not node.left and not node.right:
            return [node.val]

        return leaves(node.left) + leaves(node.right)

    return leaves(root1) == leaves(root2)
