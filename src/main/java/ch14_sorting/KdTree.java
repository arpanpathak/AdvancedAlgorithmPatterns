import java.util.*;

class KDTree {
    static class Node {
        double[] p; int depth; Node left, right;
        Node(double[] p, int depth) { this.p = p; this.depth = depth; }
    }

    private Node root;

    public void insert(double[] point) { root = insert(root, point, 0); }

    private Node insert(Node node, double[] p, int depth) {
        if (node == null) return new Node(p, depth);
        int axis = depth % 2;
        if (p[axis] < node.p[axis]) node.left = insert(node.left, p, depth + 1);
        else node.right = insert(node.right, p, depth + 1);
        return node;
    }

    /**
     * @param query the query point [x, y]
     * @param k     number of neighbors to return
     * @return      the k nearest points, nearest first
     */
    public List<double[]> findKNearest(double[] query, int k) {
        PriorityQueue<double[]> heap = new PriorityQueue<>(
            (a, b) -> Double.compare(distSq(b, query), distSq(a, query)));  // max-heap
        search(root, query, k, heap);
        List<double[]> out = new ArrayList<>(heap);
        out.sort(Comparator.comparingDouble(a -> distSq(a, query)));
        return out;
    }

    private void search(Node node, double[] q, int k, PriorityQueue<double[]> heap) {
        if (node == null) return;
        double d = distSq(node.p, q);
        if (heap.size() < k) heap.add(node.p);
        else if (d < distSq(heap.peek(), q)) { heap.poll(); heap.add(node.p); }

        int axis = node.depth % 2;
        boolean goLeft = q[axis] < node.p[axis];
        search(goLeft ? node.left : node.right, q, k, heap);

        double split = (q[axis] - node.p[axis]);
        if (heap.size() < k || split * split < distSq(heap.peek(), q)) {
            search(goLeft ? node.right : node.left, q, k, heap);
        }
    }

    private static double distSq(double[] a, double[] b) {
        double dx = a[0] - b[0], dy = a[1] - b[1];
        return dx * dx + dy * dy;
    }
}
