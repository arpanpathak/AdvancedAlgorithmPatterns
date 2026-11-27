def build_tree(preorder: list[int], inorder: list[int]) -> Optional["TreeNode"]:
    """
    @param preorder: preorder traversal (roots first)
    @param inorder:  inorder traversal (left, root, right)
    @return:         the rebuilt tree
    """
    index = {v: i for i, v in enumerate(inorder)}
    root_idx = 0

    def build(left: int, right: int) -> Optional["TreeNode"]:
        nonlocal root_idx
        if left > right:
            return None                          # empty range: no subtree

        root_val = preorder[root_idx]            # next preorder value is this root
        root_idx += 1
        mid = index[root_val]
        node = TreeNode(root_val)
        node.left = build(left, mid - 1)         # left subtree range
        node.right = build(mid + 1, right)       # right subtree range
        return node

    return build(0, len(preorder) - 1)
