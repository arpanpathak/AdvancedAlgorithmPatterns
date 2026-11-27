def delete_middle(head: Optional["ListNode"]) -> Optional["ListNode"]:
    """
    @param head: list head
    @return:     list without the middle node
    """
    if not head or not head.next:
        return None

    slow = fast = head
    prev = None

    while fast and fast.next:
        prev = slow
        slow = slow.next
        fast = fast.next.next

    prev.next = slow.next
    return head
