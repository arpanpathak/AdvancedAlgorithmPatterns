public class DeleteNodeInABST {
    /**
     * @param root BST root
     * @param key  value to delete
     * @return     new root
     */
    public TreeNode deleteNode(TreeNode root, int key) {
        if (root == null) return null;

        if (key < root.val) { root.left = deleteNode(root.left, key); return root; }
        if (key > root.val) { root.right = deleteNode(root.right, key); return root; }

        if (root.left == null) return root.right;
        if (root.right == null) return root.left;

        root.val = minValue(root.right);                    // successor
        root.right = deleteNode(root.right, root.val);      // delete the successor
        return root;
    }

    private int minValue(TreeNode node) {
        while (node.left != null) node = node.left;
        return node.val;
    }
}
