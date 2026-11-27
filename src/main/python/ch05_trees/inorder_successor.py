def inorder_successor(root: Optional["TreeNode"], p: Optional["TreeNode"]) -> Optional["TreeNode"]:
    """
    @param root: BST root
    @param p:    target node
    @return:     inorder successor of p
    """
    successor = None

    while root:
        if p.val < root.val:
            successor = root
            root = root.left
        else:
            root = root.right

    return successor
