import java.util.*;

public class CloneGraph {
    private Map<Node, Node> map = new HashMap<>();

    /**
     * @param node an original graph node (any node of the graph)
     * @return     the deep copy of the graph
     */
    public Node cloneGraph(Node node) {
        if (node == null) return null;
        if (map.containsKey(node)) return map.get(node);

        Node clone = new Node(node.val);          // register before recursing (breaks cycles)
        map.put(node, clone);

        for (Node neighbor : node.neighbors) {
            clone.neighbors.add(cloneGraph(neighbor));
        }

        return clone;
    }

    static class Node {
        public int val;
        public List<Node> neighbors = new ArrayList<>();
        public Node(int val) { this.val = val; }
    }
}
