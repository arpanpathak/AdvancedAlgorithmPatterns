def clone_graph(node: Node | None) -> Node | None:
    """
    @param node: an original graph node (any node of the graph)
    @return:     the deep copy of the graph
    """
    clones: dict[Node, Node] = {}

    def dfs(original: Node | None) -> Node | None:
        if original is None:
            return None
        if original in clones:
            return clones[original]               # already cloned -> return existing clone

        clone = Node(original.val)
        clones[original] = clone                  # register before recursing (breaks cycles)
        clone.neighbors = [dfs(n) for n in original.neighbors]
        return clone

    return dfs(node)
