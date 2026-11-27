def merge_two_lists(list1: ListNode | None, list2: ListNode | None) -> ListNode | None:
    """
    @param list1: head of the first sorted list
    @param list2: head of the second sorted list
    @return:      head of the merged sorted list
    """
    dummy = tail = ListNode(0)          # sentinel: no head special cases

    while list1 and list2:
        if list1.val <= list2.val:
            tail.next = list1           # take from list1
            list1 = list1.next
        else:
            tail.next = list2           # take from list2
            list2 = list2.next
        tail = tail.next
    tail.next = list1 or list2          # append the remainder by reference
    return dummy.next
