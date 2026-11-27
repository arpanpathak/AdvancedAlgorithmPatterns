public class InorderSuccessorInBST {
    /**
     * @param root BST root
     * @param p    target node
     * @return     inorder successor of p
     */
    public TreeNode inorderSuccessor(TreeNode root, TreeNode p) {
        TreeNode successor = null;

        while (root != null) {
            if (p.val < root.val) {
                successor = root;
                root = root.left;
            } else {
                root = root.right;
            }
        }

        return successor;
    }
}
