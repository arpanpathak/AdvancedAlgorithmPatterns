#include <memory>
#include <optional>
#include <string>
#include <unordered_map>

class LeaderboardOrderedStatisticsTree {
    struct Node {
        int score;
        std::string id;
        std::unique_ptr<Node> left;
        std::unique_ptr<Node> right;
        int size = 1;

        Node(int s, std::string i) : score(s), id(std::move(i)) {}
    };

    std::unordered_map<std::string, int> scores;
    std::unique_ptr<Node> root;

    static int sizeOf(const std::unique_ptr<Node>& node) {
        return node ? node->size : 0;
    }

    static bool lessKey(int s1, const std::string& id1, int s2, const std::string& id2) {
        return s1 != s2 ? s1 < s2 : id1 < id2;
    }

    static std::unique_ptr<Node> insert(std::unique_ptr<Node> node, int score, const std::string& id) {
        if (!node) return std::make_unique<Node>(score, id);

        if (lessKey(score, id, node->score, node->id)) {
            node->left = insert(std::move(node->left), score, id);
        } else {
            node->right = insert(std::move(node->right), score, id);
        }
        node->size = sizeOf(node->left) + sizeOf(node->right) + 1;
        return node;
    }

    static Node* minNode(Node* node) {
        while (node->left) node = node->left.get();
        return node;
    }

    static std::unique_ptr<Node> remove(std::unique_ptr<Node> node, int score, const std::string& id) {
        if (!node) return nullptr;

        if (lessKey(score, id, node->score, node->id)) {
            node->left = remove(std::move(node->left), score, id);
        } else if (lessKey(node->score, node->id, score, id)) {
            node->right = remove(std::move(node->right), score, id);
        } else {
            if (!node->left) return std::move(node->right);
            if (!node->right) return std::move(node->left);

            Node* succ = minNode(node->right.get());
            node->score = succ->score;
            node->id = succ->id;
            node->right = remove(std::move(node->right), succ->score, succ->id);
        }
        node->size = sizeOf(node->left) + sizeOf(node->right) + 1;
        return node;
    }

    static std::optional<std::string> findKthLargest(const Node* node, int k) {
        if (!node || k <= 0 || k > node->size) return std::nullopt;

        int rightSize = sizeOf(node->right);
        if (k == rightSize + 1) return node->id;
        if (k <= rightSize) return findKthLargest(node->right.get(), k);
        return findKthLargest(node->left.get(), k - rightSize - 1);
    }

public:
    void updateScore(const std::string& id, int newScore) {
        auto it = scores.find(id);
        if (it != scores.end()) {
            root = remove(std::move(root), it->second, id);
        }
        scores[id] = newScore;
        root = insert(std::move(root), newScore, id);
    }

    std::optional<std::string> getStreamerAtRank(int k) const {
        return findKthLargest(root.get(), k);
    }
};
