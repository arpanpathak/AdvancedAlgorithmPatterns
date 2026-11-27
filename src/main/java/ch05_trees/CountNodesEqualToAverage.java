public class CountNodesEqualToAverage {
    private int count = 0;

    private int[] dfs(TreeNode node) {
        if (node == null) return new int[]{0, 0};

        int[] left = dfs(node.left);
        int[] right = dfs(node.right);

        int sum = node.val + left[0] + right[0];
        int size = 1 + left[1] + right[1];

        if (node.val == sum / size) count++;
        return new int[]{sum, size};
    }

    /**
     * @param root tree root
     * @return     count of nodes equal to their subtree average
     */
    public int averageOfSubtree(TreeNode root) {
        count = 0;
        dfs(root);
        return count;
    }
}
