class IntersectionOfTwoLinkedLists {
public:
    /**
     * @param headA first list
     * @param headB second list
     * @return      intersection node or null
     */
    ListNode* getIntersectionNode(ListNode* headA, ListNode* headB) {
        if (!headA || !headB) return nullptr;

        ListNode* a = headA;
        ListNode* b = headB;

        while (a != b) {
            a = a ? a->next : headB;
            b = b ? b->next : headA;
        }

        return a;
    }
};
