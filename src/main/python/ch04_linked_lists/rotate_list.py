def rotate_right(head: Optional["ListNode"], k: int) -> Optional["ListNode"]:
    """
    @param head: list head
    @param k:    rotations
    @return:     rotated list head
    """
    if not head or not head.next:
        return head

    length = 1
    tail = head

    while tail.next:
        tail = tail.next
        length += 1

    rotations = k % length
    if rotations == 0:
        return head

    tail.next = head                 # circularize

    steps = length - rotations
    new_tail = head

    while steps > 1:
        new_tail = new_tail.next
        steps -= 1

    new_head = new_tail.next
    new_tail.next = None             # cut
    return new_head
