def get_intersection_node(headA: Optional["ListNode"], headB: Optional["ListNode"]) -> Optional["ListNode"]:
    """
    @param headA: first list
    @param headB: second list
    @return:      intersection node or null
    """
    if not headA or not headB:
        return None

    a, b = headA, headB

    while a is not b:
        a = headB if a is None else a.next
        b = headA if b is None else b.next

    return a
