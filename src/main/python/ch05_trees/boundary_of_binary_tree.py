from typing import Optional

def boundary_of_binary_tree(root: Optional["TreeNode"]) -> list[int]:
    if root is None:
        return []

    result = [root.val]

    def add_left_boundary(node: Optional["TreeNode"]) -> None:
        current = node

        while current is not None:
            if current.left is not None or current.right is not None:
                result.append(current.val)
            current = current.left if current.left is not None else current.right

    def add_leaves(node: Optional["TreeNode"], is_root: bool) -> None:
        if node is None:
            return
        if node.left is None and node.right is None and not is_root:
            result.append(node.val)
            return
        add_leaves(node.left, False)
        add_leaves(node.right, False)

    def add_right_boundary(node: Optional["TreeNode"], buf: list[int]) -> None:
        current = node

        while current is not None:
            if current.left is not None or current.right is not None:
                buf.append(current.val)
            current = current.right if current.right is not None else current.left

    add_left_boundary(root.left)
    add_leaves(root, True)

    right_boundary: list[int] = []
    add_right_boundary(root.right, right_boundary)
    result.extend(reversed(right_boundary))

    return result
