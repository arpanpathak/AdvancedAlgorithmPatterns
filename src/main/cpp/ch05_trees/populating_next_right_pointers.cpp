class PopulatingNextRightPointers {
public:
    /**
     * @param root tree root
     * @return     root with next pointers filled
     */
    Node* connect(Node* root) {
        Node* current = root;

        while (current) {
            Node* nextStart = nullptr;
            Node* prev = nullptr;
            Node* node = current;

            while (node) {
                if (node->left) {
                    if (prev) prev->next = node->left;
                    prev = node->left;
                    if (!nextStart) nextStart = node->left;
                }
                if (node->right) {
                    if (prev) prev->next = node->right;
                    prev = node->right;
                    if (!nextStart) nextStart = node->right;
                }
                node = node->next;
            }
            current = nextStart;
        }

        return root;
    }
};
