public class SwapNodesInPairs {
    /**
     * @param head list head
     * @return     head with adjacent pairs swapped
     */
    public ListNode swapPairs(ListNode head) {
        ListNode dummy = new ListNode(0);
        dummy.next = head;
        ListNode prev = dummy;

        while (prev.next != null && prev.next.next != null) {
            ListNode n1 = prev.next;
            ListNode n2 = prev.next.next;

            prev.next = n2;              // connect the pair's front
            n1.next = n2.next;           // n1 jumps to the next pair
            n2.next = n1;                // n2 lands before n1

            prev = n1;
        }

        return dummy.next;
    }
}
