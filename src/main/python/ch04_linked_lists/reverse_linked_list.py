def reverse_list(head: ListNode | None) -> ListNode | None:
    """
    @param head: the head of the singly linked list
    @return:     the head of the reversed list
    """
    prev, cur = None, head

    while cur:
        nxt = cur.next        # save the rest before breaking the link
        cur.next = prev       # flip backward
        prev, cur = cur, nxt

    return prev
