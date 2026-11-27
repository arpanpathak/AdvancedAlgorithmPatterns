public class RangeSumOfBST {
    private int sum = 0;

    private void dfs(TreeNode node, int low, int high) {
        if (node == null) return;

        if (node.val > low) dfs(node.left, low, high);
        if (node.val >= low && node.val <= high) sum += node.val;
        if (node.val < high) dfs(node.right, low, high);
    }

    /**
     * @param root BST root
     * @param low  range lower bound
     * @param high range upper bound
     * @return     sum of values in [low, high]
     */
    public int rangeSumBST(TreeNode root, int low, int high) {
        sum = 0;
        dfs(root, low, high);
        return sum;
    }
}
