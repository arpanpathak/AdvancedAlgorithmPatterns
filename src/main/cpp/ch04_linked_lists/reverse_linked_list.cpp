struct ListNode {
    int val;
    ListNode* next;
    ListNode(int x) : val(x), next(nullptr) {}
};

class ReverseLinkedList {
public:
    /**
     * @param head the head of the singly linked list
     * @return     the head of the reversed list
     */
    ListNode* reverseList(ListNode* head) {
        ListNode* prev = nullptr;
        ListNode* cur = head;

        while (cur) {
            ListNode* next = cur->next;   // save the rest
            cur->next = prev;             // flip backward
            prev = cur;
            cur = next;
        }

        return prev;
    }
};
