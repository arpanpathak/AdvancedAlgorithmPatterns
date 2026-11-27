class Codec:
    """
    @param root: the root of the binary tree
    @return:     pre-order string with "null," sentinels for missing children
    """
    def serialize(self, root: TreeNode | None) -> str:
        parts: list[str] = []

        def dfs(node: TreeNode | None) -> None:
            if node is None:
                parts.append("null")
                return
            parts.append(str(node.val))
            dfs(node.left)
            dfs(node.right)

        dfs(root)
        return ",".join(parts)

    """
    @param data: the string produced by serialize
    @return:     the reconstructed tree root
    """
    def deserialize(self, data: str) -> TreeNode | None:
        tokens = data.split(",")
        index = 0

        def build() -> TreeNode | None:
            nonlocal index
            token = tokens[index]
            index += 1
            if token == "null":
                return None
            node = TreeNode(int(token))
            node.left = build()
            node.right = build()
            return node

        return build()
