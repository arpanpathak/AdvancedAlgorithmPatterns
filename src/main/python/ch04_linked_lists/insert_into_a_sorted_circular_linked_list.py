def insert(head: "Optional[Node]", insert_val: int) -> "Optional[Node]":
    """
    @param head:       any node of the sorted circular list (or null)
    @param insert_val: value to insert
    @return:           a node of the updated list
    """
    new_node = Node(insert_val)
    if not head:
        new_node.next = new_node
        return new_node

    cur = head

    while True:
        if cur.val <= insert_val <= cur.next.val:
            new_node.next = cur.next
            cur.next = new_node
            return head

        if cur.val > cur.next.val:            # the wrap
            if insert_val >= cur.val or insert_val <= cur.next.val:
                new_node.next = cur.next
                cur.next = new_node
                return head

        cur = cur.next
        if cur is head:
            break

    new_node.next = head.next                 # all-equal
    head.next = new_node
    return head
