class ConvertBSTToSortedDoublyLinkedList {
    Node* first = nullptr;
    Node* last = nullptr;

    void dfs(Node* node) {
        if (!node) return;

        dfs(node->left);

        if (last) {
            last->right = node;
            node->left = last;
        } else {
            first = node;
        }
        last = node;

        dfs(node->right);
    }

public:
    /**
     * @param root BST root
     * @return     head of the sorted circular doubly-linked list
     */
    Node* treeToDoublyList(Node* root) {
        if (!root) return nullptr;
        first = last = nullptr;

        dfs(root);

        first->left = last;
        last->right = first;
        return first;
    }
};
