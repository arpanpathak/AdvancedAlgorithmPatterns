from collections import deque

def level_order(root: TreeNode | None) -> list[list[int]]:
    """
    @param root: the root of the binary tree
    @return:     the node values grouped by level, top to bottom
    """
    result: list[list[int]] = []
    if root is None:
        return result

    queue = deque([root])

    while queue:
        size = len(queue)                    # fence: current level size
        level: list[int] = []

        for _ in range(size):
            node = queue.popleft()
            level.append(node.val)
            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)
        result.append(level)

    return result
