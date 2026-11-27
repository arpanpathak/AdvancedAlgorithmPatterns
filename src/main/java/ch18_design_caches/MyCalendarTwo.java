public class MyCalendarTwo {
    private static class Node {
        int peak = 0, lazy = 0;
        Node left, right;
    }

    private final Node root = new Node();
    private final int MIN = 0, MAX = 1_000_000_000;

    /**
     * @param startTime booking start
     * @param endTime   booking end (exclusive)
     * @return          true if no triple-booking results
     */
    public boolean book(int startTime, int endTime) {
        int end = endTime - 1;

        if (query(root, MIN, MAX, startTime, end) >= 2) return false;

        update(root, MIN, MAX, startTime, end, 1);
        return true;
    }

    private int query(Node node, int lo, int hi, int ql, int qr) {
        if (ql <= lo && hi <= qr) return node.peak;
        push(node);
        int mid = lo + (hi - lo) / 2, best = 0;
        if (ql <= mid && node.left != null) best = Math.max(best, query(node.left, lo, mid, ql, qr));
        if (qr > mid && node.right != null) best = Math.max(best, query(node.right, mid + 1, hi, ql, qr));
        return best;
    }

    private void update(Node node, int lo, int hi, int ql, int qr, int v) {
        if (ql <= lo && hi <= qr) {
            node.peak += v;
            node.lazy += v;
            return;
        }
        push(node);
        int mid = lo + (hi - lo) / 2;
        if (ql <= mid) { if (node.left == null) node.left = new Node(); update(node.left, lo, mid, ql, qr, v); }
        if (qr > mid) { if (node.right == null) node.right = new Node(); update(node.right, mid + 1, hi, ql, qr, v); }
        node.peak = Math.max(node.left == null ? 0 : node.left.peak,
                             node.right == null ? 0 : node.right.peak);
    }

    private void push(Node node) {
        if (node.lazy == 0) return;
        if (node.left == null) node.left = new Node();
        if (node.right == null) node.right = new Node();
        node.left.peak += node.lazy;  node.left.lazy += node.lazy;
        node.right.peak += node.lazy; node.right.lazy += node.lazy;
        node.lazy = 0;
    }
}
