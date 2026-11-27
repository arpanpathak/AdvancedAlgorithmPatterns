from collections import deque

def zigzag_level_order(root: Optional["TreeNode"]) -> list[list[int]]:
    """
    @param root: tree root
    @return:     zigzag level-order values
    """
    result = []
    if not root:
        return result

    queue = deque([root])
    left_to_right = True

    while queue:
        level = deque()

        for _ in range(len(queue)):
            node = queue.popleft()

            if left_to_right:
                level.append(node.val)
            else:
                level.appendleft(node.val)

            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)

        result.append(list(level))
        left_to_right = not left_to_right

    return result
