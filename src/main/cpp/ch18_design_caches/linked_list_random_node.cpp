#include <cstdlib>

class LinkedListRandomNode {
    ListNode* head;

public:
    LinkedListRandomNode(ListNode* head) : head(head) {}

    /**
     * @return a uniformly random node value
     */
    int getRandom() {
        int count = 0, result = 0;
        ListNode* ptr = head;

        while (ptr) {
            count++;
            if (rand() % count == 0) result = ptr->val;
            ptr = ptr->next;
        }

        return result;
    }
};
