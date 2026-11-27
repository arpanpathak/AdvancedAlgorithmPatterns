public class BinarySearchTreeToGreaterSumTree {
    private int sum = 0;

    private void dfs(TreeNode node) {
        if (node == null) return;

        dfs(node.right);
        sum += node.val;
        node.val = sum;
        dfs(node.left);
    }

    /**
     * @param root BST root
     * @return     greater-sum tree root
     */
    public TreeNode bstToGst(TreeNode root) {
        sum = 0;
        dfs(root);
        return root;
    }
}
