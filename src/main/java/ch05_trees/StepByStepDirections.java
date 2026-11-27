public class StepByStepDirections {
    private TreeNode findNode(TreeNode root, int key) {
        if (root == null || root.val == key) return root;
        TreeNode left = findNode(root.left, key);
        return left != null ? left : findNode(root.right, key);
    }

    private TreeNode lca(TreeNode root, TreeNode p, TreeNode q) {
        if (root == null || root == p || root == q) return root;

        TreeNode left = lca(root.left, p, q);
        TreeNode right = lca(root.right, p, q);

        if (left != null && right != null) return root;
        return left != null ? left : right;
    }

    private boolean walk(TreeNode node, TreeNode target, StringBuilder sb, boolean up) {
        if (node == null) return false;
        if (node == target) return true;

        if (walk(node.left, target, sb, up)) { sb.append(up ? 'U' : 'L'); return true; }
        if (walk(node.right, target, sb, up)) { sb.append(up ? 'U' : 'R'); return true; }
        return false;
    }

    /**
     * @param root       tree root
     * @param startValue start node value
     * @param destValue  destination node value
     * @return           U/L/R directions
     */
    public String getDirections(TreeNode root, int startValue, int destValue) {
        TreeNode start = findNode(root, startValue);
        TreeNode dest = findNode(root, destValue);
        TreeNode ancestor = lca(root, start, dest);

        StringBuilder up = new StringBuilder();
        StringBuilder down = new StringBuilder();

        walk(ancestor, start, up, true);
        walk(ancestor, dest, down, false);

        return up.toString() + down.reverse().toString();
    }
}
