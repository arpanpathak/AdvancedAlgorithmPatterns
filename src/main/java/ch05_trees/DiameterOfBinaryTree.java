public class DiameterOfBinaryTree {
    private int max = 0;

    /**
     * @param root tree root
     * @return     longest path between any two nodes (in edges)
     */
    public int diameterOfBinaryTree(TreeNode root) {
        height(root);
        return max;
    }

    private int height(TreeNode node) {
        if (node == null) return -1;                    // edge-based height: null = -1

        int left = height(node.left);
        int right = height(node.right);

        max = Math.max(max, 2 + left + right);          // path through this node
        return 1 + Math.max(left, right);               // this node's height for the parent
    }
}
