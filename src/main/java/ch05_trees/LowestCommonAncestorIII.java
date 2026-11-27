public class LowestCommonAncestorIII {
    static class Node {
        int val;
        Node left, right, parent;
        Node(int v) { val = v; }
    }

    /**
     * @param p first node
     * @param q second node
     * @return  their lowest common ancestor
     */
    public Node lowestCommonAncestor(Node p, Node q) {
        Node a = p, b = q;

        while (a != b) {
            a = a.parent == null ? q : a.parent;
            b = b.parent == null ? p : b.parent;
        }

        return a;
    }
}
