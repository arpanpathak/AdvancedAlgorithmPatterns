def get_directions(root: Optional["TreeNode"], start_value: int, dest_value: int) -> str:
    """
    @param root:        tree root
    @param start_value: start node value
    @param dest_value:  destination node value
    @return:            U/L/R directions
    """
    def find_node(node, key):
        if not node or node.val == key:
            return node

        return find_node(node.left, key) or find_node(node.right, key)

    def lca(node, p, q):
        if not node or node is p or node is q:
            return node

        left = lca(node.left, p, q)
        right = lca(node.right, p, q)

        if left and right:
            return node

        return left or right

    def walk(node, target, sb, up):
        if not node:
            return False
        if node is target:
            return True

        if walk(node.left, target, sb, up):
            sb.append("U" if up else "L")
            return True
        if walk(node.right, target, sb, up):
            sb.append("U" if up else "R")
            return True

        return False

    start = find_node(root, start_value)
    dest = find_node(root, dest_value)
    ancestor = lca(root, start, dest)

    up, down = [], []
    walk(ancestor, start, up, True)
    walk(ancestor, dest, down, False)

    return "".join(up + down[::-1])
