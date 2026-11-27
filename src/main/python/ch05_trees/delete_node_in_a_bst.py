def delete_node(root: Optional["TreeNode"], key: int) -> Optional["TreeNode"]:
    """
    @param root: BST root
    @param key:  value to delete
    @return:     new root
    """
    if not root:
        return None

    if key < root.val:
        root.left = delete_node(root.left, key)
        return root
    if key > root.val:
        root.right = delete_node(root.right, key)
        return root

    if not root.left:
        return root.right
    if not root.right:
        return root.left

    def min_value(node):
        while node.left:
            node = node.left

        return node.val

    root.val = min_value(root.right)                 # successor
    root.right = delete_node(root.right, root.val)   # delete the successor
    return root
