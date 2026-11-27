def swap_pairs(head: Optional["ListNode"]) -> Optional["ListNode"]:
    """
    @param head: list head
    @return:     head with adjacent pairs swapped
    """
    dummy = ListNode(0)
    dummy.next = head
    prev = dummy

    while prev.next and prev.next.next:
        n1 = prev.next
        n2 = prev.next.next

        prev.next = n2              # connect the pair's front
        n1.next = n2.next           # n1 jumps to the next pair
        n2.next = n1                # n2 lands before n1

        prev = n1

    return dummy.next
