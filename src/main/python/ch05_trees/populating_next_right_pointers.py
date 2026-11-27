def connect(root: "Optional[Node]") -> "Optional[Node]":
    """
    @param root: tree root
    @return:     root with next pointers filled
    """
    current = root

    while current:
        next_start = None
        prev = None
        node = current

        while node:
            for child in (node.left, node.right):
                if child:
                    if prev:
                        prev.next = child
                    prev = child
                    if next_start is None:
                        next_start = child
            node = node.next

        current = next_start

    return root
