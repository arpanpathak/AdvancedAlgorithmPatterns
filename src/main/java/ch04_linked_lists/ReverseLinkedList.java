public class ReverseLinkedList {
    /**
     * @param head the head of the singly linked list
     * @return     the head of the reversed list
     */
    public ListNode reverseList(ListNode head) {
        ListNode prev = null, cur = head;

        while (cur != null) {
            ListNode next = cur.next;   // save the rest
            cur.next = prev;            // flip backward
            prev = cur;
            cur = next;
        }

        return prev;
    }
}
