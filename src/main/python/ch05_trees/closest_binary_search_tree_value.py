from typing import Optional

def closest_value(root: Optional["TreeNode"], target: float) -> int:
    if root is None:
        return 0

    closest = root.val
    current = root

    while current is not None:
        curr_dist = abs(current.val - target)
        best_dist = abs(closest - target)

        if curr_dist < best_dist or (curr_dist == best_dist and current.val < closest):
            closest = current.val

        current = current.left if target < current.val else current.right

    return closest
