class RotateList {
public:
    /**
     * @param head list head
     * @param k    rotations
     * @return     rotated list head
     */
    ListNode* rotateRight(ListNode* head, int k) {
        if (!head || !head->next) return head;

        int length = 1;
        ListNode* tail = head;

        while (tail->next) { tail = tail->next; length++; }

        int rotations = k % length;
        if (rotations == 0) return head;

        tail->next = head;                    // circularize

        int steps = length - rotations;
        ListNode* newTail = head;

        while (steps > 1) { newTail = newTail->next; steps--; }

        ListNode* newHead = newTail->next;
        newTail->next = nullptr;              // cut
        return newHead;
    }
};
