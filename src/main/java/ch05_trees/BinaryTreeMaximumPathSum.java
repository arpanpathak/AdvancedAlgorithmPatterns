public class BinaryTreeMaximumPathSum {
    private int ans = Integer.MIN_VALUE;

    /**
     * @param root the root of the binary tree
     * @return     the maximum sum over all paths in the tree
     */
    public int maxPathSum(TreeNode root) {
        getMaxPathSum(root);
        return ans;
    }

    private int getMaxPathSum(TreeNode node) {
        if (node == null) return 0;

        int left = getMaxPathSum(node.left);
        int right = getMaxPathSum(node.right);

        int currentMax = Math.max(Math.max(left, right) + node.val, node.val);  // straight-up
        int maxSoFar = Math.max(currentMax, left + right + node.val);           // through node
        ans = Math.max(maxSoFar, ans);                                          // global best

        return currentMax;                                                      // hand to parent
    }
}
