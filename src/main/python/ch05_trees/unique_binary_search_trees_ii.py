def generate_trees(n: int) -> list[Optional["TreeNode"]]:
    """
    @param n: node count
    @return:  all BSTs with nodes 1..n
    """
    def construct(start: int, end: int) -> list:
        if start > end:
            return [None]

        result = []

        for root in range(start, end + 1):
            for left in construct(start, root - 1):
                for right in construct(root + 1, end):
                    node = TreeNode(root)
                    node.left = left
                    node.right = right
                    result.append(node)

        return result

    return construct(1, n) if n else []
