from typing import Optional

def build_tree(inorder: list[int], postorder: list[int]) -> Optional["TreeNode"]:
    index = {v: i for i, v in enumerate(inorder)}
    post_idx = len(postorder) - 1

    def build(left: int, right: int) -> Optional["TreeNode"]:
        nonlocal post_idx
        if left > right:
            return None

        root_val = postorder[post_idx]
        post_idx -= 1
        mid = index[root_val]

        node = TreeNode(root_val)
        node.right = build(mid + 1, right)
        node.left = build(left, mid - 1)
        return node

    return build(0, len(inorder) - 1)
