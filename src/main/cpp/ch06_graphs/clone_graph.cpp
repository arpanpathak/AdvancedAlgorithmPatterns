#include <unordered_map>
#include <vector>

class CloneGraph {
    std::unordered_map<Node*, Node*> map;

    /**
     * @param node an original graph node (any node of the graph)
     * @return     the deep copy of the graph
     */
    Node* cloneGraph(Node* node) {
        if (node == nullptr) return nullptr;
        if (map.count(node)) return map[node];

        Node* clone = new Node(node->val);        // register before recursing (breaks cycles)
        map[node] = clone;

        for (Node* neighbor : node->neighbors) {
            clone->neighbors.push_back(cloneGraph(neighbor));
        }

        return clone;
    }
};
