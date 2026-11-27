def inorder_traversal(root: TreeNode | None) -> list[int]:
    """
    @param root: the root of the binary tree
    @return:     the in-order (left, node, right) node values
    """
    stack: list[TreeNode] = []
    result: list[int] = []
    current = root

    while current is not None or stack:
        while current is not None:       # descend the left spine
            stack.append(current)
            current = current.left
        current = stack.pop()            # leftmost unvisited node
        result.append(current.val)       # visit
        current = current.right          # now its right subtree

    return result
