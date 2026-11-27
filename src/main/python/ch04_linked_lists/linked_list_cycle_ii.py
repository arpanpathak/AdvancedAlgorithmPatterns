def detect_cycle(head: ListNode | None) -> ListNode | None:
    """
    @param head: the head of the linked list
    @return:     the node where the cycle begins, or None if there is no cycle
    """
    slow = fast = head

    while fast and fast.next:                 # phase 1: meet inside the cycle
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            break
    if fast is None or fast.next is None:
        return None                           # no cycle

    entry = head                              # phase 2: walk to the entry

    while entry is not slow:
        entry = entry.next
        slow = slow.next

    return entry
