public class IntersectionOfTwoLinkedLists {
    /**
     * @param headA first list
     * @param headB second list
     * @return      intersection node or null
     */
    public ListNode getIntersectionNode(ListNode headA, ListNode headB) {
        if (headA == null || headB == null) return null;

        ListNode a = headA, b = headB;

        while (a != b) {
            a = a == null ? headB : a.next;
            b = b == null ? headA : b.next;
        }

        return a;
    }
}
