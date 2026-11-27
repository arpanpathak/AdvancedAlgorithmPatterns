def has_cycle(head: ListNode | None) -> bool:
    """
    @param head: the head of the linked list
    @return:     True iff the list contains a cycle
    """
    slow = fast = head

    while fast and fast.next:
        slow = slow.next          # tortoise: 1 step
        fast = fast.next.next     # hare: 2 steps
        if slow is fast:
            return True           # pointers met inside the cycle

    return False
