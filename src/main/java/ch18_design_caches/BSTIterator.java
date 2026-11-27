import java.util.*;

public class BSTIterator {
    private final Deque<TreeNode> stack = new ArrayDeque<>();

    public BSTIterator(TreeNode root) {
        pushLeft(root);
    }

    private void pushLeft(TreeNode node) {
        while (node != null) {
            stack.push(node);
            node = node.left;
        }
    }

    /**
     * @return the next smallest value
     */
    public int next() {
        TreeNode node = stack.pop();
        pushLeft(node.right);           // the right subtree's left spine
        return node.val;
    }

    /**
     * @return true iff a next value exists
     */
    public boolean hasNext() {
        return !stack.isEmpty();
    }
}
