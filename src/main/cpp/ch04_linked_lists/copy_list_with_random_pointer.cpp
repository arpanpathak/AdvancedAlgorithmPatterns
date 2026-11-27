#include <unordered_map>

class CopyListWithRandomPointer {
    struct Node {
        int val;
        Node* next;
        Node* random;
        Node(int v) : val(v), next(nullptr), random(nullptr) {}
    };

public:
    /**
     * @param head list head
     * @return     deep copy with all pointers mirrored
     */
    Node* copyRandomList(Node* head) {
        if (!head) return nullptr;

        std::unordered_map<Node*, Node*> map;

        for (Node* cur = head; cur; cur = cur->next) {
            map[cur] = new Node(cur->val);
        }

        for (Node* cur = head; cur; cur = cur->next) {
            map[cur]->next = map[cur->next];
            map[cur]->random = map[cur->random];
        }

        return map[head];
    }
};
