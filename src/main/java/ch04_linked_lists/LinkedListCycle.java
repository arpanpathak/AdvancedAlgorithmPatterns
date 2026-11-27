public class LinkedListCycle {
    /**
     * @param head the head of the linked list
     * @return     true iff the list contains a cycle
     */
    public boolean hasCycle(ListNode head) {
        ListNode slow = head, fast = head;

        while (fast != null && fast.next != null) {
            slow = slow.next;
            fast = fast.next.next;
            if (slow == fast) return true;
        }

        return false;
    }
}
