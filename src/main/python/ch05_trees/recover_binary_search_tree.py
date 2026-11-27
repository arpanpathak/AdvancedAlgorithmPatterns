def recover_tree(root: Optional["TreeNode"]) -> None:
    """
    @param root: BST root with exactly two swapped nodes
    """
    first = second = prev = None

    def dfs(node):
        nonlocal first, second, prev
        if not node:
            return

        dfs(node.left)

        if prev and prev.val > node.val:
            if first is None:
                first = prev            # first misplaced node
            second = node               # second misplaced node
        prev = node

        dfs(node.right)

    dfs(root)
    first.val, second.val = second.val, first.val
