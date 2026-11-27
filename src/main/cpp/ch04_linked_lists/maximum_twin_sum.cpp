class MaximumTwinSumOfALinkedList {
public:
    /**
     * @param head list head
     * @return     max twin sum
     */
    int pairSum(ListNode* head) {
        ListNode* slow = head, *fast = head;

        while (fast->next && fast->next->next) { slow = slow->next; fast = fast->next->next; }

        ListNode* prev = nullptr, *cur = slow->next;

        while (cur) { ListNode* next = cur->next; cur->next = prev; prev = cur; cur = next; }

        int best = 0;
        ListNode* first = head;
        ListNode* second = prev;

        while (second) {
            best = std::max(best, first->val + second->val);
            first = first->next;
            second = second->next;
        }

        return best;
    }
};
