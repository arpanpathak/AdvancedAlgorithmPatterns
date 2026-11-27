from collections import deque

def level_order_bottom(root: Optional["TreeNode"]) -> list[list[int]]:
    """
    @param root: tree root
    @return:     bottom-up level order
    """
    result = []
    if not root:
        return result

    queue = deque([root])

    while queue:
        level = []

        for _ in range(len(queue)):
            node = queue.popleft()
            level.append(node.val)

            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)

        result.append(level)

    return result[::-1]
