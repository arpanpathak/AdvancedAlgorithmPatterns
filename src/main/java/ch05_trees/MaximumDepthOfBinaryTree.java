public class MaximumDepthOfBinaryTree {
    /**
     * @param root the root of the binary tree
     * @return     the maximum depth (longest root-to-leaf node count)
     */
    public int maxDepth(TreeNode root) {
        if (root == null) return 0;
        return 1 + Math.max(maxDepth(root.left), maxDepth(root.right));
    }
}
