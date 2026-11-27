class Node:
    def __init__(self, val, children=None):
        self.val = val
        self.children = children if children is not None else []

def serialize(root):
    if not root:
        return ""
    parts = []
    def dfs(node):
        parts.append(f"{node.val}:{len(node.children)}")

        for child in node.children:
            dfs(child)
    dfs(root)
    return ",".join(parts)

def deserialize(data):
    if not data:
        return None
    tokens = data.split(",")
    idx = 0
    def parse():
        nonlocal idx
        val_s, count_s = tokens[idx].split(":")
        idx += 1
        node = Node(int(val_s))
        node.children = [parse() for _ in range(int(count_s))]
        return node

    return parse()
