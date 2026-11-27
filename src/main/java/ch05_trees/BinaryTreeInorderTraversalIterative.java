import java.util.*;

public class BinaryTreeInorderTraversalIterative {
    /**
     * @param root the root of the binary tree
     * @return     the in-order (left, node, right) node values
     */
    public List<Integer> inorderTraversal(TreeNode root) {
        Deque<TreeNode> stack = new ArrayDeque<>();
        List<Integer> result = new ArrayList<>();
        TreeNode current = root;

        while (current != null || !stack.isEmpty()) {
            while (current != null) {            // descend the left spine
                stack.push(current);
                current = current.left;
            }
            current = stack.pop();               // leftmost unvisited node
            result.add(current.val);             // visit
            current = current.right;             // now its right subtree
        }

        return result;
    }
}
