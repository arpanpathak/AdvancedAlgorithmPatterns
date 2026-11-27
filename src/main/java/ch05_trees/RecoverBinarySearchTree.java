public class RecoverBinarySearchTree {
    private TreeNode first = null, second = null, prev = null;

    private void dfs(TreeNode node) {
        if (node == null) return;

        dfs(node.left);

        if (prev != null && prev.val > node.val) {
            if (first == null) first = prev;   // first misplaced node
            second = node;                     // second misplaced node
        }
        prev = node;

        dfs(node.right);
    }

    /**
     * @param root BST root with exactly two swapped nodes
     */
    public void recoverTree(TreeNode root) {
        dfs(root);

        int t = first.val;
        first.val = second.val;
        second.val = t;
    }
}
