class BSTIterator:
    """left-spine stack iterator"""

    def __init__(self, root: Optional["TreeNode"]):
        self.stack = []
        self._push_left(root)

    def _push_left(self, node):
        while node:
            self.stack.append(node)
            node = node.left

    def next(self) -> int:
        node = self.stack.pop()
        self._push_left(node.right)     # the right subtree's left spine
        return node.val

    def has_next(self) -> bool:
        return bool(self.stack)
