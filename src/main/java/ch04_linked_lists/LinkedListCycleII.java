public class LinkedListCycleII {
    /**
     * @param head the head of the linked list
     * @return     the node where the cycle begins, or null if there is no cycle
     */
    public ListNode detectCycle(ListNode head) {
        ListNode slow = head, fast = head;

        while (fast != null && fast.next != null) {       // phase 1: meet inside
            slow = slow.next;
            fast = fast.next.next;
            if (slow == fast) break;
        }
        if (fast == null || fast.next == null) return null;   // no cycle

        ListNode entry = head;                              // phase 2: walk to entry

        while (entry != slow) {
            entry = entry.next;
            slow = slow.next;
        }

        return entry;
    }
}
