def recover_from_preorder(traversal: str) -> Optional["TreeNode"]:
    """
    @param traversal: preorder-with-dashes string
    @return:          the rebuilt tree root
    """
    index = 0

    def build(depth: int):
        nonlocal index
        if index >= len(traversal):
            return None

        dashes = 0

        while index < len(traversal) and traversal[index] == "-":
            dashes += 1
            index += 1

        if dashes != depth:
            index -= dashes               # rewind
            return None

        value = 0

        while index < len(traversal) and traversal[index].isdigit():
            value = value * 10 + int(traversal[index])
            index += 1

        node = TreeNode(value)
        node.left = build(depth + 1)
        node.right = build(depth + 1)
        return node

    return build(0)
