from collections import defaultdict, deque
from typing import Optional

def vertical_traversal(root: Optional["TreeNode"]) -> list[list[int]]:
    if root is None:
        return []

    column_table: dict[int, list[tuple[int, int]]] = defaultdict(list)
    min_col = 0
    max_col = 0

    queue = deque([(root, 0, 0)])

    while queue:
        node, row, col = queue.popleft()
        column_table[col].append((row, node.val))
        min_col = min(min_col, col)
        max_col = max(max_col, col)

        if node.left is not None:
            queue.append((node.left, row + 1, col - 1))
        if node.right is not None:
            queue.append((node.right, row + 1, col + 1))

    result: list[list[int]] = []

    for col in range(min_col, max_col + 1):
        column_table[col].sort()
        result.append([val for _, val in column_table[col]])

    return result
