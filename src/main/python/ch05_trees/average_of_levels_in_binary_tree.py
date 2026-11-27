from collections import deque
from typing import Optional

def average_of_levels(root: Optional["TreeNode"]) -> list[float]:
    if root is None:
        return []

    result: list[float] = []
    queue = deque([root])

    while queue:
        size = len(queue)
        level_sum = 0.0

        for _ in range(size):
            node = queue.popleft()
            level_sum += node.val
            if node.left is not None:
                queue.append(node.left)
            if node.right is not None:
                queue.append(node.right)

        result.append(level_sum / size)

    return result
