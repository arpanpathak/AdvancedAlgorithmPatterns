public class MaximumSumBSTInBinaryTree {
    private record Result(boolean isBst, int sum, int min, int max) {}

    private int maxSum = 0;

    public int maxSumBST(TreeNode root) {
        maxSum = 0;
        dfs(root);
        return maxSum;
    }

    private Result dfs(TreeNode node) {
        if (node == null) {
            return new Result(true, 0, Integer.MAX_VALUE, Integer.MIN_VALUE);
        }

        Result left = dfs(node.left);
        Result right = dfs(node.right);

        if (left.isBst && right.isBst && node.val > left.max && node.val < right.min) {
            int sum = node.val + left.sum + right.sum;
            maxSum = Math.max(maxSum, sum);
            return new Result(
                true,
                sum,
                Math.min(node.val, left.min),
                Math.max(node.val, right.max)
            );
        }

        return new Result(false, 0, 0, 0);
    }
}
