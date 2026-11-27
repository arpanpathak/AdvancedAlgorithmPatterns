import java.util.*;

public class BoundaryOfBinaryTree {
    public List<Integer> boundaryOfBinaryTree(TreeNode root) {
        List<Integer> result = new ArrayList<>();
        if (root == null) return result;

        result.add(root.val);
        addLeftBoundary(root.left, result);
        addLeaves(root, result, true);

        List<Integer> rightBoundary = new ArrayList<>();
        addRightBoundary(root.right, rightBoundary);
        Collections.reverse(rightBoundary);
        result.addAll(rightBoundary);

        return result;
    }

    private void addLeftBoundary(TreeNode node, List<Integer> result) {
        TreeNode current = node;

        while (current != null) {
            if (current.left != null || current.right != null) {
                result.add(current.val);
            }
            current = (current.left != null) ? current.left : current.right;
        }
    }

    private void addLeaves(TreeNode node, List<Integer> result, boolean isRoot) {
        if (node == null) return;
        if (node.left == null && node.right == null && !isRoot) {
            result.add(node.val);
            return;
        }
        addLeaves(node.left, result, false);
        addLeaves(node.right, result, false);
    }

    private void addRightBoundary(TreeNode node, List<Integer> result) {
        TreeNode current = node;

        while (current != null) {
            if (current.left != null || current.right != null) {
                result.add(current.val);
            }
            current = (current.right != null) ? current.right : current.left;
        }
    }
}
