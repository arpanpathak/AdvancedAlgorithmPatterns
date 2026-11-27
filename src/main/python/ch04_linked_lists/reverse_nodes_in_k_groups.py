def reverse_k_group(head: Optional["ListNode"], k: int) -> Optional["ListNode"]:
    """
    @param head: list head
    @param k:    group size
    @return:     head with each k-group reversed
    """
    if not head or k == 1:
        return head

    dummy = ListNode(0)
    dummy.next = head
    start = end = dummy

    while end.next:
        for _ in range(k):
            end = end.next
            if not end:
                return dummy.next           # not enough nodes

        next_group = end.next

        # reverse [start.next, end]
        prev, cur = None, start.next
        new_tail = start.next

        while prev is not end:
            nxt = cur.next
            cur.next = prev
            prev, cur = cur, nxt

        start.next = prev                   # stitch front
        new_tail.next = next_group          # stitch back

        start = end = new_tail

    return dummy.next
