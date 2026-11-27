def middle_node(head: Optional["ListNode"]) -> Optional["ListNode"]:
    """
    @param head: list head
    @return:     the middle node
    """
    slow = fast = head

    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next

    return slow
