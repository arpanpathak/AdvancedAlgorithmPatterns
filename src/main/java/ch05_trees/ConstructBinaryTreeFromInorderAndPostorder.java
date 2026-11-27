import java.util.*;

public class ConstructBinaryTreeFromInorderAndPostorder {
    private final Map<Integer, Integer> index = new HashMap<>();
    private int postIdx;

    public TreeNode buildTree(int[] inorder, int[] postorder) {
        index.clear();

        for (int i = 0; i < inorder.length; i++) {
            index.put(inorder[i], i);
        }
        postIdx = postorder.length - 1;
        return build(postorder, 0, inorder.length - 1);
    }

    private TreeNode build(int[] postorder, int left, int right) {
        if (left > right) return null;

        int rootVal = postorder[postIdx--];
        int mid = index.get(rootVal);

        TreeNode node = new TreeNode(rootVal);
        node.right = build(postorder, mid + 1, right);
        node.left = build(postorder, left, mid - 1);
        return node;
    }
}
