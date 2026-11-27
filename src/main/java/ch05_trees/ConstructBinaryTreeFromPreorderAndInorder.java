import java.util.*;

public class ConstructBinaryTreeFromPreorderAndInorder {
    private final Map<Integer, Integer> index = new HashMap<>();
    private int rootIdx = 0;

    /**
     * @param preorder preorder traversal (roots first)
     * @param inorder  inorder traversal (left, root, right)
     * @return         the rebuilt tree
     */
    public TreeNode buildTree(int[] preorder, int[] inorder) {
        for (int i = 0; i < inorder.length; i++) index.put(inorder[i], i);
        return build(preorder, 0, inorder.length - 1);
    }

    private TreeNode build(int[] preorder, int left, int right) {
        if (left > right) return null;                     // empty range: no subtree

        int rootVal = preorder[rootIdx++];                 // next preorder value is this root
        TreeNode node = new TreeNode(rootVal);
        int mid = index.get(rootVal);
        node.left = build(preorder, left, mid - 1);        // left subtree range
        node.right = build(preorder, mid + 1, right);      // right subtree range
        return node;
    }
}
