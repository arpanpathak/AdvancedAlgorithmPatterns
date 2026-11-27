from collections import deque

def largest_values(root: Optional["TreeNode"]) -> list[int]:
    """
    @param root: tree root
    @return:     max value per level
    """
    result = []
    if not root:
        return result

    queue = deque([root])

    while queue:
        level_max = float("-inf")

        for _ in range(len(queue)):
            node = queue.popleft()
            level_max = max(level_max, node.val)

            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)

        result.append(level_max)

    return result
