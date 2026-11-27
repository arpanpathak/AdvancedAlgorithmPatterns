import java.util.*;

public class MaximumWidthOfBinaryTree {
    private record IndexedNode(TreeNode node, long index) {}

    public int widthOfBinaryTree(TreeNode root) {
        if (root == null) return 0;

        Deque<IndexedNode> queue = new ArrayDeque<>();
        queue.offer(new IndexedNode(root, 0L));
        long maxWidth = 0;

        while (!queue.isEmpty()) {
            int size = queue.size();
            long left = queue.peek().index();
            long right = left;

            for (int i = 0; i < size; i++) {
                IndexedNode current = queue.poll();
                long normalized = current.index() - left;
                right = current.index();

                if (current.node().left != null) {
                    queue.offer(new IndexedNode(current.node().left, 2 * normalized + 1));
                }
                if (current.node().right != null) {
                    queue.offer(new IndexedNode(current.node().right, 2 * normalized + 2));
                }
            }

            maxWidth = Math.max(maxWidth, right - left + 1);
        }

        return (int) maxWidth;
    }
}
