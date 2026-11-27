def odd_even_list(head: Optional["ListNode"]) -> Optional["ListNode"]:
    """
    @param head: list head
    @return:     odd-then-even grouped list
    """
    if not head:
        return None

    odd, even = head, head.next
    even_head = even

    while even and even.next:
        odd.next = odd.next.next
        odd = odd.next

        even.next = even.next.next
        even = even.next

    odd.next = even_head
    return head
