class LowestCommonAncestorIII {
    struct Node {
        int val;
        Node* parent;
    };

public:
    /**
     * @param p first node
     * @param q second node
     * @return  their lowest common ancestor
     */
    Node* lowestCommonAncestor(Node* p, Node* q) {
        Node* a = p;
        Node* b = q;

        while (a != b) {
            a = a->parent ? a->parent : q;
            b = b->parent ? b->parent : p;
        }

        return a;
    }
};
