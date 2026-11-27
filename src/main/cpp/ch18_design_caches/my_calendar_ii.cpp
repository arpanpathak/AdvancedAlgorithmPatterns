class MyCalendarTwo {
    struct Node {
        int peak = 0, lazy = 0;
        Node* left = nullptr;
        Node* right = nullptr;
    };

    Node* root = new Node();
    const int MIN = 0, MAX = 1e9;

    void push(Node* node) {
        if (!node->lazy) return;
        if (!node->left) node->left = new Node();
        if (!node->right) node->right = new Node();
        node->left->peak += node->lazy;  node->left->lazy += node->lazy;
        node->right->peak += node->lazy; node->right->lazy += node->lazy;
        node->lazy = 0;
    }

    int query(Node* node, int lo, int hi, int ql, int qr) {
        if (ql <= lo && hi <= qr) return node->peak;
        push(node);
        int mid = lo + (hi - lo) / 2, best = 0;
        if (ql <= mid && node->left) best = std::max(best, query(node->left, lo, mid, ql, qr));
        if (qr > mid && node->right) best = std::max(best, query(node->right, mid + 1, hi, ql, qr));
        return best;
    }

    void update(Node* node, int lo, int hi, int ql, int qr, int v) {
        if (ql <= lo && hi <= qr) { node->peak += v; node->lazy += v; return; }
        push(node);
        int mid = lo + (hi - lo) / 2;
        if (ql <= mid) { if (!node->left) node->left = new Node(); update(node->left, lo, mid, ql, qr, v); }
        if (qr > mid) { if (!node->right) node->right = new Node(); update(node->right, mid + 1, hi, ql, qr, v); }
        node->peak = std::max(node->left ? node->left->peak : 0,
                              node->right ? node->right->peak : 0);
    }

public:
    /**
     * @param startTime booking start
     * @param endTime   booking end (exclusive)
     * @return          true if no triple-booking results
     */
    bool book(int startTime, int endTime) {
        int end = endTime - 1;
        if (query(root, MIN, MAX, startTime, end) >= 2) return false;
        update(root, MIN, MAX, startTime, end, 1);
        return true;
    }
};
