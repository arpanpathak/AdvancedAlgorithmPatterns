public class ReverseNodesInKGroup {
    /**
     * @param head list head
     * @param k    group size
     * @return     head with each k-group reversed
     */
    public ListNode reverseKGroup(ListNode head, int k) {
        if (head == null || k == 1) return head;

        ListNode dummy = new ListNode(0);
        dummy.next = head;
        ListNode start = dummy, end = dummy;

        while (end.next != null) {
            for (int i = 0; i < k; i++) {
                end = end.next;
                if (end == null) return dummy.next;   // not enough nodes
            }

            ListNode nextGroup = end.next;
            ListNode[] rev = reverse(start.next, end);

            start.next = rev[0];                      // stitch front
            rev[1].next = nextGroup;                  // stitch back

            start = rev[1];
            end = rev[1];
        }

        return dummy.next;
    }

    private ListNode[] reverse(ListNode head, ListNode tail) {
        ListNode prev = null, cur = head;
        ListNode newTail = head;

        while (prev != tail) {
            ListNode next = cur.next;
            cur.next = prev;
            prev = cur;
            cur = next;
        }

        return new ListNode[]{prev, newTail};
    }
}
