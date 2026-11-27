def is_palindrome(head: Optional["ListNode"]) -> bool:
    """
    @param head: list head
    @return:     true iff the list reads the same forward and backward
    """
    if not head or not head.next:
        return True

    slow = fast = head                       # step 1: middle (first middle for even)

    while fast.next and fast.next.next:
        slow = slow.next
        fast = fast.next.next

    prev = None                              # step 2: reverse the second half
    curr = slow.next

    while curr:
        nxt = curr.next
        curr.next = prev
        prev = curr
        curr = nxt

    while prev:                              # step 3: compare halves
        if head.val != prev.val:
            return False
        head = head.next
        prev = prev.next

    return True
