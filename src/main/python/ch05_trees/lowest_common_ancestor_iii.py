def lowest_common_ancestor(p: "Node", q: "Node") -> "Node":
    """
    @param p: first node
    @param q: second node
    @return:  their lowest common ancestor
    """
    a, b = p, q

    while a != b:
        a = a.parent if a.parent else q
        b = b.parent if b.parent else p

    return a
