def tree_to_doubly_list(root: "Optional[Node]") -> "Optional[Node]":
    """
    @param root: BST root
    @return:     head of the sorted circular doubly-linked list
    """
    if not root:
        return None

    first = last = None

    def dfs(node):
        nonlocal first, last
        if not node:
            return

        dfs(node.left)

        if last:
            last.right = node
            node.left = last
        else:
            first = node
        last = node

        dfs(node.right)

    dfs(root)

    first.left = last
    last.right = first
    return first
