public class LongestUnivaluePath {
    private int best = 0;

    private int dfs(TreeNode node) {
        if (node == null) return 0;

        int left = dfs(node.left);
        int right = dfs(node.right);

        int cl = node.left != null && node.left.val == node.val ? left + 1 : 0;
        int cr = node.right != null && node.right.val == node.val ? right + 1 : 0;

        best = Math.max(best, cl + cr);        // bend through current node
        return Math.max(cl, cr);               // straight chain upward
    }

    /**
     * @param root tree root
     * @return     length of the longest univalue path (in edges)
     */
    public int longestUnivaluePath(TreeNode root) {
        best = 0;
        dfs(root);
        return best;
    }
}
