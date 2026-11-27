def pair_sum(head: Optional["ListNode"]) -> int:
    """
    @param head: list head
    @return:     max twin sum
    """
    slow = fast = head

    while fast.next and fast.next.next:
        slow = slow.next
        fast = fast.next.next

    prev, cur = None, slow.next

    while cur:
        nxt = cur.next
        cur.next = prev
        prev, cur = cur, nxt

    best = 0
    first, second = head, prev

    while second:
        best = max(best, first.val + second.val)
        first = first.next
        second = second.next

    return best
