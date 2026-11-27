def add_two_numbers(l1: Optional["ListNode"], l2: Optional["ListNode"]) -> Optional["ListNode"]:
    """
    @param l1: first number (reversed digits)
    @param l2: second number (reversed digits)
    @return:   the sum (reversed digits)
    """
    head = ListNode(0)           # dummy head
    ptr = head
    carry = 0

    while l1 or l2:
        sum_ = (l1.val if l1 else 0) + (l2.val if l2 else 0) + carry
        ptr.next = ListNode(sum_ % 10)
        ptr = ptr.next
        carry = sum_ // 10

        if l1: l1 = l1.next
        if l2: l2 = l2.next

    if carry:                    # final carry node
        ptr.next = ListNode(carry)

    return head.next
