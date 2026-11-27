class InsertIntoASortedCircularLinkedList {
    struct Node {
        int val;
        Node* next;
        Node(int v) : val(v), next(nullptr) {}
    };

public:
    /**
     * @param head      any node of the sorted circular list (or null)
     * @param insertVal value to insert
     * @return          a node of the updated list
     */
    Node* insert(Node* head, int insertVal) {
        Node* newNode = new Node(insertVal);
        if (!head) { newNode->next = newNode; return newNode; }

        Node* cur = head;
        do {
            if (cur->val <= insertVal && insertVal <= cur->next->val) {
                newNode->next = cur->next;
                cur->next = newNode;
                return head;
            }
            if (cur->val > cur->next->val) {                 // the wrap
                if (insertVal >= cur->val || insertVal <= cur->next->val) {
                    newNode->next = cur->next;
                    cur->next = newNode;
                    return head;
                }
            }
            cur = cur->next;
        } while (cur != head);

        newNode->next = head->next;                          // all-equal
        head->next = newNode;
        return head;
    }
};
