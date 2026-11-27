def remove_nth_from_end(head: Optional["ListNode"], n: int) -> Optional["ListNode"]:
    """
    @param head: list head
    @param n:    position from the end (1-based)
    @return:     list without the n-th-from-end node
    """
    dummy = ListNode(0)
    dummy.next = head

    fast = slow = dummy

    for _ in range(n):
        fast = fast.next

    while fast.next:
        slow = slow.next
        fast = fast.next

    slow.next = slow.next.next
    return dummy.next
