public class MaximumTwinSumOfALinkedList {
    /**
     * @param head list head
     * @return     max twin sum
     */
    public int pairSum(ListNode head) {
        ListNode slow = head, fast = head;

        while (fast.next != null && fast.next.next != null) { slow = slow.next; fast = fast.next.next; }

        ListNode prev = null, cur = slow.next;

        while (cur != null) { ListNode next = cur.next; cur.next = prev; prev = cur; cur = next; }

        int best = 0;
        ListNode first = head, second = prev;

        while (second != null) {
            best = Math.max(best, first.val + second.val);
            first = first.next;
            second = second.next;
        }

        return best;
    }
}
