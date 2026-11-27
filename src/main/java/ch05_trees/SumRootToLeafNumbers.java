public class SumRootToLeafNumbers {
    private int sum = 0;

    private void dfs(TreeNode node, int soFar) {
        if (node == null) return;
        int next = soFar * 10 + node.val;

        if (node.left == null && node.right == null) sum += next;
        else {
            dfs(node.left, next);
            dfs(node.right, next);
        }
    }

    /**
     * @param root tree root
     * @return     sum of all root-to-leaf numbers
     */
    public int sumNumbers(TreeNode root) {
        sum = 0;
        dfs(root, 0);
        return sum;
    }
}
