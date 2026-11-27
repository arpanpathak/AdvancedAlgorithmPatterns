def distance_k(root: Optional["TreeNode"], target: Optional["TreeNode"], k: int) -> list[int]:
    """
    @param root:   tree root
    @param target: the center node
    @param k:      target distance
    @return:       values of nodes at distance k from target
    """
    parent = {}

    def build(node, par):
        if not node:
            return
        parent[node] = par
        build(node.left, node)
        build(node.right, node)

    build(root, None)

    result = []

    def collect(node, depth, visited):
        if not node or node in visited:
            return
        visited.add(node)

        if depth == 0:
            result.append(node.val)
            return
        collect(node.left, depth - 1, visited)
        collect(node.right, depth - 1, visited)
        collect(parent.get(node), depth - 1, visited)

    collect(target, k, set())
    return result
