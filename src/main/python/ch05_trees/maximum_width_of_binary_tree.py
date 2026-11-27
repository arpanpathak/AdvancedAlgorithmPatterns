from collections import deque
from typing import Optional

def width_of_binary_tree(root: Optional["TreeNode"]) -> int:
    if root is None:
        return 0

    queue = deque([(root, 0)])
    max_width = 0

    while queue:
        size = len(queue)
        left = queue[0][1]
        right = left

        for _ in range(size):
            node, idx = queue.popleft()
            right = idx
            normalized = idx - left

            if node.left is not None:
                queue.append((node.left, 2 * normalized + 1))
            if node.right is not None:
                queue.append((node.right, 2 * normalized + 2))

        max_width = max(max_width, right - left + 1)

    return max_width
