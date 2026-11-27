class ReverseNodesInKGroup {
    std::pair<ListNode*, ListNode*> reverse(ListNode* head, ListNode* tail) {
        ListNode* prev = nullptr;
        ListNode* cur = head;
        ListNode* newTail = head;

        while (prev != tail) {
            ListNode* next = cur->next;
            cur->next = prev;
            prev = cur;
            cur = next;
        }

        return {prev, newTail};
    }

public:
    /**
     * @param head list head
     * @param k    group size
     * @return     head with each k-group reversed
     */
    ListNode* reverseKGroup(ListNode* head, int k) {
        if (!head || k == 1) return head;

        ListNode dummy(0);
        dummy.next = head;
        ListNode* start = &dummy;
        ListNode* end = &dummy;

        while (end->next) {
            for (int i = 0; i < k; i++) {
                end = end->next;
                if (!end) return dummy.next;         // not enough nodes
            }

            ListNode* nextGroup = end->next;
            auto [newStart, newEnd] = reverse(start->next, end);

            start->next = newStart;                  // stitch front
            newEnd->next = nextGroup;                // stitch back

            start = end = newEnd;
        }

        return dummy.next;
    }
};
