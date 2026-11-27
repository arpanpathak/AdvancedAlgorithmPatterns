def copy_random_list(head: "Optional[Node]") -> "Optional[Node]":
    """
    @param head: list head
    @return:     deep copy with all pointers mirrored
    """
    if not head:
        return None

    node_map = {}
    cur = head

    while cur:
        node_map[cur] = Node(cur.val)
        cur = cur.next

    cur = head

    while cur:
        node_map[cur].next = node_map.get(cur.next)
        node_map[cur].random = node_map.get(cur.random)
        cur = cur.next

    return node_map[head]
